"""Audit decoded video luma and compare matched frames with the preceding edition."""
import subprocess as sp, numpy as np
from pathlib import Path
import sys,os
os.chdir(Path(__file__).resolve().parents[2])
orig=Path('out/v6/parts')
new=Path('out/v8/space')
out=Path('out/v8/qc')
examples={'1472_VP':12,'1536_S19':55,'1600_LP':50,'1792_S21':92}
ff=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-threads','2','-filter_threads','1','-filter_complex_threads','1']
def luma(f):
    # Diagnostic only. Reject moving edges and dark full-black pixels. This is not a perceptual score.
    raw=sp.check_output([*ff,'-i',str(f),'-vf','crop=3840:1600:0:280,scale=960:400:flags=area,format=gray','-f','rawvideo','-'])
    x=np.frombuffer(raw,dtype=np.uint8).reshape(-1,400,960).astype(np.int16)
    assert len(x)==(128 if 'S21' in f.name else 64)
    y=x[5:100 if 'S21' in f.name else -3]
    if 'LP' in f.name: y=y[0:30]
    if 'S19' in f.name: y=y[0:28]
    c=y[1:-1,1:-1,1:-1]
    good=(c>=6)&(c<=155)
    for a in (y[:,:,:-2],y[:,:,2:]):good &= np.abs(c-a[1:-1,1:-1])<=3
    for a in (y[:,:-2],y[:,2:]):good &= np.abs(c-a[1:-1,:,1:-1])<=3
    k=y[:-2,1:-1,1:-1];j=y[2:,1:-1,1:-1]
    good &= np.abs(k-j)<=4
    err=np.abs(2*c-k-j)[good]/2
    print(f.name,'mean Y',round(float(y.mean()),2),'quiet-pixel samples',len(err),'mean abs time residual',round(float(err.mean()),3) if len(err) else None,'p99',np.percentile(err,99) if len(err) else None,'peak mean shift',float(np.abs(np.diff(x.mean((1,2)))).max()))
    if f.parent==orig: return
    if 'VP' in f.name:
        assert np.max(abs(np.diff(x.mean((1,2)))))<10
    assert not (np.abs(x[1:]-x[:-1]).sum(axis=(1,2))==0).any(), f
def compare():
    inputs=[];filters=[];tiles=''
    for k,(shot,frame) in enumerate(examples.items()):
        for j,folder in enumerate([orig,new]):
            idx=2*k+j
            inputs+=['-threads','1','-ss',str(frame/24),'-i',str(folder/(shot+'.mp4'))]
            filters+=[f'[{idx}:v]trim=end_frame=1,setpts=PTS-STARTPTS,crop=3840:1600:0:280,scale=1200:500:flags=lanczos+accurate_rnd:in_color_matrix=bt709:out_color_matrix=bt601:out_range=full,format=yuvj444p,pad=1208:508:4:4:black[t{idx}]']
            tiles+=f'[t{idx}]'
    filters+=[tiles+'xstack=inputs=8:grid=2x4']
    sp.run([*ff,*inputs,'-filter_complex',';'.join(filters),'-frames:v','1','-q:v','2','-map_metadata','-1',str(out/'Sparrow-Orbit-Comparison.jpg')],check=True)
for shot in examples:
    if len(sys.argv)>1 and shot[5:] not in sys.argv: continue
    for folder in [orig,new]:luma(folder/(shot+'.mp4'))
if len(sys.argv)==1:compare()
