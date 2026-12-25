"""Prepare typography and the source celestial environment for the title compositor."""
from pathlib import Path
import os
for k in ['OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[k]='1'
import numpy as np
from PIL import ImageFont,ImageDraw,Image,ImageFilter
from scipy.spatial.transform import Rotation
root=Path(__file__).resolve().parents[3];os.chdir(root)
out=Path('out/v6/finale')
( out/'plates').mkdir(exist_ok=True,parents=True)
# Identical NASA map and world rotation to the 38 mm camera on the original S22.
sky=np.load('site/galaxy.npy',mmap_mode='r')
assert sky.shape==(3072,6144,3)
with open(out/'galaxy.f32','wb') as stream:
    for i in range(0,len(sky),32):np.float32(sky[i:i+32]).tofile(stream)
np.float32(Rotation.from_euler('xyz',[.50,.35,2.5]).as_matrix()).tofile(out/'camera.f32')
# Native texture for the emblem. Prefilter it once, keeping its original transparency.
em=Image.open('site/emblem.png').crop((120,90,1134,960)).convert('RGBA')
em=em.resize((600,515),Image.Resampling.LANCZOS)
np.asarray(em.convert('RGBa')).tofile(out/'emblem.rgba')
# Closing line, p.638 of the local transcription. Centre optically using the ink bounds.
line='May our blink not be forgotten.'
S=3; W,H=3840,400
font=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',S*128,index=5)
A=Image.new('L',(S*W,S*H));d=ImageDraw.Draw(A)
tracking=.051*128*S
adv=[font.getlength(ch)+tracking for ch in line]
pen=(S*W-sum(adv)+tracking)/2
for ch,a in zip(line,adv):
    d.text((pen,250*S),ch,font=font,fill=255,anchor='ls')
    pen+=a
A=A.resize((W,H),Image.Resampling.LANCZOS)
print('Closing quote',A.getbbox())
with open(out/'quote.dat','wb') as f:
    np.asarray(A).tofile(f);np.asarray(A.filter(ImageFilter.GaussianBlur(12))).tofile(f)
