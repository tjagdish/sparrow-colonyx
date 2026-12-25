// Expanding water vapour driven laterally by two open flame trenches.
// Metres / seconds. Semi-Lagrangian velocity, clamped high-order density transport,
// vorticity confinement and pressure projection. Ground reflects normal velocity.
#include "field.h"
using namespace gas;
float length(V a){return sqrtf(dot(a,a));}
inline V safe(V a){
    a.x=clamp(a.x,0.f,A-1.001f);a.y=clamp(a.y,0.f,B-1.001f);a.z=clamp(a.z,0.f,C-1.001f);return a;
}
#define EACH _Pragma("omp parallel for schedule(static)") for(int i=AB+A+1;i<N-AB-A-1;i++)
static V v[N],nextV[N],om[N];static float p[N],q[N],rhs[N],d[N],keep[N],d2[N],mag[N];
static float speed[N];
int main(){
    float dt=1.f/48,scale=dt/dx;
    for(int i=0;i<N;i++){
        V a=site(i);
        float x=abs(a.x),y=a.y+(a.x<0?-.24f:.07f)*x,z=a.z;
        keep[i]=sat((96-x)/8)*sat((48-abs(a.y))/7)*sat((48-z)/6);
        speed[i]=expf(-sq((x-8)*.22f)-sq(y*.21f)-sq((z-2.9f)*.42f));
        v[i]={.5f,-.2f,0};
    }
    vector<uchar> store(N);
    for(int frame=0;frame<128;frame++){
        for(int sub=0;sub<2;sub++){
            float s=(frame-9+sub*.5f)/24.f;
            float on=smooth((s+.032f)/.19f),b=1-.6f*smooth((s-2.3f)/1.65f);
            EACH{
                V a=site(i);
                V aa=v[i+1]-v[i-1],bb=v[i+A]-v[i-A],cc=v[i+AB]-v[i-AB];
                om[i]=V{bb.z-cc.y,cc.x-aa.z,aa.y-bb.x}*.5f;
                mag[i]=length(om[i]);
            }
            EACH{
                V a=site(i);
                float g=speed[i],sw=(a.x>0?1.f:-1.f);
                V grad{mag[i+1]-mag[i-1],mag[i+A]-mag[i-A],mag[i+AB]-mag[i-AB]};
                auto m=v[i]+cross(grad,om[i])*(.145f/(.001f+length(grad)));
                if(g>.0001f){
                    float n=noise(((a.x-sw*11)-s*sw*24)*.47f,a.y*.39f+a.z*.95f);
                    float n2=noise(-a.z*.71f+s*5.7f,a.x*.62f+a.y*.52f);
                    float drive=g*(.76f+.25f*n+.24f*n2);
                    float e=.80f*on*b;
                    V jet=V{sw*(68.f+16*n2), (sw<0?-10.f:-5.f)+17*n,7.f+11.f*n+9*n2}*e;
                    m=ler(m,jet,sat(g*.78f));
                    float wet=(.023f+1.24f*on*b)*(1+.52f*n+.28f*n2);
                    d[i]=max(d[i],drive*wet);
                }
                m.z+=dt*9.6f*min(1.f,d[i]*1.9f);
                m=m*(keep[i]*.997f);
                if(i<AB*2)m.z=max(.0f,m.z);
                nextV[i]=m;
            }
            for(int i=0;i<AB;i++){nextV[i]=nextV[i+AB];nextV[i].z=0;d[i]=d[i+AB];}
            EACH{
                auto z=.5f*((nextV[i+1].x-nextV[i-1].x)+(nextV[i+A].y-nextV[i-A].y)+(nextV[i+AB].z-nextV[i-AB].z));
                rhs[i]=speed[i]*on*b*5.f-z;
            }
            for(int j=0;j<6;j++){
                EACH{q[i]=(p[i+1]+p[i-1]+p[i+A]+p[i-A]+p[i+AB]+p[i-AB]+rhs[i])*(1.f/6);}
                EACH{p[i]=(q[i+1]+q[i-1]+q[i+A]+q[i-A]+q[i+AB]+q[i-AB]+rhs[i])*(1.f/6);}
                for(int i=0;i<AB;i++)p[i]=p[i+AB];
            }
            EACH{
                nextV[i]=nextV[i]-V{p[i+1]-p[i-1],p[i+A]-p[i-A],p[i+AB]-p[i-AB]}*.5f;
            }
            EACH{
                V pos{float(i%A),float(i%AB/A),float(i/AB)};
                V a=safe(pos-nextV[i]*scale);
                v[i]=sample(nextV,a); d2[i]=sample(d,a);
            }
            EACH{
                V pos{float(i%A),float(i%AB/A),float(i/AB)};
                float r=d2[i],c=r;
                if(r>1e-5f){
                    float e=d[i]-sample(d2,safe(pos+v[i]*scale));
                    c=clamp(r+.415f*e,.31f*r,r*1.55f);
                }
                d[i]=min(1.5f,c*keep[i]*.995f);
            }
        }
        float tot=0,peak=0;
        for(int i=0;i<N;i++){
            tot+=d[i];peak=max(peak,d[i]);store[i]=to8(209*sqrtf(max(d[i],0.f)));
        }
        char path[200];sprintf(path,"out/v7/launch/steam/%03d.bin",frame);
        FILE*f=fopen(path,"wb");fwrite(store.data(),1,N,f);fclose(f);
        if(frame%8==7)fprintf(stderr,"%d mass %.0f max %.3f\n",frame,tot,peak);
    }
}
