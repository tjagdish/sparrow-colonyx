"""Linked camera and stellar aperture. Preserve all source models, animate the camera independently."""
from pathlib import Path
src=Path('film/v8/layers.py').read_text()
src=src.replace("Path('out/v8')","Path('out/reprise')").replace('threads=10','threads=8')
src=src.replace('    poses=[]','''    def chase(t,f):
        t=max(t,0)
        u=.24*t+.76*ease(t)
        # Part company with the engines in a single continuous take.
        # The approach to the string accelerates. The camera falls behind.
        dx=632+1720*(.68*t**1.6+.32*t)
        place=3300*t**2.6
        loc=(place-dx,-229+48*u,111-57*u)
        aim=(place+430+1300*u,0,0)
        return dict(pos=loc,to=aim,roll=-3.4+12*u,lens=29+3.3*u)
    fly(n,chase,lens=29)
    s.cycles.max_bounces=2;s.cycles.adaptive_threshold=.047
    s.cycles.use_denoising=True
    poses=[]''')
import os
if os.getenv('LAST_PART'):
    src=src.replace("destination/'cam.txt'","destination/'camera-check.txt'").replace('threads=8','threads=5')
exec(compile(src,'film/reprise/away.py','exec'))
