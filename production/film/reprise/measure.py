from pathlib import Path
import numpy as np,sys,subprocess as sp,cv2
cv2.setNumThreads(1)
def load(src,start=0,count=40):
    cmd=['ffmpeg','-nostdin','-threads','2','-filter_threads','1','-v','error','-ss',str(start/24),'-i',src,'-vf','crop=3840:1600,scale=960:400:flags=area,format=gray','-frames:v',str(count),'-f','rawvideo','-']
    return np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,400,960)
for source in ['v9','reprise']:
    a=load('out/'+source+'/parts/0920_S11.mp4')
    print(source,'active frame mean',a[10:15].mean((1,2)).round(2),'near white %',((a[10:15]>=245).mean((1,2))*100).round(3))
    print('flash shadow luma right',(a[10:15,:,640:]).mean((1,2)).round(2))
    core=a[26:38,100:210,230:330]
    print('late smoke levels',np.percentile(core,[5,50,95]),'stddev',np.std(core))
if len(sys.argv)>1:
    a=load('out/reprise/parts/0960_S12.mp4',32,32)
    assert len(a)==32
    d=np.abs(a[1:].astype(float)-a[:-1]).mean((1,2))
    assert min(d)>.01
    print('rabbit frame deltas',np.round(d,3))
