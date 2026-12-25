"""Check the second half of the finished city reveal once the words have gone."""
from inspect_ny import build,analyze,flag,report,ROOT,QC,gaussian_filter,np,sp,json
from lines import lines
from timeline import jobs
def main():
    film=ROOT/'out/v6/parts/0256_NY.mp4'
    first=lines[5][0]-jobs['NY'][0]
    count=jobs['NY'][2]-first
    assert count==35
    cmd=['ffmpeg','-nostdin','-threads','2','-filter_threads','1','-v','error','-ss',str(first/24),'-i',str(film),
         '-an','-vf','crop=3840:1600:0:280,extractplanes=y','-pix_fmt','gray','-f','rawvideo','-']
    probe=build();probe.configure(6,first)
    xy=np.empty((480*200,7),dtype=np.float32)
    plates=[];rows=[]
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for i in range(first,first+count):
            incoming=proc.stdout.read(3840*1600)
            assert len(incoming)==3840*1600
            lum=(np.frombuffer(incoming,np.uint8).reshape(1600,3840).astype(np.float32)-16)*(255./219)
            match=(lum[::2,::2]+lum[::2,1::2]+lum[1::2,::2]+lum[1::2,1::2])*.25
            rows.append(dict(frame=i,mean=float(lum.mean()),repeat=bool(plates and np.array_equal(lum,plates[-1][0]))))
            plates.append((lum,gaussian_filter(match,.9)))
            if len(plates)>=3:
                n=probe.tracks_for(i,xy.ctypes.data)
                rows[-2].update(analyze(plates,xy[:n]))
                plates.pop(0)
        assert proc.wait()==0
    results=report(rows);alarms=flag(rows)
    out={'first':first,'count':count,'flags':alarms,'medians':results,'details':rows}
    (QC/'encoded-skyline.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Clear skyline, encoded',first,count,results['walls'],alarms)
if __name__=='__main__':main()
