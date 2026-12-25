// Moist predawn air. Analytic light extinction around flood lamps in screen
// space is evaluated at the projected fixture, with depth tests at each source.
struct Halo{float x,y,r;V c;};
vector<Halo> haloes;
template<class ScreenType>void beacons(Cam cam,const ScreenType&g){
    haloes.clear();
    if(cut==17)return;
    auto add=[&](V p,V c,float radius){
        V s=cam.proj(p);
        if(s.z<0||abs(s.x)>.61f||abs(s.y)>.3f)return;
        int u=int((.5f+s.x)*g.w),v=int(s.y*g.w+g.h*.5f);
        if(u>0&&u<g.w&&v>0&&v<g.h){
            if(g.buf[v*g.w+u].z>0&&1.f/g.buf[v*g.w+u].z<1.f/s.z-1.88f&&cam.eye.y> -72)return;
        }
        if(cut==16){
            V ray=norm(p-cam.eye);
            float t=-(cam.eye.x*ray.x+cam.eye.y*ray.y)/(sq(ray.x)+sq(ray.y));
            auto fog=steam.march(cam.eye,ray,len(p-cam.eye),t,seconds);
            c=c*(1.f-fog.opacity*.985f);
        }
        haloes.push_back({s.x,s.y,cam.focal*radius*s.z,c});
    };
    for(float s:{-1.f,1.f}){
        add({s*32,-32,24.68f},arc*1.02f,1.57f);
        add({s*19,9,13.37f},arc*.67f,.74f);
        add({s*62,-21,21.67f},arc*1.1f,1.18f);
    }
    for(int i=-1;i<=1;i++){
        V p=center(i);
        add(p+V{12.5,3,63.1},V{2.17f,.05f,.021f},.41f);
        for(int j=0;j<5;j++)add(p+V{16.1f,-.6f,6.4f+j*9.2f},V{.75f,.73f,.68f},.34f);
    }
}
void scatter(Area<V>&pic){
    for(auto h0:haloes){
        float cx=w*(.5f+h0.x),cy=w*h0.y+.5f*h,r=w*h0.r;
        int A=max(0,int(cx-r*23)),B=min(w,int(cx+r*23));
        int C=max(0,int(cy-r*8)),D=min(h,int(cy+r*8));
        for(int y=C;y<D;y++)for(int x=A;x<B;x++){
            float u=(x-cx)/r,v=(y-cy)/r;
            float d=sq(u)+sq(v);
            float g=.68f*expf(-d*1.68f)+.34f*expf(-d*.24f)+.094f*expf(-d*.061f);
            float strip=.066f*expf(-sq(u*.067f)-sq(v*4.5f));
            pic(x,y)=pic(x,y)+h0.c*g+h0.c*V{.41,.67,.99}*strip;
        }
    }
}
V vaportrail(V c,V o,V r,float d,float tm){
    if(cut==17)return c;
    float t=-o.y/r.y;
    float a=0;V mist{};
    if(cut==13||cut==16)for(int k:{-1,0,1}){
        if(k==0&&cut==16)continue;
        V base=center(k);float range=t+(base.y-3.85f)/r.y;
        if(d+1.28f<range)continue;
        V p=o+r*range-base;
        float v=(36.1f-p.z);float x=-p.x-3.68f;
        if(x<-.8f||x>28.f||v< -3||v>27.f)continue;
        float t0=tm+23.7f*k;
        float outward=(x-.47f*v+1.45f*noise(.25f*x+.28f*v,t0*.61f));
        float u=x-t0*3.1f,w=v-t0*2.33f;
        float f=fract(u*.41f,w*.49f+.39f*t0)+.36f*fract(2.13f*u,1.38f*w);
        float spread=1.06f+.39f*x;
        float depth=gauss((v-.41f*x-.048f*sq(x)+.64f*f)/spread);
        float factor=.47f*expf(-x*.114f)*sstep(-.15,1.15,x)*sstep(17,8,x)*sstep(-1.13,1.22,f)*depth;
        c=ler(c,V{.56,.64,.75}+V{.43,.175,.058}*smooth(x*.16f),factor);
    }
    if(cut==13&&t>0&&d>.8f*t){
        V p=o+r*t;
        float q=fract(p.x*.128f-.45f*tm,p.z*.33f+.166f*tm);
        float drift=.32f*expf(-sq((p.z-1.48f)*.225f))*sstep(-.81f,.91f,q+.12f);
        c=ler(c,V{.19f,.22f,.285f},drift);
    }
    return c;
}

// Entrained coolant. Initial droplets originate just under the front lip
// of the ring. Use ballistic launch vectors, damp horizontal velocity and
// integrate a 165 degree exposure in the same camera and depth field.
void spray(Area<V>&pic,const Cam&cm,const Screen&screen){
    if(cut!=15||seconds<.425f||getenv("DRY"))return;
    auto r=[](int i,int k){return .5f+.5f*hash1(21317u*i+803u*k+73);};
    for(int i=0;i<3540;i++){
        int cluster=i/9;
        float born=.415f+powf(r(cluster,22),1.45f)*2.10f+.072f*r(i,18);
        float age=seconds-born;
        if(age<.0f||age>1.7f)continue;
        float a=pi*(1.1f+.79f*r(cluster,31))+.085f*r(i,2);
        V u=rot(a),v=cross(Z,u);
        float phase=sstep(.42f,.70f,born);
        V base=u*(8.19f+.36f*r(i,13))+Z*(.62f+1.12f*r(i,7));
        float c=.68f+.62f*r(i,3);
        V horizontal=(u*(7.7f+13.6f*r(cluster,36))+v*(11.3f*(r(cluster,33)-.5f)+r(i,22)*4.f))*c;
        float dz=2.f+8.f*r(cluster,30)+3.5f*(r(i,9)-.5f);
        auto point=[&](float age){
            float t=1-expf(-age*1.54f);
            return base+horizontal*(t/1.54f)+Z*(dz*(1-expf(-age*.71f))/.71f-4.9f*age*age);
        };
        V p=point(age);V s=cm.proj(p);
        if(p.z<.02f||s.z<.015f||s.z>.109f||abs(s.x)>.51f||abs(s.y)>.225f)continue;
        V a0=cm.proj(point(age-.0096f)),a1=cm.proj(point(age+.0096f));
        float radius=max(.57f,w*cm.focal*s.z*ler(.0018f,.0132f,powf(r(i,6),3.f)));
        float path=hypot(a0.x-a1.x,a0.y-a1.y)*w;
        int steps=clamp(int(path*1.13f+1.f),2,107);
        float fade=sstep(.0f,.065f,age)*sstep(1.68f,.47f,age)*sstep(.01f,.66f,p.z);
        float density=fade*(.47f+.43f*phase)*(.7f+.6f*r(i,3))*(.43f+.57f*ignition);
        float speck=powf(.5f+.5f*cosf(i*7.3f+age*8.f),6.f);
        V ref=V{1,.64f,.366f}*(.36f+.73f*speck)+arc*.073f;
        float amp=density*min(1.f,1.68f*radius/(1+path))*.64f*min(1.f,path/steps);
        for(int k=0;k<steps;k++){
            V d=ler(a0,a1,(k+.5f)/steps);
            float x=w*(.5f+d.x),y=h*.5f+w*d.y;
            if(x<6||x>w-6||y<6||y>h-6)continue;
            if(screen.buf[int(x*screen.w/w)+screen.w*int(y*screen.h/h)].z>d.z+.0015f)continue;
            for(int iy=int(y-radius);iy<=y+radius;iy++)for(int ix=int(x-radius);ix<=x+radius;ix++){
                float m=sstep(radius+.5f,radius-.37f,hypotf(ix+.5f-x,iy+.5f-y));
                auto& q=pic(ix,iy);
                q=ler(q,ref,amp*m);
            }
        }
    }
}
