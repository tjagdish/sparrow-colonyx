// The hero title keeps the original Blender take. Match the hero plane at the
// near bevel. Continue the dolly and the optical pullback against the original
// spherical sky. Reproject the star field onto viewing rays independently.
#include "optic.h"
#include <cassert>
#include <memory>
#include <fstream>
extern "C" {
#include <libswscale/swscale.h>
#include <libavutil/pixfmt.h>
}
constexpr int W=3840,H=1600;
const string D="out/v6/finale/";
constexpr float F=1920*38.f/36.f;
V one={1,1,1};
float win(float a,float b,float t){return smooth((t-a)/(b-a));}
float gauss(float x,float m,float sig){return expf(-sq((x-m)/sig));}
template<typename T>void load(const string&path,T*data,size_t n){
    ifstream file(path,ios::binary);
    if(!file.read((char*)data,sizeof(T)*n)){fprintf(stderr,"Missing data in %s\n",path.c_str());exit(3);}
}
struct Camera{
    float d,c,s,cz,l;
    Camera(float f,bool ext=false){
        float t=sat(f/191.f);
        cz=ler(-.35f,-.05f,smooth(t));
        d=ler(11.2f,15.4f,1-(1-t)*(1-t)*(1-t));
        float z=ler(-.02f,-.30f,smooth(t));
        l=F;
        if(ext){
            // Hold the exact physical lens and dolly while the optical portions
            // blend. Begin the extension once the original view is fully resolved.
            float u=sat((f-93)/307.f);
            float r=1.53f*u*u-.53f*u*u*u;
            float v=smooth((f-93)/279.f);
            d+=2.95f*r;
            z+=.032f*v;
            l*=1-.156f*v;
        }
        float q=(z-cz)/d;c=1/sqrtf(1+q*q);s=q*c;
    }
    // X=horizontal pixels per metre, Y=vertical pixel coord at z.
    V screen(float z)const{
        float t=(d-.29f)*c+(z-cz)*s;
        return {l/t,400.f-l*((z-cz)*c-(d-.29f)*s)/t,0};
    }
    V surface(float pixY) const {
        float q=(400-pixY)/l;
        float len=(d-.29f)/(c-q*s);
        return {len/l,cz+(s+c*q)*len,0};
    }
};
struct Backdrop{
    static constexpr int w=5264,h=2352;
    static constexpr float lens=4110.f;
    vector<V> field;
    void init(){
        V rot[3];load(D+"camera.f32",rot,3);
        const int wid=6144;
        vector<V> sky(wid*3072);
        load(D+"galaxy.f32",sky.data(),sky.size());
        field.resize(w*h);
        for(int y=0;y<h;y++)for(int x=0;x<w;x++){
           V dir=norm({(x+.5f-.5f*w)/lens,1,(.5f*h-y-.5f)/lens});
           V p={dot(rot[0],dir),dot(rot[1],dir),dot(rot[2],dir)};
           float u=wid*.5f-atan2f(p.y,p.x)*(wid/(2*M_PI))-.5f;
           float v=1536-asinf(p.z)*(3072/M_PI)-.5f;
           int i=int(u),j=int(v);float a=u-i,b=v-j;
           auto at=[&](int x,int y){return sky[clamp(y,0,3071)*wid+(x+wid)%wid];};
           V q=ler(ler(at(i,j),at(i+1,j),a),ler(at(i,j+1),at(i+1,j+1),a),b);
           auto tone=[](float r){r=max(0.f,r);return 225.f*r/(r+.66f);};
           field[y*w+x]={tone(q.x),tone(q.y),tone(q.z)};
        }
    }
    V sample(float x,float y)const{
       x=clamp(x,0.f,w-1.004f);y=clamp(y,0.f,h-1.004f);
       int i=int(x),j=int(y),k=j*w+i;
       return ler(ler(field[k],field[k+1],x-i),ler(field[k+w],field[k+w+1],x-i),y-j);
    }
} sky;
struct Plate{
    vector<Pixel> src;
    void read(int frame){
        char path[80];snprintf(path,sizeof path,"plates/%04d.rgb",frame);
        src.resize(1920*800);load(D+path,src.data(),src.size());
    }
    V sample(float x, float y)const{
        if(x<0||x>=1919||y<0||y>=799)return V{};
        int i=int(x),j=int(y),k=j*1920+i;
        return ler(ler(vec(src[k]),vec(src[k+1]),x-i),ler(vec(src[k+1920]),vec(src[k+1921]),x-i),y-j);
    }
};
unique_ptr<Plate> plates[192];
Plate& plate(int f){
    if(!plates[f]){
        plates[f]=make_unique<Plate>();plates[f]->read(f);
    }
    return *plates[f];
}
void original(vector<Pixel>&dst,const Plate&P){
   static SwsContext*ctx=nullptr;
   ctx=sws_getCachedContext(ctx,1920,800,AV_PIX_FMT_RGB24,W,H,AV_PIX_FMT_RGB24,SWS_LANCZOS|SWS_ACCURATE_RND|SWS_FULL_CHR_H_INT,nullptr,nullptr,nullptr);
   const uchar*in[]={(uchar*)P.src.data(),nullptr,nullptr,nullptr};
   uchar*out[]={(uchar*)dst.data(),nullptr,nullptr,nullptr};
   int is[]={3*1920,0,0,0},os[]={3*W,0,0,0};
   if(!ctx||sws_scale(ctx,in,is,0,800,out,os)!=H)exit(4);
}
struct Ink{
    vector<uchar> a;
    void init(string path){a.resize(W*400*2);load(path,a.data(),a.size());}
    void write(vector<Pixel>&img,int baseline,float amount,V col,float light=0)const{
        if(amount<.0001f)return;
        for(int y=0;y<400;y++)for(int x=0;x<W;x++){
            int j=y*W+x;float alpha=a[j]*(amount/255.f),glow=a[W*400+j]*(amount/255.f);
            if(alpha==0&&glow==0)continue;
            Pixel&p=img[(baseline-250+y)*W+x];
            V b=vec(p);
            V c=b*(1-.35f*glow)+V{13,15,19}*(glow*light);
            p=rgb(ler(c,col,alpha));
        }
    }
} line,colony,author;
struct Sprite{uchar r,g,b,a;};
struct Emblem{
    vector<Sprite> star;
    void init(){star.resize(600*515);load(D+"emblem.rgba",star.data(),star.size());}
    void draw(vector<Pixel>&dst,int f,float scale,float cy,float alpha){
        if(alpha<=.0001f)return;
        const float width=478*scale,height=412*scale;
        // Sustain the three glints already drawn on the emblem through the last piano notes.
        for(int y=max(0,int(cy-height*.5f)-95);y<=cy+height*.5f+95;y++){
            for(int x=int(W/2-width*.5f)-110;x<=W/2+width*.5f+110;x++){
                float u=(x+.5f-W/2)/width+.5f,v=(y+.5f-cy)/height+.5f;
                float sx=u*600-.5f,sy=v*515-.5f;
                Pixel&p=dst[y*W+x];V c=vec(p);
                if(sx>=0&&sy>=0&&sx<599&&sy<514){
                   int i=int(sx),j=int(sy),k=j*600+i;
                   float dx=sx-i,dy=sy-j;
                   float a[4]={(1-dx)*(1-dy),dx*(1-dy),(1-dx)*dy,dx*dy};
                   int ix[4]={k,k+1,k+600,k+601};
                   V z={};float m=0;
                   for(int p=0;p<4;p++){auto&s=star[ix[p]];z=z+V{float(s.r),float(s.g),float(s.b)}*a[p];m+=s.a*a[p];}
                   c=c*(1-alpha*m/255.f)+z*(alpha*1.08f);
                }
                if(f>=294){
                  auto glint=[&](float cx,float cy,float note){
                    float a=(u-cx)*width,b=(v-cy)*height,d=sqrtf(a*a+b*b);
                    float mag=win(note-5,note+1,f)*expf(-max(0.f,f-note-2)*.111f);
                    return mag*(122*expf(-d*.11f)+32*expf(-d*.025f)+65*expf(-abs(b)*.8f-abs(a)*.027f));
                  };
                  c=c+V{.85f,.93f,1}*(glint(.1425f,.603f,310)+glint(.857f,.603f,334)+glint(.5f,.177f,352));
                }
                p=rgb(c);
            }
        }
    }
} emblem;
void render(int f,vector<Pixel>&dst){
    int at=min(191,f);
    float mix=win(55,93,f);
    if(f<93)original(dst,plate(at));
    Camera now(f,true);
    if(f>55){
        // 7 temporal samples stabilise the brushed metal after the animated softbox
        // has crossed the word. Match by projected surface point, not screen pixel.
        int from=max(0,at-3),to=min(191,at+3);
        float drift=win(62,264,f),atmos=win(90,311,f);
        float light=.2f*win(247,326,f);
        for(int g=from;g<=to;g++)plate(g);
        for(int y=0;y<H;y++){
            float py=(y+.5f)*.5f;
            auto src=now.surface(py);
            float yd=src.y;
            float skyV=(400-py)/now.l;
            float a=(now.c-skyV*now.s);
            float v=sky.h/2.f-.5f-sky.lens*((now.s+skyV*now.c)/a);
            float step=sky.lens/(2*now.l*a);
            bool near=(yd> -1.30f&&yd<1.30f);
            struct F{float x,y,s;const Plate*p;};
            F tap[7];
            float wsum=0;
            if(near)for(int i=from;i<=to;i++){
                Camera cam(i);V p=cam.screen(yd);
                float w=1-abs(i-at)*.235f;
                tap[i-from]={p.x*src.x*.5f,p.y-.5f,w,plates[i].get()};wsum+=w;
            }
            float sweep=gauss(f,311,37);
            float yspot=gauss(yd,.36f,.43f);
            float yband=gauss(yd,.02f,.22f);
            for(int x=0;x<W;x++){
                float xx=x+.5f-W/2,dy=(y+.5f-H/2)/H;
                V point=sky.sample(sky.w*.5f-.5f+xx*step,v);
                float fall=1-.90f*(.56f*sq(xx/W)+sq(dy));
                V c=(point*V{1.11f,1.16f,1.34f}*(.84f+.97f*atmos)+V{.1f,.4f,2.0f})*fall;
                float hx=src.x*.5f*xx;
                if(near&&abs(hx)<5.75f){
                    V sum={};
                    for(int j=0;j<=to-from;j++){
                        auto t=tap[j];
                        sum=sum+t.p->sample(959.5f+xx*t.x,t.y)*t.s;
                    }
                    V p=sum*(1/wsum);
                    // Carry the softbox and blue halation into the cross-over at their
                    // original colour and exposure. The displaced sky comes through the counters.
                    float band=win(5.69f,4.95f,abs(hx))*win(1.25f,.58f,abs(yd));
                    float key=win(10,43,max({p.x,p.y,p.z}));
                    float bias=.45f*(1-win(62,105,f));
                    float w=band*ler(key,1.f,bias);
                    float energy=gauss(hx,(f-305)*.17f,2.45f);
                    p=p*(1-.115f*drift+.025f*atmos+light*energy*yspot);
                    p=p+V{28,22,16}*(sweep*yband*energy);
                    c=ler(c,p,w);
                }
                int j=y*W+x;
                if(f<93)c=ler(vec(dst[j]),c,mix);
                dst[j]=rgb(c);
            }
        }
    }
    if(f>35){
        float g=win(55,362,f);
        float height=298+118*g;
        emblem.draw(dst,f,1-.229f*g,height,sat((f-35)/34.f));
    }
    float quote=win(67,91,f)*win(209,185,f);
    line.write(dst,1125,quote,{244,241,235},.8f);
    float imprint=win(224,252,f);
    float name=win(265,307,f);
    colony.write(dst,1054,imprint,{244,242,239},.55f);
    author.write(dst,1206,name,{248,247,244},.6f+.85f*gauss(f,312,25));
    if(f>=355){
        float fade=powf(sat((383-f)/28.f),1.10f);
        for(auto&p:dst)p=rgb(vec(p)*fade);
    }
    for(int j=max(0,at-12);j<max(0,at-3);j++)plates[j].reset();
}
int main(int argc,char**argv){
    double start=omp_get_wtime();
    sky.init();emblem.init();line.init(D+"quote.dat");
    colony.init("out/v5/typography/1976.dat");author.init("out/v5/typography/2008.dat");
    vector<Pixel>out(W*H);
    for(int i=0;i<(argc>1?argc-1:384);i++){
       int f=argc>1?atoi(argv[1+i]):i;
       render(f,out);
       if(fwrite(out.data(),3,W*H,stdout)!=W*H)return 9;
       if(f%24==23)fprintf(stderr,"F%d %.1fs\n",f,omp_get_wtime()-start);
    }
    return 0;
}
