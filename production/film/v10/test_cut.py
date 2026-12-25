"""Compare both delivered edits by presentation time. Never open the manuscript."""
from pathlib import Path
from subprocess import check_output
import json
ROOT = Path(__file__).resolve().parents[2]

def packets(version):
    movie=ROOT/'out'/version/'site'/'Sparrow-4K.mp4'
    data=json.loads(check_output(['ffprobe','-v','error','-show_packets','-show_data_hash','sha256',
        '-show_entries','packet=stream_index,pts_time,duration_time,data_hash','-of','json',movie]))
    out=[]
    for stream in (0,1):
        frames=sorted((float(p['pts_time']),float(p['duration_time']),p['data_hash'])
                      for p in data['packets'] if p['stream_index']==stream)
        out.append(frames)
    return out

import re
old,music=packets('v9')
new,mix=packets('v10')
assert len(old)==len(new)==2304
assert music==mix and len(mix)==4501
def manifest(version):
    base=ROOT/'out'/version/'site'
    return [(base/n).resolve() for n in re.findall(r"file '([^']+)'",(base/'edit.txt').read_text())]
p,q=manifest('v9'),manifest('v10')
assert [f.name for f in p]==[f.name for f in q]
assert len(q)==len(set(q))==25
bounds=[int(f.name[:4]) for f in q]+[2304]
revised=[(bounds[i],bounds[i+1]) for i in range(25) if p[i]!=q[i]]
assert all(p0==q0 or q0.parent==ROOT/'out/v10/parts' for p0,q0 in zip(p,q))
assert revised==[(384,512),(512,576),(576,668),(960,1024),(1024,1176),(1176,1280),
                 (1408,1472),(1536,1600),(1728,1760),(1760,1792)]
assert len(list((ROOT/'out/v10/S062304').glob('*.png')))==64
assert (ROOT/'out/v10/parts/0576_S06.mp4').stat().st_mtime_ns>(ROOT/'out/v10/S062304/0063.png').stat().st_mtime_ns
assert (ROOT/'out/v10/parts/1408_S17.mp4').stat().st_size>0 and (ROOT/'out/v10/ascent/luma.csv').exists()
assert p[-1]==q[-1]
print('Revised',[(a,b) for a,b in revised])
allowed={i for a,b in revised for i in range(a,b)}
changed=set()
for n,(a,b) in enumerate(zip(old,new)):
    assert a[:2]==b[:2],(n,a[:2],b[:2])
    if a[2]!=b[2]:changed.add(n)
assert not changed-allowed, sorted(changed-allowed)
for lo,hi in revised:
    assert len(changed&set(range(lo,hi)))>=(hi-lo)*.70
print('Verified',len(changed),'replacement frames.',2304-len(allowed),'frames outside revised shots unchanged.')
print('All',len(mix),'audio packets and timestamps identical to the preceding release.')
