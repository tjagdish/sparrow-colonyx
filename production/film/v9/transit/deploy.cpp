#include "camera.h"
#include "orbit.h"
#include "optics.h"
#include "eagle.h"
#include "deploy.h"
// S19 is the orbital photograph from v8 with its transparent ship layer
// reconstructed from the articulated mesh. Keep the Earth, original
// maps, solar occultation, engine timing and lens response intact.
int main(int argc,char**argv){
 assert(argc>=3);
 string name="S19",dir="out/v8/S192400";
 int w=atoi(argv[1]),h=w*5/12;
 vector<Lens>cam=cameras(dir);sky.load();maps();
 Deployment eagle(dir,cam);
 vector<Pixel> pixels(w*h);
 bool stream=string(argv[2])=="stream";
 vector<int> indices;
 if(stream){for(int i=0;i<64;i++)indices.push_back(i);}
 else for(int k=2;k<argc;k++)indices.push_back(atoi(argv[k]));
 for(int frame:indices){
   double tick=omp_get_wtime();
   eagle.expose(frame);
   Lens lens=cam[frame];Earth earth(false,frame,lens);
   Picture<V> image(w,h),skyLayer(w,h);
   vector<Jet> jets;
   if(frame>=35)for(int k=0;k<7;k++)jets.emplace_back(lens,k,frame,false);
   #pragma omp parallel for schedule(dynamic,12)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
     skyLayer.at(i,j)=earth.shoot(lens.ray(x,y));
   }
   int aTime=max(0,frame-1),bTime=min(63,frame+1);
   const Lens &before=cam[aTime],&after=cam[bTime];float inverse=w/float(bTime-aTime);
   #pragma omp parallel for schedule(dynamic,16)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
     V d=lens.ray(x,y),point=V{x,y,0};
     V path=(after.project(d)-before.project(d))*inverse;
     V a=trail(skyLayer,i,j,path,.49f);
     a=eagle.over(x,y,a);
     for(auto&jet:jets)a=a+jet.emit(point);
     image.at(i,j)=a;
   }
   optical(image,pixels,frame,name);
   if(stream)assert(fwrite(pixels.data(),sizeof(Pixel),pixels.size(),stdout)==pixels.size());
   else save(("out/v9/transit/"+name+"-"+to_string(frame)+".png").c_str(),pixels,w,h);
   if(!stream||!(frame%4))fprintf(stderr,"%s %d, %.2fs, solar x=%.3f y=%.3f\n",name.c_str(),frame,omp_get_wtime()-tick,earth.solar.x,earth.solar.y);
 }
}
