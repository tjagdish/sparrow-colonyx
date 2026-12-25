# change from frame to frame: a jump shows as a spike against its neighbours
import numpy as np, glob, sys
from PIL import Image
for s in sys.argv[1:]:
    fs=sorted(glob.glob(f'out/film/{s}/*.png')); A=[np.asarray(Image.open(f).convert('RGB').resize((480,200),Image.BOX)).astype(np.float32) for f in fs]
    d=np.array([np.abs(a-b).mean() for a,b in zip(A,A[1:])]); m=np.array([a.mean() for a in A]); loc=np.array([np.median(d[max(0,i-3):i+4]) for i in range(len(d))]); r=d/np.maximum(loc,.15); i=int(r.argmax())
    print(f'{s}: {len(fs)} frames, median {np.median(d):.2f} max {d.max():.2f}, worst jump x{r.max():.2f} at {fs[i][-8:-4]}, brightness {m.min():.0f}-{m.max():.0f}, darkest frame {fs[int(m.argmin())][-8:-4]}')
