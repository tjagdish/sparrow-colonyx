"""Assemble verified shot replacements without ever writing to the previous cuts."""
import subprocess as sp
import os,hashlib,sys,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
original=Path('out/v9/site')
revision=Path('out/v10')
out=revision/'site'
out.mkdir(exist_ok=True)
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',p]))['streams']
def audiosum(p):
    return sp.check_output(['ffmpeg','-v','error','-i',p,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).decode().strip()
files=re.findall(r"'(.*?\.mp4)'",(original/'edit.txt').read_text())
assert len(files)==25
frames=[int(Path(f).name[:4]) for f in files]+[2304]
selected={p.stem[5:] for p in (revision/'parts').glob('*.mp4') if not p.name.endswith('.build.mp4')}
assert not (list((revision/'parts').glob('*.build.mp4'))), 'incomplete render'
assert selected and selected <= {Path(p).stem[5:] for p in files} - {'S22'}
print('Changed shots',sorted(selected))
cuts=[]
for i,rel in enumerate(files):
    name=Path(rel).name
    shot=name[5:-4]
    p=revision/'parts'/name if shot in selected else (original/rel).resolve()
    info=probe(p)[0]
    assert (info['codec_name'],info['width'],info['height'],info['avg_frame_rate'],int(info['nb_frames']))==('h264',3840,2160,'24/1',frames[i+1]-frames[i]),(p,info)
    cuts.append("file '"+os.path.relpath(p,out)+"'")
edl=out/'edit.txt';edl.write_text('\n'.join(cuts)+'\n')
master=out/'Sparrow-4K.mp4'; tmp=out/'assembling.mp4'; source=original/'Sparrow-4K.mp4'
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',edl,'-i',source,
 '-map','0:v:0','-map','1:a:0','-c','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000',
 '-video_track_timescale','24000','-map_metadata','-1','-metadata','title=Sparrow | A ColonyX Novel by Dan English','-movflags','+faststart',tmp],check=True)
video,audio=probe(tmp)
assert int(video['nb_frames'])==2304 and float(video['duration'])==96 and float(audio['duration'])==96 and video['avg_frame_rate']=='24/1'
assert audiosum(source)==audiosum(tmp)
ts=sorted(map(int,sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',tmp]).decode().splitlines()))
assert ts==list(range(0,2304000,1000))
if '--workprint' not in sys.argv:sp.run(['ffmpeg','-v','error','-xerror','-threads','3','-i',tmp,'-f','null','-'],check=True)
tmp.replace(master)
print(master,master.stat().st_size,video['nb_frames'],'frames',video['duration'],'seconds',audiosum(master),flush=True)


if '--workprint' in sys.argv:
    import shutil
    num=int(sys.argv[-1]);review=revision/f'review{num+1}'
    review.mkdir(parents=True,exist_ok=True)
    printname=review/f'round{num}.mp4'
    if printname.exists():raise FileExistsError(printname)
    sp.run(['cp','-c',master,printname],check=True)
    shutil.copyfile(edl,review/f'round{num}.txt')
    print('Screening copy',printname)
