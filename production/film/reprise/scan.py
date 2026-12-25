"""Optical and tonal checks on every picture of the old and new cut."""
from pathlib import Path
import sys,numpy as np,cv2 as cv,subprocess as sp,csv,re
sys.path.insert(0,'film/v6')
from timeline import CUT, START
cv.setNumThreads(1)
W,H=576,240
cmd=['ffmpeg','-v','error','-xerror','-nostdin','-filter_threads','1','-threads','2','-i']
out=Path('out/reprise/qc')
base=Path('out/v9/site')
def frames(file):
    return np.frombuffer(sp.check_output(cmd+[str(file),'-vf',f'crop=3840:1600:0:280,scale={W}:{H}:flags=area,format=gray','-f','rawvideo','-']),'uint8').reshape(-1,H,W)
def source(label):
    if label=='partial':
        old=source('v9')
        buf=old.copy()
        for path in sorted(Path('out/reprise/parts').glob('*_*.mp4')):
            if 'build' in path.name:continue
            i=int(path.name[:4])
            take=frames(path)
            buf[i:i+len(take)]=take
        return buf
    cache=out/(label+'-review.raw')
    src=Path('out')/label/'site/Sparrow-4K.mp4'
    if not cache.exists() or cache.stat().st_mtime<src.stat().st_mtime:
        frames(src).tofile(cache)
    return np.memmap(cache,dtype=np.uint8,mode='r').reshape(2304,H,W)
flow=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_FAST)
flow.setFinestScale(1)
y,x=np.mgrid[:H,:W].astype(np.float32)
coords=np.stack([x,y],2)
def statistics(a):
    prev=a[0]
    for i,cur in enumerate(a):
        before=prev
        prev=cur
        l=cur.astype(np.float32)
        delta=np.abs(l-before)
        base=[l.mean(),(cur<2).mean(),(cur>250).mean(),delta.mean(),delta.max(),abs(l-cv.GaussianBlur(l,(7,7),1.35)).mean()]
        if i>0 and i+1<len(a):
            repro=[]
            for other in [before,a[i+1]]:
                v=flow.calc(cur,other,None)
                repro.append(cv.remap(other,coords+v,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE))
            residual=l-.5*(repro[0].astype('f')+repro[1])
            err=abs(residual-cv.GaussianBlur(residual,(5,5),1.2))
            base.extend([err.mean(),(err>5).mean(),err.reshape(10,24,24,24).mean((1,3)).max()])
        else:base.extend([0,0,0])
        yield base
label=sys.argv[1]
v8=source('v9')
new=source(label)
assert v8.shape==new.shape
def detail(x):return [round(float(v),5) for v in x]
notes=[]
with (out/(label+'-check.csv')).open('w') as f:
    writer=csv.writer(f)
    writer.writerow(['frame','shot','version','luma','black','clipped','mean delta','max delta','detail','moving residual','high residual fraction','peak tile'])
    for start,(shot,first,n) in zip(START,CUT):
        old,now=v8[start:start+n],new[start:start+n]
        a=np.array(list(statistics(old)))
        b=np.array(list(statistics(now))) if not np.array_equal(old,now) else a
        for j in range(n):
            for version,record in [('v9',a),(label,b)]:writer.writerow([start+j,shot,version]+detail(record[j]))
            if j and b[j,4]==0 and a[j,4]>0 and b[j,0]>4:notes.append(('stationary',start+j))
            if abs(a[j,0]-b[j,0])>38:notes.append(('large change',start+j))
            if b[j,3]-a[j,3]>9:notes.append(('step',start+j))
        if a is b:print(start,shot,n,'identical',flush=True);continue
        print(start,shot,n,'luma/clip%/detail/residual/edges>5%',flush=True)
        for k in [a,b]:
            print('   ',np.round(np.mean(k[:,[0,2,5,6,7]],axis=0)*[1,100,1,1,100],3),flush=True)
        if shot=='HB':
            for k in [old,now]:print('road contrast',round(float(np.std(k[:,148:,194:437])),2))
        if shot=='NY':
            for k in [old,now]:print('last 32 frames lower city spread',round(float(np.std(k[-32:,128:,75:493])),2))
        if shot=='S14':
            for k in [old,now]:print('carving high percentile',np.percentile(k[20:89,57:195,148:464],99.9))
        if shot in ['A1','S21','S19','WI','S13']:
            lo,hi={'A1':(157,211),'S21':(43,69),'S19':(51,59),'WI':(2,30),'S13':(13,92)}[shot]
            print('motion detail',start+lo,start+hi-1,[round(float(k[lo:hi,6].mean()),3) for k in [a,b]])
print('Flags',notes[:25],len(notes),'frames',len(new))
