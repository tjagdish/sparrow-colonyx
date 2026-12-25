// Angular mapping across a fictional string loop. The incoming and outgoing
// ray fields sample two different directions in the same measured sky.
struct Loop{
   Lens cam;
   float f,location,total,age,expansion,latch,glide;
   bool last;
   Loop(const Lens& l,float frame,bool lastshot):cam(l),f(frame),last(lastshot){
      float t=f/127.f;
      location=last?3400.f-3300.f*powf(t,2.6f):3400;
      total=last?1:ss(-3,40,f);
      age=last?1:ss(37,41,f);
      expansion=last?ss(46,127,f):0.f;
      glide=last?.35f+t:f/185.f;
      latch=last?0.f:g((f-40)*.257f);
   }
   V trace(V d,float px)const{
      V place=cam.origin+d*((location-cam.origin.x)/d.x);
      float x=-place.y/640,y=place.z/640;
      float r2=x*x+y*y;
      V sky0=sky.field(d,.37f);
      if(r2>4.5f)return sky0;
      float r=sqrtf(max(.0000001f,r2)),theta=atan2f(y,x);
      float u=x/r,v=y/r;
      float footprint=px*(location-cam.origin.x)/(640.f*cam.f);
      float angle=fpart(.25f-.5f*theta/pi);
      float arc=ss(-.021f,.005f,total-angle);
      if(total<.999f)arc*=ss(.001f,.036f,angle)+ss(.91f,.999f,total)*ss(.036f,.001f,angle);
      else arc=1.f;
      float spark=g(len(V{x-sinf(2*pi*total),y-cosf(2*pi*total),0})*16.f)*(1.f-ss(33,40,f))*(last?0.f:1.f);
      float z=r-1.f;
      float bends=.081f/(.065f+abs(z))-.068f;
      float flash=last?1+expansion*.79f:1+latch;
      float split=clamp(.51f+.5f*u+.15f*v,.0f,1.f);
      V tint=ler(V{.33,.57,1},V{1,.64,.39},smooth(split));
      V base=sky0;
      float grav=ss(.77f,.008f,abs(z))*arc;
      if(grav>.0002f){
          float stretch=1.08f+bends-.18f*glide;
          V vec=norm(V{1.0f,-u*stretch,v*stretch});
          V alt=sky.field(vec,.56f);
          base=ler(base,alt,grav);
      }
      // The view through the lens follows a different great circle. At the limb
      // a thin secondary image wraps the primary sky into an annulus.
      if(r<1.006f&&age>0){
         float res=1/(1+.47f*r2);
         float lens=(.18f*res+.024f*r2/(.29f+1-r2))*(1-.17f*glide);
         float cx=(x*.88f+y*.47f)*lens,cy=(-x*.47f+y*.88f)*lens;
         float ax=.301f+cx-.019f*glide,ay=.508f-cy*1.63f+.013f*glide;
         V neb=sky.at(ax,ay);
         V dust=sky.at(.305f+.064f*u+bends*.22f,.455f+.179f*v+bends*.39f);
         V blue=V{.33,.599,.976};
         float body=lum(neb);
         V gate=(V{.016,.036,.070}+neb*V{.69f,1.67f,3.05f}+V{.26,.344,.42}*(sqrtf(body)*.61f));
         gate=gate+neb*V{1,.9,.75}*(1.55f*ss(.08f,.31f,body));
         gate=gate+V{.035,.08,.17}*ss(.65f,1,r)+dust*blue*(2.35f*g(z*12));
         gate=gate*(1+.70f*latch+.81f*expansion);
         base=ler(base,gate,age*ss(1.003f,.997f,r));
      }
      if(abs(z)<.67f){
         float k=56.f*theta;
         float q=noise(u*16+glide,v*16+glide*.64f);
         float curve=z+.0023f*q;
         float depth=1.f+.23f*noise(u*4+glide,v*4)+.24f*q;
         float thin=max(footprint*.64f,.00155f);
         float light=1.51f*g(curve/thin)*(.0026f/thin)+.91f*g(z*157.f)+.32f*g(z*49)+.17f*g(z*19);
         float caustic=.26f*g((z-.014f-.004f*q)*412.f)+.17f*g((z+.023f+.003f*q)*231.f);
         float plume=0;
         if(abs(z)<.26f){
            float a=noise(u*37+glide*2,v*37+z*4);
            float w=fract(u*9+z*12,v*9+z*5+glide);
            float d=fract(u*115+z*15+w,v*115+z*26-glide*.69f);
            float n=.59f+.38f*w+.19f*d+.14f*a;
            plume=.204f*max(.05f,n)*g(z*(9.8f-3.4f*w));
         }
         float streak=0;
         for(float t:{.0f,1.57f,3.14159f,4.71239f}){
            float q=theta+t+glide*1.43f;
            float l=z-.038f*sinf(q*2+.15f*sin(11*q))-.031f;
            streak+=.301f*g(l/(.0029f+footprint*.63f))*g((cosf(q+.77f)-.42f)*2.6f);
         }
         V flux=tint*(light+caustic+plume+streak)+V{.70,.84,1.f}*(.074f*g(z*6.2f)+.38f*g(z*95.f));
         base=base+flux*(arc*depth*flash)+V{1,.85,.59}*(spark*2.f);
         if(!last&&f<38)base=base+V{1,.64,.30}*(.21f*g((y-cosf(2*pi*total))*171.f)*g((x-sinf(2*pi*total))*6.3f))*(1-ss(31,38,f));
      }
      return base;
   }
};
Lens head(float f){
    float t=f/63,u=.72f*t+.28f*smooth(t);
    Lens l;l.origin=V{-604.f+478.f*u,-65+86*u,49.f-83.f*u};
    l.fwd=norm(V{1,.02f-.031f*u,.005f-.023f*u});V r=norm(cross(l.fwd,Z)),v=cross(l.fwd,r);
    float angle=-.34f+.39f*u;l.right=r*cosf(angle)+v*sinf(angle);l.down=v*cosf(angle)-r*sinf(angle);
    l.f=.886f+.155f*u;return l;
}
