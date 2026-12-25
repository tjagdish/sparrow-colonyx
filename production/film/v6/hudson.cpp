#include "harbor.h"
#include <cstdlib>
#include <iostream>
struct Image {
   int w,h;vector<V>rgb;
   Image(int w,int h):w(w),h(h),rgb(w*h){}
   V sample(float x,float y)const{
      x=clamp(x,.0f,w-1.003f);y=clamp(y,.0f,h-1.003f);
      int i=int(y)*w+int(x);
      return ler(ler(rgb[i],rgb[i+1],x-int(x)),ler(rgb[i+w],rgb[i+w+1],x-int(x)),y-int(y));
   }
};
struct Ripple{
    V d;float k,rate,height,phase;
};
const int UW=512;
struct Sea{
   vector<Ripple> waves;
   Sea(){
      mt19937 eng(42);auto p=[&](){return float(eng()>>8)/16777216.f;};
      for(int k=0;k<17;k++){
         float wavelength=16.5f*powf(.713f,k)*(.95f+.1f*p()),freq=2*pi/wavelength;
         V d=rot(.46f+p()*1.84f+(k%4==0?1.53f:0.f));
         waves.push_back({d,freq,sqrtf(9.81f*freq),(.034f+.032f*p())*(k<4?.73f:.58f),p()*pi*2});
      }
   }
   V normal(V x,float t,float size,float v,float&z)const {
      V o=Z;z=0;
      for(auto&w:waves){
         float k=w.k,s=.35f*size*k*min(20.f,1.f/v);
         if(s>4.8f)break;
         float a=dot(w.d,x)*k-w.rate*t+w.phase;
         float amp=w.height/(1.f+.79f*s*s);
         float q=sinf(a); float b=cosf(a);
         o=o-w.d*((1+.32f*q)*b*amp);
         z+=q*(amp/k);
      }
      return norm(o);
   }
} sea;
#include "shoal.h"
V surf(const Image&mirror,V ray,V eye,V dir,float d,float t,float pix,const Cam&cam){
   V pt=eye+ray*d;
   float z;
   float lee=noise(.025f*pt.x+.03f*t,.024f*pt.y);
   float gust=fract(.043f*pt.x+.021f*t,.063f*pt.y+.028f*t);
   V q=pt+V{lee*4.6f,3.4f*noise(pt.x*.037f,pt.y*.032f),0};
   V n=sea.normal(q,t,pix,-dir.z,z);
   pt=pt+ray*(z/ray.z);
   float lit=solar(pt);
   V flat=dir;flat.z*=-1.f;
   V refl=reflect(dir,n);
   float lens=ler(.39f,.116f,sstep(32.f,215.f,d))*(.93f+.29f*gust+.32f*lee);
   V r=norm(ler(flat,refl,lens));
   r.z=max(r.z,.001f);r.z*=-1;
   float f=cam.focal*mirror.w/dot(cam.front,r);
   float x=mirror.w*.5f+dot(cam.right,r)*f-.5f,y=mirror.h*.5f+dot(cam.down,r)*f-.5f;
   float blur=min(8.f,d*.009f)*(.65f+.25f*gust);
   V env=mirror.sample(x,y)*.54f+(mirror.sample(x-.24f*blur,y+blur)+mirror.sample(x+.24f*blur,y-blur))*.23f;
   float fresnel=.042f+.92f*powf(1.f-sat(abs(dot(n,dir))),4.8f);
   V silt=V{.183,.142,.095}*(.35f+.22f*n.x+.92f*lit+.10f*fract(pt.x*.24f-t*.061f,pt.y*.29f));
   float source=gauss(len(refl-Sun)*18)*lit;
   float reflectance=ler(.23f,.565f,sstep(30.f,190.f,d))+.55f*fresnel;
   V body=ler(silt+V{.020,.033,.048}*(1.f-lit),env,sat(reflectance));
   // Foam marks the intersection of the moving river and the sandstone.
   float ed=abs(len((pt-Y*4.f-X*.4f)*V{1,1,0})-30.55f);
   float foam=sstep(.55,.03,ed+.26f*noise(pt.x*1.6f+t*.4f,pt.y*1.9f));
   body=ler(body,V{.45,.454,.41},foam*sat(.32f+noise(pt.x*5+t,pt.y*6)));
   body=body+V{1,.72,.47}*(source*1.26f);
   float dist=shoals->sample(pt);
   float rip=noise(pt.x*.33f+t*.33f,pt.y*.28f);
   float film=(.03f+.64f*smooth(rip*.66f+noise(pt.y*2.8f,pt.x*3.1f+t*.85f)*.46f+.035f));
   body=body*(.42f+.58f*sstep(.032f,12.f,dist+.5f*rip));
   body=ler(body,V{.45,.48,.475},film*(1-sstep(.19f,3.35f,dist+.95f*rip)));
   float hst=expf(-185.f*sq(dot(norm(V{dir.x,dir.y,.0f}),cross(Sun,Z))));
   float direct=sstep(.86f,.995f,dot(refl,Sun));
   float creek=(.23f+.77f*lit)*hst*(.39f+smooth(.33f+2.4f*n.x+1.02f*n.y+.38f*gust));
   body=body+V{1,.67,.42}*(creek*direct+.125f*lit*sq(direct));
   body=body+V{.075,.047,.021}*(sstep(137.f,23.f,d)*(.35f+.65f*lit));
   V final=air(body,pt,eye,dir);
   return ler(final,sky.show(dir),1.f*sstep(1700.f,3800.f,d));
}
void draw(const Cam& c,Image& pic,Screen& hit,const Image*mirror,float t){
  int w=pic.w,h=pic.h;float focal=c.focal*w;
  hit.render(c);
  #pragma omp parallel for schedule(dynamic,8)
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){
     int j=y*w+x;
     V ray=c.ray((x+.5f-.5f*w)/w,(y+.5f-.5f*h)/w);
     V dir=norm(ray);Hit&v=hit.buf[j];V color;
     float water=-ray.z/c.eye.z;
     if(mirror&&water>v.z){
        float d=1.f/water;v={water,-2};
        color=surf(*mirror,ray,c.eye,dir,d,t,d/focal,c);
     }else if(v.id>=0){
        float d=1.f/v.z;V pos=c.eye+ray*d;
        V albedo=shader(pos,dir,tris[v.id],v.id,d/focal);
        color=mirror?air(albedo,pos,c.eye,dir):ler(albedo,air(albedo,pos,c.eye,dir),.11f);
     }else color=sky.show(dir);
     pic.rgb[j]=color;
  }
}
void smoke(Image&pic,const Screen&hit,const Cam&cam,float f);
void box(const vector<V>&a,vector<V>&b,int w,int h,int r,bool vert){
  int len=vert?h:w,num=vert?w:h,k=vert?w:1;
  for(int i=0;i<num;i++){
     int j=vert?i:i*w;V s=a[j]*(r+1.f);
     for(int p=1;p<=r;p++)s=s+a[j+k*p];
     for(int p=0;p<len;p++){
        b[j+k*p]=s*(1.f/(2*r+1));
        s=s+a[j+k*min(len-1,p+r+1)]-a[j+k*max(0,p-r)];
     }
  }
}
#include "sunhaze.h"
V grade(V color,V glow,float v){
   auto curve=[](float x){
      x=max(0.f,x);
      return (x*(1.64f*x+.137f))/(x*(1.13f*x+.58f)+.152f);
   };
   V c=color*V{1.06f,.96f,.938f};
   c=c+glow*V{.72f,.47f,.305f};
   c=V{curve(c.x),curve(c.y),curve(c.z)};
   float l=dot(c,{.21,.72,.07});
   c=ler(white*l,c,1.04f);
   c=c+V{.003,.012,.026}*sq(1-l)+V{.008,.006,.003};
   return c*(255.f*(1-v));
}
void frame(int f,int target,int scale,bool proof){
    double now=omp_get_wtime();
    int W=target,H=W*5/12,w=W*scale,h=H*scale;
    int rw=min(2160,w);Image reflection(rw,rw*5/12);Cam C(f);
    {
       Screen mirrors(rw,reflection.h);draw(C.mirror(),reflection,mirrors,nullptr,f/24.f);
    }
    double tt=omp_get_wtime();
    Image scene(w,h);Screen hit(w,h);draw(C,scene,hit,&reflection,f/24.f);
    double st=omp_get_wtime();
    smoke(scene,hit,C,f/24.f);
    scattered(scene,hit,C);
    const int B=6;
    int sw=w/B,sh=h/B;Image glow(sw,sh),lights(sw,sh),temp(sw,sh);
    for(int y=0;y<sh;y++)for(int x=0;x<sw;x++){
       V a{};
       for(int v=0;v<B;v++)for(int u=0;u<B;u++) {
          V p=scene.rgb[(y*B+v)*w+x*B+u];
          a=a+p*(sstep(.59,.96,p.x)*.83f+sstep(.22,.68,p.x)*.2f);
       }
       lights.rgb[y*sw+x]=a*(1.f/(B*B));
    }
    for(float r:{.006f,.027f,.081f}){
       int rad=max(1,int(sw*r));
       for(int k=0;k<2;k++){
          box(lights.rgb,temp.rgb,sw,sh,rad,false);
          box(temp.rgb,lights.rgb,sw,sh,rad,true);
       }
       for(int j=0;j<sw*sh;j++)glow.rgb[j]=glow.rgb[j]+lights.rgb[j]*.38f;
    }
    vector<Pixel>res(W*H);Cam prev(f-.5f),next(f+.5f);
    #pragma omp parallel for schedule(dynamic,8)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
       V col{};int x0=x*scale,y0=y*scale;
       float xc=x0+.5f*scale-.5f,yc=y0+.5f*scale-.5f;
       auto h0=hit.buf[(y0+scale/2)*w+x0+scale/2];
       V ray=C.ray((x+.5f-W*.5f)/W,(y+.5f-H*.5f)/W);
       V pos=C.eye+ray*(1.f/max(h0.z,.00002f));
       V dv=(next.proj(pos)-prev.proj(pos))*(w*.37f);
       float ll=sqrtf(sq(dv.x)+sq(dv.y));if(ll>74)dv=dv*(74/ll);
       // Integrate a centered shutter over the supersampled image. No stochastic sampling.
       int taps=clamp(int(ll*.8f)+2,3,23);
       float total=0;
       for(int k=0;k<taps;k++){
          float t=(k+.5f)/taps-.5f;
          float m=1.0f-.97f*t*t;
          float xj=xc+dv.x*t,yj=yc+dv.y*t;
          if(scale>1){
             col=col+(scene.sample(xj-.51f,yj-.51f)+scene.sample(xj+.51f,yj-.51f)+scene.sample(xj-.51f,yj+.51f)+scene.sample(xj+.51f,yj+.51f))*(.25f*m);
          }else col=col+scene.sample(xj,yj)*m;
          total+=m;
       }
       V b=glow.sample((xc+.5f)/B-.5f,(yc+.5f)/B-.5f);
       float v=.52f*sq(float(x)/W-.5f)+.37f*sq(float(y)/H-.5f);
       res[y*W+x]=rgb(grade(col*(1.f/total),b,v));
    }
    char path[128];snprintf(path,sizeof path,"out/v6/%s/NY/%04d.png",proof?"qc":(getenv("PROXY")?"revision":"render"),f);
    save(path,res,W,H);
    fprintf(stderr,"NY %3d %d x%d  water %.2fs  scene %.2fs  total %.2fs\n",f,W,scale,tt-now,st-tt,omp_get_wtime()-now);
}
#include "smoke.h"
int main(int argc,char**argv){
   double t=omp_get_wtime();
   sky.load();tris.reserve(1500000);city();park();shoals=make_unique<Shoals>();
   sm=make_unique<SunMap>(5896,2600,V{704,740,100},2.1f);
   nearSm=make_unique<SunMap>(5000,1440,V{0,0,17},12);
   fprintf(stderr,"Triangles %zu, ready in %.2fs\n",tris.size(),omp_get_wtime()-t);
   int width=atoi(argv[1]),scale=atoi(argv[2]);bool proof=argc>3;
   if(proof){for(int k=3;k<argc;k++)frame(atoi(argv[k]),width,scale,true);}
   else for(int f=0;f<128;f++){
      char path[128];snprintf(path,sizeof path,"out/v6/%s/NY/%04d.png",getenv("PROXY")?"revision":"render",f);if(ifstream(path).good())continue;
      frame(f,width,scale,false);
   }
}
