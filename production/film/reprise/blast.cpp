// Projected volumes for the convoy. Coordinates are metres at the rear bus.
// Static seeds, moving material coordinates. Depth samples integrate transmittance
// and spectral emission. A second much shallower volume moves along the road.
#include "grade.h"
static float lattice[128*128*128];
inline float val(int i,int j,int k){return lattice[(i&127)+128*(j&127)+16384*(k&127)];}
inline float n3(float x,float y,float z){
 int i=floorf(x),j=floorf(y),k=floorf(z);float a=smooth(x-i),b=smooth(y-j),c=smooth(z-k);
 auto layer=[&](int l){return ler(ler(val(i,j,l),val(i+1,j,l),a),ler(val(i,j+1,l),val(i+1,j+1,l),a),b);};
 return ler(layer(k),layer(k+1),c);
}
float eddy(float x,float y,float z){
 float a=n3(x,y,z);
 float b=n3(z*2.11f+.23f*a,x*2.11f-.32f*a,y*2.11f+.38f*a);
 float c=n3(x*4.13f+b*.52f,z*4.13f+a*.37f,y*4.13f);
 return a+.53f*b+.29f*c+.155f*n3(y*8.5f+c,x*8.5f,z*8.5f)+.082f*n3(z*17,x*17+c,y*17);
}
struct Puff{float x,y,z,r,heat;};
struct Mist{V c;float a;};
struct Cloud{
 vector<Puff> p;
 float t,fl,wd;
 Cloud(float time):t(time){
   fl=expf(-t*13.1f);wd=t*10.7f;
   for(int i=0;i<18;i++){
     float a=unit(214+i)*6.283f, h=unit(i+34);
     float age=max(.001f,t-.213f*unit(i+9)+.065f);
     float growth=1-expf(-age*4.3f);
     float height=2+(3+10*h)*growth+(4+7*h)*age;
     float extent=(6+5*unit(i+83))*growth;
     float radius=(3.6f+5.2f*unit(i+47))*(.15f+.85f*growth)+1.47f*age;
     p.push_back({cosf(a)*extent-wd*(.21f+height*.034f),sinf(a)*extent*.71f,height,radius,unit(i+77)});
   }
   p.push_back({-wd*.3f,0,3+t*3,4+6*min(t*3,1.f),1.0f});
   p.push_back({-wd*.6f,3,3,2+5*min(t*3,1.f),.45f});
 }
 // Fractal rollup stretches toward screen left at altitude. Slow mixing
 // cools the skin before it reaches the interior.
 Mist trace(float X,float Z)const{
   if(Z< -2||Z>44||X< -48||X>26)return {};
   float stretch=1.f/(.42f+.58f*(1-expf(-t*4)));
   float x=(X+wd*(.22f+Z*.032f))*stretch*.243f+19, z=(Z-10*t)*stretch*.224f;
   float dx=2.23f*fract(x*.44f,z*.44f+t*.67f);
   float dz=2.17f*fract(41+z*.52f,x*.47f-.49f*t);
   float tr=1;V sum{};
   for(int k=0;k<43&&tr>.009f;k++){
     float y=16.5f-.79f*k;
     float d=1000,h=0;
     for(const Puff&q:p){
       float j=sq(X+dx-q.x)+sq(y-q.y)+sq(Z+dz-q.z)-sq(q.r);
       if(j<d){d=j;h=q.heat;}
     }
     if(d>83)continue;
     float v=y*.20f*stretch+t;
     float a=eddy(x+.24f*dz,v,z+.32f*dx);
     float b=eddy(z*1.69f+21,v*1.49f-.65f*t,x*1.57f+a*.7f);
     float field=-d*.059f+2.24f*a+.85f*b;
     float rho=sstep(-.82f,1.85f,field);
     if(rho<.0001f)continue;
     float lit=1.22f-.59f*t-.034f*Z+.15f*h+.32f*b+.22f*a+.13f*field-.026f*y+.61f*fl;
     float hot=sstep(.14f,1.19f,lit);
     float edge=.67f+.36f*a+.22f*b-.015f*Z;
     V soot=V{34,24,24}+V{52,24,10}*max(.12f,edge)+V{50,14,3}*sstep(13,3,Z);
     V emit=ler(V{165,49,12},V{255,124,22},sstep(.2f,.65f,lit));
     emit=ler(emit,V{266,228,131},sstep(.65f,1.42f,lit));
     emit=ler(emit,V{303,272,238},sstep(1.42f,2.1f,lit));
     float alpha=1-expf(-rho*(.83f-.51f*hot));
     sum=sum+ler(soot,emit,sstep(.11f,.73f,lit))*(tr*alpha);tr*=1-alpha;
   }
   return {sum,1-tr};
 }
};
void convoy(Pixels& im,int f){
 char path[180];snprintf(path,sizeof path,"out/v6/render/S11/%04d.png",f);
 Frame img(path);scale(im,img.px.data(),img.w,img.h);
 finish(im,"expose",f);roadside(im,f);
 if(f<10)return;
 float t=(f-10+.7f)/24.f;
 Cloud gas(t);
 constexpr int pitch=3,nx=738,ny=350;
 vector<Mist> grid(nx*ny);
 #pragma omp parallel for schedule(dynamic,3)
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){
    float u=i*pitch/float(W),v=j*pitch/float(H);
    grid[i+j*nx]=gas.trace((u-.353f)*210.f,(.615f-v)*87.5f);
 }
 SkyFill base(im);
 float flare=expf(-t*12),pulse=expf(-t*3.25f);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    int k=i+j*W; V col=vec(im[k]);
    float u=i/float(W),v=j/float(H),x=(u-.353f)*210,z=(.615f-v)*87.5f;
    float r=sq(x/25)+sq((z-6)/21.f);
    float flash=(.55f+1.05f*pulse)*expf(-r*.54f);
    float sky=sstep(.626f,.596f,v)*sstep(.588f,.558f,v+max(0.f,u-.35f)*.88f)*sstep(.652f,.49f,u);
    float left=sstep(.369f,.342f,u)*sstep(.625f,.601f,v);
    sky=max(left,sky);
    if(u<.66f&&v<.656f){
      // Suppress the old off-axis gas sphere and its bright point particles.
      V mean=base.at(i,j);
      float high=sstep(9,43,Y709(col)-Y709(mean));
      V clean=ler(col,mean,high*.97f);
      float amt=sstep(67,21,sqrtf(sq(x+6)+sq(.87f*(z-12))));
      float wnd=fract(x*.054f+t*.7f,z*.12f+t*.13f);
      V air=V{68,33,18}+V{9,5,2}*wnd+V{124,66,26}*(.51f*flash + (.34f+1.08f*pulse)*expf(-r*.19f));
      air=air+V{67,63,48}*(pulse*expf(-r*.48f));
      V skycol=ler(clean,air,amt*.998f);
      col=ler(col,skycol,sky);
      if(i<(nx-1)*pitch&&j<(ny-1)*pitch){
        int l=i/pitch+nx*(j/pitch);float a=(i%pitch)/float(pitch),b=(j%pitch)/float(pitch);
        auto mix2=[&](int ix){return Mist{ler(grid[ix].c,grid[ix+1].c,a),ler(grid[ix].a,grid[ix+1].a,a)};};
        Mist m=mix2(l),n=mix2(l+nx);
        float occ=max(sky,sstep(5.f,-.3f,x)*sstep(-.55f,.55f,z));
        float alpha=ler(m.a,n.a,b)*occ;
        col=col*(1-alpha)+ler(m.c,n.c,b)*occ;
      }
      // Broad ground-hugging sediment fan. Distant pin lights are swallowed
      // first, then a nearer section of the convoy goes into silhouette.
      float front=4+42*(1-expf(-t*2.7f));
      float a=fract(x*.226f+t*2.9f,z*.54f-t*.8f);
      float b=fract(x*.68f+a,z*1.1f-t);
      float drift=sstep(front+1,front-7,abs(x+4*t)+2*a);
      float ht=(1+4.1f*min(t*2,1.f)+1.61f*a+.69f*b)*drift;
      float dust=drift*sstep(ht+1.3f,ht-1.5f,z)*sstep(-2.1f,-.7f,z)*sstep(12.f,3.7f,x);
      V sand=V{104,51,27}+V{29,20,9}*(a+.31f*b)+V{134,85,23}*(pulse+expf(-sq(x/11))*.65f);
      col=ler(col,sand,dust*(.82f+.1f*b));
    }
    // Reflected light only on facing material. Retain the moving occluders.
    float light=sstep(.66f,.51f,v)*sstep(.24f,.47f,u)*sstep(.98f,.58f,u);
    float glint=sstep(85,170,col.x)*sstep(215,119,col.z);
    col=col+V{44,30,13}*(light*glint*(.42f+pulse+.8f*flare));
    float e=flare*(4.1f*expf(-1.8f*r)+.076f)+.12f*pulse*expf(-1.23f*r);
    col=col+(V{264,250,216}-col)*V{1,.9,.75}*(1-expf(-e));
    im[k]=rgb(col);
 }
 // Remove the plate's early roll and introduce a damped impulse at arrival.
 float dt=f-21,hit=dt>=0?expf(-dt*.265f):0;
 float roll=(f>=11?.80f*expf(-(f-11)/5.25f)*sinf((f-10)*1.36f):0)*rad;
 float theta=roll+.0035f*hit*sinf(dt*1.82f);
 Pixels dirty=im;
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
    float x1=x-W*.5f,y1=y-H*.5f;
    im[x+y*W]=rgb(sample(dirty,x-theta*y1+hit*4*sinf(dt*1.35f),y+theta*x1+hit*12*cosf(dt*1.91f)));
 }
}
void adjoining(Pixels& im,string shot,int f){
 SkyFill fill(im);
 #pragma omp parallel for schedule(dynamic,8)
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   float u=i/float(W),v=j/float(H),t=f/24.f;
   int k=i+j*W;V c=vec(im[k]),avg=fill.at(i,j);float l=Y709(c),low=Y709(avg);
   if(shot=="FI"){
     float h=v-.038f*t, x=u*7.5f-.62f*t;
     float a=eddy(x,4+t*.65f,3.5f*h+1.37f*t);
     float b=eddy(2.51f*x+a,5-t*.38f,9*h+3.28f*t);
     float mask=sstep(.91f,.73f,v)*sstep(41,113,c.x)*sstep(18,87,low);
     float soot=mask*sstep(-.69f,.76f,a+.42f*b+.71f-v*1.19f);
     float ember=sstep(154,245,l)*sstep(.58f,.22f,v)*sstep(38,97,l-low);
     V burn=V{36,23,20}+V{59,20,5}*(1.25f-a*.61f-b*.22f);
     c=ler(c,burn,.81f*soot);
     c=ler(c,avg,ember*.75f);
     c=c*V{.99,.938,.89}+V{4,2,1}*sstep(0,41,low);
     c=c+V{12,5,1}*sstep(75,200,low)*sstep(89,21,l);
   }else{
     float fall=sstep(.14f,1.78f,t);
     float dust=sstep(.22f,.53f,v)*sstep(.71f,.42f,v)*fall;
     float red=sstep(49,147,c.x-c.y)*sstep(37,0,abs(c.y-c.z))*sstep(.33f,.68f,v);
     c=c*(1.f-fall*(.06f+.22f*sstep(.25f,.86f,v)));
     c=ler(c,V{159,88,45},dust*.26f);
     c=c+V{37,13,6}*red;
   }
   im[k]=rgb(c);
 }
}
int main(int argc,char**argv){
 for(int i=0;i<128*128*128;i++)lattice[i]=hash1(i*7919u+129382);
 string s=argv[1];Pixels img(W*H);
 for(int f=atoi(argv[2]);f<atoi(argv[3]);f++){
   if(s=="S11")convoy(img,f);
   else{if(fread(img.data(),3,img.size(),stdin)!=img.size())return 4;adjoining(img,s,f);}
   if(fwrite(img.data(),3,img.size(),stdout)!=img.size())return 5;
 }
}
