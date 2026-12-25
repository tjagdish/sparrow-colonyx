"""Build a dawn view from the opposite end of the Eagle from the departure shot."""
from pathlib import Path
import subprocess as sp
dst=Path('out/v10')
src=Path('film/v8/orbit.h').read_text()
for a,b in [('V{.721,.693,0}','V{-.85,.527,0}'),('-.050f','-.171f'),(':.178f',':.162f'),(':-.37f',':.052f'),(':-7.f+54.f*clock',':9.f+29.f*clock'),('12.2f','16.55f'),('-99.2f','-102.0f')]:
    assert a in src,a
    src=src.replace(a,b)
src=src.replace('grazing)*.83f','grazing)*.49f').replace('lit*.55f','lit*.30f')
(dst/'dawn.h').write_text(src)
geometry=Path('film/v9/transit/deploy.h').read_text().replace('out/v9/transit/eagle.bin','out/v10/eagle.bin').replace('S19','S06')
geometry='#include "../../film/v10/transport.h"\n'+geometry.replace('stable.at(i,j)=sum*(1.f/den);','stable.at(i,j)=sum*(1.f/den); if(hit.group==0&&orig.alpha>.96f)stable.at(i,j).c=docking(pos,stable.at(i,j).c,view,1.f/(w*lens.f*hit.inv));')
(dst/'stabilize.h').write_text(geometry)
src=Path('film/v9/transit/deploy.cpp').read_text()
src=src.replace('"orbit.h"','"dawn.h"').replace('"deploy.h"','"stabilize.h"')
src=src[:src.index('// S19')]+"""
// The two rings turn in opposite directions. Match surface samples in their local spaces.
int main(int argc,char**argv){
 assert(argc>=5);
 string name="S06",dir="out/v10/S06"+string(argv[3]);
 int w=atoi(argv[2]),h=w*5/12;
"""+src[src.index(' vector<Lens>cam'):]
src=src.replace('string(argv[2])','string(argv[4])').replace('for(int k=2;k<argc','for(int k=(string(argv[4])=="pipe"?5:4);k<argc')
src=src.replace('if(frame>=35)for(int k=0;k<7;k++)jets.emplace_back(lens,k,frame,false);','')
src=src.replace('if(stream)assert(fwrite','if(stream||string(argv[4])=="pipe")assert(fwrite').replace('out/v9/transit/','out/v10/qc/').replace('S19 %d','Bow %d')
(dst/'dawn.cpp').write_text(src)
build=next(l for l in Path('film/v8/build.sh').read_text().splitlines() if l.startswith('clang++')).split(' film/v8/')[0].split()
sp.run(build+['-Ifilm/v8','-Ifilm/v9/transit','out/v10/dawn.cpp','-o','out/v10/dawn'],check=True)
