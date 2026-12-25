"""Resolve S22 Blender plates with v5 colour. Use the full, un-faded take."""
from pathlib import Path
import os,sys,inspect,time
root=Path(__file__).resolve().parents[3]
os.chdir(root)
for k in ['OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
sys.dont_write_bytecode=True
sys.path.insert(0,str(root/'film/v5'))
sys.argv=['film','final']
import numpy as np
import cut
sys.path[:0]=[str(root/'film')]
import edit
edit.WORDS=[]
edit.EM=None
out=root/'out/v6/finale'
plates=out/'plates'
plates.mkdir(exist_ok=True,parents=True)
code=inspect.getsource(edit.finish).replace('s = a[::4, ::4]', 's = a[::4, ::4] * (1 - avg) + a.reshape(200,4,480,4,3).sum(axis=3).sum(axis=1)*(.0625*avg)')
assert 'avg' in code
exec(code,edit.__dict__)
assert cut.at('S22',0)==1920
start=time.monotonic()
for f in range(192):
    p=plates/f'{f:04d}.rgb'
    if p.exists() and p.stat().st_size==1920*800*3:continue
    edit.avg=max(0,min(1,(f-55)/26.))
    if f<56:
        a=np.frombuffer(edit.frame(1920+f),np.uint8).reshape(1080,1920,3)[140:940]
    else:
        a=np.uint8(edit.finish(edit.src('S22',f),'S22',f)*255+.5)
    a.tofile(p)
    if f%24==23: print('Plate',f,'elapsed',round(time.monotonic()-start,2),flush=True)
