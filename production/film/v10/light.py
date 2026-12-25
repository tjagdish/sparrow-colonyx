"""Find the points of light across the cut in the final decoded frames."""
import numpy as np
from pathlib import Path
import subprocess as sp
def center(shot,index,near):
    path=Path('out/v10/parts')/shot
    frame=sp.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-i',path,'-vf',
        f'select=eq(n\\,{index}),crop=3840:1600:0:280,scale=in_color_matrix=bt709,format=rgb24',
        '-frames:v','1','-f','rawvideo','-'])
    x0,y0=1320,974
    window=np.frombuffer(frame,'uint8').reshape(1600,3840,3)[y0:1394,x0:2120].mean(axis=2)
    y,x=np.where(window>=near)
    assert len(x)>50
    point=np.array([x.mean()+x0,y.mean()+y0])
    print(shot,index,'bright area centre',point.round(1),'normalized',np.round(point/[3840,1600],4))
    return point
a=center('1728_MW.mp4',31,236)
b=center('1760_SP.mp4',0,250)
distance=np.linalg.norm(a-b)
print('Distance in delivered pixels',round(float(distance),1))
assert distance<32
