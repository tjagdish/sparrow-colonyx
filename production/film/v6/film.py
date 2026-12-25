"""Assemble the sixth local screening from immutable earlier renders and new shots."""
from pathlib import Path
import sys,os,runpy,shutil,subprocess as sp,numpy as np,inspect
import timeline as edl
root=Path(__file__).resolve().parents[2]
os.chdir(root);v=root/'out/v6';ref=root/'out/v5'
sys.path.insert(0,str(root/'film/v5'))
args0=sys.argv[1:];cmd=args0[0]
sys.argv=['assemble','final']
import assemble as a,preview,verify,pack
a.out=Path('out/v6');a.parts=a.out/'parts'
a.jobs=edl.jobs
for module in (a,verify,a.edit):
    module.CUT=edl.CUT;module.START=edl.START;module.at=edl.at;module.WORDS=[]
verify.v=v;verify.file=v/'site/Sparrow-4K.mp4';verify.qc=v/'qc'
preview.BASE=v/'site'
a.native={'NY','S11','S12','S14'}
a.edit.GRAIN=0
redo={'A1','NY','S03','SH','S06','S07','RE','S11','S12','S14','S13'}
def raw(s,i,folder='render'):
    if s=='A1':return v/f'render/A1/{i:04d}.hi'
    base=ref/'render' if s in ('S03','S14','S12') else v/folder if s in a.native else root/'out/film'
    return base/s/f'{i:04d}.png'
a.raw=raw
source0=a.edit.src
def source(s,i):
    if s!='A1':return source0(s,i)
    return np.fromfile(raw(s,i),dtype=np.uint16).reshape(800,1920,3).astype(np.float32)*(1./65535.)
a.edit.src=source
# Integrate LED highlights over each footprint before the bloom calculation.
# Keep the original grading for all other shots.
grade=inspect.getsource(a.edit.finish).replace('s = a[::4, ::4]', 's = (a.reshape(200,4,480,4,3).sum(axis=3).sum(axis=1)*.0625 if shot=="A1" else a[::4, ::4])')
assert 'reshape(200' in grade
exec(grade,a.edit.__dict__)
# Preserve smooth gradients on the plant as well as the fine star map. Test
# multiple encoding settings against the decoded floor and lamp footprint.
encode_src=inspect.getsource(a.encode).replace("'-crf','13'", "'-crf',os.getenv('DOME_CRF','13') if s=='A1' else '13'")
assert 'DOME_CRF' in encode_src
exec(encode_src,a.__dict__)
def setup():
    for p in ['qc','site','parts','typography']:(v/p).mkdir(parents=True,exist_ok=True)
    for t in ['site/dawn.jpg','site/sparrow.png','site/mark.png','site/index.html','qc/audio.sha256','Screening.command']:
        if not (v/t).exists():shutil.copy2(root/'film/v6/index.html' if t=='site/index.html' else ref/t,v/t)
    for s in edl.jobs:
        if s in redo:continue
        p=a.target(s);src=(v/'finale' if s=='S22' else ref/'parts')/p.name
        if src.exists() and not p.exists():shutil.copyfile(src,p)
def check():
    verify.main()
    import hashlib,json
    def packets(p):
        dat=sp.check_output(['ffprobe','-loglevel','error','-select_streams','v:0','-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,data_hash','-of','json',str(p)])
        return {int(packet['pts'])//1000:packet['data_hash'] for packet in json.loads(dat)['packets']}
    before=packets(ref/'site/Sparrow-4K.mp4');after=packets(verify.file)
    assert len(before)==len(after)==2304
    unchanged=list(range(832,920))+list(range(1280,1920))
    assert all(before[f]==after[f] for f in unchanged)
    print('All 728 locked video packets match v5.')
    pack.pack(v/'site',v/'Sparrow-Screening.zip')
if cmd=='setup':setup()
elif cmd=='test-dome':
    a.parts=v/'qc'/'dome-codec'
    a.parts.mkdir(parents=True,exist_ok=True)
    os.environ['DOME_CRF']='10'
    a.encode('A1')
elif cmd=='still':
    for item in args0[1:]:
        F=int(item);s=next(s for s,(t,_,_,c) in a.jobs.items() if t<=F<t+c)
        st,k,n,c=a.jobs[s]
        assert s in redo,s
        a.still(s,F-st+k)
elif cmd=='make':
    for key in args0[1:]:
        assert key in redo and a.existing(key),key
        a.encode(key)
elif cmd=='join':
    setup()
    for k in redo:assert a.target(k).stat().st_mtime>(v/'typography/lines').stat().st_mtime or k in ('S11','S12'),f'check title cue timing {k}'
    a.join()
elif cmd=='check':check()
elif cmd=='serve':
    sys.argv=['screen','--port','43620'];preview.run()
elif cmd=='test':
    sys.argv=['test','43620'];runpy.run_path(str(root/'film/v5/check_site.py'),run_name='__main__')
else:raise ValueError(cmd)
