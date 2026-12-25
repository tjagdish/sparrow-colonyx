// New Mexico. A stack of projected and self shaded radial height fields behind the USGS plate.
// Planimetric and vertical coordinates in metres. Azimuth measured clockwise from north.
#include "optic.h"
constexpr float rad=.017453292519943295f;
constexpr int A=8200,B=540;
constexpr float az0=258,az1=342;
float bell(float x,float c,float w){return expf(-sq((x-c)/w));}
float table(float x,float a,float b,float l,float r){return smooth((x-a+l)/l)*smooth((b+r-x)/r);}
struct Sample{float height,lit;};
struct Ridge{
 float distance;int k;
 vector<Sample> field;
 void make(int index,float d){
    distance=d;k=index;
    field.resize(A*B);
    // Stratified cliff profiles. Cap rock breaks at joints. Talus fans spread laterally below.
    #pragma omp parallel for schedule(dynamic,32)
    for(int i=0;i<A;i++){
      float az=az0+(az1-az0)*i/A,s=(az-273)*rad*d;
      float p=s*.0026f+17*k,n=fract(p*.4f,1.75f*k+11),m=fract(p*1.61f,90-k);
      float j=fract(4.6f*p,k+5.63f);
      float a=az+n*.34f+m*.18f+j*.064f;
      float top=0,foot=0;
      if(k==0){
        top=.025f+.010f*fract(.23f*p+18,72)+.003f*m+.001f*j;
        top+=.020f*(bell(a,277,5.5f)+bell(a,321,4.4f));
        top*=1-.56f*bell(a,295.2f,4.0f);foot=top*.22f;
      }else if(k==1){
        foot=.010f+.006f*n+.0016f*j;
        top=foot+.006f+.003f*m+.001f*j+.001f*n;
        top+=.020f*table(a,270,275.4f,1.4f,2.1f)+.019f*table(a,276,279.5f,1.3f,.5f);
        top+=.012f*table(a,280.6f,281.5f,.46f,.3f)+.018f*table(a,301.5f,308,1.6f,.85f);
        top+=.010f*table(a,304,306,.22f,.8f)+.029f*table(a,324,330,.84f,1.85f);
      }else if(k==2){
        foot=.0064f+.0035f*n+.002f*m;
        top=foot+.004f+.0008f*j;
        top+=.034f*table(a,283.2f,285.07f,.6f,.63f)+.017f*table(a,285.52f,286.4f,.12f,.55f);
        top+=.022f*table(a,287.5f,287.8f,.36f,.4f)+.014f*table(a,288.18f,288.4f,.06f,.33f);
        top+=.024f*table(a,312.1f,317.67f,2.6f,.45f)+.013f*table(a,317.4f,318.8f,.31f,.52f);
        top+=.030f*table(a,320.15f,320.87f,.45f,.72f)+.017f*table(a,321.6f,322.7f,.32f,.76f);
        top+=.022f*table(a,263.7f,269.8f,2.45f,.96f);
      }else{
        foot=.001f+.0016f*n;
        top=.008f+.003f*n+.0014f*m+.00074f*j+.010f*bell(a,279.3f,2.75f)+.011f*bell(a,309,1.75f)+.014f*bell(a,327,2.85f);
      }
      float valley=1.f-.73f*bell(az,295.2f,5.1f);
      for(int j0=0;j0<B;j0++){
         float v=j0/(B-1.f);
         float p1=s*.013f+17.f*k+v*.78f;
         float m1=fract(p1*.32f,v*3+11.9f),gullies=fract(p1*2.25f+1.17f*m1,v*6.1f);
         float z=v+.096f*n+.055f*m+.030f*m1+.013f*gullies+.005f*fract(p1*5.f,v*13.f);
         float slope=smooth((z-.098f)*1.38f);
         float cap=k==0||k==3?smooth((z-.19f)*1.72f):.32f*slope+.10f*smooth((z-.518f)*24)+.36f*smooth((z-.568f)*24)+.22f*smooth((z-.682f)*39);
         float h=ler(-.009f,foot,slope)+(top-foot)*cap;
         h+=.0015f*m1+.00078f*gullies+.00018f*noise(p1*9.6f,17*v);
         h+=.00037f*noise(p1*3.3f,v*36.f)*sat(cap*4);
         field[i*B+j0]={d*(h*valley*(1-.22f*bell(az,305.1f,2.21f))-.0011f),0.f};
      }
    }
    float dx=(az1-az0)*rad*d/A,dy=.164f*d/B;
    #pragma omp parallel for schedule(dynamic,32)
    for(int i=1;i<A-1;i++){
      float az=az0+(az1-az0)*i/A;
      float l=sinf(rad*(295.2f-az)),c=cosf(rad*(295.2f-az));
      for(int j=1;j<B-1;j++){
        int p=i*B+j;
        float hx=(field[p+B].height-field[p-B].height)/2/dx;
        float hy=(field[p+1].height-field[p-1].height)/2/dy;
        V normal=norm({-hx,-hy,1});
        float light=max(dot(normal,{l,c,.042f}),0.f);
        float shadow=1;
        if(light>.008f)for(int t=2;t+j<B;t+=1+t/5){
            int x=clamp(int(i+l/c*t*dy/dx),1,A-2);
            float diff=(field[x*B+j+t].height-field[p].height)/(dy*t);
            shadow=min(shadow,smooth((.083f-diff)*16.f));if(shadow<=0)break;
        }
        float band=fract(field[p].height*.13f,4.8f+.00075f*i);
        field[p].lit=.46f*normal.z+1.8f*sqrtf(light)*shadow+.112f*band+.067f*fract(.087f*i,.09f*j);
      }
    }
 }
 // Sample the visible envelope in front-to-back order. Each pixel column has its own ray,
 // azimuth, radial parallax and roll. Heights are projected onto the image plane.
 void column(V eye,V ray,float pix, V* line,int n){
    float rc=sqrtf(ray.x*ray.x+ray.y*ray.y);
    float s=ray.x/rc,c=ray.y/rc;
    float nearest=eye.x*s+eye.y*c,off=eye.x*c-eye.y*s;
    float a=(atan2f(s,c)/rad+360-az0);
    float center=a*A/(az1-az0),shift=off*A/(rad*(az1-az0)*distance);
    if(center<2||center>A-3)return;
    int last=0;float prev=0;
    float glow=bell(a+az0,295.2f,8.5f);
    float side=bell(a+az0,295.2f,18.f);
    V shade=V{204,176,163}+V{16,11,6}*side+V{21,21,15}*glow - V{19,22,18}*float(k);
    for(int j=1;j<B-1;j++){
        float fraction=1+(j/(B-1.f)-.73f)*.164f;
        float x=clamp(center+shift/fraction,1.f,A-2.01f);
        int i=int(x);
        auto u=field[i*B+j],v=field[(i+1)*B+j];
        float z=ler(u.height,v.height,x-i);
        float y=(z-eye.z)*pix*rc/(distance*fraction-nearest)+48.f;
        if(y<=last)continue;
        float li=ler(u.lit,v.lit,x-i);
        V col=shade+V{1.25,.84,.49}*((li-.30f)*(9.f+3*k));
        col=col+V{1.f,.85f,.61f}*(.106f*max(0.f,120-y));
        if(k>0)col=ler(col,V{240,189,147},glow*.28f);
        while(y>last&&last<n){
            line[last]=ler(line[last],col,sat(y-last));
            if(y<last+1)break;
            last++;
        }
        prev=y;if(last==n)break;
    }
 }
};
Ridge ranges[4];
void frame(int f,bool proof){
    char path[256];snprintf(path,sizeof path,"out/film/S03/%04d.png",f);Frame plate(path);
    int w=plate.w,h=plate.h;float focal=w*32.f/36.f,t=f/127.f;
    V eye=ler(V{420,-262,74},V{92,-66,21},smooth(t*.92f+.04f));
    V to=ler(V{-40,0,12},V{-60,18,15},smooth(t));
    V fw=norm(to-eye),rt=norm(cross(fw,{0,0,1})),up=norm(cross(rt,fw));
    float angle=rad*(-3+4.5f*smooth(t));
    V R=rt*cosf(angle)+up*sinf(angle),U=up*cosf(angle)-rt*sinf(angle);
    #pragma omp parallel for schedule(dynamic,32)
    for(int x=0;x<w;x++){
       V base=fw*focal+R*(x+.5f-w*.5f);float horizon=h*.5f+base.z/U.z-.5f;
       V ray=base-U*(base.z/U.z);
       const int n=208;V line[n],sky[n];
       float az=atan2f(ray.x,ray.y)/rad+360;
       float d=fabsf(az-295.2f),glow=bell(d,0,10);
       // Sample the atmosphere above the old set, extend downward with the original falloff.
       float ref=horizon-87;
       V zen=plate.at(x,(int)ref);
       if(d<1.7f){
            V above=plate.at(x,int(ref)-22);
            zen=ler(zen,above+V{0.f,3.3f,2.2f},smooth((1.7f-d)*1.7f));
       }
       float dist=sat(d/27.f);
       for(int j=0;j<n;j++){
           float z=(135-j);
           sky[j]=line[j]=zen+V{.188f+.033f*dist,.135f-.117f*dist,.098f-.17f*dist}*z;
       }
       for(auto&r:ranges)r.column(eye,ray,1/U.z,line,n);
       for(int y=int(horizon-141);y<=int(horizon+43);y++){
          if(y<0||y>=h)continue;
          float v=horizon-y+48;
          int j=int(v);V src=plate.at(x,y);
          float factor=smooth((v-16)/26.f)*smooth((190-v)/40.f);
          // Keep the tower mullions and domes. Use a continuous luma key to avoid temporal gates.
          factor*=smooth((src.x-116)/62.f);
          factor*=1-smooth((v-43.f)/16.f)*(1-smooth((src.y-106.f)/67.f));
          V p=ler(line[j],line[j+1],v-j);
          float rim=smooth((v-95.f)/12.f);
          if(v>=98&&d<3.4f)p=ler(p,src,rim);
          if(v>99&&d>3.4f&&abs(p.x-sky[j].x)<1.f)p=ler(p,src,smooth((v-99)/25.f));
          plate.px[y*w+x]=rgb(ler(src,p,factor));
       }
    }
    snprintf(path,sizeof path,"out/v5/%s/S03/%04d.png",proof?"qc":"render",f);
    save(path,plate.px,w,h);
}
int main(int argc,char**argv){
    double t=omp_get_wtime();
    const float dist[]={31000,17600,9750,4600};
    for(int i=0;i<4;i++)ranges[i].make(i,dist[i]);
    fprintf(stderr,"Ranges in %.2fs\n",omp_get_wtime()-t);
    if(argc>1){for(int j=1;j<argc;j++)frame(atoi(argv[j]),true);}
    else for(int i=0;i<128;i++){frame(i,false);if(i%12==0)fprintf(stderr,"Frame %d %.2fs\n",i,omp_get_wtime()-t);}
}
