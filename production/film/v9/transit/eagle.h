// Reproject the original 14-sample Cycles renders onto the ship's own
// surfaces. The ship-relative camera matrices and dimensions come from
// v8/layers.py and space.py. No filtering of the sky into the hull.
struct Exposure{
 V c; float alpha=0;
 Exposure operator+(Exposure b)const{return {c+b.c,alpha+b.alpha};}
 Exposure operator-(Exposure b)const{return {c-b.c,alpha-b.alpha};}
 Exposure operator*(float k)const{return {c*k,alpha*k};}
};
Exposure sample(const Pix4& p){
 float a=p.a*(1.f/255);
 return {V{float(p.r),float(p.g),float(p.b)}*(a*(1.f/255)),a};
}
Exposure read(const Plate& p,float u,float v){
 u=clamp(u,0.f,p.w-1.001f);v=clamp(v,0.f,p.h-1.001f);
 int x=int(u),y=int(v);
 const Pix4* a=p.d.data()+x+y*p.w;
 return ler(ler(sample(a[0]),sample(a[1]),u-x),
            ler(sample(a[p.w]),sample(a[p.w+1]),u-x),v-y);
}
struct Surface {
 V pos;
 float spin,trust;
};
Surface locate(const Lens& cam, V ray,float angle){
 V o=cam.origin;
 // The open fins are four rectangles hinged every 90 degrees. The axial
 // lattice has 5 segments, each 27 m long, on a 12 m hinge.
 const V A{0,.70710678f,.70710678f},B{0,-.70710678f,.70710678f};
 for(int n=0;n<2;n++){
    V axis=n?B:A, normal=n?A:B;
    float slope=dot(ray,normal);if(abs(slope)<.00005f)continue;
    float t=-dot(o,normal)/slope;
    V p=o+ray*t;
    if(p.x < -179 || p.x > -65)continue;
    float r=abs(dot(p,axis));
    if(r>=12 && r<147.5f)return {p,0,r<22?.44f:1.f};
 }
 // Two counter-rotating habitats. Nearest deck precedes the forward
 // habitat at an overlap. The eight spoke directions turn with each deck.
 for(int n=0;n<2;n++){
   float x=n?160.f:92.f;
   V p=o+ray*((x-o.x)/ray.x);
   float r=sqrtf(p.y*p.y+p.z*p.z);
   float dir=n?1.f:-1.f;
   if(r>=88.f&&r<=104.f)return {p,dir,.91f};
   if(r>24.f&&r<88.f){
     float q=atan2f(p.z,p.y)-angle*dir;
     float arc=(q-roundf(q/(pi*.25f))*(pi*.25f))*r;
     if(abs(arc)<4.8f)return {p,dir,.72f};
   }
 }
 // The fixed spine and engine block. A weak contribution is enough on
 // these surfaces because their depth can vary within a pixel.
 V p=o+ray*((-220.f-o.x)/ray.x);
 if(p.y*p.y+p.z*p.z<28.f*28.f)return {p,0,.49f};
 return {o+ray*((-o.x)/ray.x),0,.35f};
}
constexpr float spin_per_frame=pi*(9.f/24.f)/180.f;
struct Pass{
 const Plate* p;
 Lens lens;
 float s,c,weight;
};
struct Eagle{
 vector<unique_ptr<Plate>> buffer;
 string directory;
 vector<Lens> cameras;
 Picture<Exposure> stable;
 Eagle(const string& dir,const vector<Lens>& cam):buffer(128),directory(dir),cameras(cam){}
 void expose(int frame){
   const int radius=3;
   vector<Pass> inputs;
   for(int i=0;i<128;i++){
     int off=i-frame;
     if(abs(off)>radius){buffer[i].reset();continue;}
     if(!buffer[i]){
        char name[24];snprintf(name,24,"/%04d.png",i);
        buffer[i]=make_unique<Plate>(directory+name);
     }
     if(!off)continue;
     const float weights[]={0.f,.81f,.47f,.19f};
     inputs.push_back({buffer[i].get(),cameras[i],sinf(off*spin_per_frame),cosf(off*spin_per_frame),weights[abs(off)]});
   }
   auto& plate=*buffer[frame];
   int w=plate.w,h=plate.h;
   stable=Picture<Exposure>(w,h);
   Lens lens=cameras[frame];
   #pragma omp parallel for schedule(dynamic,8)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     Exposure original=sample(plate.d[i+j*w]);
     if(original.alpha<.001f)continue;
     V ray=lens.ray((i+.5f-.5f*w)/w,(j+.5f-.5f*h)/w);
     Surface surf=locate(lens,ray,spin_per_frame*frame);
     Exposure sum=original;
     float total=1.f;
     for(auto& in:inputs){
        V p=surf.pos;
        if(surf.spin){
           p.y=surf.pos.y*in.c-surf.pos.z*in.s*surf.spin;
           p.z=surf.pos.z*in.c+surf.pos.y*in.s*surf.spin;
        }
        V xy=in.lens.point(p);
        float u=xy.x*w+.5f*w-.5f,v=xy.y*w+.5f*h-.5f;
        if(u<0||u>=w-1||v<0||v>=h-1)continue;
        Exposure tap=read(*in.p,u,v);
        // Reject disocclusions, moving specular reflections and any
        // mismatch at the boundary between differently moving parts.
        float edge=1.f-ss(.055f,.235f,abs(tap.alpha-original.alpha));
        V delta=tap.c-original.c;
        float e=dot(delta,delta);
        float weight=in.weight*surf.trust*edge/(1.f+e*19.f);
        sum=sum+tap*weight;total+=weight;
     }
     stable.at(i,j)=sum*(1.f/total);
   }
 }
 V over(float x,float y,V bg,float mix)const{
   int w=stable.w,h=stable.h;
   // The transition to the last white exposure returns to the legacy
   // half-pixel convention so the join with the title remains unchanged.
   Exposure p=stable.sample(x*w+.5f*w-.5f*mix,y*w+.5f*h-.5f*mix);
   return bg*(1.f-p.alpha)+p.c;
 }
};
