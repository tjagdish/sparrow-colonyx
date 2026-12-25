"""Construct a private, supersampled S13 from the v7 launch scene."""
from pathlib import Path
import subprocess as sp
s=Path('film/v7/launch/portrait.cpp').read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,a
 s=s.replace(a,b)
replace('"out/v7/launch/v%d_', '"out/v9/qc/pad%d_')
replace('if(screen.buf[off+1].id==id0&&screen.buf[off+kw].id==id0&&screen.buf[off+kw+1].id==id0)sub=1;', '''if(id0<0&&screen.buf[off+1].id==id0&&screen.buf[off+kw].id==id0&&screen.buf[off+kw+1].id==id0)sub=1;''')
# The ground footprint elongates in the direction of view at grazing incidence.
# Average across that axis. Filter displaced reflections before they flicker.
replace('float dx=fract(p.x*.38f,p.y*.47f)+.46f*fract(p.x*8,p.y*11);','''float footprint=pix/max(.003f,abs(r.z));
              float shortWave=.44f/(1.f+sq(footprint*3.4f));
              float medium=1.f/(1.f+sq(footprint*.99f));
              float dx=fract(p.x*.38f,p.y*.47f)+shortWave*fract(p.x*8,p.y*11);''')
replace('float dy=fract(p.x*2,p.y*3)+.42f*fract(p.x*8,p.y*9);','''float dy=medium*fract(p.x*2,p.y*3)+shortWave*fract(p.x*8,p.y*9);''')
replace('q=fog(ground(p,r,mirror,pix),d,r);','''V avg{};
              float filter=pix+.064f*footprint;
              for(float j:{-.375f,-.125f,.125f,.375f}){
                V position=p+V{r.x,r.y,0}*(footprint*j);
                avg=avg+ground(position,r,mirror,filter);
              }
              q=fog(avg*.25f,d,r);''')
replace('int n=clamp(int(motion*.52f),2,10);','int n=clamp(int(motion*.82f),3,14);')
replace('float exposure=cut==13?.815f','float exposure=cut==13?.847f')
# Use the original set and atmosphere. The movement, length and text positions stay fixed.
Path('out/v9/pad.cpp').write_text(s)
build=next(l for l in Path('film/v7/launch/build.sh').read_text().splitlines() if l.startswith('clang++')).split(' film/v7/launch/')[0]
sp.run(build.split()+['-Ifilm/v7/launch','out/v9/pad.cpp','-o','out/v9/pad'],check=True)
