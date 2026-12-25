"""Verify S17 on disk before exposing it to the v10 edit list."""
from pathlib import Path
from subprocess import check_output
from statistics import mean
import json, os, sys, re

walk = Path(__file__).resolve().parents[3]
os.chdir(walk)
old = Path('out/v7/launch/1408_S17.mp4')
new = Path(sys.argv[1]) if len(sys.argv)>1 else Path('out/v10/parts/1408_S17.mp4')
keys = ('codec_name,profile,codec_tag_string,pix_fmt,color_range,color_space,'
        'color_primaries,color_transfer,time_base,start_pts,duration_ts,level,'
        'has_b_frames,r_frame_rate,avg_frame_rate,nb_frames,width,height,'
        'sample_aspect_ratio')
def inspect(path):
    return json.loads(check_output(['ffprobe','-v','error','-show_entries',
        'stream='+keys+':packet=pts,dts,duration,flags','-of','json',path]))
def stats(path):
    log=check_output(['ffmpeg','-xerror','-v','error','-nostdin','-threads','1',
        '-filter_threads','1','-i',path,'-vf',
        'crop=3840:1600:0:280,scale=768:320,signalstats,metadata=print:file=-',
        '-f','null','-'], text=True)
    return [[float(v) for v in re.findall(r'lavfi.signalstats.'+k+r'=(\S+)',log)]
            for k in ['YAVG','YDIF']]

a,b=inspect(old),inspect(new)
assert len(b['streams'])==1
assert a['streams']==b['streams'],(a['streams'],b['streams'])
p=b['packets']
assert len(p)==64 and 'K' in p[0]['flags']
assert sorted(v['pts'] for v in p)==list(range(0,64000,1000))
assert [v['dts'] for v in p]==[v['dts'] for v in a['packets']]
assert all(v['duration']==1000 for v in p)
print('Verified 64 video frames, matching v7 S17 stream format and presentation timing.')
u,v=stats(old)
x,y=stats(new)
assert len(x)==len(y)==64
assert min(y[1:])>0 and max(y)<30 and min(x)>20 and max(x)<220,(min(y[1:]),max(y),min(x),max(x))
assert x[-1]<u[-1] and x[-1]>24
for name,avg,diff in [('v7',u,v),('v10',x,y)]:
    k=diff.index(max(diff))
    print(f'{name} mean frame difference {mean(diff[1:]):.2f}, peak {max(diff):.2f} at f{k+1408}, last luma {avg[-1]:.2f}')
notes=Path('out/v10/ascent/luma.csv')
notes.write_text('frame,v7_luma,v10_luma,v7_diff,v10_diff\n'+''.join(f'{i+1408},{u[i]},{x[i]},{v[i]},{y[i]}\n' for i in range(64)))
