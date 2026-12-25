"""Measure true radiator tip distances and screen-space changes at the cut."""
import numpy as np,subprocess as sp,sys
from pathlib import Path
def phase(t):
    v=7.25/33
    x=max(0,min(1,(t-28)/10))
    return 25.75+v*t+(1-v)*10*x**3*(1-.5*x) if t<38 else t
def measure(s):
    p=Path('out/v9/parts/1536_S19.mp4')
    q=Path('out/v10/parts/1536_S19.mp4')
    data=np.fromfile('out/v9/transit/eagle.bin',dtype='f',count=64*23*12).reshape(64,23,3,4)
    # Last hinge + panel length, transformed to world-space at each exposure.
    tip=np.einsum('nij,j->ni',data[:,7,:,:],[-56.,0.,27.,1.])
    t=np.arange(64)
    for name,file,f in [('v9',p,t),('v10',q,np.array([phase(x) for x in t]))]:
        u=np.stack([np.interp(f,t,a) for a in tip.T],1)
        radius=np.linalg.norm(u[:,1:],axis=1)
        print(name,'tip radius at 0,12,24,35',np.round(radius[[0,12,24,35]],1),'peak radial m/s',np.round(np.diff(radius).max()*24,1),flush=True)
        a=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-threads','1','-filter_threads','1','-i',str(file),'-vf','crop=3840:1600:0:280,scale=960:400:flags=area,format=gray','-f','rawvideo','-']),np.uint8).reshape(64,400,960).astype('f')
        e=np.abs(np.diff(a,axis=0)).mean((1,2))
        print('Pre-ignition mean pixel change',round(float(e[:35].mean()),2),'peak',round(float(e[:35].max()),2),'at',e[:35].argmax()+1)
        print('Peak global change at',e.argmax()+1,'change 35–41',np.round(e[34:41],2))
        jet=(a[:,214:400,0:255]>218).sum((1,2))
        print('Bright exhaust pixels 34..40',jet[34:41],flush=True)
        assert min(e)>.01 and jet[38]>jet[35]+120
if __name__=='__main__':measure('S19')
