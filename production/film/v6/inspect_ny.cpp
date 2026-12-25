// Sparse ray / wall correspondences for inspect_ny.py. No lighting or image synthesis.
// Use the production camera and geometry builders so the QC follows final set changes.
#include "harbor.h"

constexpr int GX=480, GY=200;
constexpr int G=GX*GY;
constexpr float stride=4.f;
static bool legacy;
static float waterline;

static Cam pose(int frame) {
    if (!legacy) return Cam(float(frame));
    // film/city.py and film/kit.py. Blender local +Y is up, local -Z forward.
    float t=frame/127.f, u=smooth(t);
    auto soft=[](float s){return s*s*s*(s*(6*s-15)+10);};
    Cam c;
    c.eye={1245+55*u,686.5f+3*t,28.f+192.f*powf(soft(.97f*t+.03f),1.15f)};
    c.front=norm(V{200,697.5f-219*soft(t),116+26*soft(t)}-c.eye);
    V r=norm(cross(c.front,Z)),d=cross(c.front,r);
    float a=rad*(-1.2f+1.5f*u);
    c.right=r*cosf(a)-d*sinf(a);c.down=d*cosf(a)+r*sinf(a);
    c.focal=22.f/36.f;
    return c;
}
static void old_city(){
    ifstream f("out/v6/qc/nycheck/midtown.bin",ios::binary);assert(f);
    float h;
    for(int n,k=0; f.read((char*)&n,4); ++k){
        f.read((char*)&h,4);
        vector<V> p(n);
        for (V& v:p) f.read((char*)&v,8);
        for (int j=0;j<n;j++) wall(p[j],p[(j+1)%n],23,h,BRICK,k);
        // A conservative roof mask. Roof points never enter the facade measurement.
        for(int j=2;j<n;j++) triangle(p[0]+Z*h,p[j-1]+Z*h,p[j]+Z*h,ROOF);
    }
}
static V ray(const Cam& c,float x,float y) {
    return c.ray((x+.5f)/GX-.5f,(y+.5f-GY*.5f)/GX);
}
static V to_grid(const Cam&c,V p){
    V u=c.proj(p);
    return {GX*(u.x+.5f)-.5f,u.y*GX+GY*.5f-.5f,u.z};
}

// Find nearest intersections at 1/16th of the common 1920x800 comparison area.
// Barycentric interpolation here is on 1/depth, never on depth itself.
struct Probe {
    Cam cam;
    vector<Hit> cells=vector<Hit>(G);
    void query(int f) {
        cam=pose(f);
        fill(cells.begin(),cells.end(),Hit{});
        int i=0;
        for(auto &tri:tris){
            int index=i++;
            V a=to_grid(cam,tri.a),b=to_grid(cam,tri.b),c=to_grid(cam,tri.c);
            if(min({a.z,b.z,c.z})<=0)continue;
            int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(GX-1,int(floorf(max({a.x,b.x,c.x}))));
            int y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(GY-1,int(floorf(max({a.y,b.y,c.y}))));
            if(x1<x0||y1<y0)continue;
            b=b-a; c=c-a;
            float det=b.x*c.y-b.y*c.x;
            if(fabsf(det)<1e-8f) continue;
            for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
                float u=((x-a.x)*c.y-(y-a.y)*c.x)/det;
                float v=((y-a.y)*b.x-(x-a.x)*b.y)/det;
                if(u<0 || v<0 || u+v>1)continue;
                float z=a.z+u*b.z+v*c.z;
                Hit &h=cells[y*GX+x];
                if(z>h.z)h={z,index};
            }
        }
        for(int j=0;j<G;j++){
            float wz=ray(cam,j%GX,j/GX).z/(waterline-cam.eye.z);
            if(wz>cells[j].z)cells[j]={wz,-2};
        }
    }
    bool clear(V uv,int index) const {
        int x=int(roundf(uv.x)), y=int(roundf(uv.y));
        if(x<2||x>=GX-2||y<2||y>=GY-2)return false;
        for (int j=y-1;j<=y+1;j++) for(int i=x-1;i<=x+1;i++){
            int k=cells[j*GX+i].id;
            if(k==index)continue;
            if(k<0||index<0)return false;
            const Tri& a=tris[index];const Tri& b=tris[k];
            if(a.mat!=b.mat||a.id!=b.id||dot(a.n,b.n)<.9999f||fabsf(dot(a.n,b.a-a.a))>.02f)return false;
        }
        return true;
    }
};

struct Track{float type,x0,y0,x,y,x1,y1;};
static_assert(sizeof(Track)==7*4);
static int output(const Probe& previous,const Probe& current,const Probe& next,Track* tracks){
    int n=0;
    auto pix=[](float x){return (x+.5f)*stride-.5f;};
    for (int j=0;j<G;j++){
        Hit h=current.cells[j]; int k=h.id;if(k==-2)continue;
        float x=j%GX,y=j/GX;
        int m=k<0?-1:tris[k].mat;
        int type=k<0?0:(m<=TWIST||m==BASE)?1:m==ROCK?2:-1;
        if(type<0 || !current.clear({x,y,0},k)) continue;
        V d=ray(current.cam,x,y);
        if(k>=0 && (fabsf(dot(tris[k].n,d))<.18f||h.z>1.f/16))continue;
        if(legacy && k>=0 && h.z>1.f/150)continue; // skip physical window recesses
        auto reproject=[&](const Cam& c) {
            V v=d+(current.cam.eye-c.eye)*h.z;
            float s=GX*c.focal/dot(v,c.front);
            return V{GX*.5f-.5f+dot(v,c.right)*s,GY*.5f-.5f+dot(v,c.down)*s,0};
        };
        V a=reproject(previous.cam),b=reproject(next.cam);
        if(!previous.clear(a,k)||!next.clear(b,k))continue;
        tracks[n++]={float(type),pix(a.x),pix(a.y),pix(x),pix(y),pix(b.x),pix(b.y)};
    }
    return n;
}
// Synchronous calls from the single-threaded Python loop. No second worker.
static Probe history[3];
extern "C" void configure(int version,int first) {
    tris.clear();mt.seed(7924);
    legacy=version==5;waterline=legacy?24:0;
    if(legacy) old_city(); else {city();park();}
    history[first%3].query(first);
    history[(first+1)%3].query(first+1);
}
extern "C" int tracks_for(int f,Track* tracks) {
    history[f%3].query(f);
    return output(history[(f-2)%3],history[(f-1)%3],history[f%3],tracks);
}
