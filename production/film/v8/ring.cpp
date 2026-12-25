#include "camera.h"
#include "optics.h"
#include "loop.h"
int main(int argc,char**argv){
 assert(argc>=5);
 string name=argv[1];int w=atoi(argv[2]),h=w*5/12;int res=atoi(argv[3]);string dir="out/v8/"+name+to_string(res);
 bool last=name=="S21";vector<Lens>cam;if(last)cam=cameras(dir);sky.load();
 vector<Pixel> pixels(w*h);bool stream=string(argv[4])=="stream";vector<int> indices;
 if(stream){for(int i=0;i<(last?128:64);i++)indices.push_back(i);}
 else for(int k=4;k<argc;k++)indices.push_back(atoi(argv[k]));
 for(int frame:indices){
   double tick=omp_get_wtime();
   char id[80];snprintf(id,80,"/%04d.png",frame);
   unique_ptr<Plate> plate;if(last)plate=make_unique<Plate>(dir+string(id));
   Lens lens=last?cam[frame]:head(frame);
   Loop loop(lens,frame,last);
   Picture<V> image(w,h),bg(w,h);
   int f0=max(0,frame-1),f1=min(last?127:63,frame+1);
   Lens before=last?cam[f0]:head(f0),after=last?cam[f1]:head(f1);
   Loop first(before,f0,last),end(after,f1,last);
   float inverse=w/float(f1-f0);
   vector<Jet> jets;
   if(last)for(int k=0;k<7;k++)jets.emplace_back(lens,k,frame,true);
   #pragma omp parallel for schedule(dynamic,8)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
     V d=lens.ray(x,y),point=V{x,y,0},a=loop.trace(d,1.f/w);
     bg.at(i,j)=a;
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
     if(last){
        a=plate->over(x,y,a);
        for(auto&jet:jets)a=a+jet.emit(point);
        a=a+V{.37,.52,.89}*(ss(100,127,frame)*.25f);
     }
     image.at(i,j)=a;
   }
   optical(image,pixels,frame,name);
   if(stream)assert(fwrite(pixels.data(),sizeof(Pixel),pixels.size(),stdout)==pixels.size());
   else save(("out/v8/qc/"+name+"-"+to_string(frame)+".png").c_str(),pixels,w,h);
   if(!stream||!(frame%8))fprintf(stderr,"%s %d, %.2fs\n",name.c_str(),frame,omp_get_wtime()-tick);
 }
}
