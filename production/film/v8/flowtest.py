"""Read-only diagnostic for shimmering edges, exposure steps and motion in decoded shots."""
import cv2 as cv, numpy as np, subprocess as sp, sys
from pathlib import Path
cv.setNumThreads(1)
w,h=1440,600
y,x=np.mgrid[:h,:w].astype('float32')
coords=np.stack((x,y),2)
flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
flow.setFinestScale(1)
def read(file):
    video=sp.check_output(['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1','-i',file,'-vf',f'crop=3840:1600:0:280,scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'])
    return np.frombuffer(video,'uint8').reshape(-1,h,w)
def scan(file):
    a=read(file)
    d1=[];levels=[];jumps=[];bright=[];low=[];mid=[];out=[]
    frames=range(6,len(a)-2)
    if 'S21' in file.name:frames=range(2,106)
    if 'LP' in file.name:frames=range(4,32)
    if 'S19' in file.name:frames=range(3,35)
    for i in frames:
        b=a[i]
        c=b.astype('float32')
        # Align both neighbors to the current view. Occlusions and specular changes
        # still contribute, so compare in motion as well as reading the diagnostic.
        mapped=[]
        for f in (i-1,i+1):
            offset=flow.calc(b,a[f],None)
            mapped.append(cv.remap(a[f],coords+offset,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT).astype('float32'))
        diff=c-(mapped[0]+mapped[1])*.5
        hf=np.abs(diff-cv.GaussianBlur(diff,(5,5),1.1))
        raw=np.abs(a[i-1].astype('float32')-c)
        levels.append(np.mean(c));d1.append(np.mean(hf));jumps.append(np.mean(raw))
        bright.append(np.mean(hf>5)*100)
        low.append(np.mean(hf[(c>3)&(c<34)]) if np.any((c>3)&(c<34)) else 0)
        out.append(np.percentile(hf,99.9))
        mid.append(np.mean(hf[:,w//3:2*w//3]))
    print(str(file),'luma, unaligned change, motion-aligned detail change, darks, center, p99.9, %>5')
    print(np.round([np.mean(m) for m in [levels,jumps,d1,low,mid,out,bright]],3),'peak at',frames[np.argmax(bright)])
for label in sys.argv[1:]:
    for tree in ['v6/parts','v8/space']:
        scan(next((Path('out')/tree).glob('*_'+label+'.mp4')))
