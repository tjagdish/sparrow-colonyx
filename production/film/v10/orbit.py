from pathlib import Path
import subprocess as sp
src=Path('film/v9/transit')
dst=Path('out/v10')
geom=(src/'deploy.h').read_text().split('struct Deployment')[0]
raster=geom[geom.index('struct Key'):].split('   for(int id=0;')[1]
geom+="""
struct Raster{
 Picture<Sight> depth;
 Raster(int w,int h,const Lens& cam,const Mesh& mesh,const Pose* group):depth(w,h){
   for(int id=0;"""+raster.replace('mesh.pose[frame][id]','group[id]')
(dst/'project.h').write_text(geom)
code=(src/'deploy.cpp').read_text().replace('#include "deploy.h"','#include "project.h"\n#include "settle.h"').replace('Deployment eagle','Opening eagle')
code=code.replace('eagle.expose(frame);','eagle.expose(frame,w>1920?4128:1968);').replace('Lens lens=cam[frame];','Lens lens=viewAt(cam,phase(frame));')
code=code.replace('const Lens &before=cam[aTime],&after=cam[bTime];','const Lens before=viewAt(cam,phase(aTime)),after=viewAt(cam,phase(bTime));').replace('out/v9/transit/','out/v10/qc/')
(dst/'settle.cpp').write_text(code)
build=next(l for l in Path('film/v8/build.sh').read_text().splitlines() if l.startswith('clang++')).split(' film/v8/')[0].split()
sp.run(build+['-Ifilm/v8','-Ifilm/v9/transit','-Ifilm/v10','out/v10/settle.cpp','-o','out/v10/settle'],check=True)
