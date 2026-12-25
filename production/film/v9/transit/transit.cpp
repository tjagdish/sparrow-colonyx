#include "camera.h"
#include "optics.h"
#include "loop.h"
#include "eagle.h"
// The original lens widens in the first half of S21. Offset the distance
// of the loop in world units to keep its angular diameter increasing.
// The last 48 frames have exactly the original trajectory.
struct Transit: Loop{
 Transit(Lens lens,int frame):Loop(lens,frame,true){
   location+=850.f*(1.f-ss(0,80,frame));
 }
 V skyRay(float x,float y,float pixel,float aa)const{
    V d=cam.ray(x,y);
    V pos=cam.origin+d*((location-cam.origin.x)/d.x);
    float radius=hypotf(pos.y,pos.z);
    float coverage=aa*ss(42.f,32.f,abs(radius-640.f));
    V center=trace(d,pixel);
    if(coverage<.001f)return center;
    // A symmetric rotated grid covers subpixel caustics near the rim.
    V offset{};
    for(V tap:{V{-.375f,-.125f,0},V{.125f,-.375f,0},V{.375f,.125f,0},V{-.125f,.375f,0}})
      offset=offset+trace(cam.ray(x+tap.x*pixel,y+tap.y*pixel),pixel);
    return ler(center,offset*.25f,coverage);
 }
};
int main(int argc,char**argv){
 assert(argc>=3);
 string name="S21",dir="out/v8/S212208";
 int w=atoi(argv[1]),h=w*5/12;
 auto cam=cameras(dir);assert(cam.size()==128);
 Eagle eagle(dir,cam);
 sky.load();
 vector<Pixel> pixels(w*h);bool stream=string(argv[2])=="stream";vector<int> indices;
 if(stream){for(int i=0;i<128;i++)indices.push_back(i);}
 else for(int k=2;k<argc;k++)indices.push_back(atoi(argv[k]));
 for(int frame:indices){
   double tick=omp_get_wtime();
   char id[80];snprintf(id,80,"/%04d.png",frame);
   float aa=1.f-ss(98,109,frame);
   unique_ptr<Plate> plate;
   if(aa<1.f)plate=make_unique<Plate>(dir+string(id));
   if(aa>0)eagle.expose(frame);
   Lens lens=cam[frame];
   Transit loop(lens,frame);
   Picture<V> image(w,h),bg(w,h);
   int f0=max(0,frame-1),f1=min(127,frame+1);
   Lens before=cam[f0],after=cam[f1];
   Transit first(before,f0),end(after,f1);
   float inverse=w/float(f1-f0);
   vector<Jet> jets;
   for(int k=0;k<7;k++)jets.emplace_back(lens,k,frame,true);
   #pragma omp parallel for schedule(dynamic,8)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
     bg.at(i,j)=loop.skyRay(x,y,1.f/w,aa);
   }
   #pragma omp parallel for schedule(dynamic,8)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
     V d=lens.ray(x,y),point=V{x,y,0};
     V pos=lens.origin+d*((loop.location-lens.origin.x)/d.x);
     float k=ss(872,700,hypotf(pos.y,pos.z));
     V motion=(after.project(d)-before.project(d));
     if(k>0)motion=ler(motion,after.point({end.location,pos.y,pos.z})-before.point({first.location,pos.y,pos.z}),k);
     V a=trail(bg,i,j,motion*inverse,.46f);
     if(aa==1.f)a=eagle.over(x,y,a,aa);
     else if(aa>0)a=ler(plate->over(x,y,a),eagle.over(x,y,a,aa),aa);
     else a=plate->over(x,y,a);
     for(auto&jet:jets)a=a+jet.emit(point);
     a=a+V{.37,.52,.89}*(ss(100,127,frame)*.25f);
     image.at(i,j)=a;
   }
   optical(image,pixels,frame,name);
   if(stream)assert(fwrite(pixels.data(),sizeof(Pixel),pixels.size(),stdout)==pixels.size());
   else save(("out/v9/transit/"+name+"-"+to_string(frame)+".png").c_str(),pixels,w,h);
   if(!stream||!(frame%4))fprintf(stderr,"%s %d, %.2fs\n",name.c_str(),frame,omp_get_wtime()-tick);
 }
}
