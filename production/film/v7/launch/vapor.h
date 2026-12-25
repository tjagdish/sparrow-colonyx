// Volumetric scattering and radiating exhaust. Keep steam tied to the moving
// gas field. Lighting is cached on the simulation grid and integrated per ray.
struct Volume {
   V color;float opacity=0,link=0;
   Volume operator+(const Volume&o)const{return {color+o.color,opacity+o.opacity,link+o.link};}
   Volume operator-(const Volume&o)const{return {color-o.color,opacity-o.opacity,link-o.link};}
   Volume operator*(float t)const{return {color*t,opacity*t,link*t};}
};
// Deep compositing. Store accumulated radiance on both sides of C-14.
// The exact bell, fin and hold-down silhouettes are cut at the coverage
// sample's depth, even when we integrate steam on a coarser grid.
struct Slab {
    static constexpr int L=8;
    static constexpr float slices[L]={-29.f,-16.f,-10.f,-6.f,-3.f,0.f,5.f,15.f};
    int k=0;
    Volume taps[L+1];
    inline void record(float r,const V &c,float a,float b){
        while(k<L&&r>slices[k])taps[k++]={c,1-a,b};
    }
    inline void finish(Volume result){
        while(k<=L)taps[k++]=result;
    }
    inline Volume at(float dist)const{
        if(dist>=36.f)return taps[L];
        if(dist<slices[0])return taps[0];
        int j=1;
        while(j<L&&slices[j]<dist)j++;
        float next=j<L?slices[j]:36.f;
        return ler(taps[j-1],taps[j],(dist-slices[j-1])/(next-slices[j-1]));
    }
};
float n3(V p){
    int a=floorf(p.x),b=floorf(p.y),c=floorf(p.z);float u=smooth(p.x-a),v=smooth(p.y-b),w=smooth(p.z-c);
    unsigned h=97u*a+10007u*b+203807u*c;
    auto lane=[&](unsigned j){return ler(ler(hash1(j),hash1(j+97),u),ler(hash1(j+10007),hash1(j+10104),u),v);};
    return ler(lane(h),lane(h+203807),w);
}
struct Steam{
    vector<Volume> cells;
    V lim;
    void prep(int f){
        using namespace gas;
        char path[200];snprintf(path,sizeof path,"out/v7/launch/steam/%03d.bin",f);
        FILE* fp=fopen(path,"rb");assert(fp);
        vector<uchar> coded(N);size_t ok=fread(coded.data(),1,N,fp);assert(ok==N);fclose(fp);
        cells.resize(N);
        lim={0,0,0};
        for(int i=0;i<N;i++)if(coded[i]>3) {
           V p=site(i);
           lim.x=max(lim.x,abs(p.x)+6.47f); lim.y=max(lim.y,abs(p.y)+6.47f); lim.z=max(lim.z,p.z+6.47f);
        }
        vector<float>d(N);
        #pragma omp parallel for schedule(static)
        for(int i=0;i<N;i++)d[i]=sq(coded[i]/209.f);
        auto sample=[&](V r){
            if(r.x<0||r.y<0||r.z<0||r.x>A-1.003f||r.y>B-1.003f||r.z>C-1.003f)return .0f;
            return gas::sample(d.data(),r);
        };
        #pragma omp parallel for schedule(dynamic,4096)
        for(int i=0;i<N;i++){
            V p=site(i);float a=d[i];
            Volume out{};
            if(a>.0003f){
               V r=voxel(p);
               float h=max(1.8f,altitude-5);
               V v=V{0,0,h}-p;float distance=length2(v);
               float ambient=0,trans=0,back=0;
               V dir=norm(v);
               for(float k=1;k<22;k+=1.6f){
                   ambient+=sample(r+Z*k);
                   trans+=sample(r+dir*k);
                   back+=sample(r+skySun*k);
               }
               float oc=expf(-ambient*.58f),through=expf(-trans*.91f),sweep=expf(-back*.69f);
               float e=ignition*(3.89f+10.81f*expf(-sq((f-19.f)/4.6f)));
               float light=e*(.023f+.971f*through)*318.f/(distance+61.f);
               V amb=V{.034,.039,.061}+V{.141,.162,.234}*oc+V{.49,.217,.14}*sweep;
               V gold=ler(V{1,.238,.039},V{1,.662,.29},expf(-.00091f*distance)*through);
               V scatter=gold*(light*(cut==15?.84f:1.f))+amb;
               float sigma=min(2.43f,a*1.73f);
               out={scatter*sigma,sigma,0};
            }
            cells[i]=out;
        }
    }
    static float length2(V a){return dot(a,a);}
    Volume march(V o,V ray,float dist,float at,float tm,Slab* slab=nullptr)const{
       using namespace gas;
       float t0=.1f,t1=dist;
       auto span=[&](float a,float b,float lo,float hi){
            float u=(lo-a)/b,v=(hi-a)/b;t0=max(t0,min(u,v));t1=min(t1,max(u,v));
       };
       span(o.x,ray.x,max(-95.f,-lim.x),min(95.f,lim.x));
       span(o.y,ray.y,max(-47.f,-lim.y),min(47.f,lim.y));
       span(o.z,ray.z,.16f,min(47.f,lim.z));
       if(t0>=t1)return {};
       float a=1,b=0;V L{};
       float step=cut==15?.523f:.63f;
       float jitter=noise(ray.x*199,ray.z*235)*.18f;
       for(float t=t0+(.5f+jitter)*step;t<t1&&a>.003f;t+=step){
           if(slab)slab->record(t-at,L,a,b);
           V p=o+ray*t,r=voxel(p);
           float l=smooth((abs(p.x)-5.8f)*.085f);
           V q{abs(p.x)-tm*10.7f,p.y+2.2f*tm,p.z-4.81f*tm};
           float pulse=sstep(.0f,.5f,tm-.36f);
           float g=(.49f+.15f*min(abs(p.x),32.f))*(.31f+.69f*l)*pulse;
           if(cut==15) g=g*1.49f+(.52f+.50f*sstep(.6f,7.f,abs(p.x)))*pulse;
           if(g>.46f){
              V a=q*(cut==15?.32f:.255f);
              V warped=V{n3(a),n3(a+V{3,8,15}),n3(a+V{7.1f,-5.2f,2.71f})};
              V pp=p+warped*(g*.99f);
              pp.z=max(.39f,pp.z);
              r=voxel(pp);
              if(r.x<0||r.y<0||r.z<0||r.x>A-1.003f||r.y>B-1.003f||r.z>C-1.003f)continue;
           }
           if(r.z<.03f)r.z=.03f;
           Volume cell=sample(cells.data(),r);
           float sigma=cell.opacity;
           if(sigma<.0006f)continue;
           // Subcell eddies advected continuously with the main outflow.

           float micro=n3(q*.73f)*.72f+n3(q*1.97f)*.34f;
           float macro=cut==15?n3(q*.46f+V{12,7,39}):.69f*n3(q*.37f+V{12,7,39});
           float mass=sigma*step*max(.086f,1+micro*.9f+.88f*macro);
           float trans=1/(1+mass*(1+.60f*mass));
           L=L+cell.color*(a*(1-trans)*(1-.39f*micro-.52f*macro)/sigma);
           if(t<at)b+=a*(1-trans);
           a*=trans;
       }
       return {L,1-a,b};
    }
} steam;
namespace deck {
constexpr int A=500,B=560,C=52,N=A*B*C;
constexpr float grid=2.12f;
V origin{-530,-351,-65};
struct Cell{
    float d=0,s=0;
    Cell operator+(Cell b)const{return {d+b.d,s+b.s};}
    Cell operator-(Cell b)const{return {d-b.d,s-b.s};}
    Cell operator*(float t)const{return {d*t,s*t};}
};
vector<Cell> field;
Cell at(V p){
    V r=(p-origin)*(1/grid);
    if(r.x<0||r.x>A-1.001f||r.y<0||r.y>B-1.001f||r.z<0||r.z>C-1.001f)return {};
    int i=int(r.x),j=int(r.y),k=int(r.z);
    auto f=field.data()+i+A*(j+B*k);
    float u=r.x-i,v=r.y-j,w=r.z-k;
    Cell a=ler(ler(f[0],f[1],u),ler(f[A],f[A+1],u),v);f+=A*B;
    Cell b=ler(ler(f[0],f[1],u),ler(f[A],f[A+1],u),v);
    return ler(a,b,w);
}
float density(V p){
    V q=p*.0105f;
    float uplift=9.f*noise(q.x*.54f,q.y*.54f);
    float z=p.z-uplift;
    if(z>33.f)return 0.f;
    if(z< -43.f)return 1.f;
    V r=q*1.72f+V{3.23f,-18.54f,8.2f};
    r.z*=1.4f;
    float rough=n3(r*2.f);
    V h=r+V{n3(q*1.83f),n3(q*2.5f),n3(q+V{86,56,24})}*.28f;
    float v=(.75f-abs(n3(h)))*.436f+.35f*n3(q*.71f)+.22f*rough+.102f*n3(h*4.36f)+.057f*n3(h*9.7f)+.026f*n3(h*18.73f);
    return sstep(-.065f,.48f,v-.244f-z*.023f);
}
void build(){
    field.resize(N);
    #pragma omp parallel for schedule(dynamic,2400)
    for(int i=0;i<N;i++){
       V p=origin+V{float(i%A),float((i/A)%B),float(i/(A*B))}*grid;
       field[i].d=density(p);
    }
    #pragma omp parallel for schedule(dynamic,1200)
    for(int i=0;i<N;i++){
       if(field[i].d<.0001f)continue;
       V p=origin+V{float(i%A),float((i/A)%B),float(i/(A*B))}*grid;
       float t=0,h=0;
       for(float k=2;k<80;k+=3.f){
          t+=at(p+skySun*k).d;
          if(k<25)h+=at(p+Z*k).d;
          if(t>14)break;
       }
       field[i].s=.033f+.12f*expf(-.26f*h)+.62f*expf(-.176f*t)+1.5f*expf(-.85f*t);
    }
}
Volume march(V o,V ray,float dist,float atZ,float sec){
    if(ray.z>=-.0001f)return {};
    float start=max(2.f,(43.f-o.z)/ray.z),end=min({1100.f,dist,(-61.f-o.z)/ray.z});
    if(start>=end)return {};
    V cum{};
    float a=1,b=0;
    float step=1.95f;
    float drift=sec*.87f;
    float f=0;
    for(float t=start;t<end&&a>.004f;t+=step){
       step=1.47f+t*.00545f;
       V real=o+ray*t;
       float radius=sq(real.x)+sq(real.y);
       float wake=expf(-radius/811.f)*sstep(-41.f,24.f,altitude);
       V p=real-X*drift-Z*(14.4f*wake);
       auto c=at(p);if(c.d<.00003f)continue;
       float q=c.d;
       if(q<.96f){
          float n=n3(p*.22f)+n3(p*.47f)*.67f+n3(p*.94f)*.36f;
          q*=max(.018f,1+1.06f*n);
          c.s*=1-.33f*n;
       }
       float light=c.s;
       float top=1-sstep(425,823,t);
       q*=top;
       float od=q*.57f*step;
       float tr=1/(1+od*(1+.5f*od));
       float below=expf(-(radius+sq(altitude-real.z-5))*.00034f);
       float punch=1-.92f*sstep(18,124,altitude);
       V amber=V{1,.32,.085}*(below*3.4f*punch);
       V l=V{.016f,.063f,.164f}+V{.39f,.57f,.99f}*min(.24f,light)+V{1,.693f,.505f}*powf(max(.0f,light),1.33f);
       l=ler(l,V{.25,.337,.495}+V{.33,.142,.091}*expf(-10.f*sq(ray.x-.237f)),sstep(267,810,t)*.49f);
       cum=cum+(l+amber)*(a*(1-tr));
       if(t<atZ)b+=a*(1-tr);
       a*=tr;
    }
    float far=1-sstep(370.f,812.f,start*1.42f);
    return {cum*far,(1-a)*far,b*far};
}
}
// Distributed radiance across seven individual nozzles, multi-scale advected
// boundary turbulence and shock cells. The far exhaust expands rather than
// tapering to a modelled point.
V exhaust(V o,V r,float at,float dist,float time){
    if(ignition<.001f||at<0||dist<at-12)return {};
    V p=o+r*at;float z=altitude+.065f-p.z;
    if(z< -8||z>207||p.z<-.71f&&cut!=17)return {};
    float radius=sqrtf(sq(p.x)+sq(p.y));
    if(radius>11+z*.26f)return {};
    float lenmix=smooth(z*.056f);
    V tangent=norm(cross(r,Z));
    float local=dot(p,tangent);
    float mx=local;
    float edge=fract(mx*.35f,(z-time*65.f)*.094f);
    float vort=fract(mx*1.53f,(z-time*111)*.28f);
    float ripple=.62f*edge+.19f*vort+.08f*fract(mx*4.1f,(z-time*88)*.72f);
    if(cut==16)ripple*=1.39f;
    float w=4.f+.090f*z+.34f*sinf(z*.49f);
    float s=(radius+ripple*(.46f+lenmix*1.38f))/w;
    float core=expf(-2.27f*sq(s)*sq(s))*sstep(-1.4f,6.8f,z);
    float hot=expf(-z*.027f)*(1+.23f*edge+.14f*vort);
    float shock=.76f+.24f*cosf(z*.77f+ripple*.61f);
    float vis=sstep(at-5.f,at+1.f,dist);
    V shell=V{1,.192f,.041f}*(hot*expf(-1.18f*s*s)*(2.9f+3.6f*shock));
    V jet=V{1,.693,.414}*(hot*core*(12.8f+3.8f*shock));
    float tail=sstep(140.f,39.f,z+ripple*11.f);
    V L=(shell+jet)*(vis*tail*sstep(2.f,8.f,z));
    if(z<17.f&&radius<11){
       for(int j=0;j<7;j++){
           V b=j==6?V{}:rot(j*pi/3)*3.2f;
           float k=dot(b,r)/max(.01f,sq(r.x)+sq(r.y));
           float h=z-r.z*k;
           if(h<-.15f||dist<at+k-1.f)continue;
           float x=abs(local-dot(b,tangent));
           float wid=.95f+.078f*h+.10f*sin(h*2.341f+ripple);
           float t=(x+.088f*ripple)/wid;
           float rr=expf(-sq(t)*1.22f);
           V col=ler(V{.48f,.68f,1.f},V{1,.535,.19},smooth(h/3.1f));
           float near=sstep(-.15f,.28f,h)*sstep(16.4f,6.2f,h);
           near*=sstep(at+k-1.f,at+k+.91f,dist)*(.68f+.35f*sstep(0,4,h));
           L=L+(col*(rr*11.f)+V{1,.235,.054}*(expf(-.66f*t*t)*2.6f))*near;
       }
    }
    if(cut==16){
        float near=sstep(27.f,3.f,z);
        L=L*ler(V{.96f,.81f,.73f},V{.63f,.61f,.72f},near);
        L=L*(.87f+.13f*cosf(z*.72f+.38f*ripple)+.096f*edge);
    }
    return L*ignition;
}
