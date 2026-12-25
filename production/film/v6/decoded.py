"""Contrast v5 and v6 after the final grade, lettering and AVC encode.
Use world-coordinate probe points that are clear of the direct text.
"""
from steadiness import ROOT,OUT,PATCHES,project,stats
import json,subprocess as sp,sys,numpy as np
WINDOWS={'West aisle':(4,22),'Left LED':(4,35),'Upper LED':(48,93),
 'Approach':(90,108),'Aisle':(117,144),'Focus pull':(145,159),'High LED':(141,175)}
H,W=800,1920
def patches(movie):
    params=['ffmpeg','-v','error','-nostdin','-threads','2','-filter_threads','1','-i',str(movie),
            '-frames:v','183','-an','-vf','crop=3840:1600:0:280,extractplanes=y,scale=1920:800:flags=area',
            '-pix_fmt','gray','-f','rawvideo','pipe:1']
    cams=np.loadtxt(ROOT/'v6/poses.txt')
    samples={name:[] for name in WINDOWS}
    grid=np.mgrid[-1:1:19j,-1:1:23j].reshape(2,-1).T
    with sp.Popen(params,stdout=sp.PIPE) as p:
        for f in range(183):
            frame=np.frombuffer(p.stdout.read(W*H),np.uint8).reshape(H,W)
            for name,_,_,xyz,dx,dy in PATCHES:
                s,t=WINDOWS[name]
                if f<s or f>t:continue
                pts=project(cams[f],xyz+np.column_stack((grid*(dx,dy),np.zeros(len(grid)))))
                x,y=np.floor(pts).astype(int).T
                u,v=(pts-np.floor(pts)).T
                a=frame[y,x]*(1-u)+frame[y,x+1]*u
                b=frame[y+1,x]*(1-u)+frame[y+1,x+1]*u
                samples[name].append((a*(1-v)+b*v-16)*(255/219))
        assert p.wait()==0
    return samples
def main():
    part='--part' in sys.argv
    a,b=[patches(ROOT/x/('parts/0000_A1.mp4' if part else 'site/Sparrow-4K.mp4')) for x in ('v5','v6')]
    if '--test-dome' in sys.argv:b=patches(ROOT/'v6/qc/dome-codec/0000_A1.mp4')
    report={'input':'AVC parts' if part else 'full masters','method':'Decode luma, area-average to 1920 x 800 active. Track the same scene points in each version. Report RMS of second difference divided by sqrt(6). Values include compression, grading and fades.','patches':{}}
    for name in a:
        sample=np.stack((a[name],b[name]),axis=1)
        data=stats(sample)
        report['patches'][name]={'frames':WINDOWS[name],**data}
        print(name,WINDOWS[name],np.round(data['pixel_rms'],3),round(data['lower_pct'],1),'%')
    (OUT/('dome-codec/test.json' if '--test-dome' in sys.argv else 'decoded-a1.json')).write_text(json.dumps(report,default=lambda x:x.tolist(),indent=2)+'\n')
if __name__=='__main__':main()
