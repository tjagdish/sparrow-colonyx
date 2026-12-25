struct Jet {
    V start,slope;float l,w,amp,so;
    Jet(const Lens& cam,int n,float f,bool final){
      float a=n*2*pi/6;
      V base={-292,n==6?0:12.5f*cosf(a),n==6?0:12.5f*sinf(a)};
      start=cam.point(base);
      slope=cam.point(base-X*125.f)-start;l=len(slope);slope=slope*(1/l);
      w=cam.f*4.33f/dot(base-cam.origin,cam.fwd);
      amp=final?1.f+.4f*f/128.f:ss(35.1f,38.3f,f)*(1+.67f*g((f-38)*.41f));
      so=(final?1:ss(36,42,f))*(1+.03f*sinf(f*.48f+n*2.31f));
    }
    V emit(V p)const{
      V delta=p-start;
      float x=dot(delta,slope),y=abs(delta.x*slope.y-delta.y*slope.x);
      if(y>w*7+.21f*max(0.f,x)||x<-w*8)return {};
      float t=max(.0f,x/max(.0001f,l));
      float r=y/(w+x*.036f+.000001f);
      float q=ss(-.95f*w,.4f*w,x)*expf(-t*2.55f/max(.02f,so));
      V c=V{.19,.43,1.f}*(.205f*g(r*.70f)*q)+V{.56,.8,1.f}*(1.1f*g(r*2.10f)*q);
      c=c+V{.14,.38,.87}*(g(y/(w*2.2f+.080f*abs(x)))*ss(-w,.7f*w,x)*.085f*expf(-t*1.90f));
      c=c+V{1.f,.97,1.f}*(1.24f*expf(-dot(delta,delta)/(w*w*1.03f)));
      return (c+V{.046,.108,.31}*g(len(delta)*.34f/w))*amp;
    }
};
float fog(V d,V o,float f){
 V q=o+d*((-.008f-o.y)/d.y);float x=q.x+.090f,y=q.z+.108f;
 float s=ss(8,24,f),t=ss(28,62,f);
 float a=x*8,b=y*8;
 float r=sqrtf(x*x*1.06f+y*y*.92f);
 float wav=fract(a*.9f,b*.9f)+.19f*fract(a*5.4f,b*5.4f);
 float l=.060f+.074f*s+.013f*t;
 float alpha=ss(l+.009f,l*.34f,r+.013f*wav);
 if(alpha<.0001f)return 0;
 return alpha*ss(8,23,f)*(1-.94f*t)*(.78f+.07f*fract(a*11,b*11)+.026f*noise(a*74,b*74));
}
V film(V a){
 auto f=[](float q){q=max(q,.0f);return q<.694f?q:.694f+.305f*(1-expf(-3.2787f*(q-.694f)));};
 return V{f(a.x),f(a.y),f(a.z)};
}
void optical(Picture<V>& image,vector<Pixel>& pixels,int frame,string name){
 int w=image.w,h=image.h;bool vp=name=="VP";
 auto small=image.shrink(4);auto glow=small;
 for(int i=0;i<glow.v.size();i++){
    V a=glow.v[i];glow.v[i]=a*ss(.144f,.65f,lum(a));
 }

 glow.blur(1.3f,2);
 auto hal=glow.shrink(4);hal.blur(.00111f*w,3);
 auto big=hal;big.blur(.00225f*w,3);
 bool end=name=="S21";
 #pragma omp parallel for
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
    float x=(i+.5f)/w-.5f,y=(j+.5f-h*.5f)/w;
    V a=image.at(i,j),m=glow.sample((i+.5f)/4-.5f,(j+.5f)/4-.5f);
    V b=hal.sample((i+.5f)/16-.5f,(j+.5f)/16-.5f),c=big.sample((i+.5f)/16-.5f,(j+.5f)/16-.5f);
    a=a+m*.138f+b*.201f+c*.289f;
    a=film(a*(1.f-(vp?.84f:.59f)*(x*x+y*y)));
    if(vp)a=a+V{.33,.40,.48}*sq(1-ss(-2,6,frame))*.19f;
    if(name=="LP")a=ler(a,V{.93,.955,1.0},.51f*g((frame-40)*.36f));
    if(end)a=ler(a,white,powf(ss(109,127,frame),2.18f));
    pixels[j*w+i]=rgb(a*255.f);
 }
}
