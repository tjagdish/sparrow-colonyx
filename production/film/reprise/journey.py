from pathlib import Path
import subprocess as sp
d=Path('out/reprise')
src=Path('film/v9/transit/transit.cpp').read_text()
src=src.replace('out/v8/S212208','out/reprise/S211728').replace('out/v9/transit/','out/reprise/qc/')
src=src.replace('location+=850.f*(1.f-ss(0,80,frame));','''// Perspective follows the ship camera and the same accelerating world path.
   // As the Eagle closes, the arc expands beyond the cinema aperture.
   float t=frame/127.f;
   location-=205.f*t*(1-t);
   ''')
src=src.replace('float aa=1.f-ss(98,109,frame);','float aa=stream?1.f:0.f;')
src=src.replace('if(stream){for(int i=0;i<128;i++)indices.push_back(i);}', '''if(stream){for(int i=argc>=4?atoi(argv[3]):0;i<(argc>=5?atoi(argv[4]):128);i++)indices.push_back(i);}''')
src=src.replace('if(aa>0)eagle.expose(frame);','''if(aa>0){
      char next[132];snprintf(next,132,"out/reprise/S211728/%04d.png",min(127,frame+4));
      int tries=0;
      auto complete=[&](){
        for(int j=max(frame-3,0);j<=min(127,frame+4);j++){
          char fn[132];snprintf(fn,132,"out/reprise/S211728/%04d.png",j);
          std::ifstream file(fn,std::ios::binary);
          if(!file || !file.seekg(-8,std::ios::end))return false;
          char end[4];file.read(end,4);
          if(memcmp(end,"IEND",4))return false;
        }
        return true;
      };
      while(!complete()){
        if(++tries>700)return 8;
        std::this_thread::sleep_for(std::chrono::milliseconds(500));
      }
      eagle.expose(frame);
    }''')
src='#include <filesystem>\n#include <thread>\n'+src
src=src.replace('if(aa==1.f)a=eagle.over(x,y,a,aa);','''if(aa==1.f){
       float sx=x*eagle.stable.w+.5f*eagle.stable.w-.5f;
       float sy=y*eagle.stable.w+.5f*eagle.stable.h-.5f;
       Exposure ship=eagle.stable.sample(sx,sy);
       if(ship.alpha>.0003f){
         // Cold light reaches the edges facing the loop as the ship accelerates.
         V gate=lens.point({loop.location,0,0});
         V side=gate-point;
         float r=max(.001f,len(side));
         float dx=side.x/r,dy=side.y/r;
         float up=eagle.stable.sample(sx+dx*1.23f,sy+dy*1.23f).alpha;
         float edge=sat(ship.alpha-up);
         float d=ss(17,120,frame);
         V bounce=V{.19,.46,.94}*((.078f*ship.alpha+.56f*edge)*d*d);
         float passing=ss(-.017f,.005f,x+.64f*y+.18f-.002f*frame);
         ship.c=ship.c*ler(white,V{.84,.965,1.26},d*passing);
         a=a*(1-ship.alpha)+ship.c+bounce;
       }
     }''').replace('ss(100,127,frame)*.25f','ss(100,127,frame)*.23f')
(d/'journey.cpp').write_text(src)
build=next(l for l in Path('film/v9/transit/build.sh').read_text().splitlines() if l.startswith('clang++')).split(' film/')[0].split()
sp.run(build+['-Ifilm/v9/transit',str(d/'journey.cpp'),'-o',str(d/'journey')],check=True)
