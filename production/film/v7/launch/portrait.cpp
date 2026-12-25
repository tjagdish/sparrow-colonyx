#include "harbor.h"
#include "field.h"
#include "letter.h"
#include "set.h"
#include "surface.h"
#include "light.h"
#include "vapor.h"
int w,h;
float now(){return float(omp_get_wtime());}
double t0;
void mark(const char*s){if(getenv("PROFILE")){double t=omp_get_wtime();fprintf(stderr,"%s %.3f ",s,t-t0);t0=t;}}
float height(float f){
    if(cut==17)return -75.f+2.8f*f+.035f*f*f;
    float g=f+(cut==16?64:0);
    if(cut==13||g<44.f)return 2.4f;
    return 2.4f+.01092f*sq(g-44);
}
Cam lens(float f){
    float t=f/(cut==13?103.f:63.f),u=t*.47f+.53f*smooth(t),z=height(f);
    Cam a;float roll,jolt=0;V aim;
    if(cut==13){
        a.eye=ler(V{-28,-155,1.14},V{-9,-97,3.6},u);
        aim=ler(V{6,0,23},V{1.8,0,27.1},u);roll=ler(-1.3f,-.1f,u);
        a.focal=.764f;
    }else if(cut==15){
        a.eye=ler(V{-6.9f,-28.7f,1.03},V{-12.6f,-32.f,1.49f},t);
        aim={1,0,4.68f+(z-2.4f)*.74f+2.82f*smooth(t)};
        a.focal=.899f;roll=-2.31f;
        jolt=sstep(9,16,f)*(.067f+.071f*expf(-sq((f-22)*.14f)));
    }else if(cut==16){
        a.eye=ler(V{-66,-178,4.7},V{-87,-174,11.2f},u);
        aim={2.6f,0,22.8f+z-6.f*smooth(t)};
        a.focal=ler(1.077f,1.245f,u);roll=ler(.48f,1.21f,t);jolt=.194f;
    }else{
        a.eye=ler(V{-113,-237,35},V{65,-202,120},u);
        float track=sstep(-1,31,f);
        aim={ler(34.f,-22.f,u),0,ler(3.f,z+17.f,track)};
        a.focal=ler(.805f,1.089f,t);roll=ler(-6.37f,6.9f,u);
        jolt=.127f+.55f*expf(-sq((f-24.f)*.16f));
    }
    auto step=[&](float q){float d=q*3.1f;return .69f*sinf(.817f*f+d)+.45f*sinf(1.123f*f+d*1.822f)+.46f*sinf(1.913f*f+d*.734f);};
    aim=aim+V{step(2),step(3),step(.5f)}*jolt;
    a.front=norm(aim-a.eye);V r=norm(cross(a.front,Z)),d=cross(a.front,r);
    a.roll=roll*rad;
    a.right=r*cosf(a.roll)+d*sinf(a.roll);a.down=d*cosf(a.roll)-r*sinf(a.roll);
    return a;
}
template<class T> struct Area{
   int width,rows;vector<T>buf;
   Area(int W,int H):width(W),rows(H),buf(W*H){}
   T get(float x,float y)const{
       x=clamp(x,0.f,width-1.001f);y=clamp(y,0.f,rows-1.001f);int i=int(x)+int(y)*width;
       return ler(ler(buf[i],buf[i+1],frac(x)),ler(buf[i+width],buf[i+width+1],frac(x)),frac(y));
   }
   T&operator()(int x,int y){return buf[x+width*y];}
};
#include "atmosphere.h"
V ray(const Cam&cm,float x,float y,int w,int h){return norm(cm.ray((x+.5f-.5f*w)/w,(y+.5f-.5f*h)/w));}
float plane(V o,V d){return -(o.x*d.x+o.y*d.y)/max(.001f,sq(d.x)+sq(d.y));}
float reach(Hit hit,const Cam&cm,V r){
    float d=hit.id<0?1e4f:1.f/(hit.z*dot(cm.front,r));
    if(r.z<-.00001f&&cut!=17&&cm.eye.z>0)d=min(d,-cm.eye.z/r.z);
    return d;
}
V ground(V p,V r,V mirror,float pixel){
    float x=p.x,y=p.y,dist=len(p);
    float g=fract(x*.48f,y*.45f),fine=fract(x*4,y*4);
    float edge=min(1-wave(.137f*x),1-wave(.174f*y));
    float gap=sstep(.021f+pixel*.08f,.01f,edge)*sstep(.42f,.015f,pixel);
    float m=asphalt.sample(x/5.f,y/5.f,.37f*pixel);
    float wet=.18f+.73f*sstep(-.75f,.18f,g+.38f*fine+(m-.29f)*3.f);
    float light=.05f+.78f*m-.18f*gap+.076f*fine;
    float reflected=wet*(.136f+.61f*sq(sq(1.f-abs(r.z))))*(.43f+1.9f*m-.52f*gap+.12f*fine);
    float paint=(1-sstep(.10,.14,abs(abs(x)-16.31f)))*sstep(-5,-18,y);
    V c=V{.054,.064,.073}*light+V{.12,.088,.04}*paint+
        V{.32f,.147f,.066f}*(ignition*expf(-sq(dist/27))*(1.f-.59f*gap));
    return c+mirror*(reflected*.66f);
}
Volume gather(Area<Slab>&a,float x,float y,float range){
    x=clamp(x,0.f,a.width-1.001f);y=clamp(y,0.f,a.rows-1.001f);
    int i=x,j=y;
    return ler(ler(a(i,j).at(range),a(i+1,j).at(range),frac(x)),
               ler(a(i,j+1).at(range),a(i+1,j+1).at(range),frac(x)),frac(y));
}
void vapor(Area<Volume>&air,Area<Slab>&layers,bool deep,Screen&screen,Cam cm){
    if(cut==13)return;
    int sw=air.width,sh=air.rows;
    #pragma omp parallel for schedule(dynamic,2)
    for(int y=0;y<sh;y++)for(int x=0;x<sw;x++){
        int ix=(x+.5f)*screen.w/sw,iy=(y+.5f)*screen.h/sh;
        V d=ray(cm,x,y,sw,sh);
        float z=reach(screen.buf[ix+iy*screen.w],cm,d);
        float at=plane(cm.eye,d);
        if(deep) {
            auto& slab=layers(x,y);
            Volume result=steam.march(cm.eye,d,1e4f,at,seconds,&slab);
            slab.finish(result);
            continue;
        }
        air(x,y)=cut==17?deck::march(cm.eye,d,z,at,seconds):steam.march(cm.eye,d,z,at,seconds);
    }
}
void metalreflection(Area<V>&wet,Cam cm){
    if(cut==17)return;
    Cam mirror=cm.mirror();
    int ww=wet.width,hh=wet.rows;
    Screen aim(ww,hh);aim.render(mirror);
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<hh;y++)for(int x=0;x<ww;x++){
        V r=ray(mirror,x,y,ww,hh);
        if(r.z<=-.01f)continue;
        Hit hit=aim.buf[y*ww+x];
        float l=reach(hit,mirror,r);
        V c=hit.id<0?morning(r):light(mirror.eye+r*l,r,hit.id,l/ww);
        c=fog(c,l,r);
        float at=plane(mirror.eye,r);
        if(ignition>0)c=c+exhaust(mirror.eye,r,at,l,seconds)*.64f;
        wet(x,y)=c;
    }
    vector<V> tmp(ww*hh);
    for(int i=0;i<2;i++){
       box(wet.buf,tmp,ww,hh,max(1,ww/390),false);
       box(tmp,wet.buf,ww,hh,max(1,ww/115),true);
    }
}
void shot(Area<V>&target,Area<V>&vel,Cam cm){
    int sa=getenv("SS")?atoi(getenv("SS")):1;
    int factor=getenv("VF")?atoi(getenv("VF")):2;
    int kw=w*sa,kh=h*sa;
    Screen screen(kw,kh);screen.render(cm);beacons(cm,screen);mark("raster");
    Area<V> wet(w/2,h/2);metalreflection(wet,cm);mark("reflect");
    bool deep=cut==15&&!getenv("FLAT");
    Area<Slab> layers(deep?w/factor:1,deep?h/factor:1);
    Area<Volume> air(w/factor,h/factor);vapor(air,layers,deep,screen,cm);mark("smoke");
    Cam prev=lens(frameid-.23f),next=lens(frameid+.23f);
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
       V c{},speed{};
       float dx=(x+.5f)/factor-.5f,dy=(y+.5f)/factor-.5f;
       auto cloud=air.get(dx,dy);
       int sub=sa*sa;
       if(sub>1){
           int off=x*sa+y*sa*kw; int id0=screen.buf[off].id;
           if(screen.buf[off+1].id==id0&&screen.buf[off+kw].id==id0&&screen.buf[off+kw+1].id==id0)sub=1;
       }
       for(int si=0;si<sub;si++){
          int ix=x*sa+si%sa,iy=y*sa+si/sa;
          V r=sub==1?ray(cm,x,y,w,h):ray(cm,ix,iy,kw,kh);
          auto hit=screen.buf[ix+kw*iy];
          float d=reach(hit,cm,r);
          V p=cm.eye+r*d;
          float pix=d/(w*cm.focal),at=plane(cm.eye,r);
          if(deep)cloud=gather(layers,dx,dy,d-at);
          V q;
          if(cut!=17&&p.z<.001f&&r.z<0&&d<1e4f){
              float dx=fract(p.x*.38f,p.y*.47f)+.46f*fract(p.x*8,p.y*11);
              float dy=fract(p.x*2,p.y*3)+.42f*fract(p.x*8,p.y*9);
              V mirror=wet.get(x*.5f+dx*w*.00112f,y*.5f+dy*w*.0038f);
              q=fog(ground(p,r,mirror,pix),d,r);
          }else if(hit.id>=0)q=fog(light(p,r,hit.id,pix),d,r);
          else q=morning(r);
          q=vaportrail(q,cm.eye,r,d,seconds);V plume=ignition>0?exhaust(cm.eye,r,at,d,seconds):V{};
          if(cut==17&&d>1000&&r.z<.014f){
              float range=-cm.eye.z/min(-.001f,r.z);
              V patch=cm.eye+r*range;
              float a=sstep(.014f,-.105f,r.z);
              float b=sstep(2900.f,770.f,range);
              float haze=expf(-18.f*sq(atan2f(r.x,r.y)-.237f));
              V forward=V{.271f,.343f,.494f}+V{.86f,.368f,.123f}*haze;
              float c1=fract(patch.x*.009f,patch.y*.009f);
              float c2=fract(patch.x*.026f,patch.y*.024f);
              V bank=(V{.24f,.325f,.515f}+V{.34f,.18f,.065f}*haze)*(1.f+.17f*c1+.066f*c2);
              q=ler(q,ler(forward,bank,b),a);
          }
          c=c+(q*(1-cloud.opacity)+cloud.color+plume*(1-cloud.link));
          if(si==0){
              bool rocket=hit.id>=0&&tris[hit.id].mat<=PORT&&tris[hit.id].id==0;
              V v=rocket?Z:V{};
              if(luminosity(plume)>.18f)v=Z;
              speed=(next.proj(p+v*(height(frameid+.23f)-altitude))-prev.proj(p+v*(height(frameid-.23f)-altitude)))*w;
              if(cut==17&&d>2000&&r.z>-.01f)speed=speed*.35f;
          }
       }
       target(x,y)=c*(1.f/sub);
       vel(x,y)=speed;
    }
    spray(target,cm,screen); mark("surfaces");
}
inline float filmic(float x){
    // Toe, gentle shoulder and headroom for the hottest plumes.
    x=max(.0f,x-.0045f);
    return sqrtf(sat((x*(2.12f*x+.106f))/(x*(2.15f*x+.929f)+.236f)));
}
void optics(Area<V>&im,Area<V>&speed,vector<Pixel>&pixels){
   int bw=w/4,bh=h/4;
   Area<V> bloom(bw,bh);
   vector<V> a(bw*bh),b(bw*bh),c(bw*bh);
   #pragma omp parallel for schedule(static)
   for(int y=0;y<bh;y++)for(int x=0;x<bw;x++){
      V p{};
      for(int v=0;v<4;v++)for(int u=0;u<4;u++){
          V raw=im(x*4+u,y*4+v);
          float l=luminosity(raw);
          p=p+raw*(smooth((l-.28f)*2.75f)*(.0625f/(1+.086f*l)));
      }
      a[x+bw*y]=p;
   }
   for(int k=0;k<5;k++){
      float r=(k==0?.0035f:k==1?.010f:k==2?.029f:k==3?.076f:.084f);
      int rx=max(1,int(r*bw)),ry=k==4?max(1,int(bw*.00095f)):rx;
      box(a,b,bw,bh,rx,false);box(b,c,bw,bh,ry,true);
      box(c,b,bw,bh,rx,false);box(b,c,bw,bh,ry,true);
      V hue=k==4?V{.017f,.027f,.048f}:V{.064f,.059f,.056f};
      for(int i=0;i<bw*bh;i++)bloom.buf[i]=bloom.buf[i]+c[i]*hue;
   }
   float exposure=cut==13?.815f:cut==15?.72f-.43f*sstep(10,21,frameid):cut==16?.52f:.65f;
   #pragma omp parallel for schedule(static)
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
      float u=(x+.5f)/w-.5f,v=(y+.5f)/h-.5f;
      V vel=speed(x,y),p=im(x,y);
      float motion=abs(vel.x)+abs(vel.y);
      if(motion>.65f){
         int n=clamp(int(motion*.52f),2,10);
         V s=p;
         for(int j=1;j<=n;j++){
            float k=j*.5f/n;
            for(float dir:{1.f,-1.f}){
                 float xx=x+dir*k*vel.x,yy=y+dir*k*vel.y;
                 auto d=speed(clamp(int(xx+.5f),0,w-1),clamp(int(yy+.5f),0,h-1));
                 float delta=abs(vel.x-d.x)+abs(vel.y-d.y);
                 bool cover=(delta>2.9f&&abs(d.x)+abs(d.y)<motion*.65f);
                 s=s+(cover?p:im.get(xx,yy));
             }
         }
         p=ler(p,s*(1.f/(n*2+1)),smooth((motion-.65f)*1.5f));
      }
      V glow=bloom.get((x-1.5f)*.25f,(y-1.5f)*.25f);
      p=(p+glow)*(exposure*(1-.71f*(u*u+v*v*.61f)));
      float L=luminosity(p);
      p=ler(white*L,p,1.062f);
      V col{filmic(p.x),filmic(p.y),filmic(p.z)};
      col=col+V{.009f,.013f,.019f}*(1-smooth(L*5));
      pixels[x+w*y]=rgb(col*255.f);
   }
   mark("optics");
}
void run(int n,vector<Reveal>&titles,bool stream){
    frameid=n;tt=n/(cut==13?103.f:63.f);seconds=(n+(cut==16?64:0))/24.f;
    altitude=height(n);ignition=cut==13?0.f:cut==15?.285f*gauss((n-10.f)/1.21f)+sstep(11,20,n):1;
    up=sstep(2.4f,14.5f,altitude);
    skySun=norm(azim(cut==17?.237f:.474f)+Z*(cut==17?.084f:.072f));
    t0=omp_get_wtime();
    set();mark("geometry");
    float span=cut==15?68:cut==17?89:188;
    V ref=cut==17?Z*(altitude+20):cut==15?Z*14:Z*32;
    side=make_unique<Atlas>(min(w,2496),skySun,span,ref);
    key=make_unique<Atlas>(min(w,2496),keydir,span,ref);mark("shadows");
    if(cut==15||cut==16)steam.prep(n+(cut==16?64:0));mark("vapor-init");
    Cam cam=lens(n);
    Area<V> a(w,h),v(w,h);
    shot(a,v,cam);scatter(a);
    vector<Pixel> raw(w*h);
    optics(a,v,raw);
    if(!stream){
       char path[200];snprintf(path,sizeof path,"out/v7/launch/v%d_%03d.png",cut,n);
       save(path,raw,w,h);fprintf(stderr,"%s\n",path);
    }else{
       vector<Pixel> final;
       if(w==3840)swap(raw,final);
       else{final.resize(W*H);scale(final,raw.data(),w,h);}
       if(cut==13)for(bool bright:{false,true})for(auto&c:titles)c.expose(final,n+1176,bright);
       if(fwrite(final.data(),3,final.size(),stdout)!=final.size())exit(1);
       if(n%8==7)fprintf(stderr,"S%d f%03d %.2f sec\n",cut,n,omp_get_wtime()-t0);
       mark("write");
       if(getenv("PROFILE"))fprintf(stderr,"\n");
    }
}
int main(int argc,char**argv){
    if(argc<4)return 3;
    w=atoi(argv[1]);h=w*5/12;cut=atoi(argv[2]);assert(w%48==0&&w>300);
    bool stream=string(argv[3])=="stream";
    geometry();dawn();
    skySun=norm(azim(.237f)+Z*.084f);
    if(cut==17)deck::build();
    ifstream table("out/v6/typography/lines");Reveal cue;vector<Reveal>titles;int m;
    while(table>>cue.a>>cue.end>>cue.top>>cue.size>>cue.kind>>cue.rise>>cue.fade>>cue.width>>m){
       cue.beats.resize(m);for(auto&p:cue.beats)table>>p.first>>p.second;titles.push_back(cue);
    }
    assert(titles.size()==14);
    if(stream){
       for(int i=argc>4?atoi(argv[4]):0;i<(argc>5?atoi(argv[5]):cut==13?104:64);i++)run(i,titles,true);
    }else for(int i=3;i<argc;i++)run(atoi(argv[i]),titles,false);
}
