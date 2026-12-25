"""A separate silent A/B review. No changes to shot speeds. Left goes black when the old stone shot ends."""
from pathlib import Path
from subprocess import run,check_output
import json,os
from cut import at
os.chdir(Path(__file__).resolve().parents[2])
here=Path('out/v5/qc')
def make(*args):
    run(list(map(str,args)),check=True)
def main():
    make('clang++','-fobjc-arc','-O2','-framework','AppKit','film/v5/review.mm','-o',here/'slates')
    make(here/'slates')
    v4='out/film/Sparrow-trailer.mp4'
    v5='out/v5/site/Sparrow-4K.mp4'
    edl=[(384,at('S03',0),128,128),(876,at('HB',6),148,148),(1152,at('S14',0),128,192)]
    playlist=[]
    for i,(start,st5,a,b) in enumerate(edl):
        pr=f'comparison-{i}.mp4'
        playlist.append(f"file '{pr}'")
        stack=(f'[0:v]trim=end_frame={a},setpts=PTS-STARTPTS,crop=1920:800:0:140,scale=1536:640:flags=lanczos,setsar=1,tpad=stop={b-a}:color=black[left];'
               f'[1:v]trim=end_frame={b},setpts=PTS-STARTPTS,crop=3840:1600:0:280,scale=1536:640:flags=lanczos,setsar=1[right];'
               f'[left][right]hstack=inputs=2:shortest=1[comparison];'
               f'[2:v]format=yuv420p,setsar=1,setpts=PTS-STARTPTS[label];'
               f'[label][comparison]vstack=inputs=2:shortest=1[out]')
        make('ffmpeg','-y','-v','error','-ss',start/24,'-threads','2','-i',v4,'-ss',st5/24,'-threads','3','-i',v5,
            '-loop','1','-framerate','24','-i',here/f'slate{i}.png','-filter_complex_threads','2','-filter_complex',stack,'-map','[out]',
            '-frames:v',b,'-an','-threads','4','-c:v','libx264','-preset','fast','-crf','14','-colorspace','bt709','-color_primaries','bt709',
            '-color_trc','bt709','-pix_fmt','yuv420p','-video_track_timescale','24000',here/pr)
        print('finished',pr,flush=True)
    (here/'comparison.txt').write_text('\n'.join(playlist)+'\n')
    out=here/'Sparrow-v4-v5.mp4'
    make('ffmpeg','-v','error','-f','concat','-safe','0','-i',here/'comparison.txt','-c','copy','-bsf:v',
         'setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000','-movflags','+faststart','-y',out)
    info=json.loads(check_output(['ffprobe','-v','error','-show_streams','-of','json',out]))['streams']
    assert len(info)==1 and int(info[0]['nb_frames'])==468 and float(info[0]['duration'])==19.5
    make('ffmpeg','-v','error','-xerror','-threads','4','-i',out,'-f','null','-')
    print(out,'468 frames, 19.5 s, silent')
if __name__=='__main__':main()
