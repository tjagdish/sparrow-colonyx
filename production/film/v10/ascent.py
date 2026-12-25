"""Prepare pitch, tracking and roll alternatives on the same v9 ascent set."""
from pathlib import Path
import subprocess as sp
d=Path('out/v10/ascent')
d.mkdir(exist_ok=True)
s=Path('out/v9/ascent/source.cpp').read_text().replace('out/v9/ascent/v','out/v10/ascent/v')
def update(old,new):
    global s
    assert s.count(old)==1,old
    s=s.replace(old,new)
# The camera travels in the same direction as the launch. Let it lag for
# a few beats while the ship clears the cloud, then gradually meet its pace.
update('ler(V{-113,-237,35},V{65,-202,120},u)','ler(V{-103,-243,35},V{11,-216,101},u)')
update('float track=sstep(-1,31,f);','float track=sstep(-1,34,f);')
update('ler(34.f,-22.f,u),0,ler(3.f,z+17.f,track)','ler(27.f,-17.f,u),0,ler(3.f,z+17.f,track)-7.6f*gauss((f-23.5f)*.101f)')
update('ler(.805f,1.089f,t)','ler(.827f,1.032f,t)')
update('ler(-6.37f,6.9f,u)','ler(-3.20f,3.1f,u)')
update('jolt=.127f+.55f','jolt=.107f+.32f')
(d/'source.cpp').write_text(s)
build=next(l for l in Path('film/v7/launch/build.sh').read_text().splitlines() if l.startswith('clang++')).split(' film/v7/launch/')[0].split()
sp.run(build+['-Ifilm/v7/launch','-Ifilm/v9/ascent',str(d/'source.cpp'),'-o',str(d/'ascent')],check=True)
