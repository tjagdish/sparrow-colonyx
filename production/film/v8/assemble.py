"""Assemble verified shot replacements without ever writing to the previous cuts."""
import subprocess as sp
import os,hashlib,sys,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
os.chdir(ROOT)
v=Path('out/v7');revision=Path('out/v8'); original=Path('out/v6')
preview='--proof' in sys.argv
out=revision/('proof' if preview else 'site')
out.mkdir(exist_ok=True)
def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',p]))['streams']
def audiosum(p):
    return sp.check_output(['ffmpeg','-v','error','-i',p,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-']).decode().strip()
files=re.findall(r"'(.*?\.mp4)'",(original/'parts/edit.txt').read_text())
frames=[int(f[:4]) for f in files]+[2304]
new={'A1':'opening','S13':'launch','S15':'launch','S16':'launch','S17':'launch','S22':'finale'}
cuts=[]
for i,name in enumerate(files):
    shot=name[5:-4]
    p=original/'parts'/name
    if shot in new and (not preview or new[shot]!='launch'):p=v/new[shot]/name
    if shot=='NY' and (v/'opening'/name).is_file():p=v/'opening'/name
    if shot in ('VP','S19','LP','S21') and (not preview or (revision/'space'/name).is_file()):p=revision/'space'/name
    info=probe(p)[0]
    assert (info['codec_name'],info['width'],info['height'],info['avg_frame_rate'],int(info['nb_frames']))==('h264',3840,2160,'24/1',frames[i+1]-frames[i]),(p,info)
    cuts.append("file '"+os.path.relpath(p,out)+"'")
edl=out/'edit.txt';edl.write_text('\n'.join(cuts)+'\n')
master=out/'Sparrow-4K.mp4'; tmp=out/'assembling.mp4'; source=original/'site/Sparrow-4K.mp4'
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',edl,'-i',source,
 '-map','0:v:0','-map','1:a:0','-c','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000',
 '-video_track_timescale','24000','-map_metadata','-1','-metadata','title=Sparrow | A ColonyX Novel by Dan English','-movflags','+faststart',tmp],check=True)
video,audio=probe(tmp)
assert int(video['nb_frames'])==2304 and float(video['duration'])==96 and float(audio['duration'])==96 and video['avg_frame_rate']=='24/1'
assert audiosum(source)==audiosum(tmp)
ts=sorted(map(int,sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',tmp]).decode().splitlines()))
assert ts==list(range(0,2304000,1000))
sp.run(['ffmpeg','-v','error','-xerror','-threads','3','-i',tmp,'-f','null','-'],check=True)
tmp.replace(master)
print(master,master.stat().st_size,video['nb_frames'],'frames',video['duration'],'seconds',audiosum(master),flush=True)
