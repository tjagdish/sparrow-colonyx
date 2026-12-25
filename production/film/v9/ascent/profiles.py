"""Read actual 4K frames to compare plume geometry and the cut to the cabin."""
from pathlib import Path
from subprocess import check_output
from statistics import mean, pstdev
import os
os.chdir(Path(__file__).resolve().parents[3])

def sample(path, frame, crop):
    x,y,w,h=crop
    raw=check_output(['ffmpeg','-v','error','-xerror','-nostdin','-threads','1',
        '-ss',f'{frame/24:.8f}','-i',path,'-frames:v','1','-filter_threads','1',
        '-vf',f'crop={w}:{h}:{x}:{280+y},scale=in_color_matrix=bt709,format=rgb24',
        '-f','rawvideo','-'])
    assert len(raw)==w*h*3
    return raw

def profile(path):
    # Linear cross-section in the lower part of f1428's brightest plume core.
    # Use the same 80 columns on both frames. Green avoids red saturation.
    w,h=80,328
    raw=sample(path,20,(1620,1032,w,h))
    rows=[raw[3*w*y+1:3*w*(y+1):3] for y in range(h)]
    cols=list(zip(*rows))
    def crossing(c,threshold):
        ys=[y for y,v in enumerate(c) if v>=threshold]
        return max(ys) if ys else -1
    traces=[(crossing(c,244),crossing(c,224)) for c in cols]
    traces=[(a,b) for a,b in traces if a>=0 and b<h-1]
    upper,lower=zip(*traces)
    print(f'f1428: {len(traces)} valid traces, green 244 to 224 in {mean(lower)-mean(upper):.1f} px, 244 contour standard deviation {pstdev(upper):.1f} px')
    peak=sample(path,63,(0,0,3840,240))
    print('f1471, top 240 rows RGB', tuple(round(mean(peak[i::3]),1) for i in range(3)))

if __name__=='__main__':
    for path in ['out/v7/launch/1408_S17.mp4','out/v9/parts/1408_S17.mp4']:
        if Path(path).exists():
            print(path)
            profile(path)
