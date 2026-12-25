// Wind pushes the tops of the plumes back across the skyline. Integrate in world
// space, ordered by depth, and stop against real geometry at each pixel. Turbulence
// is advected continuously through a fixed lattice, with no frame-dependent seeds.
struct Plume{
   V origin;
   float tall,width,drift,alpha;
};
const V Across{.70710678f,-.70710678f,0},Along{.70710678f,.70710678f,0};
struct Layer{
   Plume s;float d,delta;int index;
};
void smoke(Image&pic,const Screen&hit,const Cam&cam,float secs){
    const Plume all[]={
      {{1390,1380,90},540,116,-290,.83},
      {{-109,690,42},273,86,-149,.78},
      {{434,456,100},365,82,-214,1.0},
      {{670,375,99},195,44,-80,.66},
      {{586,23,38},336,76,-220,1.06},
      {{341,121,115},177,42,-74,.84},
      {{70,230,121},115,21,-52,.63},
      {{946,95,75},311,76,-153,.69},
      {{1613,2155,100},390,103,-195,.62},
      {{111,1766,25},421,111,-233,.84}
    };
    vector<Layer> frames;
    int index=314;
    for(auto a:all){
        for(int j=-6;j<=6;j++)frames.push_back({a,dot(a.origin,Along)+j*a.width*.246f,j*.246f,index});
        index+=16;
    }
    sort(frames.begin(),frames.end(),[](Layer a,Layer b){return a.d>b.d;});
    const int w=pic.w,h=pic.h,scale=max(1,w/1680);
    for(auto &layer:frames){
        Plume s=layer.s;float plane=layer.d,k=layer.delta,idx=layer.index;
        float dist=plane-dot(cam.eye,Along),sx=dot(s.origin,Across);
        V o=Along*plane+Across*sx;
        float left=w-1,right=0,top=h-1,btm=0;
        auto add=[&](float x,float z){
           V u=cam.proj(o+Across*x+Z*(z+s.origin.z));
           float a=w*(.5f+u.x),b=.5f*h+w*u.y;
           left=min(left,a-3);right=max(right,a+3);top=min(top,b-3);btm=max(btm,b+3);
        };
        for(float a:{-1.55f,1.55f}){
           add(a*s.width,0);add(s.drift+a*s.width*1.56f,s.tall);add(s.drift*.21f+a*s.width*1.4f,.5f*s.tall);
        }
        if(right<=0||left>=w-2||btm<=0||top>=h-2||dist<2)continue;
        int l=max(0,int(left)/scale-1),r=min((w+scale-1)/scale,int(right)/scale+1);
        int u=max(0,int(top)/scale-1),b=min((h+scale-1)/scale,int(btm)/scale+1);
        Image cloud(r-l+2,b-u+2);
        V wind=Across*(secs*2.6f)-Z*(secs*3.7f);
        auto ray=[&](float x,float y){return cam.ray((x+.5f-.5f*w)/w,(y+.5f-.5f*h)/w);};
        // Store opacity, directional light and inverse depth on a soft low-resolution grid.
        #pragma omp parallel for schedule(dynamic,8)
        for(int y=0;y<cloud.h;y++)for(int x=0;x<cloud.w;x++){
           V rd=ray((x+l)*scale,(y+u)*scale);
           float inv=dot(rd,Along)/dist;
           V p=cam.eye+rd*(1.f/inv);
           float a=(p.z-s.origin.z)/s.tall;
           if(a<=0||a>=1)continue;
           float m=dot(p-s.origin,Across),dz=p.z-s.origin.z;
           float turbulence=.32f+.68f*smooth(a*1.64f);
           float bend=s.drift*(a*a*(1.5f-.5f*a));
           float size=.17f+.95f*a;
           float dx=(m-bend)/s.width;
           if(dx*dx+k*k>sq(size*1.86f+.28f))continue;
           V mat=(p+wind)*(1.18f/s.width);
           float uv=mat.z-k*.39f,st=dot(mat,Across)*.91f+idx;
           float n=noise(2.f*st,2.12f*uv)+.48f*noise(3.91f*uv,st*4.3f);
           float n2=noise(uv*1.8f+idx,st*1.67f);
           float q=fract(st*3.46f+.34f*n2,uv*3.38f+.29f*n);
           float ddx=dx+(.16f+.14f*a)*n2;
           float radius=sqrtf(ddx*ddx+sq(k+.22f*n)) / size;
           float body=1-radius+.45f*n+.31f*q;
           float density=smooth(1.22f*body+.245f)*smooth(a*14.f)*sq(smooth((1-a)*2.05f))*(1-.23f*a);
           float opac=s.alpha*density*(.56f/(.36f+.64f*size));
           float illum=sat(.08f+.21f*(q+n)+.44f*k+.39f*ddx+.4f*a+.14f*n2);
           cloud.rgb[y*cloud.w+x]={opac,opac*illum,0};
        }
        float haze=sat(.68f*(1-expf(-.00036f*dist)));
        V ash=ler(V{.052,.055,.064},V{.416,.43,.46},haze);
        V edge=ler(V{.495,.315,.197},V{.98,.827,.71},haze);
        #pragma omp parallel for schedule(dynamic,8)
        for(int y=u*scale;y<min(b*scale,h);y++)for(int x=l*scale;x<min(w,r*scale);x++){
           int j=y*w+x;
           V a=cloud.sample(float(x)/scale-l,float(y)/scale-u);if(a.x<.00008f)continue;
           if(dot(ray(x,y),Along)<=hit.buf[j].z*dist)continue;
           pic.rgb[j]=pic.rgb[j]*(1-a.x)+ash*a.x+edge*a.y;
        }
    }
}
