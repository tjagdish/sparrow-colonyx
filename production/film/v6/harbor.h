#include "battery.h"
constexpr float sunAz=1.32f,sunH=.108f;
const V Sun=norm(azim(sunAz)+Z*sunH);
struct Skyscan{
 vector<Pixel> px;int w,h;
 void load(){
    FILE*f=fopen("out/v6/nyc/sky/p07.jpg","rb");assert(f);
    jpeg_decompress_struct c;jpeg_error_mgr jerr;
    c.err=jpeg_std_error(&jerr);jpeg_create_decompress(&c);jpeg_stdio_src(&c,f);jpeg_read_header(&c,TRUE);
    c.out_color_space=JCS_RGB;jpeg_start_decompress(&c);w=c.output_width;h=c.output_height;
    px.resize(w*h);while(c.output_scanline<c.output_height){JSAMPROW a=(uchar*)&px[w*c.output_scanline];jpeg_read_scanlines(&c,&a,1);}
    jpeg_finish_decompress(&c);jpeg_destroy_decompress(&c);fclose(f);
 }
 V sample(V dir)const{
    float a=atan2f(dir.x,dir.y)-sunAz;
    float el=asinf(clamp(dir.z,-1.f,1.f));
    float x=frac(.601f+.159154943f*a)*w;
    float y=clamp(.479f-.38f*(el-.10f),0.f,.493f)*h;
    int i=int(x)&(w-1),j=int(y),k=(i+1)&(w-1);float u=x-int(x),v=y-j;
    V c=ler(ler(vec(px[j*w+i]),vec(px[j*w+k]),u),ler(vec(px[(j+1)*w+i]),vec(px[(j+1)*w+k]),u),v);
    return c;
 }
 V show(V ray)const{
    V q=sample(ray)*(1/255.f);
    float h=ray.z;float b=dot(q,V{.25f,.60f,.15f});
    float d2=dot(ray-Sun,ray-Sun);
    float hot=expf(-5.f*d2);
    V c=(ler(white*b,q,1.43f)-white*.48f)*1.63f+V{.382,.411,.454};
    c=c*(.87f-.51f*sstep(.114f,.36f,h))+V{.15,.052,.011}*hot;
    c=ler(c,V{.389,.445,.523}+V{.39,.148,.012}*hot,.91f*expf(-12.f*max(h,.0f)));
    return c+V{.14,.084,.022}*expf(-32*d2)+V{1,.76,.42}*(.38f*expf(-420*d2)+.9f*expf(-3760*d2)+1.72f*sstep(.000091,.000055,d2));
 }
} sky;
struct Cam {
   V eye,front,right,down;
   float focal,roll;
   Cam()=default;
   Cam(float f){
      float t=sat(f/127.f), u=smooth(t);
      float r=.36f*t+.64f*u;
      // Start at water level, retreat into the harbor and rise above the park.
      float dist=56.f+498.f*(.078f*t+.922f*powf(t,1.81f)*(2.02f-1.02f*t));
      float bearing=ler(.778f,.879f,r);
      eye=azim(bearing)*(-dist)+Y*4;
      float high=powf(t,1.78f)*(2.0f-t);
      eye.z=1.94f+142.f*high;
      float azi=ler(.961f,.759f,r);
      float inclination=.074f+.08f*sinf(t*pi)-.082f*r;
      front=norm(azim(azi)+Z*inclination);V R=norm(cross(front,Z)),D=cross(front,R);
      roll=rad*ler(-1.7f,.26f,u);
      right=R*cosf(roll)+D*sinf(roll);down=D*cosf(roll)-R*sinf(roll);
      focal=ler(.66f,.665f,u);
   }
   V proj(V p)const{
      V a=p-eye;float q=1.f/dot(front,a);
      return {dot(a,right)*focal*q,dot(a,down)*focal*q,q};
   }
   V ray(float x,float y)const{return front+(right*x+down*y)*(1.f/focal);}
   Cam mirror()const{
      Cam m=*this;m.eye.z*=-1;m.front.z*=-1;m.right.z*=-1;m.down.z*=-1;return m;
   }
};
struct Hit{float z=0;int id=-1;};
struct Screen {
 int w,h;vector<Hit> buf;
 Screen(int W,int H):w(W),h(H),buf(w*h){}
 void put(V a,V b,V c,int id){
    float xf=min({a.x,b.x,c.x}),xl=max({a.x,b.x,c.x});
    if(xf>w-1||xl<0)return;
    float yf=min({a.y,b.y,c.y}),yl=max({a.y,b.y,c.y});
    if(yf>h-1||yl<0)return;
    int x0=ceilf(max(xf,0.f)),x1=min(xl,float(w-1)),y0=ceilf(max(yf,0.f)),y1=min(yl,float(h-1));
    if(x0>x1||y0>y1)return;
    b=b-a;c=c-a;
    float det=b.x*c.y-c.x*b.y;if(abs(det)<1e-7f)return;
    float ux=c.y/det,vx=-b.y/det,uy=-c.x/det,vy=b.x/det;
    for(int y=y0;y<=y1;y++){
       float baseU=(y-a.y)*uy,baseV=(y-a.y)*vy;
       // Scanline segment clipped to three edge equations for long thin rails and spires.
       int low=x0,high=x1;
       if(x1-x0>49){
          auto edge=[&](float dx,float q){
             if(dx>1e-9f)low=max(low,(int)min(float(w),max(0.f,a.x-q/dx-1)));
             if(dx< -1e-9f)high=min(high,(int)max(-1.f,min(float(w),a.x-q/dx+1)));
          };
          edge(ux,baseU);edge(vx,baseV);edge(-ux-vx,1-baseU-baseV);
       }
       for(int x=low;x<=high;x++){
          float u=baseU+(x-a.x)*ux,v=baseV+(x-a.x)*vx;
          if(min({u,v,1.f-u-v})<-2e-6f)continue;
          Hit&hit=buf[y*w+x];float z=a.z+b.z*u+c.z*v;
          if(z>hit.z)hit={z,id};
       }
    }
 }
 void render(Cam cm){
    auto proj=[&](V p){V q=cm.proj(p);return V{q.x*w+.5f*w-.5f,q.y*w+.5f*h-.5f,q.z};};
    int k=0;
    for(auto&t:tris){
        V a=proj(t.a),b=proj(t.b),c=proj(t.c);
        if(min({a.z,b.z,c.z})>0)put(a,b,c,k);
        k++;
    }
 }
};
struct SunMap:Screen {
  V r,d,center;float m;
  SunMap(int W,int H,V p,float scale):Screen(W,H),center(p),m(scale){
     r=norm(cross(Sun,Z));d=cross(Sun,r);
     for(int j=0;j<tris.size();j++){
        auto&t=tris[j];put(proj(t.a),proj(t.b),proj(t.c),j);
     }
  }
  V proj(V p)const{
    V v=p-center;
    return {dot(v,r)*m+w*.5f,dot(v,d)*m+h*.5f,dot(v,Sun)+4500.f};
  }
  float visibility(V p,int id,float bias)const{
    V q=proj(p);
    if(q.x<2||q.x>w-3||q.y<2||q.y>h-3)return 1.f;
    int i=int(q.x),j=int(q.y)*w;
    auto at=[&](int k){auto hit=buf[k];return hit.id==id?1.f:smooth((q.z-hit.z+bias)*1.45f);};
    return ler(ler(at(i+j),at(i+j+1),q.x-i),ler(at(i+j+w),at(i+j+w+1),q.x-i),frac(q.y));
  }
};
unique_ptr<SunMap>sm,nearSm;
float solar(V pos,int id=-2){
   float a=sm->visibility(pos,id,1.18f);
   if(pos.z>40||abs(pos.x)>191||abs(pos.y)>180||a<.001f)return a;
   return a*nearSm->visibility(pos,id,.50f);
}
V air(V c,V p,V eye,V ray){
    float z=max(.0f,p.z),dz=len(p-eye);
    float d2=dot(ray-Sun,ray-Sun);
    float haze=expf(-8.7f*d2);
    float low=expf(-.0095f*(.55f*z+.45f*abs(eye.z)));
    float mist=.000217f+(.000426f+.00034f*haze)*low;
    float D=expf(-dz*mist*1.056f - .80f*smooth((dz-1400.f)/1600.f));
    V fog=ler(V{.254,.326,.412},V{.595,.402,.293},haze);
    V c1=c*D+fog*(1-D);
    float horizon=smooth((dz-1810.f)/2180.f);
    float wet=expf(-z*.021f)*smooth((dz-95.f)*.002f);
    V tint=ler(V{.248,.273,.28},V{.79,.427,.213},haze);
    c1=ler(c1,tint,.28f*wet);
    if(horizon>.001f)c1=ler(c1,sky.show(ray),.82f*horizon);
    return c1+V{.16,.066,.022}*(haze*(1.f-D)+expf(-110*d2)*.42f);
}
V reflect(V r,V n){return r-n*(dot(n,r)*2);}
float ramp(float a,float halfwidth,float texel){return smooth(.5f+(halfwidth-abs(a))/max(.011f,texel));}
V brick(V p,V n,int id,float pix){
   float angle=atan2f(p.y-4.f,p.x);
   float x=angle*30.55f,z=p.z;
   int j=int(floorf(z/.314f));
   float u=(x+hashf(j,12)*1.25f)/.81f,v=z/.314f;
   float x1=.5f-wave(u)*.5f,y1=.5f-wave(v)*.5f;
   float t=sstep(.26f,.055f,pix);
   float chink=1-sstep(.005f-.42f*pix,.032f+.42f*pix,min(x1*.81f,y1*.314f));
   float stain=fract(x*.41f,z*.61f),rough=fract(p.x*8+p.y*11,z*9);
   float q=.95f+.18f*hash1(mixid(int(floorf(u)),j))*t+.115f*rough*t+.18f*stain;
   q*=.51f+.49f*sstep(.0f,1.13f+stain*.17f,z);
   float edge=sstep(.06f,.0f,y1)*t;
   V col=V{.49,.262,.18}*q+V{.04,.03,.02}*(t*rough);
   col=ler(col,V{.19,.16,.145},chink*t*.87f);
   return col+white*(edge*.053f);
}
V shader(V p,V ray,const Tri&t,int index,float pix){
    int mat=t.mat,id=t.id;float val=t.value;
    V n=t.n;
    if(dot(n,ray)>0)n=n*(-1);
    float lam=max(0.f,dot(n,Sun)),sun=lam>.001f?solar(p,index):0;
    float skyAmbient=.326f+.172f*n.z+.084f*n.x-.068f*n.y;
    float ht=p.z;
    float x=p.x*n.y-p.y*n.x,z=p.z;
    float sf=hashf(id,94);
    V stone{.49,.459,.425},color=stone,spec{};
    if(mat<=TWIST||mat==BASE){
        // Real-world bay widths, recesses, cornices and reflected sky.
        bool glass=mat>=CURTAIN;
        float pitch=mat==TWIST?1.52f:glass?1.86f+.37f*sf:2.43f+sf*.98f;
        float level=mat==TWIST?4.04f:glass?3.91f+sf*.225f:3.27f+.56f*sf;
        if(mat==TWIST)x=.73f*(p.x-304.5f)+.69f*(p.y-1063.f);
        float u=x/pitch+sf,v=z/level+hashf(id,35),cx=floorf(u),cy=floorf(v);
        float pu=min(2.f,pix/max(.14f,abs(dot(n,ray)))/pitch),pv=pix/level;
        float U=frac(u)-.50f,Vv=frac(v)-.5f;
        float width=glass?(mat==GRID?.385f:.465f):mat==TEN?.314f:mat==BRICK?.247f:.335f;
        float height=glass?(mat==GRID?.386f:.447f):.327f;
        float lx=ler(ramp(U,width,pu),2*width,sstep(.36f,.92f,pu));
        float ly=ler(ramp(Vv,height,pv),2*height,sstep(.36f,.92f,pv));
        float window=lx*ly;
        float tone=hashf(int(cx),int(cy)+id*32);
        float near=sstep(1.f,.22f,(pu+pv)*.5f);
        float row=hashf(id,int(cy)),col=hashf(id+11,int(cx));
        float g=.22f+.78f*near;
        float dirt=fract(x*.23f+sf*30,z*.049f)*.062f+noise(x*1.7f,z*.07f)*.05f*near;
        V rock=mat==BRICK?V{.42,.30,.24}:mat==GRANITE?V{.713,.699,.652}:mat==TEN?V{.574,.51,.425}:V{.375,.388,.397};
        rock=rock*(val*(.86f+.28f*sf+dirt));
        float sill=ramp(Vv+height+.017f,.029f,pv)*lx;
        float rib=ramp(abs(U)-width-.019f,.0175f,pu)*ly;
        rock=rock*(1.f+.26f*sill+.153f*rib-.065f*(1-lx));
        float recessed=ramp(U-.036f,width,pu)*ramp(Vv+.045f,height,pv);
        float seal=ramp(Vv+height-.016f,.025f,pv)*lx;
        float transom=ramp(Vv-.143f,.016f,pv)*lx;
        if(glass){
           transom+=ramp(Vv+.28f,.042f,pv)*lx;
           transom+=ramp(U+.008f,.016f,pu)*ly;
        }else{
           transom+=ramp(U,.017f,pu)*ly;
           float belt=ramp(frac((u+.5f)*.25f)-.016f,.023f,pu*.25f)*sstep(.8f,.1f,pu);
           rock=rock*(1.f-.29f*belt-.09f*col);
        }
        window*=1-.33f*transom-.25f*seal;
        if(!glass){
           float deco=sstep(.25f,.07f,pv)*ramp(frac(v*.2f)-.094f,.013f,pv*.2f);
           rock=rock*(1.f-.38f*deco);
        }
        float holes=(tone>.913f||tone<.055f||row>.989f);
        float ruin=fract(x*.085f+sf*16,z*.044f-8)+.18f*fract(x*.21f,z*.20f);
        float burn=sstep(.618f,1.31f,ruin+.13f*hash1(int(cy)*2501+int(cx)));
        if(mat==TWIST)burn*=.12f;
        if(mat==TWIST&&z>390)window*=.52f;
        V pn=norm(n+V{-.014f*(tone-.5f),.027f*(tone-.47f),.026f*(col-.53f)+.038f*(tone-.51f)}*near);
        V refl=reflect(ray,pn);
        float rheight=refl.z+.0009f*z;
        float fac=sstep(-.11f,.19f,rheight)*(.76f+.35f*sf);
        float Fres=.9f-.5f*abs(dot(n,ray));
        float reflectedLight=fac*(glass?.68f:.48f)*Fres*(.84f+.24f*(tone-.5f)*g+.095f*row);
        V env=ler(V{.198,.218,.222},sky.sample(refl)*V{.00365,.0041,.00452},sstep(.0f,.19f,rheight+.018f));
        float shade=ler(1.f,.46f,near*holes);
        if(!glass)shade*=.63f;
        V pane=V{.061,.082,.11}*(.68f+tone*near*.69f);
        V glint=V{1,.722,.422}*(gauss(len(refl-Sun)*24.f)*sun*1.65f);
        spec=(env*reflectedLight+glint)*(window*shade*(1-.83f*burn));
        if(!glass&&tone>.69&&tone<.844f&&row>.32f){
           float light=sstep(.15f,.22f,wave(u+.13f))*near;
           pane=pane+V{.28,.26,.22}*light;
        }
        if(mat==BASE)pane=pane*1.8f;
        color=ler(rock,pane,window)*(1-.69f*burn);
        color=color*(1-.26f*near*window*(1-recessed)-.085f*row);
        if(mat==TWIST)spec=spec*(.99f+1.2f*abs(n.x));
        if(glass){
           float seam=sstep(.82f,.08f,pu)*ramp(frac(u*.2f)-.5f,.007f,pu*.2f);
           float stripe=ramp(frac(v*.125f)-.056f,.044f,pv*.125f);
           color=color*(1-.22f*stripe)+V{.135,.18,.215}*seam;
           spec=spec*(1-.26f*stripe);
        }
        float ao=.39f+.61f*sstep(0,155,z);
        skyAmbient*=ao;
        float damp=sstep(9,0,z+2.8f*dirt);color=color*(1-.58f*damp);
    }else if(mat==ROCK)color=brick(p,n,id,pix);
    else if(mat==MECH||mat==ROOF){
       color=(mat==MECH?V{.42,.41,.395}:V{.32,.33,.345})*(val*(.89f+.15f*noise(p.x*.35f,p.y*.26f+z*.4f)+.12f*sf));
       if(mat==MECH)color=color*(1-.38f*ramp(frac(z*2.8f)-.5f,.16f,pix*2.8f));
    }else if(mat==TILE){
       float u=atan2f(p.y-4,p.x)*58,v=z*19;
       color=V{.282,.26,.244}*(.83f+.12f*fract(u*.07f,v*.12f)+.22f*noise(u,v)*sstep(.48f,.012f,pix));
       color=color*(1-.21f*ramp(frac(v)-.5f,.15f,pix*5.f)*sstep(.21f,.028f,pix));
    }else if(mat==GLASS){color={.32,.31,.27};spec=V{.23,.197,.15}*fabsf(n.y);}
    else if(mat==TREE||mat==LEAF){color=(mat==LEAF?V{.23,.226,.119}:V{.18,.146,.122})*val;}
    else if(mat==COPPER)color=V{.094,.302,.285};
    else if(mat==PIER||mat==TIMBER){color=V{.42,.281,.18}*val;}
    else if(mat==CASEMENT||mat==DARK)color={.060,.061,.055};
    else if(mat==METAL||mat==CAP){
       color=mat==CAP?V{.54,.495,.443}:V{.378,.39,.395};
       spec=V{.082,.092,.105}*(n.z+.92f)+V{.78,.53,.33}*(sun*gauss(len(reflect(ray,n)-Sun)*9));
    }
    V diffuse=V{.765,.863,1.00}*skyAmbient+V{1,.657,.364}*(sun*(.10f+1.16f*sqrtf(lam)));
    return color*diffuse+spec;
}
