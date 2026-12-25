// Sparrow | An original view of the shoulder of a New Mexico road.
// Build on macOS or Linux: c++ -O3 -std=c++17 -ffast-math -pthread tracks.cpp -o tracks
// ./tracks 0 72 | ffmpeg -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 24 -i - -threads 2 -c:v libx264 -crf 13 -pix_fmt yuv420p -movflags +faststart tracks.mp4
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <thread>
#include <vector>
using namespace std;
using U=unsigned;
constexpr int W=1080,H=1920,N=4100,M=6550;
constexpr float d=.00145f;
struct Stone {float z,c;};
vector<Stone> surface(N*M);
vector<unsigned char> rgb(W*H*3);
inline float sat(float f){return clamp(f,0.f,1.f);}
inline float ease(float x){x=sat(x);return x*x*(3-2*x);}
inline float s(float a,float b,float x){return ease((x-a)/(b-a));}
inline float blend(float a,float b,float t){return a+t*(b-a);}
inline float grit(int x,int y){
 U n=U(x)*0xbef91327u+U(y)*0xd5937481u;
 n^=n>>16;n*=0x7feb352du;n^=n>>15;n*=0x846ca68bu;n^=n>>16;
 return n*(1.f/4294967296.f);
}
inline float noise(float x,float y){
 int i=floorf(x),j=floorf(y);float u=ease(x-i),v=ease(y-j);
 return blend(blend(grit(i,j),grit(i+1,j),u),blend(grit(i,j+1),grit(i+1,j+1),u),v);
}
inline float n(float x,float y,float k){return noise(x*k,y*k)-.5f;}
inline float rep(float x,float r){return x-r*floorf(x/r+.5f);}
template<class T>void lines(int count,T f){
 constexpr int workers=2;thread t[workers];for(int i=0;i<workers;i++)t[i]=thread([&,i]{for(int j=i*count/workers;j<(i+1)*count/workers;j++)f(j);});
 for(auto &a:t)a.join();
}
void build(int j){
 float y=j*d;
 for(int i=0;i<N;i++){
  float x=(i-N/2)*d;
  float a=n(x,y,1.4),b=n(x,y,3.7),c=n(x,y,12),e=n(x,y,38),f=n(x,y,95),g=n(x,y,267),h=grit(i,j)-.5f;
  float z=.053f*a+.021f*b+.006f*c+.0028f*e+.0018f*f+.00105f*g+.00055f*h;
  float xx=x+.018f*c+.011f*e+.007f*f+.004f*g+.0016f*h;
  float yy=y+.016f*c+.009f*e+.006f*f+.003f*g+.0012f*h;
  float ripple=sinf(70*x+12*y+6.5*b+2*c+.7*e+14*a);
  z+=.00195f*ripple*(.55f+a);
  float alb=.98f+.17f*a+.14f*b+.13f*c+.12f*e+.14f*f+.18f*g+.29f*h;
  float lane=.53f*(yy-1.3f)-.037f*(yy-1.3f)*(yy-1.3f);
  float u=(xx-lane)*.9f; if(u<-.9f)u+=1.74f;
  float v=yy*1.12f-.014f*yy*yy+u*(.51f-.067f*(yy-1.3f));
  float w=fabsf(u);
  float wheel=s(.227f,.179f,w);
  if(w<.36f){
   float lug=fabsf(rep(v+.047f*(u>0)+.53f*w,.105f));
   float shoulder=s(.039f,.029f,lug)*s(.116f,.133f,w);
   float center=s(.038f,.028f,fabsf(rep(v+.043f*(u<0)-.61f*w,.105f)))*s(.006f,.016f,w)*s(.122f,.109f,w);
   float groove=max(center,shoulder);
   z=z*(1-.35f*wheel)-wheel*(.018f+.016f*groove)+(.018f+.018f*e+.012f*c+.006f*f)*s(.181f,.219f,w)*s(.311f,.214f,w);
   alb*=1.f-wheel*(.06f+.12f*groove);
  }
  // Wind-scoured stones and scattered coarse gravel
  for(float size:{.045f,.129f,.29f}){
   int i0=floorf(x/size),j0=floorf(y/size);
   float t=grit(i0+372,j0+58);
   if(t<.71f+size*.55f+b*.10f)continue;
   float dx=x/size-i0-.32f-.36f*grit(i0,j0),dy=y/size-j0-.32f-.36f*grit(j0+23,i0);
   float m=1-(dx*dx+dy*dy*1.5f)*(.75f+.25f*t)*48.f/(.13f+.9f*grit(i0+13,j0+78))+.19f*f+.13f*g;
   if(m>0){
    z+=sqrtf(m)*size*(.04f+.08f*grit(j0,i0+79))*(1-wheel*.91f);
    alb*=.55f+.62f*grit(i0+44,j0+37);
   }
  }
  surface[j*N+i]={z,alb};
 }
}
void shade(int j){
 int row=j*N;
 float horizon=-100;
 for(int i=0;i<N;i++){
  auto &p=surface[row+i];float z=p.z;
  horizon=max(z,horizon-.28f*d);
  float visibility=s(.0039f,0,horizon-z);
  int k=row+i;
  if(i<33||i>=N-33||j<33||j>=M-33)continue;
  float dx=(surface[k+1].z-surface[k-1].z)/(.0029f);
  float dy=(surface[k+N].z-surface[k-N].z)/(.0029f);
  float direct=visibility*max(0.f,(dx+.28f)/sqrtf(1+dx*dx+dy*dy));
  float cavity=0;
  for(int r:{4,13,32}){
   float diff=.25f*(surface[k-r].z+surface[k+r].z+surface[k+r*N].z+surface[k-r*N].z)-z;
   cavity+=clamp(diff/(r*d),-.16f,.5f);
  }
  p.c*=.99f-.42f*cavity;
  p.c*=(.145f+.087f*sat(dx))+.94f*sqrtf(direct);
 }
}
void frame(float t){
 float x0=.129f-.225f*t, height=.93f-.096f*t;
 float ss=sinf(.653f+.016f*t),cc=sqrtf(1-ss*ss), focal=1620;
 float start=.065f+.22f*t;
 lines(W,[&](int i){
  float ray=(i-W*.5f)/focal;
  int last=H-1;
  float prev=H,pc=0;
  for(int j=int((start+.175f)/d);j<M-34&&last>=0;j++){
   float Y=j*d-start;
   float ix=(x0+ray*(Y*cc+height*ss))/d+N*.5f;
   ix=clamp(ix,1.f,float(N-3));
   int base=int(ix);
   Stone *q=&surface[j*N+base];
   float z=height-blend(q[0].z,q[1].z,ix-base);
   float a=(x0+ray*(Y*cc+z*ss))/d+N*.5f;
   a=clamp(a,1.f,float(N-3));base=int(a);
   q=&surface[j*N+base];z=height-blend(q[0].z,q[1].z,a-base);
   float v=H*.5f+focal*(z*cc-Y*ss)/(Y*cc+z*ss);
   float c=blend(q[0].c,q[1].c,a-base);
   while(last>=0&&v<=last){
    float C=blend(c,pc,sat((last-v)/(prev-v+.000001f)));
    float xx=x0+ray*(Y*cc+z*ss),yy=Y+start;
    float p=xx-t*2.8f;
    float sw=noise(p*.9f,yy*1.1f);
    float swirl=noise(p*2+sw,yy*5+2*sw-.25f*t);
    float dust=sw*.5f+.34f*swirl+.16f*noise(p*6,yy*22+4*swirl);
    // Dust slips across the road in gusts at different depths.
    float wind=(i*.00083f-t*1.74f),band=last*.00089f;
    float plume=noise(wind*2.5f+4,band*4+14-t*.19f);
    float thin=noise(wind*4,band*28+plume*5);
    float streak=noise(wind*9+t*.4f,band*84+plume*20+thin*1.8f);
    float drift=.48f*plume+.29f*thin+.23f*streak;
    float cloud=s(.46f,.92f,drift);
    float haze=1-expf(-.047f*Y-.056f*Y*Y*(.53f+dust)-1.17f*s(.47f,.96f,dust)-cloud*.41f);
    float sky=.81f-.147f*ray+.12f*swirl+.13f*plume;
    float grain=(grit(i+int(t*332),last)-.5f)*3;
    float red=blend(215*C,182*sky,haze)+grain;
    float green=blend(112*C+26*C*C,110*sky,haze)+grain;
    float blue=blend(54*C+28*C*C,67*sky,haze)+grain;
    int k=(last*W+i)*3;
    rgb[k]=clamp(red,0.f,255.f);rgb[k+1]=clamp(green,0.f,255.f);rgb[k+2]=clamp(blue,0.f,255.f);
    last--;
   }
   prev=v;pc=c;
  }
 });
 // Soft focus ahead of and behind the nearest footprint.
 static vector<unsigned char> temp(rgb.size());
 for(int axis:{1,W}){
  lines(H,[&](int y){
   float radius=.3f+5.4f*s(832,0,y)+1.7f*s(1410,1920,y);
   int r=int(radius+.5f);
   if(!r){copy_n(&rgb[y*W*3],W*3,&temp[y*W*3]);return;}
   for(int x=0;x<W;x++){
    int id=(y*W+x)*3;
    int a=0,b=0,c=0,w=0;
    for(int delta=-r;delta<=r;delta++){
     int l=axis==W ? x+W*clamp(y+delta,0,H-1) : clamp(x+delta,0,W-1)+y*W;
     int weight=r+1-abs(delta);
     a+=weight*rgb[3*l];b+=weight*rgb[3*l+1];c+=weight*rgb[3*l+2];w+=weight;
    }
    temp[id]=a/w;temp[id+1]=b/w;temp[id+2]=c/w;
   }
  }); rgb.swap(temp);
 }
 fwrite(rgb.data(),1,rgb.size(),stdout);
}
int main(int argc,char**argv){
 lines(M,build);lines(M,shade);
 for(int i=atoi(argv[1]);i<atoi(argv[2]);i++)frame(i/71.f);
}
