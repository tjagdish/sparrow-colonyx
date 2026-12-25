#pragma once
#include "optic.h"
namespace gas {
constexpr int A=320,B=160,C=80,AB=A*B,N=AB*C;
constexpr float dx=.60f;
static inline V site(int i){return V{float(i%A)+.5f-.5f*A,float(i%AB/A)+.5f-.5f*B,float(i/AB)+.5f}*dx;}
static inline V voxel(V p){return p*(1/dx)+V{A*.5f-.5f,B*.5f-.5f,-.5f};}
template<class T> static inline T sample(const T* f,V s){
    int x=int(s.x),y=int(s.y),z=int(s.z);
    f+=x+A*y+AB*z;
    float u=s.x-x,v=s.y-y,w=s.z-z;
    T a=ler(ler(f[0],f[1],u),ler(f[A],f[A+1],u),v); f+=AB;
    T b=ler(ler(f[0],f[1],u),ler(f[A],f[A+1],u),v);
    return ler(a,b,w);
}
}
