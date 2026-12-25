// S17. Integrate cloud, wake and projected plume in a single coordinate frame.
// Positions are in metres. All values are scene-linear until the v7 optics pass.
namespace ascent {
// Preserve every original ring of C-14's lathed body. Between the rings on
// the taper, use chord-length Hermite interpolation to remove hard facets
// from the silhouette. The axial section and the lower skirt stay straight.
void hull() {
    int found=0;
    for(auto &part:mesh)if(part.id==0 && part.mat==BODY) {
        ++found;
        const int count=9,steps=8,segments=192;
        assert(part.verts.size()==count*96);
        V ring[count+1];
        for(int i=0;i<count;i++) {
            ring[i]=part.verts[i*96];
            assert(abs(ring[i].y)<1.e-5f);
        }
        ring[count]=V{-1.2f,0,46.2f};
        part.verts.clear();part.index.clear();
        auto add=[&](V point) {
            int offset=int(part.verts.size());
            for(int j=0;j<segments;j++) {
                part.verts.push_back(rot(j*(2*pi/segments))*point.x+Z*point.z);
                if(offset>0){
                    int a=offset+j,b=offset+(j+1)%segments;
                    part.index.push_back({a-segments,b-segments,b});
                    part.index.push_back({a-segments,b,a});
                }
            }
        };
        for(int i=0;i<count;i++) {
            add(ring[i]);
            if(i<2||i==count-1)continue;
            V delta=ring[i+1]-ring[i];
            float distance=len(delta);
            V tangent=norm(norm(ring[i]-ring[i-1])+norm(delta))*distance;
            V next=norm(norm(delta)+norm(ring[i+2]-ring[i+1]))*distance;
            for(int j=1;j<steps;j++){
                float u=float(j)/steps;
                add(ler(ring[i],ring[i+1],smooth(u))+tangent*(u*sq(1-u))-next*(sq(u)*(1-u)));
            }
        }
        int top=int(part.verts.size())-segments;
        for(int j=1;j<segments-1;j++){
            part.index.push_back({0,j+1,j});
            part.index.push_back({top,top+j,top+j+1});
        }
    }
    assert(found==1);
}

V highSky(V o,V r) {
    V source=morning(r);
    float sep=dot(r-skySun,r-skySun);
    // Rayleigh sky falls away towards the zenith. Keep warmth and the full
    // solar source near the sun; the frame darkens naturally with camera pitch.
    float above=sstep(.025f,.79f,r.z);
    float clear=sstep(.001f,.074f,sep);
    V transmission=ler(white,V{.174f,.238f,.365f},above);
    transmission=transmission*ler(white,V{.72f,.828f,.947f},sstep(.001f,.32f,r.z));
    V sky=source*ler(white,transmission,clear);
    if(r.z<.014f){
        float range=-o.z/min(-.001f,r.z);
        V p=o+r*range;
        float haze=expf(-18.f*sq(atan2f(r.x,r.y)-.237f));
        V air=V{.204f,.299f,.475f}+V{.85f,.394f,.149f}*haze;
        float roll=fract(p.x*.009f,p.y*.009f)*.144f+fract(p.x*.026f,p.y*.024f)*.068f;
        V banks=(V{.188f,.274f,.45f}+V{.34f,.18f,.065f}*haze)*(1.f+roll);
        sky=ler(sky,ler(air,banks,sstep(2900.f,770.f,range)),sstep(.014f,-.105f,r.z));
    }
    return sky;
}

// Illuminate the natural roughness in the v7 volumetric density field with a
// low, warm sun, cool skylight and light scattered from below by seven engines.
void integrate(Slab &slab,float &motionDepth,V eye,V r,float axis) {
    motionDepth=0;
    if(r.z>=-.0001f) {slab.finish({});return;}
    float start=max(2.f,(43.f-eye.z)/r.z);
    float end=min(820.f,(-61.f-eye.z)/r.z);
    if(start>=end) {slab.finish({});return;}
    float drift=seconds*.87f;
    float emergence=sstep(-49.f,-3.f,altitude);
    float spread=sstep(-36.f,68.f,altitude);
    float flame=1-.93f*sstep(17,121,altitude);
    float haze=expf(-10.f*sq(r.x-.237f));
    float fade=1-sstep(370.f,812.f,start*1.42f);
    V air=V{.219f,.329f,.488f}+V{.39f,.162f,.078f}*haze;
    float a=1,b=0,step=1.f;
    V total{};
    for(float t=start;t<end && a>.00055f;t+=step){
        float delta=t-axis;
        V world=eye+r*t;
        float radius=sq(world.x)+sq(world.y);
        // Continuous changes to the spatial sampling rate keep the edges of
        // the wake steady. Resolve the vapour next to the silhouette finely.
        float close=sstep(3600.f,270.f,radius);
        step=ler(1.02f+t*.00355f,.53f,close);
        slab.record(delta,total,a,b);
        V p=world-X*drift;
        float wake=expf(-radius/1090.f)*emergence;
        float eddy=0;
        if(radius<8192.f) {
            V q=p*.102f-Z*(seconds*.655f);
            eddy=n3(q)+.51f*n3(q*2.19f)+.22f*n3(q*4.77f);
            // A raised, broken lip rolls outward; the hot gas clears a channel.
            float lip=expf(-sq((sqrtf(radius)-13.f-6.f*spread)*.107f));
            p.z-=wake*(6.1f+5.4f*eddy+lip*8.1f);
            p.x+=wake*(eddy*2.1f);
        }
        // Wind shears the top of the bank into nested rolls. Sample both
        // density and cached incident light at the same displaced site.
        V patch=p*.082f;
        float fold=n3(patch)+.51f*n3(patch*2.09f)+.248f*n3(patch*4.674f);
        p.z+=2.27f*fold;
        auto c=deck::at(p);
        if(c.d<.00003f)continue;
        float density=c.d;
        float micro=0;
        if(density<.995f){
            V q=p*.193f;
            micro=n3(q)+.58f*n3(q*2.33f)+.29f*n3(q*4.23f);
            density*=max(.032f,1+1.13f*micro);
        }
        float tunnel=expf(-radius/169.f)*emergence;
        density*=(1-.816f*tunnel)*fade*(1-sstep(420,818,t));
        float od=density*.459f*step;
        float tr=expf(-od);
        float mass=a*(1-tr);
        float light=max(.001f,c.s*(1-.358f*micro-.112f*fold));
        float lightTop=min(.257f,light);
        V cool=V{.009f,.024f,.062f}+V{.261f,.48f,.925f}*lightTop;
        V sun=V{1.05f,.794f,.549f}*powf(light,1.57f);
        V sky=ler(cool+sun,air,.59f*sstep(215,801,t));
        // Broad secondary scattering and the small, bright contact zone
        // have different falloffs. The contact pool follows the exhaust axis.
        float toBell=altitude-world.z;
        float near=expf(-(radius+sq(toBell-12.f))*.00063f);
        float pool=expf(-(radius*.00034f+sq(toBell-7.f)*.00032f));
        float hot=expf(-radius*.00295f)*sstep(-12.f,18.f,toBell)*sstep(111,39,toBell);
        V bounce=V{1.f,.337f,.072f}*(1.31f*pool+1.36f*near)+V{1.f,.51f,.181f}*(1.63f*hot);
        V lightCloud=sky+bounce*(flame*(1+.146f*eddy-.12f*micro));
        total=total+lightCloud*mass;
        // The plume is a luminous volume. Each wafer of cloud screens the
        // fraction of the light-emitting column deeper than this sample.
        float halfRange=10.7f+.213f*clamp(toBell,0.f,55.f);
        b+=mass*sstep(halfRange,-halfRange,delta+step*.5f);
        motionDepth+=mass*t;
        a*=tr;
    }
    slab.finish({total,1-a,b});
}

V skin(V p,V r,int id,float pixel) {
    V painted=light(p,r,id,pixel);
    auto &piece=tris[id];
    if(piece.mat==PORT){
        // The glass is seated behind a satin bevel. Its warm reflected light
        // falls off at grazing angles instead of drawing luminous square edges.
        float k=roundf(atan2f(p.y,p.x)*6.f/pi);
        V axis=rot(k*pi/6.f);
        float x=abs(dot(p,cross(Z,axis)));
        float y=abs(p.z-altitude-36.8f);
        float q=hypotf(max(0.f,x-.122f),max(0.f,y-.134f));
        float glass=sstep(.104f,.055f,q);
        float view=sstep(.036f,.694f,-dot(r,axis));
        float roll=1.f-y*.93f-x*.71f;
        V gasket=V{.062f,.085f,.126f}+V{.41f,.32f,.213f}*gauss((q-.084f)/.027f);
        return ler(gasket,painted*(roll*(.56f+.22f*view)),glass);
    }
    if(piece.mat!=BODY && piece.mat!=SKIRT && piece.mat!=BAND)return painted;
    V normal=piece.n;
    if(dot(normal,r)>0)normal=normal*(-1.f);
    float rim=sq(sq(1-sat(-dot(normal,r))));
    float sunward=sat(.43f+1.4f*dot(normal,skySun));
    float cloudshine=.28f+.72f*sstep(225,37,altitude);
    V lightWrap=V{.095f,.146f,.249f}+(V{1,.576f,.219f}*(sunward*.67f));
    float upright=atan2f(p.x,-p.y);
    float side=dot(normal,skySun);
    float sheen=(.64f+.36f*fract(9.f*upright,.113f*(p.z-altitude)))*gauss((side+.19f)*5.9f);
    V reflected=V{.197f,.139f,.081f}*(sheen*cloudshine);
    return painted+reflected+lightWrap*rim+V{.061f,.078f,.098f}*(cloudshine*.28f);
}
} // namespace ascent

void shot(Area<V>&target,Area<V>&vel,Cam cm){
    int sa=getenv("SS")?atoi(getenv("SS")):2;
    int factor=getenv("VF")?atoi(getenv("VF")):3;
    int kw=w*sa,kh=h*sa;
    assert(sa==1||sa==2);
    Screen screen(kw,kh);screen.render(cm);mark("raster");
    Area<Slab> clouds(w/factor,h/factor);
    Area<float> depths(w/factor,h/factor);
    #pragma omp parallel for schedule(dynamic,2)
    for(int y=0;y<clouds.rows;y++)for(int x=0;x<clouds.width;x++){
        V r=ray(cm,x,y,clouds.width,clouds.rows);
        ascent::integrate(clouds(x,y),depths(x,y),cm.eye,r,plane(cm.eye,r));
    }
    mark("clouds");
    Cam prev=lens(frameid-.23f),next=lens(frameid+.23f);
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
       V c{},speed{};
       float dx=(x+.5f)*clouds.width/w-.5f,dy=(y+.5f)*clouds.rows/h-.5f;
       int sub=sa*sa;
       if(sub>1){
           int off=x*sa+y*sa*kw; int id0=screen.buf[off].id;
           if(screen.buf[off+1].id==id0&&screen.buf[off+kw].id==id0&&screen.buf[off+kw+1].id==id0)sub=1;
       }
       for(int si=0;si<sub;si++){
          int ix=x*sa+si%sa,iy=y*sa+si/sa;
          V r=sub==1?ray(cm,x,y,w,h):ray(cm,ix,iy,kw,kh);
          auto hit=screen.buf[ix+kw*iy];
          float d=reach(hit,cm,r);
          V p=cm.eye+r*d;
          float at=plane(cm.eye,r);
          Volume layer=gather(clouds,dx,dy,d-at);
          V q=hit.id<0?ascent::highSky(cm.eye,r):ascent::skin(p,r,hit.id,d/(w*cm.focal));
          V plume=exhaust(cm.eye,r,at,d,seconds);
          // Leave separation between the seven streams until they blend.
          float stage=altitude-(cm.eye.z+r.z*at);
          plume=plume*ler(V{.667f,.571f,.516f},V{.807f,.778f,.726f},sstep(2,23,stage));
          float link=sat(layer.link);
          V direct=plume*(1-link);
          c=c+(q*(1-layer.opacity)+layer.color+direct);
          if(si==0){
              V column=cm.eye+r*at;
              V object=(hit.id>=0)?p:column;
              V motor=(next.proj(object+Z*(height(frameid+.23f)-altitude))-prev.proj(object+Z*(height(frameid-.23f)-altitude)))*w;
              V remote=(next.proj(p)-prev.proj(p))*(.236f*w);
              V mist=cm.eye+r*(depths.get(dx,dy)/max(.0001f,layer.opacity));
              if(layer.opacity>.0001f) {
                 V haze=(next.proj(mist)-prev.proj(mist))*w;
                 remote=ler(remote,haze,layer.opacity);
              }
              V objectMotion=ler(motor,remote,layer.opacity);
              // Extend hull velocity a little beyond the silhouette so the
              // finite shutter covers moving edges on both sides of the hull.
              float extent=column.z-altitude;
              float around=sstep(10.f,5.96f,hypotf(column.x,column.y))*sstep(-4,1,extent)*sstep(50,46.4f,extent);
              V background=ler(remote,motor,sstep(.14f,3.9f,luminosity(direct)));
              speed=hit.id>=0?objectMotion:ler(background,objectMotion,around);
          }
       }
       target(x,y)=c*(1.f/sub);
       vel(x,y)=speed;
    }
    mark("surfaces");
}
