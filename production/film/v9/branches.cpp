#include "optic.h"
#include <cassert>
constexpr int w=3840,h=1600,N=w*h,gx=1440,gy=600;
struct Vector{float x,y;
 Vector operator+(Vector q)const{return {x+q.x,y+q.y};}
 Vector operator-(Vector q)const{return {x-q.x,y-q.y};}
 Vector operator*(float m)const{return {x*m,y*m};}};
struct Wind{
 vector<Vector>map;
 Wind():map(gx*gy){}
 Vector get(int i,int j)const{
    float x=clamp((i+.5f)*.375f-.5f,.0f,gx-1.001f),y=clamp((j+.5f)*.375f-.5f,.0f,gy-1.001f);
    int k=int(y)*gx+int(x);
    return ler(ler(map[k],map[k+1],x-int(x)),ler(map[k+gx],map[k+gx+1],x-int(x)),y-int(y))*(1.f/.375f);
 }
};
struct Plate{
 vector<Pixel>data;
 Plate():data(N){}
 V sample(float x,float y)const{
    x=clamp(x,.0f,w-1.001f);y=clamp(y,.0f,h-1.001f);
    int k=int(y)*w+int(x);
    return ler(ler(vec(data[k]),vec(data[k+1]),x-int(x)),ler(vec(data[k+w]),vec(data[k+w+1]),x-int(x)),y-int(y));
 }
 void read(){assert(fread(data.data(),3,N,stdin)==N);}
};
int main(int argc,char**argv){
 int start=atoi(argv[1])-1696,count=atoi(argv[2]);
 FILE* flow=fopen("out/v9/wind.bin","rb");assert(flow);
 Wind prior,after;
 Plate a,b,c,out;b.read();a=b;
 for(int f=0;f<32;f++){
    if(f<31)c.read();else c=b;
    for(auto*p:{&prior,&after})assert(fread(p->map.data(),sizeof(Vector),gx*gy,flow)==gx*gy);
    if(f>=start&&f<start+count){
     #pragma omp parallel for schedule(static)
     for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int k=y*w+x;
        V p=vec(b.data[k]);Vector l=prior.get(x,y),r=after.get(x,y);
        Vector v=(r-l)*(f==0||f==31?1.f:.5f);
        float length=sqrtf(sq(v.x)+sq(v.y));v=v*min(1.f,23.f/max(.01f,length));
        V light=p;float wt=1;
        // A smooth shutter across moving blossoms. Use a variance limit on
        // motion-aligned temporal samples where the wind reveals the sky.
        for(int j:{-4,-3,-2,-1,1,2,3,4}){
          float phase=j*.064f;
          float wgt=1.f-.34f*sq(j*.25f);
          light=light+b.sample(x+phase*v.x,y+phase*v.y)*wgt;
          wt+=wgt;
        }
        light=light*(1.f/wt);
        float conf=1.f/(1+.14f*(sq(l.x+r.x)+sq(l.y+r.y)));
        V acc=light;float total=1;
        auto include=[&](V u){
           V diff=u-p;float e=dot(diff,diff)/11200.f;
           float w=.31f*conf/(1+e);
           acc=acc+u*w;total+=w;
        };
        if(f>0)include(a.sample(x+l.x,y+l.y));
        if(f<31)include(c.sample(x+r.x,y+r.y));
        V col=acc*(1/total);
        // Hold the pink petal color and cooler shade in the old bark.
        float bloom=smooth((col.x-col.y-14)/39.f)*smooth((col.z-col.y-1)/27.f);
        col=col+V{9,1,6}*bloom;
        out.data[k]=rgb(col);
     }
     assert(fwrite(out.data.data(),3,N,stdout)==N);
    }
    swap(a,b);swap(b,c);
 }
}
