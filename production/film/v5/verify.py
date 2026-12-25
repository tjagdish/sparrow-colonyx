"""Full-timeline checks. Run from walk. Reads the self-hosted film and the original AAC."""
from pathlib import Path
import json,hashlib,subprocess as sp,sys,numpy as np
from cut import *
ROOT=Path(__file__).resolve().parents[2]
v=ROOT/'out/v5';qc=v/'qc';file=v/'site/Sparrow-4K.mp4'
def run(*args):
    return sp.check_output([str(s) for s in args])
def probe(p):
    return json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',p))
def audio(p):
    return run('ffmpeg','-v','error','-i',p,'-vn','-c:a','copy','-f','hash','-hash','sha256','-').decode().strip().split('=')[-1]
def main():
    d=probe(file)
    video,a=d['streams'];frames=int(video['nb_frames'])
    wide=video['width'];high=video['height'];fps=video['avg_frame_rate']
    print('video',wide,high,frames,fps,video['pix_fmt'],video['color_space'],video['codec_name'],video['profile'])
    print('audio',a['codec_name'],a['sample_rate'],a['channels'],a['duration'])
    assert frames==TOTAL and (wide,high)==(3840,2160) and fps=='24/1'
    assert float(video['duration'])==96 and float(a['duration'])==96
    assert video['time_base']=='1/24000' and video['color_space']=='bt709'
    meta=file.open('rb').read(1048576)
    assert 0<meta.find(b'moov')<meta.find(b'mdat')
    pts=json.loads(run('ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts,dts,duration','-of','json',file))['packets']
    assert sorted(p['pts'] for p in pts)==list(range(0,TOTAL*1000,1000))
    assert np.all(np.diff([p['dts'] for p in pts])==1000)
    assert all(p['duration']==1000 for p in pts)
    ha=audio(file)
    assert ha==audio(ROOT/'out/film/Sparrow-trailer.mp4')
    for x in (qc/'audio.sha256').read_text().splitlines():
        v0,path=x.split('  ',1)
        assert v0==hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    print('unchanged AAC packet payload',ha)
    print('All frame timestamps continuous at 24 fps. Movie header before media. Decoding.')
    cmd=['ffmpeg','-xerror','-v','error','-threads','6','-filter_threads','2','-i',str(file),'-map','0:v:0','-vf','crop=3840:1600:0:280,scale=240:100:flags=area','-f','rawvideo','-pix_fmt','rgb24','-']
    A=np.frombuffer(sp.check_output(cmd),np.uint8).reshape(-1,100,240,3)
    assert len(A)==TOTAL
    m=A.mean((1,2,3));colors=A.mean((1,2))
    purple=np.nonzero((colors[:,0]>18)&(colors[:,1]<9)&(colors[:,2]>18))[0].tolist()
    diff=np.zeros(TOTAL)
    for i in range(1,TOTAL):
        diff[i]=np.abs(A[i].astype(np.int16)-A[i-1]).mean()
    median=np.array([np.median(diff[max(1,i-4):i+5]) for i in range(TOTAL)])
    jumps=[(i,round(float(diff[i]),1),round(float(diff[i]/max(.3,median[i])),1)) for i in range(1,TOTAL) if i not in START and diff[i]>6 and diff[i]>3.5*median[i]]
    # In v4 the portal blows out for the final three frames, then resolves into the title.
    # Treat those frames as a deliberate transition only if every channel is near white.
    white=list(range(at('S21',125),at('S22',0)))
    assert white==[1917,1918,1919] and np.min(A[white])>248 and min(m[white])>252.
    assert m[white[0]-2]<m[white[0]] and m[white[-1]+1]<m[white[-1]]
    results={};bad_black=[];stuck=[]
    for (s,first,n),st in zip(CUT,START):
        if s=='black':continue
        rg=range(st+1,st+n)
        stuck.extend(i for i in rg if diff[i]<.02 and m[i]>1.25 and i not in white[1:])
        black=[i for i in rg if m[i]<1.2 and min(i-st,st+n-1-i)>10]
        bad_black+=black
        results[s]={'first':st,'count':n,'mean':round(float(m[st:st+n].mean()),2),'median_change':round(float(np.median(diff[st+1:st+n])),3)}
        if s in ('S03','HB','S11','S12','S23','S14'):print(s,results[s])
    unexpected=[r for r in jumps if r[0] not in (930,1290,1301,1302,1640)]
    print('inside-shot jumps',jumps,'portal whiteout',white)
    print('purple',purple,'unplanned black',bad_black,'bright frames stalled',stuck)
    print('total bytes',file.stat().st_size)
    result={'file':file.name,'width':wide,'height':high,'fps':fps,'duration':float(a['duration']),'frames':TOTAL,'audio_payload_sha256':ha,'bytes':file.stat().st_size,'shots':results,'portal_whiteout':white,'purple':purple,'unplanned_black':bad_black,'jumps':jumps,'stuck':stuck}
    (qc/'verification.json').write_text(json.dumps(result,indent=2))
    assert [row[0] for row in jumps]==[930,1290,1301,1302,1640]
    assert not purple and not bad_black and not unexpected and not stuck,(unexpected,stuck)
    print('Passed.')
if __name__=='__main__':main()
