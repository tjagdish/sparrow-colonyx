"""Compare the same fixed world-space lamp and floor probes used by v7."""
from pathlib import Path
import sys
sys.path.insert(0,"film/v6")
import decoded
import json
import numpy as np
out=Path("out/v9/opening")
file=Path("out/v9/parts/0000_A1.mp4")
data = [decoded.patches(Path("out/v7/opening/0000_A1.mp4")), decoded.patches(file)]
result={}
for patch in data[0]:
    samples=np.stack([x[patch] for x in data],axis=1)
    scores=decoded.stats(samples)
    print(patch, np.round(scores["pixel_rms"],3), np.round(scores["mean_rms"],3))
    result[patch]={"frames":decoded.WINDOWS[patch],**scores}
(out/"qc/fixed.json").write_text(json.dumps(result,default=lambda val:val.tolist(),indent=2)+"\n")

# At f181 the top crossbar passes exactly at the height of "AND YET,".
# Sample the left side of the same bar clear of the text, then letter interiors.
import subprocess as sp
def label_crop(path):
    args=['ffmpeg','-v','error','-nostdin','-threads','1','-filter_threads','1',
          '-ss','7.540000','-i',str(path),'-frames:v','1','-an','-vf',
          'crop=1100:136:1280:904,extractplanes=y','-threads','1','-pix_fmt',
          'gray','-f','rawvideo','pipe:1']
    y=np.frombuffer(sp.check_output(args),np.uint8).reshape(136,1100)
    return np.clip((y.astype(float)-16)*255/219,0,255)
def crossing():
    prev=label_crop('out/v7/opening/0000_A1.mp4')
    curr=label_crop(file)
    # This portion of the lamp is clear of lettering.
    bars=[a[44:96,80:256] for a in (prev,curr)]
    letters=[a[:,330:952] for a in (prev,curr)]
    bright=letters[0]>215
    assert bright.sum()>2500
    levels=dict(frame=181,bar_luma_p95=[np.percentile(a,95) for a in bars],
                letter_interior_luma=[np.mean(a[bright]) for a in letters])
    print('f181',levels)
    (out/'qc/crossing.json').write_text(json.dumps(levels,indent=2)+'\n')
crossing()
