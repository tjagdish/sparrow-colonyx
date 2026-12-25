#include "optic.h"
#include <cassert>
#include <fstream>
#include <memory>
constexpr float pi=3.14159265f,rad=pi/180;
const V Z{0,0,1},X{1,0,0},Y{0,1,0},white{1,1,1};
float len(V a){return sqrtf(dot(a,a));}
float ss(float a,float b,float t){return smooth((t-a)/(b-a));}
float g(float t){return expf(-t*t);}
float lum(V a){return .215f*a.x+.7f*a.y+.085f*a.z;}
float fpart(float x){return x-floorf(x);}
struct Lens{
 V origin,right,down,fwd;float f;
 V ray(float x,float y)const{return norm(fwd*f+right*x+down*y);}
 V project(V v)const{float d=dot(v,fwd);return V{dot(v,right),dot(v,down),0}*(f/d);}
 V point(V p)const{return project(p-origin);}
};
vector<Lens> cameras(string dir){
 ifstream dat(dir+"/cam.txt");vector<Lens> out; Lens lens;
 auto get=[&](V& v){dat>>v.x>>v.y>>v.z;};
 while(dat.good()){get(lens.origin);get(lens.right);get(lens.down);get(lens.fwd);dat>>lens.f;
 if(dat)out.push_back(lens);}
 assert(out.size()>=64);return out;
}
struct Pix4{uchar r,g,b,a;};
struct Plate{
 int w,h; vector<Pix4> d;
 Plate(string name){
    png_image p{};p.version=PNG_IMAGE_VERSION;
    if(!png_image_begin_read_from_file(&p,name.c_str())){fprintf(stderr,"Missing %s\n",name.c_str());exit(2);}
    p.format=PNG_FORMAT_RGBA;w=p.width;h=p.height;d.resize(w*h);
    assert(png_image_finish_read(&p,nullptr,d.data(),0,nullptr));png_image_free(&p);
 }
 V over(float x,float y,V bg)const{
    x=clamp(x*w+w*.5f-.5f,.0f,w-1.01f);y=clamp(y*w+h*.5f-.5f,.0f,h-1.01f);
    int p=int(x)+w*int(y);
    auto col=[&](const Pix4 &c){
      V a=vec({c.r,c.g,c.b})*(1.f/255.f);
      return ler(bg,a,c.a*(1.f/255.f));
    };
    return ler(ler(col(d[p]),col(d[p+1]),fpart(x)),ler(col(d[p+w]),col(d[p+w+1]),fpart(x)),fpart(y));
 }
};
template<class T>struct Picture{
 int w,h;vector<T> v;
 Picture(int a=0,int b=0):w(a),h(b),v(w*h){}
 T& at(int x,int y){return v[x+y*w];}
 T sample(float x,float y) const{
  x=clamp(x,0.f,w-1.01f);y=clamp(y,0.f,h-1.01f);
  int i=int(x)+w*int(y);
  return ler(ler(v[i],v[i+1],fpart(x)),ler(v[i+w],v[i+1+w],fpart(x)),fpart(y));
 }
 void blur(float r,int n){
  vector<T> aux(w*h);
  for(int pass=0;pass<n;pass++)for(int axis=0;axis<2;axis++){
   int m=axis?w:h,L=axis?h:w,s=axis?w:1,k=max(1,int(r));float inv=1.f/(2*k+1);
   #pragma omp parallel for
   for(int i=0;i<m;i++){
    int start=axis?i:i*w;
    T sum=v[start]*float(k+1);
    for(int j=1;j<=k;j++)sum=sum+v[start+j*s];
    for(int j=0;j<L;j++){
     aux[start+j*s]=sum*inv;
     sum=sum+v[start+s*min(j+k+1,L-1)]-v[start+s*max(j-k,0)];
    }
   }
   v.swap(aux);
  }
 }
 Picture shrink(int k)const{
  Picture b(w/k,h/k);
  #pragma omp parallel for
  for(int j=0;j<b.h;j++)for(int i=0;i<b.w;i++){
   T a={};for(int y=0;y<k;y++)for(int x=0;x<k;x++)a=a+v[k*i+x+(k*j+y)*w];
   b.at(i,j)=a*(1.f/(k*k));
  }
  return b;
 }
};
struct Gray{
 int w,h;vector<uchar>d;
 float at(float x,float y)const{
  x=clamp(x,.0f,w-1.01f);y=clamp(y,.0f,h-1.01f);
  int i=int(x)+int(y)*w;float u=fpart(x),v=fpart(y);
  return (d[i]*(1-u)+d[i+1]*u)*(1-v)+(d[i+w]*(1-u)+d[i+w+1]*u)*v;
 }
} lights[7],weather;
struct Sky {
 vector<__fp16> data;
 void load(){
    FILE*s=fopen("site/galaxy.npy","rb");assert(s);fseek(s,128,SEEK_SET);
    data.resize(3072*6144*3);assert(fread(data.data(),2,data.size(),s)==data.size());fclose(s);
 }
 V at(float u,float v)const{
    float x=fpart(u)*6144,y=clamp(v*3072,0.f,3070.99f);
    int i=int(x),j=int(y),k=i==6143?0:i+1;
    auto get=[&](int a,int b){int p=(a+b*6144)*3;return V{data[p],data[p+1],data[p+2]};};
    return ler(ler(get(i,j),get(k,j),fpart(x)),ler(get(i,j+1),get(k,j+1),fpart(x)),fpart(y));
 }
 V field(V ray,float strength)const{
    V s=at(.09f+atan2f(ray.y,ray.x)*(.5f/pi),.48f-asinf(ray.z)/pi);
    return V{.005,.009,.018}+s*(strength/(1.f+.42f*lum(s)));
 }
}sky;
void maps(){
 FILE*f=fopen("out/v8/bluemarble.dat","rb");assert(f);
 for(auto&t:lights){assert(fread(&t.w,4,1,f)&&fread(&t.h,4,1,f));
    t.d.resize(t.w*t.h);assert(fread(t.d.data(),1,t.d.size(),f)==t.d.size());}
 fclose(f);
 png_image p{};p.version=PNG_IMAGE_VERSION;
 assert(png_image_begin_read_from_file(&p,"site/earth/clouds.png"));p.format=PNG_FORMAT_GRAY;
 weather.w=p.width;weather.h=p.height;weather.d.resize(p.width*p.height);
 assert(png_image_finish_read(&p,nullptr,weather.d.data(),0,nullptr));png_image_free(&p);
}
// Apply a finite exposure along the projected angular path. Use the same shutter
// as Cycles on foreground surfaces. The far sky and the loop have different depths.
V trail(const Picture<V>&a,int i,int j,V delta,float shutter){
    delta=delta*shutter;
    float length=len(delta);int n=clamp(int(2+length*.87f),2,14);
    V sum=a.v[i+a.w*j]*.78f;
    n+=n%2;
    float wt=.78f;
    for(int k=0;k<n;k++){
        float t=(k+.5f)/n-.5f;float u=1-.7f*t*t;
        sum=sum+a.sample(i+delta.x*t,j+delta.y*t)*u;
        wt+=u;
    }
    return sum*(1.f/wt);
}
