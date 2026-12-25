// Resolve the dome in world space. The original light transport and lens blur are
// in the Cycles plates. Use the Blender mesh for primary surface correspondence.
// Colours are in floating point until after the grade. No optical flow.
#include "optic.h"
#include <fstream>
#include <memory>
#include <cassert>
constexpr int w=1920,h=800,N=w*h;
struct Camera {
  V o,r,d,f;
  float lens,focus,fstop;
  V ray(float x,float y)const { return f+r*((x-959.5f)/lens)+d*((y-399.5f)/lens); }
  V project(V a)const {V b=a-o; float z=dot(b,f); return {dot(b,r)*lens/z+959.5f,dot(b,d)*lens/z+399.5f,1.f/z};}
} cams[256];
struct Tri{int i,j,k;};
struct Mesh {int kind;vector<V> pt;vector<Tri> tris;};
vector<Mesh> meshes;
void init(){
  ifstream cam("out/v6/poses.txt");
  for(auto&c:cams){
      for(float*v:{&c.o.x,&c.o.y,&c.o.z,&c.r.x,&c.r.y,&c.r.z,&c.d.x,&c.d.y,&c.d.z,&c.f.x,&c.f.y,&c.f.z,&c.lens,&c.focus,&c.fstop})cam>>*v;
      assert(cam&&c.lens>100);
  }
  ifstream input("out/v6/dome.bin",ios::binary);assert(input);
  int a,b,k;
  while(input.read((char*)&a,4)){
     input.read((char*)&b,4);input.read((char*)&k,4);
     meshes.emplace_back();auto&m=meshes.back();m.kind=k;m.pt.resize(a);m.tris.resize(b);
     input.read((char*)&m.pt[0],a*12);input.read((char*)&m.tris[0],b*12);assert(input);
  }
}
template<typename T> void box1(const vector<T>&in,vector<T>&out,int r,bool ver){
    int a=ver?h:w,b=ver?w:h,step=ver?w:1;
    for(int k=0;k<b;k++){
       int j=ver?k:k*w;T s=in[j]*float(r+1);
       for(int i=1;i<=r;i++)s=s+in[j+i*step];
       for(int i=0;i<a;i++){
          out[j+step*i]=s*(1.f/(r*2+1));
          s=s+in[j+min(a-1,i+r+1)*step]-in[j+max(i-r,0)*step];
       }
    }
}
template<typename T>void blur(vector<T>&a,vector<T>&b,int r){
    box1(a,b,r,false);box1(b,a,r,true);
}
struct Plate{
   vector<V> col;
   vector<float> inv,protection,edge;
   vector<uchar> id;
   int num;
   void tri(V a,V b,V c,int k) {
       int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(w-1,int(floorf(max({a.x,b.x,c.x}))));
       int y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(h-1,int(floorf(max({a.y,b.y,c.y}))));
       if(x0>x1||y0>y1)return;
       b=b-a;c=c-a;
       float det=b.x*c.y-c.x*b.y;if(fabsf(det)<1e-7f)return;
       float ud=c.y/det,vd=-b.y/det;
       for(int y=y0;y<=y1;y++){
           float u0=(y-a.y)*(-c.x/det),v0=(y-a.y)*(b.x/det);
           for(int x=x0;x<=x1;x++){
              int j=y*w+x;
              float u=u0+(x-a.x)*ud,v=v0+(x-a.x)*vd;
              if(min({u,v,1-u-v})<-1e-5f)continue;
              float z=a.z+b.z*u+c.z*v;
              if(z>inv[j]){inv[j]=z;id[j]=k;}
           }
       }
   }
   void raster(){
       Camera C=cams[num];
       inv.assign(N,0);id.assign(N,0);
       vector<V>p;
       for(int y=0;y<h;y++)for(int x=0;x<w;x++){
           float z=-C.ray(x,y).z/C.o.z;
           if(z>.032f){inv[y*w+x]=z;id[y*w+x]=2;}
       }
       for(auto&m:meshes){
           if(m.kind==2)continue;
           p.resize(m.pt.size());
           for(int i=0;i<p.size();i++)p[i]=C.project(m.pt[i]);
           for(auto t:m.tris){
              V a=p[t.i],b=p[t.j],c=p[t.k];
              float minz=min({a.z,b.z,c.z});
              if(minz>0){tri(a,b,c,m.kind);continue;}
              if(max({a.z,b.z,c.z})<=0)continue;
              V tri3[]={m.pt[t.i],m.pt[t.j],m.pt[t.k]},q[6];int len=0;
              for(int j=0;j<3;j++){
                 V A=tri3[j],B=tri3[(j+1)%3];
                 float az=dot(A-C.o,C.f)-.05f,bz=dot(B-C.o,C.f)-.05f;
                 if(az>=0)q[len++]=C.project(A);
                 if((az>=0)!=(bz>=0))q[len++]=C.project(ler(A,B,az/(az-bz)));
              }
              for(int k=2;k<len;k++)tri(q[0],q[k-1],q[k],m.kind);
           }
       }
   }
   void load(int frame){
       num=frame;char path[256];snprintf(path,sizeof path,"out/film/A1/%04d.png",num);
       Frame I(path);assert(I.w==w&&I.h==h);
       col.resize(N);raster();
       // Do not let defocussed far layers leak onto the clover or thin stems.
       vector<float>temp(N),back(N),weight(N);
       vector<V>mix(N),tmp(N);
       protection.resize(N);edge.assign(N,0);
       for(int j=0;j<N;j++){
           V c=vec(I.px[j]);col[j]=c;
           float fg=(id[j]==1);protection[j]=fg;
           mix[j]=c*(1-fg);weight[j]=1-fg;back[j]=inv[j]*(1-fg);
       }
       Camera C=cams[num];
       float farCoC=C.lens*C.lens*(.036f/w)/C.fstop/C.focus;
       if(num<171){
          int r=clamp(int(.079f*farCoC+.5f),1,8);
          for(int k=0;k<3;k++){
              blur(mix,tmp,r);blur(weight,temp,r);blur(back,temp,r);
              blur(protection,temp,3);
          }
          for(int j=0;j<N;j++){
              float inside=sat(protection[j]);
              edge[j]=smooth(inside*7.f)*smooth((1.f-inside)*3.0f);
              if(id[j]==1){protection[j]=1;continue;}
              float p=smooth(protection[j]*5.f);protection[j]=p;
              float coc=farCoC*abs(1.f-C.focus*inv[j]);
              float b=smooth((coc-3)/19.f)*(1-p)*smooth((weight[j]-.42f)*2.2f);
              col[j]=ler(col[j],mix[j]*(1.f/max(.2f,weight[j])),b*.985f);
              // Approximate a cone, not a ray, on the out-of-focus shelving.
              inv[j]=ler(inv[j],back[j]/max(weight[j],.25f),b*.83f);
          }
       }
   }
   V get(float x,float y)const{
       int i=int(x),j=int(y),k=j*w+i;float u=x-i,v=y-j;
       return ler(ler(col[k],col[k+1],u),ler(col[k+w],col[k+w+1],u),v);
   }
};
unique_ptr<Plate> plates[256];
void resolve(int f,int lo,int hi,bool test){
    const Plate&cur=*plates[f];const Camera&C=cams[f];
    vector<V>out(N);
    #pragma omp parallel for schedule(dynamic,6)
    for(int y=0;y<h;y++){
        for(int x=0;x<w;x++){
            int j=y*w+x;
            V c=cur.col[j],q=C.ray(x,y);
            float z=cur.inv[j];
            V all=c;float sum=1;
            float plant=cur.protection[j];
            float sky=(z<.001f);
            float wide=smooth((C.lens*C.lens*(.036f/w)/C.fstop*abs(1.f/C.focus-z)-3.f)/16);
            float flat=cur.id[j]==2;
            float span=ler(4.4f+flat*4.5f,11.5f,wide*(1-plant));
            span=ler(span,5.7f,plant);
            float lum=.23f*c.x+.62f*c.y+.15f*c.z;
            float bright=smooth((lum-100.f)/98.f);
            float threshold=ler(12.8f+7*flat,24.f+bright*16.f,wide);
            threshold=ler(threshold,11.6f+5*wide,plant);
            float limit=1.f/sq(threshold);
            V world=q; // inverse-distance homogeneous coordinates
            for(int i=lo;i<=hi;i++){
                if(i==f||abs(i-f)>=span)continue;
                const Camera&R=cams[i];
                const Plate&ref=*plates[i];
                V ray=world+(C.o-R.o)*z;
                float depth=dot(R.f,ray);
                float factor=R.lens/depth;
                float px=dot(R.r,ray)*factor+959.5f,py=dot(R.d,ray)*factor+399.5f;
                if(px<0||py<0||px>=w-1.001f||py>=h-1.001f)continue;
                int k=int(py+.5f)*w+int(px+.5f);
                float conf=1.f;
                if((cur.id[j]==1)!=(ref.id[k]==1))conf=.035f;
                else if(cur.id[j]!=1)conf*=1.f-smooth((ref.protection[k]-plant)*2.3f);
                V a=ref.get(px,py);
                V diff=a-c;
                float e=dot(diff*diff,{.22f,.57f,.21f})*limit;
                float tw=sq(1-sq((i-f)/span));
                float m=tw*conf/(1+e*e);
                all=all+a*m;sum+=m;
            }
            V mean=all*(1.f/sum);
            // Strong temporal integration for irradiance, guard in-focus detail,
            // leaving the recorded starfield alone beyond the greenhouse.
            float keep=ler(.05f,.017f,max(wide,flat));
            keep=ler(keep,.20f,plant);
            if(sky&&f>155)keep=.68f;
            keep=ler(keep,.965f,cur.edge[j]);
            out[j]=ler(mean,c,keep);
        }
    }
    if(test){
       vector<Pixel>img(N),ids(N);
       for(int j=0;j<N;j++){
          img[j]=rgb(out[j]);
          ids[j]=rgb(V{cur.protection[j]*220.f,cur.inv[j]*310.f,(cur.id[j]==2?220.f:0.f)}+cur.col[j]*.25f);
       }
       char p[128];snprintf(p,sizeof p,"out/v6/qc/A1/%04d.png",f);save(p,img,w,h);
       snprintf(p,sizeof p,"out/v6/qc/A1/%04d_mask.png",f);save(p,ids,w,h);
    }else{
       char p[128];snprintf(p,sizeof p,"out/v6/render/A1/%04d.hi",f);
       // 16-bit intermediate, already through the original Blender display transform.
       vector<uint16_t>raw(N*3);
       for(int j=0;j<N*3;j++)raw[j]=uint16_t(clamp(((float*)out.data())[j]*257.f+.5f,0.f,65535.f));
       FILE* file=fopen(p,"wb");assert(file);assert(fwrite(raw.data(),2,N*3,file)==N*3);fclose(file);
    }
}
int main(int argc,char**argv){
    init();double t=omp_get_wtime();
    int start=argc==3?atoi(argv[1]):0,end=argc==3?atoi(argv[2]):256;
    for(int a=start;a<end;a+=6){
       int b=min(end,a+6),lo=max(0,a-11),hi=min(255,b+10);
       for(int i=max(0,lo-8);i<lo;i++)plates[i].reset();
       #pragma omp parallel for schedule(dynamic)
       for(int i=lo;i<=hi;i++)if(!plates[i]){
          plates[i]=make_unique<Plate>();plates[i]->load(i);
       }
       for(int f=a;f<b;f++)resolve(f,lo,hi,argc==3);
       fprintf(stderr,"Dome %d/%d in %.1fs\n",b,end,omp_get_wtime()-t);
    }
}
