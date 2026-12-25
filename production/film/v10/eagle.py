"""A bow-side reveal of the existing 3-D Eagle. Obtain Cycles foreground & camera transforms."""
import os,sys
from pathlib import Path
src=Path('film/v8/layers.py').read_text()
src=src.replace("Path('out/v8')","Path('out/v10')").replace('threads=10','threads=7' if int(sys.argv[2])>1200 else 'threads=3')
src=src[:src.index("        if what=='S19':")]+"""
        sunlight((-.841,.532,.094),12.0,(1,.78,.55),disc=False)
        fill((.21,.18,-.87),.60,(.30,.55,1),27)
        fill((.79,-.57,.30),.17,(.59,.70,.92),25)
        fill((-.51,-.24,-.31),.27,(.45,.61,1),26)
        def track(t,f):
            # The aperture of the shaft opens into the two counterrotating rings.
            u=.77*t+.23*ease(t)
            return dict(pos=mix((468,-149,64),(513,-543,84),u),to=mix((145,0,7),(65,0,-21),u),roll=mix(-18,1,u))
        fly(n,track,lens=32)
        for mat in ('win','blu','hot','red'):
            m=bpy.data.materials[mat];m.cycles.emission_sampling='NONE'
        glow(win,[(-1,3.7),(n,3.7)])
        s.view_settings.exposure=-.26
"""+src[src.index('    poses=[]'):]
src=src.replace("exec(compile(src,'orbital-set','exec'))","src=src.replace('n = 128; stage(.35, 96, .015);','n = 64; stage(.35, 96, .015);');exec(compile(src,'orbital-set','exec'))")
exec(compile(src,'film/v10/eagle.py','exec'))
