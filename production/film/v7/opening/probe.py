"""Compare the same fixed world-space lamp and floor probes used by v6."""
from pathlib import Path
import sys
sys.path.insert(0,"film/v6")
import decoded
import json
import numpy as np
out=Path("out/v7/opening")
file=out/"0000_A1.mp4"
data = [decoded.patches(Path("out/v6/parts/0000_A1.mp4")), decoded.patches(file)]
result={}
for patch in data[0]:
    samples=np.stack([x[patch] for x in data],axis=1)
    scores=decoded.stats(samples)
    print(patch, np.round(scores["pixel_rms"],3), np.round(scores["mean_rms"],3))
    result[patch]={"frames":decoded.WINDOWS[patch],**scores}
(out/"qc/fixed.json").write_text(json.dumps(result,default=lambda val:val.tolist(),indent=2)+"\n")
