#pragma once
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <algorithm>
#include <string>
#include <vector>
#include <array>
#include <random>
#include <chrono>
#include <jpeglib.h>
#include <png.h>
#include <omp.h>
using namespace std;
using uchar=unsigned char;
struct V {float x=0,y=0,z=0;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float t)const{return {x*t,y*t,z*t};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
};
float sat(float a){return min(1.f,max(0.f,a));}
float smooth(float v){v=sat(v);return v*v*(3-2*v);}
template<class T>T ler(T a,T b,float u){return a+(b-a)*u;}
float hash1(uint32_t a){a^=a>>16;a*=0x7feb352d;a^=a>>15;a*=0x846ca68b;a^=a>>16;return ((a&0xffffff)/8388608.f)-1;}
float noise(float x,float y){
 int i=int(floorf(x)),j=int(floorf(y));float u=smooth(x-i),v=smooth(y-j);
 unsigned m=uint32_t(i)*97u+uint32_t(j)*10007u;
 return ler(ler(hash1(m),hash1(m+97),u),ler(hash1(m+10007),hash1(m+10104),u),v);
}
float fract(float x,float y){
 return noise(x,y)+.47f*noise(1.92f*y+.76f*x,.76f*y-1.92f*x)+.253f*noise(4.21f*x+.8f*y,4.21f*y-.8f*x)+.113f*noise(9.64f*y,9.64f*x);
}
struct Pixel{uchar r,g,b;};
uchar to8(float a){return uchar(clamp(a+.5f,0.f,255.f));}
Pixel rgb(V a){return {to8(a.x),to8(a.y),to8(a.z)};}
V vec(Pixel p){return V{float(p.r),float(p.g),float(p.b)};}
void save(const char*name,vector<Pixel>&image,int w,int h){
    png_image p{};p.version=PNG_IMAGE_VERSION;p.width=w;p.height=h;p.format=PNG_FORMAT_RGB;p.flags=PNG_IMAGE_FLAG_FAST;
    if(!png_image_write_to_file(&p,name,0,image.data(),0,nullptr)){fprintf(stderr,"%s\n",p.message);exit(1);}
}
static_assert(sizeof(Pixel)==3);
struct Frame{
    int w,h;vector<Pixel> px;
    Frame(string name){
        png_image p{};p.version=PNG_IMAGE_VERSION;
        if(!png_image_begin_read_from_file(&p,name.c_str())){fprintf(stderr,"Missing %s\n",name.c_str());exit(2);}
        p.format=PNG_FORMAT_RGB;w=p.width;h=p.height;
        px.resize(w*h);
        if(!png_image_finish_read(&p,nullptr,px.data(),0,nullptr)){fprintf(stderr,"%s\n",p.message);exit(2);}
        png_image_free(&p);
    }
    V at(int i,int j)const{return vec(px[clamp(j,0,h-1)*w+clamp(i,0,w-1)]);}
};
float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V norm(V a){return a*(1.f/sqrtf(dot(a,a)));}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
float sq(float x){return x*x;}
