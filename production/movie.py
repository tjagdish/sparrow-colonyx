"""Render or reassemble the 96-second movie. Never replaces an existing master."""
from pathlib import Path
import argparse,hashlib,json,os,subprocess as sp,sys,tempfile
ROOT=Path(__file__).resolve().parent
NAMES=json.loads((ROOT/'shots.json').read_text())
REFERENCE='0cff2bc5fa57b2a9dfea5a7c052098dead6c62ae8520c69f763436764b6e1224'
def probe(file):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_entries',
        'stream=codec_type,codec_name,width,height,avg_frame_rate,nb_frames,time_base,duration',file]))['streams']
def validate(file, frames, audio=False):
    if not file.is_file():raise SystemExit(f'Missing clip {file}')
    data=probe(file)
    if len(data)!=(2 if audio else 1):raise SystemExit(f'Wrong number of tracks in {file.name}')
    v=data[0]
    if (v['codec_name'],v['width'],v['height'],v['avg_frame_rate'],v['time_base'],int(v['nb_frames']))!=('h264',3840,2160,'24/1','1/24000',frames):
        raise SystemExit(f'Wrong picture dimensions, codec or timing in {file.name}')
    if audio:
        if data[1]['codec_type']!='audio' or abs(float(data[1]['duration'])-96)>.025:
            raise SystemExit('Check the sound mix. It must run exactly 96 seconds.')
        pts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts','-of','csv=p=0',file]).splitlines()
        if sorted(map(int,pts))!=list(range(0,2304000,1000)):raise SystemExit('Frame timing check failed.')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path,help='New output file ending in .mp4')
    group=p.add_mutually_exclusive_group()
    group.add_argument('--rebuilt',action='store_true',help='Use all available rebuilt clips, retaining other original shots')
    group.add_argument('--from-source',action='store_true',help='Run the base and layer rebuilds for every shot before assembly')
    group.add_argument('--only',nargs='+',choices=[n[5:-4] for n in NAMES],help='Use only these rebuilt shots, retain other original shots')
    p.add_argument('--mix',type=Path,help='Encode a 96-second stereo WAV in place of the original sound')
    a=p.parse_args()
    dst=a.output.resolve()
    if dst.suffix.lower()!='.mp4' or dst.exists():p.error('Choose a new MP4 filename.')
    if a.from_source:
        for tool,flag in [('rebuild_base.py','--check'),('rebuild_layers.py','--check'),
                          ('rebuild_base.py','--all'),('rebuild_layers.py','--all')]:
            sp.run([sys.executable,'-B',tool,flag],cwd=ROOT,check=True)
    shots=[];used=[]
    for i,name in enumerate(NAMES):
        num=int(name[:4])
        end=int(NAMES[i+1][:4]) if i<24 else 2304
        key=name[5:-4]
        new=ROOT/'out/rebuild/parts'/name
        if a.from_source or key in (a.only or []) or (a.rebuilt and new.is_file()):
            f=new
            used.append(key)
        else:f=ROOT/'out/reprise/parts'/name
        validate(f,end-num)
        shots.append("file '"+f.relative_to(ROOT).as_posix()+"'\n")
    if len(shots)!=25 or (a.rebuilt and not used):p.error('Check the shot list and rebuilt clips.')
    print('Using rebuilt clips',', '.join(used) if used else 'none',flush=True)
    mix=a.mix.resolve() if a.mix else ROOT/'film/audio/feature.m4a'
    audio=['-c:a','aac','-b:a','320k','-ar','48000'] if a.mix else []
    dst.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dst.parent) as work:
        out=Path(work)/'Sparrow.mp4'
        with tempfile.NamedTemporaryFile(dir=ROOT,suffix='.txt',mode='w',encoding='utf-8') as table:
            table.writelines(shots);table.flush()
            sp.run(['ffmpeg','-v','error','-nostdin','-f','concat','-safe','1','-i',table.name,'-i',mix,
                '-map','0:v','-map','1:a:0','-c','copy',*audio,'-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000',
                '-video_track_timescale','24000','-map_metadata','-1','-metadata','title=Sparrow | A ColonyX Novel by Dan English',
                '-movflags','+faststart',out],check=True)
        validate(out,2304,True)
        digest=hashlib.sha256()
        with out.open('rb') as src:
            for b in iter(lambda:src.read(2**20),b''):digest.update(b)
        if dst.exists():raise SystemExit(f'{dst.name} appeared during the render. Choose another filename.')
        out.rename(dst)
    print(dst,digest.hexdigest())
    if digest.hexdigest()==REFERENCE:print('Byte-for-byte match with the delivered 4K master.')
if __name__=='__main__':main()
