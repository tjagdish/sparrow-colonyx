"""Private v5. All input paths local. Run in walk with out/venv/bin/python.
assemble.py still S14:12 S12:21 ... | make [A1 S03 ...] | join
v4 input images and music are read-only. No v4 cut or cache can be overwritten.
"""
import os,sys,subprocess as sp,time,json
from pathlib import Path
from cut import CUT,START,TOTAL,WORDS
args=sys.argv[1:]; sys.argv=['v5','final']
root=Path(__file__).resolve().parents[2]
os.chdir(root)
os.environ['ALT_S03']='../v5/render/S03'
os.environ['VECLIB_MAXIMUM_THREADS']='1';os.environ['OPENBLAS_NUM_THREADS']='1'
sys.path.insert(0,str(root/'film'))
import edit
assert edit.CUT==CUT
edit.WORDS=[] # animated lettering is composited after scaling, at native 3840
out=Path('out/v5');parts=out/'parts'
jobs={}
native={'HB','S11','S12','S14'}
for i,(name,a,n) in enumerate(CUT):
    if name=='black':continue
    end=next((t for t,(s,_,_) in zip(START[i+1:],CUT[i+1:]) if s!='black'),TOTAL)
    jobs[name]=(START[i],a,n,end-START[i])
def raw(s,f,folder='render'):
    base=(out/folder) if s in native or s=='S03' else Path('out/film')
    return base/s/f'{f:04d}.png'
def existing(s):
    st,a,n,c=jobs[s]
    return all(raw(s,f).exists() and raw(s,f).stat().st_size>1000 for f in range(a,a+n))
def picture(s,F):
    if s=='S23':
        f=F-jobs[s][0]+jobs[s][1]
        # The plant is alive as the countdown resumes. Cut directly to the pad.
        im=edit.finish(edit.src('S23',f),'S23',f)
        im*=min(1.,max(.0,(f-46)/12.))**1.16
        return bytes(1920*140*3)+(im*255+.5).astype('uint8').tobytes()+bytes(1920*140*3)
    return edit.frame(F)
def source(s,st,a,c,folder):
    return [str(out/'cinema'),s,str(st),str(a),str(c),folder if s in native else 'standard']
def target(s):
    return parts/f'{jobs[s][0]:04d}_{s}.mp4'
def media(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams'][0]
ff=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-filter_threads','2','-f','rawvideo','-pixel_format','rgb24','-s','3840x1600','-r','24','-i','pipe:0']
def still(s,f):
    st,a,n,c=jobs[s];F=st+f-a
    folder='render' if raw(s,f).is_file() else 'qc'
    cmd=source(s,F,f,1,folder)
    pic=sp.check_output(cmd,input=None if s in native else picture(s,F))
    outname=str(out/'qc'/f'final_{s}_{f}.jpg')
    sp.run(ff+['-vf','scale=1440:600:flags=lanczos','-frames:v','1','-q:v','2',outname],input=pic,check=True)
    print(outname)
def encode(s):
    st,a,n,c=jobs[s];p=target(s)
    if not existing(s):
        print('waiting for',s,flush=True);return
    if p.is_file() and os.getenv('REMAKE')!='1':
        assert int(media(p)['nb_frames'])==c
        print('retained',s,flush=True);return
    tmp=p.with_suffix('.building.mp4')
    start=time.monotonic()
    print('begin',s,c,time.strftime('%T'),flush=True)
    cmd=source(s,st,a,c,'render')
    # Preserve the density of small stars and fine lettering. Use a closed GOP and identical
    # video parameters across shots. Do not silently re-use an in-progress encode.
    x=ff+['-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,pad=3840:2160:0:280:black,setsar=1',
        '-c:v','libx264','-pix_fmt','yuv420p','-preset','fast','-crf','13','-profile:v','high','-level:v','5.1',
        '-g','48','-bf','3','-threads',os.getenv('ENC','4'),'-x264-params','rc-lookahead=18:aq-mode=3:aq-strength=0.78:ref=3:open-gop=0',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
        '-video_track_timescale','24000','-fps_mode','passthrough','-an',str(tmp)]
    film=sp.Popen(cmd,stdin=sp.PIPE if s not in native else sp.DEVNULL,stdout=sp.PIPE)
    enc=sp.Popen(x,stdin=film.stdout)
    film.stdout.close()
    if s not in native:
        try:
            for i in range(c):
                film.stdin.write(picture(s,st+i))
                if i%50==49:print(s,i+1,'/',c,round(time.monotonic()-start,1),flush=True)
        finally:film.stdin.close()
    q=film.wait();r=enc.wait()
    assert (q,r)==(0,0),(s,q,r)
    info=media(tmp);assert (int(info['nb_frames']),info['width'],info['height'])==(c,3840,2160),info
    tmp.replace(p)
    print('finished',s,c,round(time.monotonic()-start,1),'s',p.stat().st_size,flush=True)
def join():
    edl=[]
    for s,(st,a,n,c) in jobs.items():
        p=target(s)
        assert p.is_file() and int(media(p)['nb_frames'])==c,(s,c)
        edl.append(f"file '{p.name}'")
    (parts/'edit.txt').write_text('\n'.join(edl)+'\n')
    product=out/'site'/'Sparrow-4K.mp4';tmp=out/'Sparrow-4K.joining.mp4'
    sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(parts/'edit.txt'),'-i','out/film/Sparrow-trailer.mp4',
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000',
            '-video_track_timescale','24000','-c:a','copy','-map_metadata','-1','-metadata','title=Sparrow | A ColonyX Novel by Dan English',
            '-movflags','+faststart',str(tmp)],check=True)
    info=media(tmp)
    assert int(info['nb_frames'])==TOTAL and float(info['duration'])==96 and info['avg_frame_rate']=='24/1',info
    tmp.replace(product);print(product,product.stat().st_size)
if __name__=='__main__':
    if args[0]=='still':
        for item in args[1:]:
            s,f=item.split(':');still(s,int(f))
    elif args[0]=='make':
        for name in (args[1:] or jobs):
            encode(name)
    elif args[0]=='join':join()
    else:raise SystemExit(__doc__)
