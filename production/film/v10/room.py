"""Camera originals from the previous production. Composite before the new type pass."""
import os,sys
from pathlib import Path
os.environ['VECLIB_MAXIMUM_THREADS']='1'
os.environ['ALT_S03']='../v5/render/S03'
sys.path.insert(0,'film/v6')
import timeline as tl
shot=sys.argv[1]
sys.argv=['print','final']
sys.path.insert(0,'film')
import edit
edit.GRAIN=0
edit.CUT=tl.CUT
edit.START=tl.START
edit.WORDS=[]
st,k,length,count=tl.jobs[shot]
dest=Path('out/v10/clean')/shot
dest.mkdir(exist_ok=True,parents=True)
for i in range(count):
    f=k+i
    file=dest/f'{i:04}.rgb'
    if file.exists() and file.stat().st_size==1920*800*3:continue
    if i<length:
        assert (Path('out/v5/render' if shot=='S03' else 'out/film')/shot/f'{f:04}.png').is_file()
    buf=edit.frame(st+i)
    assert len(buf)==1920*1080*3
    file.write_bytes(buf[140*1920*3:-140*1920*3])
    if i%16==0: print(shot,i,flush=True)
