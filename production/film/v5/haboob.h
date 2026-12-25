// Sunlit leading edge of a haboob. Metres, same camera and sun as fresh.py.
// A grid of dust extinction and a second field of direct solar transmittance.
// Only the dense, distant front needs a volume. Near the road Cycles shades
// individual grit, scrub and layers of wind-blown sediment.
namespace Haboob {
constexpr int SX=224,SY=1190,SZ=152;
constexpr float grid=1.5f,x0=434,y0=-1050;
struct Cell{ float rho,light; };
struct Dust{float a,l;};
struct Grid {
 vector<Cell> data;
 Cell* row(int y,int z){return data.data()+SX*(y+z*SY);}
 float n3(float x,float y,float z)const{
    int a=int(floorf(x)),b=int(floorf(y)),c=int(floorf(z));float i=smooth(x-a),j=smooth(y-b),k=smooth(z-c);
    uint32_t seed=a*197u+b*7499u+c*86011u;
    auto plane=[&](uint32_t h){
        return ler(ler(hash1(h),hash1(h+197),i),ler(hash1(h+7499),hash1(h+7696),i),j);
    };
    return ler(plane(seed),plane(seed+86011),k);
 }
 Grid(){
   data.resize(SX*SY*SZ);
   // Wrinkle the crest, roll the leading edge forward over a slower layer at the foot.
   #pragma omp parallel for schedule(dynamic,4)
   for(int j=0;j<SY;j++){
      float y=y0+grid*j;
      float base=588-30*fract(y*.006f,11)+.09f*y;
      float crest=133+19*fract(y*.0068f,-2)+9*fract(y*.015f,15)+.040f*y;
      for(int k=0;k<SZ;k++){
         float z=grid*k;
         float billow=fract(y*.013f+2,z*.013f+11);
         float floor=fract(y*.023f+7,z*.020f+5);
         float edge=base+26*billow+9*floor+45*sq((z-82)/85.f);
         float top=crest+9*floor;
         auto rowp=row(j,k);
         for(int i=0;i<SX;i++){
             float x=x0+i*grid;
             if(x<edge-49||z>top+46)continue;
             float u=x+.22f*z+11*floor,v=y+14*billow+.25f*z,w=z+.08f*(x-base)+10*billow;
             float q=n3(u*.023f,v*.023f,w*.023f);
             float curl=q*19;
             float ax=x-edge+curl,az=top-z+curl;
             float d=min(ax,az)-sq(max(0.f,49-abs(ax-az)))/196.f;
             if(d< -25)continue;
             if(d<46){
                 d+=13*n3((u+w)*.032f,(v-w)*.032f,(v-u-w)*.032f)
                   +7*n3(v*.097f,w*.097f,u*.097f)
                   +3.7f*n3((u-v)*.131f,(u+v)*.131f,w*.178f)
                   +1.8f*hash1(i*237u+j*93147u+k*129u);
             }
             rowp[i].rho=smooth((d+10)/30)*(.074f+.031f*q)*smooth((SX-i)/27.f);
         }
      }
   }
   // Transport light from the exposed side across the whole grid.
   for(int y=0;y<SY;y++){
      for(int z=SZ-1;z>=0;z--){
        Cell* p=row(y,z);
        if(!y||z==SZ-1){for(int i=0;i<SX;i++)p[i].light=1;continue;}
        Cell* a=row(y-1,z); Cell* b=row(y-1,z+1);
        for(int i=0;i<SX-1;i++){
            float t=ler(ler(a[i].light,a[i+1].light,.2826f),ler(b[i].light,b[i+1].light,.2826f),.5217f);
            p[i].light=t*expf(-1.66f*p[i].rho);
        }
        p[SX-1].light=1;
      }
   }
 }
 Dust ray(V p,V v,float f) {
    float t=(f-6)/24.f;
    float dx=grid*2;
    float vy=v.y/v.x,vz=v.z/v.x;
    float step=dx*sqrtf(1+sq(vy)+sq(vz));
    float d=x0-10*t-p.x;
    float y=(p.y+vy*d-y0-7*t)/grid,z=(p.z+vz*d-3.8f*t)/grid;
    float a=1,l=0;
    for(int x=1;x<SX-2;x+=2){
       y+=vy*2;z+=vz*2;
       if(z>SZ-2||y<0||y>SY-2)break;
       int j=(int)y,k=(int)max(0.f,z);
       Cell *p=row(j,k)+x;
       float r=y-j,s=max(0.f,z)-k;
       float ar=ler(ler(p[0].rho,p[SX].rho,r),ler(p[SX*SY].rho,p[SX*SY+SX].rho,r),s);
       if(ar<.00002f)continue;
       float beam=ler(ler(p[0].light,p[SX].light,r),ler(p[SX*SY].light,p[SX*SY+SX].light,r),s);
       float tr=step*ar;
       float opacity=tr*(1+tr*(-.5f+tr*.16667f));
       l+=a*opacity*beam;
       a*=1-opacity;
       if(a<.008f)break;
    }
    return {1-a,l};
 }
};
void render(vector<Pixel>&dst,int f){
    static Grid dust;
    float t=(f-6)/43.f;
    V p=ler(V{-18.1f,4.03f,3.88f},V{70.3f,12.8f,10.5f},t);
    V dir=norm(V{64.f,-13.1f+2*t,-1.45f-4.5f*t});
    V right=norm(cross(dir,V{0,0,1})),up=cross(right,dir);
    float roll=ler(-1.46f,1.38f,t)*.0174532925f;
    V h=(right*cosf(roll)+up*sinf(roll))*(1.44f/W);
    V v=(up*cosf(roll)-right*sinf(roll))*(1.44f/W);
    constexpr int K=3,N=W/K+1,M=300;
    vector<Dust> samples(N*M);
    #pragma omp parallel for schedule(dynamic,4)
    for(int j=0;j<M;j++){
        for(int i=0;i<N;i++){
            V raydir=dir+h*(i*K-W*.5f)+v*(H*.5f-j*K);
            if(raydir.z>-.054f) samples[j*N+i]=dust.ray(p,raydir,f);
        }
    }
    #pragma omp parallel for schedule(static)
    for(int y=0;y<min((M-1)*K,H);y++){
        for(int x=0;x<W;x++){
            auto* s=&samples[(y/K)*N+x/K];
            float u=(x%K)/float(K),w=(y%K)/float(K);
            float a=ler(ler(s[0].a,s[1].a,u),ler(s[N].a,s[N+1].a,u),w);
            if(a<.001f)continue;
            float beam=ler(ler(s[0].l,s[1].l,u),ler(s[N].l,s[N+1].l,u),w);
            float z=dir.z+h.z*(x-W*.5f)+v.z*(H*.5f-y);
            // Wisps part along the road. Heavy sediment reaches the horizon on the left,
            // backlit grit drifts across the foot of the crest towards the right.
            float pos=dir.y+h.y*(x-W*.5f)+v.y*(H*.5f-y);
            float dist=(601-18*t-p.x)/(dir.x+h.x*(x-W*.5f)+v.x*(H*.5f-y));
            float ym=pos*dist+p.y-11*t;
            float zm=dist*z+p.z-4*t;
            float near=fract(.0092f*ym-.0018f*zm,.012f*zm+91);
            float curl=fract(.021f*ym+.205f*near+70,.017f*zm-.15f*near);
            float grit=fract(.067f*ym+.39f*near,.058f*zm+.48f*curl+13);
            float silt=fract(.144f*ym-.5f*grit+49,.153f*zm+.71f*curl);
            float streak=sat(.41f+.42f*near+.27f*curl+.06f*grit);
            float foot=zm+4*t+5.2f*near+2.4f*curl;
            float spray=fract(.0054f*ym+.09f*curl,.083f*foot+8+.13f*grit);
            float mix=smooth((foot+11+3*spray)/26.f)*ler(.68f,.89f,smooth((zm-11)/69.f))*
                    (1.f-streak*.57f*smooth((89-zm)/78.f));
            V c=vec(dst[y*W+x]);
            float r=x/float(W);
            float plumes=8*near+7*curl+3.6f*grit+2.f*silt+7*spray*smooth((46-zm)/37.f);
            V shade=V{106,70,41}+V{24,25,24}*r+V{1,.80,.60}*plumes;
            V sun=V{106,112,104}*(.86f+.18f*r);
            V result=shade*a+sun*beam;
            dst[y*W+x]=rgb(c*(1-mix*a)+result*mix);
        }
    }
}
} // namespace
