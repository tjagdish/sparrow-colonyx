// Radiance in linear light, compressed once at output. All distances in metres.
float luminosity(V a){return a.x*.245f+a.y*.68f+a.z*.075f;}
V skySun;
void dawn(){
    FILE*f=fopen("out/v6/nyc/sky/p00.jpg","rb");assert(f);
    jpeg_decompress_struct c;jpeg_error_mgr jerr;
    c.err=jpeg_std_error(&jerr);jpeg_create_decompress(&c);jpeg_stdio_src(&c,f);jpeg_read_header(&c,TRUE);
    c.out_color_space=JCS_RGB;jpeg_start_decompress(&c);sky.w=c.output_width;sky.h=c.output_height;
    sky.px.resize(sky.w*sky.h);while(c.output_scanline<c.output_height){JSAMPROW a=(uchar*)&sky.px[sky.w*c.output_scanline];jpeg_read_scanlines(&c,&a,1);}
    jpeg_finish_decompress(&c);jpeg_destroy_decompress(&c);fclose(f);
}
V morning(V ray){
    float h=ray.z,dd=dot(ray-skySun,ray-skySun);
    float azdiff=atan2f(ray.x,ray.y)-atan2f(skySun.x,skySun.y);
    float x=frac(.611f+.159154943f*azdiff)*sky.w;
    float y=clamp(.497f-.30f*abs(asinf(h)-skySun.z),.0f,.496f)*sky.h;
    if(cut==17)y=clamp(.481f-.382f*asinf(h),0.f,.497f)*sky.h;
    int i=int(x),j=int(y),k=(i+1)%sky.w;i%=sky.w;float u=frac(x),v=frac(y);
    V c=ler(ler(vec(sky.px[j*sky.w+i]),vec(sky.px[j*sky.w+k]),u),ler(vec(sky.px[(j+1)*sky.w+i]),vec(sky.px[(j+1)*sky.w+k]),u),v)*(1.f/255.f);
    if(cut==17){
       float rim=sstep(-.021f,.092f,h);
       V sc=ler(c*c*c*V{.79f,.92f,1.22f},V{.016f,.107f,.258f},sstep(.01,.45f,h)*.82f);
       sc=ler(V{.295f,.362f,.522f}+V{.5f,.289f,.103f}*expf(-18.f*sq(azdiff)),sc,rim);
       return sc*(.61f+.56f*expf(-5*dd))+V{.054f,.133f,.24f}*(.64f+.38f*expf(-h*5))+V{1,.535f,.235f}*(.71f*expf(-19*dd)+1.6f*expf(-137*dd)+8.f*expf(-1650*dd)+180.f*sstep(.000057f,.00003f,dd));
    }
    c=c*c;
    float v1=max(.0f,h);
    V sc=c*c*V{.86,.67,.61}*ler(.22f,.66f,expf(-5*v1));
    V air=V{.013,.022,.048}*(.65f+.32f*expf(-v1));
    sc=sc*(.86f-.52f*sstep(.12,.81,v1))+air;
    float hot=expf(-14.f*dd);
    return sc*V{.55f,.65f,.91f}+V{.023f,.052f,.087f}*(.37f+.71f*expf(-6.5f*v1))+V{1,.38,.102}*(.023f*expf(-v1*14)+.112f*hot+.26f*expf(-67*dd));
}
struct Atlas:Screen{
    V u,v,w,mid;float size;
    V proj(V p)const{
       p=p-mid;
       return V{dot(p,u)*size+.5f*Screen::w,dot(p,v)*size+.5f*h,dot(p,w)+2048.f};
    }
    Atlas(int n,V dir,float span,V target):Screen(n,n),w(dir),mid(target),size(n/span){
        u=norm(cross(w,Z));v=norm(cross(w,u));
        int i=0;
        for(auto&t:tris){
            if(t.mat!=LIGHT&&t.mat!=AMBER&&t.mat!=BEACON&&t.mat!=GL)put(proj(t.a),proj(t.b),proj(t.c),i);
            i++;
        }
    }
    float cast(V p,float b,int id)const{
        V q=proj(p);
        if(q.x<1||q.y<1||q.x>Screen::w-3||q.y>h-3)return 1;
        int at=int(q.x)+int(q.y)*Screen::w;
        auto check=[&](int i){return buf[i].id==id?1.f:sstep(-.02f,.13f,q.z+b-buf[i].z);};
        return ler(ler(check(at),check(at+1),frac(q.x)),ler(check(at+Screen::w),check(at+Screen::w+1),frac(q.x)),frac(q.y));
    }
};
const V keydir=norm(V{-.73,-.70,.39});
unique_ptr<Atlas> side,key;
V warm{1,.49,.205},sunlight{1,.52,.232};
float emissive(float x){return expf(-x*3);}
V clouds(V p) { return V{.14f,.17f,.23f};}
V light(V p,V ray,int id,float pixel){
    auto &t=tris[id];
    V n=t.n;if(dot(n,ray)>0)n=n*(-1);
    int m=t.mat;
    if(m==TOP||m==BEACON)return V{14,.24,.033}*(.38f+.62f*sstep(.04f,.6f,sinf(seconds*4+t.b.x*.57f)));
    if(m==LIGHT||m==GL)return arc*((m==LIGHT?9.6f:6.7f)*t.value);
    if(m==PORT)return V{2.6f,2.18f,1.43f}*(.65f+.5f*noise(p.x,p.y));
    if(m==AMBER)return V{1,.49,.182}*(5.5f*t.value);
    float sp=.13f,rgh=.34f,amb=1;
    V albedo;
    bool mainShip=(m<=PORT&&t.id==0);
    if(m<=PORT){
        V a=p-active(t.id);
        float z=a.z;
        if(m==BODY||m==SKIRT||m==BAND){
            float r=sqrtf(sq(a.x)+sq(a.y));
            float u=atan2f(a.x,-a.y)*5.5f;
            V tn=norm(V{a.x,a.y,0});V nn=tn*sqrtf(max(0.f,1-n.z*n.z))+Z*n.z;
            if(abs(n.z)<.995f)n=nn;
            float thin=.013f+pixel;
            float x=(u+17.27876f)*.752313f,y=z*.443f;
            float gapX=.665f*(1-wave(x)),gapY=1.13f*(1-wave(y));
            float panel=hashf(int(floorf(x))+40*t.id,int(floorf(y)));
            float girth=sstep(.039f+pixel,.0f,gapY);
            float joint=sstep(.021f+pixel,0.f,min(gapX,gapY));
            float seams=sstep(.5f,.01f,pixel)*sstep(.14f,.0f,min(gapX,gapY));
            float grime=fract(u*2.f,z*.115f);
            float stip=fract(u*11,z*4.1f);
            float br=1+.077f*grime+.042f*stip-.086f*(1-panel)-.18f*seams-(.56f*joint+.17f*girth)*(.031f/(thin+.016f));
            br*=.79f+.21f*sstep(6.74f,8.21f,z);
            br*=1-.22f*gauss((z-7.22f)*3.4f)-.096f*gauss((z-14.5f)*4)-.13f*gauss((z-24.4f)*4);
            float roll=.009f*noise(u*1.5f,4+.33f*z)+.014f*noise(u*5,4+z*.57f);
            n=norm(n+cross(n,Z)*(roll+.013f*grime)+Z*(.007f*noise(u*8,z*9)));
            albedo=whitepaint*(.82f*br);
            float tx=greeble.sample(u/17.27876f+.115f*t.id,z*.040f,pixel*.064f);
            float gun=scuffed.sample(u*.17f,z*.175f,pixel*.14f);
            albedo=albedo*(.21f+tx*1.01f+.28f*gun);
            rgh=.27f-.057f*grime+.11f*(1-tx);sp=.27f;
            if(m==SKIRT){
                float s=sstep(.21f,.01f,pixel);
                float tile=sstep(.45f,.52f,abs(frac(z*2.4f)-.5f))+sstep(.45f,.52f,abs(frac(u*2.45f)-.5f));
                albedo=steel*(br*.29f*(1-.5f*s*tile));sp=.34;rgh=.37;
            }
            if(m==BAND)albedo=steel*(.45f*br);
            if(z>=45.16f)albedo=metal*(.47f*br);
        }else if(m==TAG){
            albedo=V{.074,.085,.095};rgh=.57f;sp=.05f;
        }else if(m==FIN){
            albedo=steel*.244f;sp=.135f;rgh=.61f;
        }else if(m==BELL){
            albedo=V{.14,.126,.113}*(1+.22f*noise(p.x*6,p.y));sp=.59f;rgh=.31;
        }else{albedo=metal*.45f;sp=.184f;rgh=.29f;}
    }else if(m==GANT||m==DIA||m==PAINT){
       albedo=V{.53,.155,.057}*(1+.27f*noise(p.x+p.y,p.z*.25f));sp=.15;
    }else if(m==PIPE||m==RIM){albedo=metal*.56f;sp=.61f;rgh=.24;}
    else if(m==GUARD||m==GOLD)albedo=V{.925,.54,.175};
    else if(m==SOOT){albedo=V{.027,.021,.02};sp=.0f;}
    else if(m==CABLE||m==RUBBER){albedo=V{.051,.05,.05};sp=.074f;}
    else if(m==TANK){albedo=metal*.8f;}
    else if(m==CONCRETE)albedo=whitepaint*.38f;
    else if(m==BUILD||m==WALL){
       albedo=steel*.56f;
       if(abs(n.z)<.43f){
           float xf=dot(p,cross(Z,n))*.302f,yf=p.z*.35f;
           float l=hashf(floorf(xf),floorf(yf)+int(t.a.x));
           if(l>.92f&&wave(xf)<.42f&&wave(yf)<.26f)return (l>.96f?arc:warm)*.96f;
       }
    }else{albedo=steel*.65f;if(m==VENT||m==MOUNT)albedo=albedo*.52f;}
    albedo=albedo*t.value;
    if(m>=GANT||m==SKIRT||m==BELL||m==FIN||m==RCS||m==JET||m==DOOR){
        V d=p;
        if(m<=PORT)d=d-active(t.id);
        float u=(d.x+d.y*.54f)*.35f,v=(d.z+d.y*.5f)*.31f;
        float oil=scuffed.sample(u,v,pixel*.31f);
        float pat=greeble.sample(u*.52f,v*.48f,pixel*.21f);
        albedo=albedo*(.028f+1.73f*oil+.36f*pat);
        rgh*=.42f+.63f*oil+.33f*pat;
        sp*=.81f+.48f*pat;
    }
    float ndv=max(.0f,-dot(n,ray));
    auto direct=[&](V dir,float vis,V col){
        float d=dot(n,dir);if(d<=.002f||vis<=.001f)return V{};
        float l=dot(dir-ray,dir-ray);
        float h=dot(n,dir-ray);
        float alpha=rgh*rgh;
        float spec=sq(alpha/(.01f+(1+(alpha*alpha-1)*h*h/max(l,.0001f))))*sp*.12f;
        float fres=.85f+2.1f*sq(sq(1-ndv));
        return (albedo+white*min(4.f,spec*fres))*col*(d*vis);
    };
    V ref=reflect(ray,n);
    float env=.21f+.79f*sstep(-.6,.83,n.z);
    V diffuse=albedo*(ler(V{.027,.024,.023},V{.102,.145,.223},env));
    V spec=V{.074,.116,.2}*((sp*.72f+.19f*sq(1-ndv))*sstep(-.52f,.39f,ref.z));
    V lightV=diffuse*.54f+spec*.35f;
    float sunV=side?side->cast(p+n*.082f,.122f,id):1.f;
    float keyV=key?key->cast(p+n*.10f,.136f,id):1.f;
    float nearP=expf(-.0052f*max(0.f,len(p)-60));
    if(cut==17){
        lightV=lightV*1.73f+direct(skySun,sunV,sunlight*5.92f);
        float edge=sstep(.32f,.87f,dot(n,skySun))+.46f*(1-ndv)*(1-ndv);
        lightV=lightV+V{1,.59f,.367f}*(edge*(1-ndv))*max(.0f,dot(n,skySun)+.49f);
        lightV=lightV+albedo*V{.044,.062,.11}*sstep(-.36,.71,-n.x);
    }else{
        float cone=.36f+.64f*powf(.5+.5f*sinf(p.z*.222+1.4f+sin(p.x*.22f)),2.f);
        lightV=lightV+direct(skySun,sunV,warm*1.83f)+direct(keydir,keyV,arc*(cone*nearP*.71f));
        if(m<=PORT){
            V patch=p-active(t.id);
            float sn=gauss((patch.z-29.8f)*.238f)*sstep(.2f,.93f,-n.y);
            lightV=lightV+albedo*V{.78,.80,.88}*(sn*.28f*max(0.f,1-.75f*up));
        }
    }
    if(cut!=17){
        V left=norm(V{-13,-14,12}-p);
        V sc=direct(left,1,V{1,.61,.36}*(47.f/(8.f+sq(len(V{-12,-14,8}-p)))));
        lightV=lightV+sc;
        if(m<=PORT){
            V loc=p-active(t.id); float noV=max(0.f,-dot(n,ray));
            float bay=clamp(1.07f-.97f*abs(loc.z-22.f)/39.f,.24f,1.f);
            float ring=gauss((loc.z-6.92f)*4.1f)+gauss((loc.z-14.55f)*3.f)+gauss((loc.z-24.3f)*4.1f);
            float cloud=.83f+.12f*sin(loc.z*.52f)+.09f*noise(loc.x*.54f,loc.z*.63f);
            lightV=lightV*(bay*cloud*(1-.42f*ring));
            V streak=V{.46f,.59f,.86f}*(.38f*gauss((n.x+.69f)/.085f)+.19f*gauss((n.x+.56f)/.21f));
            float strip=expf(-sq((loc.z-24.f)*.063f))*sstep(.0f,.65f,-n.y);
            lightV=lightV+streak*strip+V{1,.44f,.145f}*(sq(1-noV)*sstep(.14f,.78f,n.x)*.56f);
        }
    }
    if(ignition>.002f){
        V v=V{0,0,altitude-3.76f}-p;
        float r=dot(v,v);
        float k=ignition*(cut==17?.41f:.68f);
        if(mainShip){
            k*=1-.85f*sstep(0,18.f,p.z-altitude);
            if(m==SOOT)return V{1,.6,.3}*(k*11);
        }
        lightV=lightV+direct(norm(v),1,V{1,.38,.12}*(k*850/(r+42)));
        lightV=lightV+(albedo+white*.075f)*V{1,.327,.092}*(k*177.f/(r+61));
    }
    lightV=lightV*(.142f+.858f*sstep(-.36f,3.25f,p.z));
    return lightV;
}
V fog(V col,float dist,V ray){
    if(cut==17)return col;
    V nearColor=V{.047f,.069f,.105f}+V{.19,.066,.021}*expf(-3.2f*dot(ray-skySun,ray-skySun));
    float low=expf(-sq(ray.z*9));
    float fog=1-expf(-.00073f*dist-.0000038f*sq(max(0.f,dist-136)));
    float b=sstep(162,412,dist);
    float sh=expf(-.0035f*max(0.f,dist-111));
    float horizon=expf(-.031f*max(0.f,dist*ray.z));
    nearColor=ler(nearColor,V{.175f,.151f,.159f}+V{.14f,.066f,.021f}*expf(-4.f*dot(ray-skySun,ray-skySun)),b*.77f);
    return ler(col,nearColor,sat(fog*.77f+low*.44f*b));
}
