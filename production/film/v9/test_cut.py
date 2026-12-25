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

old,music=packets('v8')
new,mix=packets('v9')
assert len(old)==len(new)==2304
assert music==mix and len(mix)==4501
revised=[(0,256),(256,384),(876,920),(920,960),(960,1024),(1024,1176),(1176,1280),(1408,1472),(1536,1600),(1696,1728),(1792,1920)]
allowed={i for a,b in revised for i in range(a,b)}
changed=set()
for n,(a,b) in enumerate(zip(old,new)):
    assert a[:2]==b[:2],(n,a[:2],b[:2])
    if a[2]!=b[2]:changed.add(n)
assert not changed-allowed, sorted(changed-allowed)
for lo,hi in revised:
    assert len(changed&set(range(lo,hi)))>=(hi-lo)*.88
print('Verified',len(changed),'replacement frames.',2304-len(allowed),'frames outside the eleven shots unchanged.')
print('All',len(mix),'audio packets and timestamps identical to the preceding release.')
