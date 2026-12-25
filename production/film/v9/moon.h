// Chapter 149. The cover lifts just enough for moonlight to reach the cars.
// Reconstruct the train.py 39 mm camera to keep this layer out of the lens plane.
void tracks(Pixels&im,int f){
 float t=f/63.f;
 V eye=ler(V{17,-34,1.42},V{19,-20.8,1.23},t);
 float jolt=.012f+.011f*gauss((f-29)*.10f);
 auto sway=[&](float k){
    float a=f*(1+.13f*k);
    return .5f*jolt*(sinf(a*.37f+.3f+k*2.1f)+sinf(a*.83f+1.9f+k*2.1f)*.5f+sinf(a*1.61f+4.1f+k*2.1f)/3+sinf(a*2.7f+.7f+k*2.1f)*.25f);
 };
 eye=eye+V{sway(0),sway(1),sway(2)};
 V front=norm(ler(V{-5,0,3.78},V{11,0,2.69},t)-eye);
 V r=norm(cross(front,Z)),u=cross(r,front);
 float roll=(.46f-.74f*t)*rad;
 V right=r*cosf(roll)+u*sinf(roll),up=u*cosf(roll)-r*sinf(roll);
 V source=V{-.362,1,.171}*2200;
 V m=norm(source-eye);float focal=W*39.f/36;
 auto project=[&](V p){V d=p-eye;return V{W*.5f,H*.5f,0}+V{dot(d,right),-dot(d,up),0}*(focal/dot(d,front));};
 V lamp=project(V{-13.974f+.83f*f+.00276f*f*f,0,2.86});
 float beam=sstep(1.18f,.925f,lamp.x/W);
 float lifted=sstep(5,53,f);
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    Pixel &a=im[y*W+x];V p=vec(a);
    float l=Y709(p);
    if(y<H*.425f&&abs(project(source).x-x)<.26f*W){
       V ray=norm(front+(right*(x+.5f-W*.5f)-up*(y+.5f-H*.5f))*(1.f/focal));
       float dx=(ray.x-m.x)*40,dy=(ray.z-m.z)*40,d=sqrtf(dx*dx+dy*dy);
       float sky=sstep(60,100,l)*sstep(-3.f,9.f,p.z-p.x)+sstep(113.f,148.f,l)*sstep(1.1f,.90f,d);
       sky=min(1.f,sky)*sstep(.423f,.339f,y/float(H));
       if(sky>0&&d<4.4f){
          float h=dx-1.82f*t;
          float a=fract(h*1.43f,dy*3.14f-.74f*dx+.27f*t);
          float b=fract(h*3.17f+1.2f+.35f*a,dy*7.74f-1.46f*dx-.26f*t+18.6f);
          float cirrus=dy-.24f*dx-.23f+.34f*a+1.66f*lifted;
          float fog=sstep(1.37f,.03f,abs(cirrus))*(.78f+.11f*b+.082f*a);
          float cover=sstep(4.4f,1.1f,d)*sky;
          float mist=gauss(d*.64f);
          V cloud=V{54,76,98}+V{60,60,57}*mist+V{1,1,1}*(10.f*a+5.4f*b);
          p=ler(p,cloud,cover*sat(.025f+fog*.74f));
          p=p+V{1,.94,.86}*(cover*mist*(4+13*lifted)*(1.f-fog));
       }
    }
    if(beam>0){
       float cx=x-lamp.x,cy=y-lamp.y;
       float halo=gauss(cx/257)*gauss(cy/100);
       float haze=gauss((cy-.045f*cx)/(23+.091f*max(0.f,cx)))*gauss(cx/710)*sstep(-9,87,cx);
       p=p+V{1,.907,.738}*((11.0f*halo+8.4f*haze)*beam*sstep(244,148,l));
    }
    a=rgb(p);
 }
}
