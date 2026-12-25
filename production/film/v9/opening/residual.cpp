// The 16-bit light pass is immutable. Reproject by real mesh depth at the edge of
// every foreground silhouette. Treat sky and floor as their own tracked layers.
#define main v6main
#include "../../v6/stilllight.cpp"
#undef main
#include <iomanip>
string base="out/v9/opening/";
string source="out/v6/render/A1/";
float y709(V c){return .2126f*c.x+.7152f*c.y+.0722f*c.z;}
constexpr float cu=.5f;
V cubic(V a,V b,V c,V d,float x){
    V s1=(c-a)*cu,s2=(d-b)*cu,n=(c-b);
    return b+(s1+(n*3.f-s1*2.f-s2+(s1+s2-n*2.f)*x)*x)*x;
}
struct Light:Plate{
    vector<float> near;
    void load(int f,string path,bool mesh=true){
        num=f;
        if(path=="pipe"){
            // Average the four UHD luma samples under each resolved ray. No
            // regrading, interpolation or chroma upsampling during validation.
            vector<unsigned char> y(4*N);
            assert(fread(y.data(),1,4*N,stdin)==4*N);col.resize(N);
            for(int j=0;j<N;j++){
                int pos=(j/w)*4*w+(j%w)*2;
                float l=(int(y[pos])+y[pos+1]+y[pos+2*w]+y[pos+2*w+1]-64.f)*(255.f/876.f);
                col[j]={l,l,l};
            }
        }else{
        char file[200];snprintf(file,200,"%s%04d.hi",path.c_str(),f);
        FILE* fd=fopen(file,"rb");assert(fd);
        vector<uint16_t> buf(N*3);
        assert(fread(buf.data(),2,N*3,fd)==N*3);fclose(fd);
        col.resize(N);
        for(int j=0;j<N;j++)col[j]=V{float(buf[3*j]),float(buf[3*j+1]),float(buf[3*j+2])}*(1.f/257.f);
        }
        if(!mesh)return;
        raster();near.resize(N);edge.resize(N);protection.resize(N);
        if(f<181){
            // Smooth foreground weight and inverse depth at silhouette pixels
            // (rays can see background through the camera pupil).
            for(int j=0;j<N;j++){
                float v=(id[j]==1);protection[j]=v;
                near[j]=inv[j]*v;
            }
            vector<float>scratch(N);
            for(int n=0;n<3;n++){blur(protection,scratch,3);blur(near,scratch,3);}
            for(int j=0;j<N;j++){
                float p=sat(protection[j]);
                near[j]=id[j]==1?inv[j]:(p>.0008f?near[j]/p:inv[j]);
                edge[j]=smooth(p*9)*smooth((1-p)*9);
            }
        }
    }
    V cubicAt(int j,float u)const{return cubic(col[j-1],col[j],col[j+1],col[j+2],u);}
    V sample(float x,float y)const{
        int i=x,l=y,j=l*w+i;float u=x-i,v=y-l;
        return cubic(cubicAt(j-w,u),cubicAt(j,u),cubicAt(j+w,u),cubicAt(j+2*w,u),v);
    }
};
unique_ptr<Light> src[256];
struct Tracked{
    V p;float z;
    Tracked(const Camera&c,V ray,float z):p(ray+c.o*z),z(z){}
    V at(const Camera&c)const{
        const V ray=p-c.o*z;
        const float iz=1.f/dot(ray,c.f),q=c.lens*iz;
        return {dot(ray,c.r)*q+959.5f,dot(ray,c.d)*q+399.5f,z*iz};
    }
};
bool inside(V p){return p.x>=1&&p.y>=1&&p.x<w-2&&p.y<h-2;}
float residual(Tracked tr,int f,float center){
    auto p=tr.at(cams[f-1]), q=tr.at(cams[f+1]);
    if(!(inside(p)&&inside(q)))return -1.f;
    float a=y709(src[f-1]->sample(p.x,p.y)),b=y709(src[f+1]->sample(q.x,q.y));
    return abs((a+b-2*center)*.40824829f);
}
bool visible(int f,V p,float z,bool near){
    if(!inside(p))return false;
    auto&r=*src[f];int j=int(p.y+.5f)*w+int(p.x+.5f);
    float target=near?r.near[j]:r.inv[j];
    // Cull newly visible samples and occluded edges by the same geometry
    // for both versions. Only compare locations on the same surface.
    if(near&&r.protection[j]<.004f)return false;
    if(abs(target-p.z)>max(.01f,.033f*p.z))return false;
    if(!near&&r.protection[j]>.002f)return false;
    return true;
}
void metric(int f,bool map){
    auto& cur=*src[f];
    auto& C=cams[f];
    vector<Pixel>m(map?N:0);
    double sum[7]={},n[7]={},bads[7]={},g[7]={};
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        if(source=="pipe"&&y>=197&&y<540)continue; // clear of central titles
        int j=y*w+x;
        V c=cur.col[j],ray=C.ray(x,y);
        float z=cur.inv[j],lum=y709(c);
        bool near=cur.protection[j]>.005f;
        Tracked point(C,ray,near?cur.near[j]:z);
        if(!visible(f-1,point.at(cams[f-1]),z,near)||!visible(f+1,point.at(cams[f+1]),z,near))continue;
        float e=residual(point,f,lum);
        if(!(e>=0&&e<255))continue;
        bool strip=x<130||x>=w-130||y<64||y>=h-64;
        bool edge=cur.edge[j]>.01f,frt=cur.id[j]==1;
        int idx=edge?0:frt?1:cur.id[j]==2?2:z<.001f?3:4;
        float q=e*e;
        double energy=(x>=2&&x<w-2&&y>=2&&y<h-2)?(
            sq(y709(cur.col[j-2])-y709(cur.col[j+2]))+
            sq(y709(cur.col[j-2*w])-y709(cur.col[j+2*w])) )*.0625:0;
        g[idx]+=energy;g[6]+=energy;if(strip)g[5]+=energy;
        sum[idx]+=q;n[idx]++;bads[idx]+=e>3;
        if(strip){sum[5]+=q;n[5]++;bads[5]+=e>3;}
        sum[6]+=q;n[6]++;bads[6]+=e>3;
        if(map)m[j]=rgb(c*.23f+V{1.f,.46f,.015f}*(e*34.f));
    }
    if(map){char filename[210];snprintf(filename,sizeof filename,"%sqc/%04d_%s.png",base.c_str(),f,source.find("v6")!=string::npos?"v6":"v9");save(filename,m,w,h);}
    printf("%d",f);
    for(int i=0;i<7;i++)printf(",%.5f,%d,%d,%.5f",sum[i],int(n[i]),int(bads[i]),g[i]);
    printf("\n");fflush(stdout);
}
void diagnose(int a,int b,int step){
    printf("frame");for(auto name:{"edge","leaves","floor","sky","room","margins","all"})printf(",%sSumSq,%sCount,%sTail,%sGradSq",name,name,name,name);printf("\n");
    for(int f=a;f<b;f+=step){
        #pragma omp parallel for if(source!="pipe") num_threads(3)
        for(int i=f-1;i<=f+1;i++)if(!src[i]){
           src[i]=make_unique<Light>();src[i]->load(i,source,true);
        }
        metric(f,step>1);
        for(int i=f-1;i<=min(f+1,f+step-2);i++)src[i].reset();
    }
}
void integrate(int a,int b);
int main(int argc,char**argv){
    init();int a=atoi(argv[2]),b=atoi(argv[3]);
    if(string(argv[1])=="render"){integrate(a,b);return 0;}
    if(string(argv[1])=="v9")source=base+"render/";
    if(string(argv[1])=="pipe")source="pipe";
    diagnose(a,b,atoi(argv[4]));
}

// A signed, symmetric time window around each world point. A local line accounts
// for the changing background visible through the pupil. Centering where samples
// only exist on one side would otherwise pull the backlight into the silhouette.
float dist2(V v){return dot(v*v,V{.23f,.58f,.19f});}
V temporal(int f,int j,V c,Tracked tr,float width,float bound,float wing){
    struct Sample{V d;float t,w;};
    Sample samples[16];
    int k=0;
    float invtol=1.f/(bound*bound);
    // The camera is well-sampled across a broad pupil in the early frames.
    // Favor the tracked history a little more in those defocused regions.
    float mass=ler(.79f,.54f,smooth((width-5.f)*.27f));
    V slope{};float z=.42f;
    int extent=int(width-.0001f);
    int a=max(0,f-extent), b=min(255,f+extent);
    for(int m=a;m<=b;m++){
        if(m==f)continue;
        auto p=tr.at(cams[m]);if(!inside(p))continue;
        auto& ref=*src[m];
        float t=float(m-f);
        auto cc=ref.sample(p.x,p.y);
        V delta=cc-c;
        float d2=dist2(delta)*invtol;
        float weight=sq(1-sq(t/width))/(1+sq(d2/(1.f+wing*sq(t))));
        // Prevent subpixel flicker where a tracked point enters or exits
        // the edge of a shot. Fade it down over a narrow border.
        weight*=sat(min({p.x-1,p.y-1,w-2.f-p.x,h-2.f-p.y})*.085f);
        slope=slope+delta*(weight*t); z+=weight*t*t;
        samples[k++]={delta,t,weight};
    }
    slope=slope*(1.f/z);
    V accum{};
    for(int i=0;i<k;i++){
        auto&s=samples[i];
        V diff=s.d-slope*s.t;
        float weight=s.w/(1.f+sq(dist2(diff)*invtol*1.15f));
        mass+=weight;accum=accum+diff*weight;
    }
    return c+accum*(1.f/mass);
}
constexpr int reach=8;
void rebuild(int f){
    auto&cur=*src[f];auto&C=cams[f];
    vector<V>pred(N),out(N);
    #pragma omp parallel for schedule(dynamic,12)
    for(int y=0;y<h;y++){
        for(int x=0;x<w;x++){
            int j=y*w+x;
            float edge=cur.edge[j],plant=cur.id[j]==1;
            V col=cur.col[j],ray=C.ray(x,y);
            float z=cur.inv[j];
            float floor=cur.id[j]==2;
            float sky=z<.0001f&&f>156;
            float coc=C.lens*C.lens*(.036f/w)/C.fstop*abs(1.f/C.focus-z);
            float wide=smooth((coc-4.f)*.0714f);
            float weight=max(edge,plant);
            // Extend the motion of the nearest leaf into its out-of-focus halo.
            // Only use this hypothesis for the clover. Across the glass and the
            // steelwork each pixel uses its own geometric motion.
            float nearMix=smooth((cur.protection[j]-.001f)*13.f);
            float trackedZ=plant?z:(nearMix>.04f?cur.near[j]:z);
            float width=ler(4.6f,8.92f,wide);
            width=ler(width,7.9f,weight);
            if(sky)width=5.15f;
            else if(floor&&nearMix<.001f)width=max(width,6.85f);
            float bright=smooth((y709(col)-100.f)*.0125f);
            float tol=ler(16.5f+7.f*bright,11.8f,wide);
            tol=ler(tol,16.7f+bright*9.f,edge);
            if(sky)tol=15.8f;
            V p=temporal(f,j,col,Tracked(C,ray,trackedZ),width,tol,edge*.22f);
            if(trackedZ!=z&&nearMix<.999f){
                V alt=temporal(f,j,col,Tracked(C,ray,z),width,tol,.003f);
                p=ler(alt,p,nearMix);
            }
            // The projected depth is exact on foliage interiors. A very small
            // self term preserves the Cycles texture without reintroducing noise.
            float keep=ler(.026f,.007f,edge);
            pred[j]=ler(p,col,keep);
        }
    }
    // Optical reconstruction after the temporal fit. At close focus the
    // silhouette contains true fine leaf veins and is kept crisp. As the lens
    // pulls back the LED racks and roof have subpixel geometry. Integrate a
    // further fraction of the camera shutter along those fast edges. Use the
    // local motion field, not copies of adjacent frames.
    auto get=[&](float x,float y){
        x=clamp(x,0.f,w-1.001f);y=clamp(y,0.f,h-1.001f);
        int i=x,k=y,j=k*w+i;
        return ler(ler(pred[j],pred[j+1],x-i),ler(pred[j+w],pred[j+w+1],x-i),y-k);
    };
    #pragma omp parallel for schedule(dynamic,12)
    for(int y=0;y<h;y++){
        for(int x=0;x<w;x++){
            int j=y*w+x;V c=pred[j],ray=C.ray(x,y);
            float z=cur.inv[j],weight=max(cur.edge[j],float(cur.id[j]==1));
            float coc=C.lens*C.lens*(.036f/w)/C.fstop*abs(1.f/C.focus-z);
            float wide=smooth((coc-4.f)*.0714f)*(1-weight);
            float sky=(z<.0001f&&f>156);
            float focus=smooth((f-122.f)/45.f);
            float strength=ler(.125f,.86f,wide);
            strength=ler(strength,.43f,focus);
            strength=ler(strength,.23f,sky);
            float bw=ler(9.f,18.f,focus);
            V s{};float n=0;
            for(int off:{-w,1,w,-1}){
                V u=pred[clamp(j+off,0,N-1)]-c;
                if(abs(off)==1&&(x==0||x==w-1))continue;
                float wgt=1.f/(1.f+sq(dist2(u)/sq(bw)));
                s=s+u*wgt;n+=wgt;
            }
            V result=c+s*(strength/(1+n));
            if(focus>0&&!sky&&cur.id[j]!=1){
                Tracked tr(C,ray,z);
                auto v=(tr.at(cams[min(255,f+1)])-tr.at(cams[f-1]))*.5f;
                float speed=sqrt(sq(v.x)+sq(v.y));
                float amt=focus*smooth(speed*.43f);
                // Each moving surface follows its own projected velocity.
                // Extend the shutter along fast lamp bars, including the outer
                // edges of the lens. Leave the stars and the clover untouched.
                // Smoothly limit travel to ~8 source pixels to avoid crossing
                // a foreground bar into a different depth layer.
                float rise=smooth((f-134.f)/28.f)*smooth((247.f-f)/26.f);
                float reachPx=ler(.158f,.242f,rise)*speed;
                float radius=reachPx/sqrtf(1.f+sq(reachPx/8.3f));
                float scale=radius/(speed+.00001f);
                V sum=result;
                int steps=8;
                for(int k=1;k<=steps;k++){
                    float a=scale*k/(steps+.5f);
                    sum=sum+get(x+a*v.x,y+a*v.y)+get(x-a*v.x,y-a*v.y);
                }
                result=ler(result,sum*(1.f/(2*steps+1)),amt*ler(.79f,.93f,rise));
            }
            out[j]=result;
        }
    }
    char file[200];snprintf(file,sizeof file,"%srender/%04d.hi",base.c_str(),f);
    vector<uint16_t> buffer(N*3);
    for(int i=0;i<N*3;i++)buffer[i]=uint16_t(clamp(((float*)out.data())[i]*257.f+.5f,0.f,65535.f));
    auto fd=fopen(file,"wb");assert(fd);assert(fwrite(buffer.data(),2,N*3,fd)==N*3);fclose(fd);
}
void integrate(int a,int b){
    double start=omp_get_wtime();
    for(int f=a;f<b;f++){
        int lo=max(f-reach,0),hi=min(255,f+reach);
        if(lo>0)src[lo-1].reset();
        if(f==a){
            #pragma omp parallel for
            for(int i=lo;i<=hi;i++){
                src[i]=make_unique<Light>();src[i]->load(i,source,true);
            }
        }else if(!src[hi]){
           src[hi]=make_unique<Light>();src[hi]->load(hi,source,true);
        }
        rebuild(f);
        if(f%10==0||f==b-1)fprintf(stderr,"A1 %d / %d  %5.1f seconds  %4.2f fps\n",f+1,b,omp_get_wtime()-start,(f+1-a)/(omp_get_wtime()-start));
    }
}
