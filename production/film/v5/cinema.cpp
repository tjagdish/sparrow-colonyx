// Digital intermediate. Keep the original film's framing, grade and optical treatment
// where locked. Composite native material and all type at UHD, in a single encode.
#include "optic.h"
#include <fstream>
extern "C" {
#include <libswscale/swscale.h>
#include <libavutil/pixfmt.h>
}
constexpr int W=3840,H=1600;
#include "haboob.h"
constexpr float div255=1.f/255.f;
V bound(V c){return {sat(c.x),sat(c.y),sat(c.z)};}
struct Cue {
   int a,b,top;string kind;vector<uchar>alpha,soft;
   void load(){
       alpha.resize(400*W);soft.resize(400*W);
       ifstream src("out/v5/typography/"+to_string(a)+".dat",ios::binary);
       src.read((char*)alpha.data(),alpha.size());src.read((char*)soft.data(),soft.size());
       if(!src){fprintf(stderr,"Check title %d\n",a);exit(2);}
   }
   void apply(vector<Pixel>&image,int f){
       if(f<a||f>=b)return;
       if(alpha.empty())load();
       bool card=kind=="card",shorter=kind=="say"&&b-a<70;
       float blend=sat((f-a+1.f)/(card?2.f:shorter?7.f:10.f))*sat((b-f)/(card?3.f:shorter?7.f:10.f));
       int cnt=W*400;
       for(int y=max(0,-top);y<min(H-top,400);y++){
          float center=sat(1.14f-.42f*fabsf(((top+y)/float(H)-.505f)/.045f));
          V col=card?V{.96f,.98f,1.f}*max(.55f,center):V{.97f,.965f,.95f};
          for(int x=0;x<W;x++){
              int z=y*W+x;
              if(!alpha[z]&&!soft[z])continue;
              auto&p=image[z+top*W];V c=vec(p)*div255;
              float shadow=soft[z]*blend*div255;
              if(card)c=c+V{.26f,.36f,.6f}*(shadow*.8f);
              else c=c*(1.f-min(.64f,shadow*1.92f));
              p=rgb(ler(c,col,alpha[z]*blend*div255)*255.f);
          }
       }
   }
};
vector<Cue> cues;
void scale(vector<Pixel>&dst,Pixel*src,int w,int h){
   if(w==W&&h==H){memcpy(dst.data(),src,W*H*3);return;}
   static SwsContext*ctx=nullptr;
   ctx=sws_getCachedContext(ctx,w,h,AV_PIX_FMT_RGB24,W,H,AV_PIX_FMT_RGB24,SWS_LANCZOS|SWS_ACCURATE_RND|SWS_FULL_CHR_H_INT,nullptr,nullptr,nullptr);
   if(!ctx)exit(5);
   const uchar* in[4]={(uchar*)src};uchar* out[4]={(uchar*)dst.data()};
   int is[4]={3*w},os[4]={3*W};
   if(sws_scale(ctx,in,is,0,h,out,os)!=H)exit(6);
}
void box(vector<V>&in,vector<V>&out,int w,int h,int r,bool ver){
   int inner=ver?h:w,outer=ver?w:h,step=ver?w:1;
   for(int k=0;k<outer;k++){
     int j=ver?k:k*w;
     V s=in[j]*float(r+1);for(int l=1;l<=r;l++)s=s+in[j+step*l];
     float q=1.f/(2*r+1);
     for(int x=0;x<inner;x++){
        out[j+x*step]=s*q;
        s=s-in[j+max(0,x-r)*step]+in[j+min(inner-1,x+r+1)*step];
     }
   }
}
struct Glow {
   int w,h;vector<V>b;
   Glow(vector<Pixel>&im){
      w=W/8;h=H/8;b.resize(w*h);
      vector<V>a(w*h),z(w*h),f(w*h);
      for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        V c={};
        for(int j=0;j<8;j+=2)for(int i=0;i<8;i+=2){
           V p=vec(im[(y*8+j)*W+x*8+i])*div255;
           c=c+p*sat((max({p.x,p.y,p.z})-.74f)*4.f);
        }
        a[y*w+x]=c*.0625f;
      }
      for(int r:{3,11,30}){
        box(a,z,w,h,r,false);box(z,f,w,h,r,true);
        box(f,z,w,h,r,false);box(z,f,w,h,r,true);
        for(int j=0;j<w*h;j++)b[j]=b[j]+f[j]*(r==3?.45f:.37f);
      }
      box(a,z,w,h,70,false);box(z,f,w,h,1,true);
      for(int j=0;j<w*h;j++)b[j]=b[j]+f[j]*V{.32,.43,.61};
   }
   V get(int x,int y){
      float i=clamp((x-3.5f)*.125f,0.f,w-1.001f),j=clamp((y-3.5f)*.125f,0.f,h-1.001f);
      int k=int(j)*w+int(i);
      return ler(ler(b[k],b[k+1],i-int(i)),ler(b[k+w],b[k+w+1],i-int(i)),j-int(j));
   }
};
// Smooth sampling noise in the thin volume above the rails. Guide the filter
// with local colour distances, avoiding wires, silhouettes and moving steel.
void atmosphere(vector<Pixel>&dst){
   const int rows=1170;
   vector<Pixel> tmp(W*H);
   for(int r:{1,3,6}){
      #pragma omp parallel for schedule(static)
      for(int y=0;y<rows;y++){
         float v=smooth((rows-y)/175.f);
         int prev=max(0,y-r)*W, next=min(rows-1,y+r)*W;
         for(int x=0;x<W;x++){
            int j=y*W+x;
            V c=vec(dst[j]);
            float strength=v*smooth((c.y-38.f)/54.f)*smooth((240.f-c.y)/47.f);
            // Warm regolith survives behind the cooler clouds, even at low contrast.
            strength*=1.f-.84f*smooth((620.f-y)/120.f)*smooth((42.f-c.z+c.x)/20.f)*smooth((c.y-84.f)/42.f);
            if(strength<.01f){tmp[j]=dst[j];continue;}
            int lo=max(0,x-r),hi=min(W-1,x+r);
            V acc={};float total=0;
            auto add=[&](int o,float w){
               V p=vec(dst[o]),d=p-c;
               float e=(.23f*d.x*d.x+.58f*d.y*d.y+.19f*d.z*d.z)*(r==1?1.f/729.f:1.f/576.f);
               w*=sq(max(0.f,1.f-e));
               acc=acc+p*w;total+=w;
            };
            add(prev+x,1);add(next+x,1);add(y*W+lo,1);add(y*W+hi,1);
            add(prev+lo,.6f);add(prev+hi,.6f);add(next+lo,.6f);add(next+hi,.6f);
            float keep=r==1?1.65f:r==3?2.f:3.2f;
            tmp[j]=rgb(ler(c,(acc+c*keep)*(1.f/(total+keep)),strength));
         }
      }
      memcpy(dst.data(),tmp.data(),rows*W*3);
   }
}
void finish(vector<Pixel>&dst,string name,int f){
   bool rail=name=="S12",storm=name=="HB",fire=name=="S11",stone=name=="S14";
   if(stone){
       // Let the apertures at the head of the shot open gently from the title.
       float fade=smooth(float(f)/10.f)*smooth((190.f-f)/23.f);
       for(int y=0;y<H;y++){
           float foot=1-.20f*smooth((y-1270.f)/320.f);
           for(int x=0;x<W;x++){
               auto&p=dst[y*W+x];V c=vec(p)*div255;
               c=ler(c,V{smooth(c.x),smooth(c.y),smooth(c.z)},.115f);
               p=rgb((c*V{1.005f,1.011f,1.045f}+V{0.f,.002f,.007f})*(fade*foot*255.f));
           }
       }
       return;
   }
   if(rail)atmosphere(dst);
   if(storm)Haboob::render(dst,f);
   Glow glow(dst);
   float contrast=rail?.18f:storm?.345f:.285f, sat1=rail?.94f:storm?1.07f:1.f;
   V gain=rail?V{1.07f,1.081f,1.136f}:storm?V{1.093f,.984f,.884f}:V{1.057f,1.f,.948f};
   V lut[256];for(int i=0;i<256;i++)lut[i]=gain*powf(i*div255,rail?.898f:.992f);
   float blast[]={.75f,.55f,.32f,.16f,.06f};
   bool flash=fire&&f>=10&&f<=14;
   #pragma omp parallel for schedule(static)
   for(int y=0;y<H;y++){
      float dy=(y/float(H)-.5f)*.95f;
      for(int x=0;x<W;x++){
         auto&p=dst[y*W+x];
         V c=V{lut[p.r].x,lut[p.g].y,lut[p.b].z};
         V b=glow.get(x,y);
         c=c+(V{1,1,1}-bound(c))*b*V{1.13f,1.f,.96f}*(rail?.63f:storm?.32f:.42f);
         c=bound(c);
         float m=(c.x+c.y+c.z)*.333333f;
         c=ler(V{m,m,m},c,sat1);c=ler(c,V{smooth(c.x),smooth(c.y),smooth(c.z)},contrast);
         float lumi=(c.x+c.y+c.z)/3.f;
         c=c+V{-.003f,.002f,.012f}*sq(1-lumi)+V{.01f,.002f,-.012f}*sq(lumi);
         float dx=(x/float(W)-.5f)*1.15f;
         c=c*(1-(dx*dx+dy*dy)*(rail?.60f:.57f));
         if(flash)c=c+V{1,.86,.66}*blast[f-10];
         p=rgb(c*255);
      }
   }
}
int main(int argc,char**argv){
   if(argc<6)return 1;
   string shot=argv[1];int start=atoi(argv[2]),first=atoi(argv[3]),count=atoi(argv[4]);
   string mode=argv[5];
   ifstream table("out/v5/typography/cues");Cue c;
   while(table>>c.a>>c.b>>c.kind>>c.top)cues.push_back(c);
   if(cues.size()!=16)return 4;
   vector<Pixel>dst(W*H),incoming(1920*1080);
   for(int i=0;i<count;i++){
       int f=first+i,F=start+i;
       if(mode=="standard"){
           if(fread(incoming.data(),3,incoming.size(),stdin)!=incoming.size()){fprintf(stderr,"Missing source picture %d\n",F);return 8;}
           scale(dst,incoming.data()+140*1920,1920,800);
       }else{
           char path[256];
           snprintf(path,sizeof path,"out/v5/%s/%s/%04d.png",mode.c_str(),shot.c_str(),f);
           Frame source(path);
           scale(dst,source.px.data(),source.w,source.h);
           finish(dst,shot,f);
       }
       for(auto&cue:cues)cue.apply(dst,F);
       if(fwrite(dst.data(),3,dst.size(),stdout)!=dst.size())return 9;
   }
}
