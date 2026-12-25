#include "camera.h"
#include "cabin.h"
#include "orbit.h"
#include "optics.h"
int main(int argc,char**argv){
 assert(argc>=5);
 string name=argv[1];int w=atoi(argv[2]),h=w*5/12;int res=atoi(argv[3]);string dir="out/v8/"+name+to_string(res);
 bool vp=name=="VP";vector<Lens>cam=cameras(dir);sky.load();maps();
 vector<Pixel> pixels(w*h);
 bool stream=string(argv[4])=="stream";
 vector<int> indices;
 if(stream){for(int i=0;i<(name=="S21"?128:64);i++)indices.push_back(i);}
 else for(int k=4;k<argc;k++)indices.push_back(atoi(argv[k]));
 for(int frame:indices){
   double tick=omp_get_wtime();
   char id[80];snprintf(id,80,"/%04d.png",frame);
   auto plate=make_unique<Plate>(dir+string(id));
   if(vp)stabilize(*plate,cam,frame,dir);
   Lens lens=cam[frame];Earth earth(vp,frame,lens);
   // The moving shutter must integrate only the unexposed sky, regardless of thread order.
   Picture<V> image(w,h),skyLayer(w,h);
   vector<Jet> jets;
   if(!vp&&frame>=35)for(int k=0;k<7;k++)jets.emplace_back(lens,k,frame,false);
   #pragma omp parallel for schedule(dynamic,12)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
     V d=lens.ray(x,y),point=V{x,y,0},a{};
     if(!vp||len(lens.origin+d*(-lens.origin.y/d.y))<.66f)a=earth.shoot(d);
     skyLayer.at(i,j)=a;
   }
   int aTime=max(0,frame-1),bTime=min(63,frame+1);
   const Lens &before=cam[aTime],&after=cam[bTime];float inverse=w/float(bTime-aTime);
   Picture<V> glass;
   if(vp){glass=skyLayer.shrink(4);glass.blur(.0036f*w,3);}
   #pragma omp parallel for schedule(dynamic,16)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
     V d=lens.ray(x,y),point=V{x,y,0};
     V path=(after.project(d)-before.project(d))*inverse;
     V a=trail(skyLayer,i,j,path,.49f);
     if(vp){
        V q=lens.origin+d*(-lens.origin.y/d.y);float r=len(q);
        if(r<.66f){
           V b=glass.sample((i+.5f)*.25f-.5f,(j+.5f)*.25f-.5f);
           float F=fog(d,lens.origin,frame);
           a=ler(a,b+V{.090,.134,.163},F)+V{.022,.051,.074}*(.14f+.54f*ss(.37f,.545f,r));
           a=a+V{.090,.139,.164}*(g((r-.506f)*162.f)*ss(-.34f,.3f,q.x)*.34f);
           // Secondary image from the outer pane, displaced relative to the foreground seal.
           a=a+glass.sample((i-.010f*w)*.25f,(j+.004f*w)*.25f)*.045f;
        }
     }
     a=plate->over(x,y,a);
     for(auto&jet:jets)a=a+jet.emit(point);
     image.at(i,j)=a;
   }
   optical(image,pixels,frame,name);
   if(stream)assert(fwrite(pixels.data(),sizeof(Pixel),pixels.size(),stdout)==pixels.size());
   else save(("out/v8/qc/"+name+"-"+to_string(frame)+".png").c_str(),pixels,w,h);
   if(!stream||!(frame%8))fprintf(stderr,"%s %d, %.2fs, solar x=%.3f y=%.3f\n",name.c_str(),frame,omp_get_wtime()-tick,earth.solar.x,earth.solar.y);
 }
}
