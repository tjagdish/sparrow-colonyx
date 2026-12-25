// Four original camera plates. Work ahead of all fades and the v6 lettering.
// Scene measurements in metres. No frame randomisation.
#include "lettering.h"
#include "harbor.h"
using Pixels=vector<Pixel>;
float Y709(V v){return dot(v,V{.2126,.7152,.0722});}
V sample(const Pixels&a,float x,float y){
 x=clamp(x,.0f,W-1.001f); y=clamp(y,.0f,H-1.001f);
 int i=int(x)+W*int(y);float u=x-int(x),v=y-int(y);
 return ler(ler(vec(a[i]),vec(a[i+1]),u),ler(vec(a[i+W]),vec(a[i+W+1]),u),v);
}
struct SkyFill {
 static constexpr int res=8,w=W/res,h=H/res;
 vector<V>b;
 SkyFill(const Pixels&in){
  b.resize(w*h);vector<V>a(w*h);
  #pragma omp parallel for
  for(int j=0;j<h;j++)for(int i=0;i<w;i++){
    V s{};for(int y=0;y<res;y++)for(int x=0;x<res;x++)s=s+vec(in[(j*res+y)*W+i*res+x]);
    b[j*w+i]=s*(1.f/(res*res));
  }
  for(int i:{3,4}){box(b,a,w,h,i,0);box(a,b,w,h,i,1);}
 }
 V at(int x,int y)const{
    float i=clamp((x-3.5f)*.125f,0.f,w-1.001f),j=clamp((y-3.5f)*.125f,0.f,h-1.001f);
    int k=int(j)*w+int(i);
    return ler(ler(b[k],b[k+1],i-int(i)),ler(b[k+w],b[k+w+1],i-int(i)),j-int(j));
 }
};
// The normal distribution is integrated over a projected footprint and a
// fraction of one shutter. Short waves disappear at grazing angles.
float glint(V p,V r,float f,float footprint){
 float along=p.x*Sun.x+p.y*Sun.y;
 float across=p.x*Sun.y-p.y*Sun.x;
 float aspect=dot(r,Sun);
 float horizon=dot(r,cross(Sun,Z));
 float align=gauss(horizon*10.0f);
 if(align<.001f||r.z<-.47f)return 0;
 float wind=noise(.061f*across+f*.0015f,.087f*along);
 float slope=0,weight=0;
 for(int k=0;k<6;k++){
    float a=.42f*powf(1.65f,k),b=a*footprint;
    float atten=1.f/(1.f+sq(b*.45f));
    float wave=a*(along+(.37f-.73f*(k%2))*across+wind*2.7f)-sqrtf(9.81f*a)*f/24.f;
    slope+=atten*sinf(wave);
    weight+=atten;
 }
 float spec=gauss((r.z+Sun.z+.284f*slope/max(1.f,weight))/.092f);
 float inSun=solar(p);
 return (18+48*inSun)*(1+.49f*wind)*align*spec*sstep(.78f,.978f,aspect);
}
void newyork(Pixels&im,int f){
 Cam c(f),c0(f-1),c1(f+1);Screen depth(W,H);depth.render(c);
 SkyFill fill(im);Pixels src=im;
 // Reproject the ungraded geometry from the two adjoining camera poses.
 // Resolve windows before adding the current frame's haze. The weights
 // drop to zero at occlusions, unrelated moving smoke and image boundaries.
 auto source=[](int index){
  char file[120];snprintf(file,sizeof file,"out/v6/render/NY/%04d.png",clamp(index,0,127));
  return Frame(file);
 };
 auto left=source(f-1),right=source(f+1);
 float rise=.34f+.66f*sstep(22,112,f);
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    int i=y*W+x;Hit hit=depth.buf[i];
    V q=c.ray((x+.5f-W*.5f)/W,(y+.5f-H*.5f)/W),ray=norm(q);
    float water=-q.z/c.eye.z;
    bool wet=water>hit.z;
    if(!wet&&hit.id<0)continue;
    float z=max(water,hit.z);
    V pos=c.eye+q*(1.f/z);
    float d=len(pos-c.eye),h=max(0.f,pos.z);
    V col=vec(src[i]),local=fill.at(x,y);
    float l=Y709(col);
    float hot=gauss(len(ray-Sun)*2.1f);
    float hold=sstep(236,144,l)*sstep(3930,2130,d);
    float base=Y709(local);
    // Rasterization coverage: bound all relighting by the opacity of the plate.
    V mist=ler(V{.78,.92,1.095},V{1.19,.94,.73},hot);
    float sunDepth=sstep(440,1250,d);
    float shadow=(1.f-sunDepth)*sstep(235,139,h)*sstep(11,59,l);
    V diff=mist*(11.5f*sunDepth*sstep(0,86,h)-14.f*shadow);
    if(!wet){
       const Tri&tri=tris[hit.id];
       if(tri.mat<=TWIST||tri.mat==BASE){
          // Integrate the repetitive window mullions using the true shutter direction.
          V accum=col;float wt=1;
          V past=c0.proj(pos),future=c1.proj(pos);
          auto collect=[&](V uv,const Pixels& view){
             float xx=W*(.5f+uv.x)-.5f,yy=H*.5f+W*uv.y-.5f;
             float safe=sstep(0,12,min({xx,yy,W-1-xx,H-1-yy}));
             if(safe<=0.f)return;
             V other=sample(view,xx,yy),e=other-col;
             float trust=.73f*safe*gauss(Y709(e)*.043f)/(1+.00029f*dot(e,e));
             accum=accum+other*trust;wt+=trust;
          };
          if(f>0)collect(past,left.px);
          if(f<127)collect(future,right.px);
          col=accum*(1.f/wt);
          V v=(future-past)*(W*.5f);
          float qv=sqrtf(sq(v.x)+sq(v.y));
          float blend=.37f*sstep(.72f,3.8f,qv)+.12f;
          float k=min(.192f,2.0f/max(.01f,qv));
          V av=(sample(src,x-k*v.x,y-k*v.y)+sample(src,x+k*v.x,y+k*v.y))*.5f;
          float edge=Y709(av)-l;
          col=ler(col,av,blend*gauss(edge*.033f));
          // The glazing and spandrels approach the sensor limit laterally.
          V side=(sample(src,x-1.2f,y)+sample(src,x+1.2f,y))*.5f;
          col=ler(col,side,.235f*gauss((Y709(side)-l)*.041f));
          V n=tri.n;if(dot(n,ray)>0)n=n*(-1);
          float skycatch=gauss(len(reflect(ray,n)-Sun)*3.8f);
          float spec=sstep(24.f,155.f,h)*skycatch*(1.f+.45f*noise(pos.z*.13f+pos.x*.023f,pos.y*.05f));
          diff=diff+V{29,19,11}*spec;
       }
       diff=diff+white*(clamp(Y709(col)-base,-17.f,17.f)*.03f);
    }else{
       float foot=d/(W*c.focal*max(.03f,-ray.z));
       float gl=glint(pos,ray,f,foot);
       float separation=clamp(l-base,-13.f,13.f);
       diff=diff+white*(separation*.43f+3.2f)+V{1,.79,.51}*gl;
       diff=diff+V{-2,1,4.1}*(1-hot);
    }
    im[i]=rgb(col+diff*(hold*rise));
 }
}
void storm(Pixels&im,int f){
 SkyFill skyfill(im);
 float t=(f-6)/43.f;
 V eye=ler(V{-18.1f,4.03f,3.88f},V{70.3f,12.8f,10.5f},t);
 V dir=norm(V{64.f,-13.1f+2*t,-1.45f-4.5f*t});
 V right=norm(cross(dir,Z)),up=cross(right,dir);
 float roll=ler(-1.46f,1.38f,t)*rad;
 V h=(right*cosf(roll)+up*sinf(roll))*(1.44f/W);
 V v=(up*cosf(roll)-right*sinf(roll))*(1.44f/W);
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    V ray=dir+h*(x-W*.5f)+v*(H*.5f-y);
    float d=eye.z/max(.0001f,-ray.z);
    V ground=eye+ray*d;
    float near=sstep(235,23,d),road=sstep(8.f,3.3f,abs(ground.y))*near;
    V col=vec(im[y*W+x]);float l=Y709(col);
    float local=Y709(skyfill.at(x,y));
    float detail=clamp(l-local,-28.f,29.f);
    // Amber scatter in the sunlit fringe. Bring out the individual curls above it.
    float crest=sstep(93,178,l)*sstep(.52f,.17f,y/float(H));
    float light=(l-96)*(.09f+.19f*near)+(.14f+.22f*near)*detail+19*crest;
    light-=near*(7.1f+4.0f*road);
    light*=sstep(8.f,42.f,l)*sstep(242,176,l);
    float tail=sstep(144,207,col.x)*sstep(65,139,col.x-col.y)*sstep(17,2,col.y-col.z);
    float roof=sstep(116,168,col.x)*sstep(69,117,l)*near;
    V out=col+V{1,.928,.794}*light+V{-5,1,5}*(near*sstep(97,23,l));
    out=out+V{21,52,22}*tail+V{15,9,3}*roof;
    im[y*W+x]=rgb(out);
 }
}
void roadside(Pixels&im,int f){
 SkyFill fill(im);
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    V q=vec(im[y*W+x]);float l=Y709(q);
    float fg=sstep(.56f,.91f,y/float(H));
    float d=clamp(l-Y709(fill.at(x,y)),-19.f,19.f);
    float amount=sstep(229,139,l)*sstep(5,26,l);
    float steel=sstep(57,143,l)*sstep(228,153,l)*sstep(.22f,.48f,x/float(W));
    q=q+V{.94,.98,1}*((.115f+fg*.24f)*d-3.1f*fg)*amount+V{6,5,2}*steel;
    im[y*W+x]=rgb(q);
 }
}
void family(Pixels&im,int f){
 SkyFill fill(im);
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    V q=vec(im[y*W+x]);float l=Y709(q);
    float u=x/float(W),v=y/float(H),t=(f-26.f)/119;
    float center=gauss(sq((u-ler(.614f,.513f,t))/.391f)+sq((v-.49f)/.68f));
    float mean=Y709(fill.at(x,y));
    float faced=sstep(16,62,l-mean)*sstep(96,161,l);
    float headroom=sstep(253,202,max(q.x,q.y));
    float key=1.6f+(25.f*faced+8.4f*sstep(54,138,l))*headroom;
    q=q+V{1,.945,.79}*(key*center)-V{2.9,1.2,.5}*(1-center);
    im[y*W+x]=rgb(q);
 }
}
#include "moon.h"
int main(int argc,char**argv){
 if(argc<5)return 2;
 string shot=argv[1];int first=atoi(argv[2]),last=atoi(argv[3]),offset=atoi(argv[4]);
 ifstream table("out/v6/typography/lines");Reveal c;vector<Reveal>titles;int m;
 while(table>>c.a>>c.end>>c.top>>c.size>>c.kind>>c.rise>>c.fade>>c.width>>m){
  c.beats.resize(m);for(auto&p:c.beats)table>>p.first>>p.second;
  titles.push_back(c);
 }
 if(titles.size()!=14)return 4;
 if(shot=="NY"){
   tris.reserve(1500000);city();park();
   sm=make_unique<SunMap>(5896,2600,V{704,740,100},2.1f);
   nearSm=make_unique<SunMap>(5000,1440,V{0,0,17},12);
 }
 Pixels im(W*H);
 for(int F=first;F<=last;F++){
    int f=F+offset;
    if(shot=="S14"&&F>=1144)fill(im.begin(),im.end(),Pixel{});
    else{
       char path[128];snprintf(path,sizeof path,"out/v%d/render/%s/%04d.png",(shot=="S14"||shot=="HB"||shot=="S12")?5:6,shot.c_str(),f);
       Frame img(path);scale(im,img.px.data(),img.w,img.h);
       if(shot=="NY"){
           newyork(im,f);
           if(f<14)for(auto&p:im)p=rgb(vec(p)*powf(f/14.f,.8f));
       }else if(shot=="S14"){
           finish(im,shot,60);family(im,f);
           if(F>=1126)for(auto&p:im)p=rgb(vec(p)*smooth((1144.f-F)/18.f));
       }else{
           finish(im,shot,f);if(shot=="HB")storm(im,f);else if(shot=="S11")roadside(im,f);else if(shot=="S12")tracks(im,f);else return 5;
       }
    }
    for(bool light:{false,true})for(auto&cue:titles)cue.expose(im,F,light);
    if(fwrite(im.data(),3,im.size(),stdout)!=im.size())return 9;
    if(F%16==0)fprintf(stderr,"%d ",F);
 }
}
