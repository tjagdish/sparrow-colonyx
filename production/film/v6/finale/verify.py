"""Check the finished picture at every frame against the parent film's delivery spec."""
import json
from pathlib import Path
import subprocess as sp
import sys
import numpy as np

d = Path(__file__).resolve().parents[3] / 'out/v6/finale'
movie = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else d / '1920_S22.mp4'
before = d.parents[1] / 'v5/parts/1920_S22.mp4'
n = 384
probe = json.loads(sp.check_output([
    'ffprobe', '-v','error', '-show_streams','-show_packets','-show_entries',
    'packet=pts,dts,duration', '-of','json', str(movie)
]))
v, = probe['streams']
packets = probe['packets']
assert v['codec_name']=='h264' and v['profile']=='High' and v['level']==51
assert v['width']==3840 and v['height']==2160 and v['pix_fmt']=='yuv420p'
assert v['sample_aspect_ratio']=='1:1' and v['avg_frame_rate']=='24/1'
assert v['time_base']=='1/24000' and float(v['duration'])==16
assert int(v['nb_frames'])==n and len(packets)==n
# This FFmpeg build omits primaries/TRC on this pipeline for the v5 film as well.
# Test all reported fields and match its actual H.264 sequence headers below.
assert v['color_space']=='bt709'
for k in ('color_primaries', 'color_transfer'):
    if k in v: assert v[k]=='bt709'
assert v['color_range']=='tv'
assert sorted(p['pts'] for p in packets)==list(range(0,1000*n,1000))
assert all(p['duration']==1000 for p in packets)
assert np.all(np.diff([p['dts'] for p in packets])==1000)
def scan(path,frames):
    opts=['ffmpeg','-xerror','-v','error','-threads','2','-filter_threads','1','-i',str(path),
          '-map','0:v:0','-frames:v',str(frames),'-vf','crop=3840:1600:0:280,scale=240:100:flags=area',
          '-f','rawvideo','-pix_fmt','rgb24','-']
    return np.frombuffer(sp.check_output(opts),np.uint8).reshape((frames,100,240,3))

a = scan(movie,n)
means = a.mean((1,2,3))
diff = np.r_[0.,np.abs(np.diff(a.astype(np.int16),axis=0)).mean((1,2,3))]
med = np.array([np.median(diff[max(1,i-4):i+5]) for i in range(n)])
stuck = [int(i) for i in np.where((diff<.02)&(means>1.25))[0] if i>0]
jumps = np.where((diff>6)&(diff>3.5*med))[0].tolist()
black = np.where((means<1.2)&(np.arange(n)<n-11))[0].tolist()
qc = {
    'frames':n, 'duration':16, 'dimensions':[3840,2160], 'fps':24,
    'bytes':movie.stat().st_size, 'only_video':True,'time_base':'1/24000',
    'mean_transition':np.round(means[:12],2).tolist(),
    'mean_fadeout':np.round(means[-12:],2).tolist(),
    'median_motion':float(np.median(diff[1:])),
    'minimum_motion_before_fade':float(np.min(diff[1:355])),
    'stalled':stuck,'jumps':jumps,'premature_black':black
}
if before.is_file():
    def headers(p):
        dumped = sp.check_output(['ffprobe','-v','error','-show_streams','-show_data',
                                  '-show_entries','stream=extradata','-of','json',str(p)])
        return json.loads(dumped)['streams'][0]['extradata']
    assert headers(movie)==headers(before)
    qc['v5_identical_h264_headers'] = True
    b = scan(before,35)
    qc['opening_35_frames_v5_mean_abs_error'] = float(np.abs(b.astype(np.int16)-a[:len(b)]).mean())
print(json.dumps(qc,indent=2), flush=True)
(d/'verification.json').write_text(json.dumps(qc,indent=2)+'\n')
np.savetxt(d/'motion.csv',np.column_stack((np.arange(n)+1920,means,diff)),delimiter=',',
           fmt=['%d','%.5f','%.5f'],header='global_frame,mean_rgb,mean_abs_change')
assert not jumps and not stuck and not black
assert means[-1]<.025 and np.all(np.diff(means[-28:])<0)
if 'opening_35_frames_v5_mean_abs_error' in qc:
    assert qc['opening_35_frames_v5_mean_abs_error']<.6
print('Verified 384 frames and continuous timestamps.')
