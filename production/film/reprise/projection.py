from pathlib import Path
import re,sys,subprocess as sp,os,hashlib
os.chdir(Path(__file__).resolve().parents[2])
v=Path('out/reprise')
old=Path('out/v9/site')
n=sys.argv[1]
dest=v/('site' if n=='final' else 'pass'+n)
dest.mkdir(exist_ok=True)
parts=[]
for rel in re.findall("'(.+?mp4)'",(old/'edit.txt').read_text()):
    p=v/'parts'/Path(rel).name
    if not p.exists(): p=(old/rel).resolve()
    parts.append(p)
assert len(parts)==25
edl=dest/'edit.txt'
edl.write_text(''.join("file '"+os.path.relpath(p,dest)+"'\n" for p in parts))
master=dest/'Sparrow-4K.mp4'
sp.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',edl,'-i',old/master.name,'-map','0:v','-map','1:a:0','-c','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000','-video_track_timescale','24000','-map_metadata','-1','-metadata','title=Sparrow | A ColonyX Novel by Dan English','-movflags','+faststart',master],check=True)
def aud(p):return sp.check_output(['ffmpeg','-v','error','-i',p,'-map','0:a:0','-c','copy','-f','hash','-hash','sha256','-'])
assert aud(master)==aud(old/master.name)
ts=sorted(map(int,sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts','-of','csv=p=0',master]).splitlines()))
assert ts==list(range(0,2304000,1000))
print(master,master.stat().st_size,len(ts),aud(master),flush=True)
