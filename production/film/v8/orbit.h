// Intersect each camera ray with concentric atmosphere, weather and ground shells.
// Scene distances in km. Rotate local basis vectors onto the Gulf and plains.
struct Earth{
  static constexpr float R=6371.f;
  V nadir,axis,side,north,east,sub,sun; float H,alt,clock,sigma;
  bool vp;V solar;
  Earth(bool window,float frame,const Lens&cam):vp(window){
    clock=frame/63;
    H=R+(vp?1610:1900);float h=sqrtf(1-sq(R/H));
    V front=vp?Y:norm(V{.721,.693,0});
    V right=cross(front,Z);
    float k=h+(vp?.031f:-.050f);
    float roll=vp?-.105f:.178f;
    nadir=front*k+(Z*(-cosf(roll))+right*sinf(roll))*sqrtf(1-k*k);
    axis=norm(front-nadir*dot(front,nadir));side=norm(cross(axis,nadir*-1));
    float theta=(vp?14.1f:12.2f)*rad+frame*4.4e-5f,phi=(vp?-98.7f:-99.2f)*rad+frame*2e-5f;
    float heading=rad*(vp?18.f:20.f);
    sub=V{cosf(phi)*cosf(theta),sinf(phi)*cosf(theta),sinf(theta)};
    V e={-sinf(phi),cosf(phi),0};V n=cross(sub,e);
    north=n*cosf(heading)+e*sinf(heading);east=e*cosf(heading)-n*sinf(heading);
    // Stage the sunrise around the cut. The narrow blue and amber layers are
    // measured in altitude perpendicular to the tangent, not in screen pixels.
    float a=vp?.161f:-.37f;
    alt=vp?-28.f+9.f*clock:-7.f+54.f*clock;
    float b=(R+alt)/H;
    sun=nadir*sqrtf(1-b*b)+(axis*cosf(a)+side*sinf(a))*b;
    solar=cam.project(sun);
  }
  V globe(V d)const{
    return sub*(-dot(d,nadir))+north*dot(d,axis)+east*dot(d,side);
  }
  float lamp(float x,float y,float lod)const{
    int i=min(int(lod),5);
    float k=1.f/(1<<i);
    return ler(lights[i].at(x*k-.5f,y*k-.5f),lights[i+1].at(x*k*.5f-.5f,y*k*.5f-.5f),sat(lod-i))*.0039215686f;
  }
  V shoot(V d)const{
    float mu=dot(d,nadir),u=H*mu;float impact=H*sqrtf(max(0.f,1.f-mu*mu));
    float z=mu>0?impact-R:1e4f;
    float ang=len(d-sun);float sunnear=g(ang*2.9f),hot=g(ang*15.f);
    if(z>260)return sky.field(d,.14f)+V{.982,.58,.34}*(.079f*sunnear+.27f*hot)*(.49f+(vp?0:ss(-6,35,alt))*1.15f)+V{1,.83,.53}*(.20f*g(ang*22))*ss(-20,8,alt);
    float sunup=vp?0:ss(-6,35,alt);
    V c{.004,.009,.016};
    if(z>0)c=sky.field(d,.14f)*ss(-.1,62,z);
    else{
      float delta=sqrtf((R+impact)*(R-impact));
      float distance=u-delta;
      V normal=(d*distance-nadir*H)*(1.f/R);
      V geo=globe(normal);
      float lat=asinf(geo.z)/rad,lon=atan2f(geo.y,geo.x)/rad;
      float x=(lon+135)*240,y=(65-lat)*240;
      float grazing=delta/R;
      // Prefilter small lights and integrate the light escaping from each cloud bank.
      float lod=clamp(log2f(1.93f*distance/2200.f*(1.f+.17f/max(.04f,grazing))),.34f,5.92f);
      float lights0=lamp(x,y,lod),lit=lamp(x,y,min(5.99f,lod+2.9f));
      float cloudDistance=u-sqrtf((R+8+impact)*(R+8-impact));
      V high=globe((d*cloudDistance-nadir*H)*(1.f/(R+8)));
      float a=4095.5f+atan2f(high.y,high.x)*(4096/pi);
      float b=2047.5f-asinf(high.z)*(4096/pi);
      float l=fract(a*.055f,b*.055f);
      float swirl=noise(a*.187f+l,b*.187f);
      float ax=a+1.23f*l+.43f*swirl,by=b+1.4f*swirl+.21f*l;
      float q=fract(ax*1.14f,by*1.14f);
      float density=weather.at(ax,by)/255.f;
      float c2=weather.at(ax+.73f,by-.43f)/255.f;
      float fleck=(q*.08f+.029f*fract(ax*6,by*6))*ss(.05,.42,density);
      float cl=sat(density*1.13f+fleck);
      float opacity=1.f-expf(-cl*1.64f/(.55f+.69f*grazing));
      float shadow=clamp(.79f+1.5f*(density-c2)+.12f*q,.26f,1.32f);
      float twilight=expf(-9.5f*grazing)*(.3f+sunnear*.7f);
      float air=1.f-expf(-.018f/(.026f+grazing));
      V earth=V{.012,.029,.051}+V{.04,.10,.20}*air;
      V mist=V{.095,.158,.23}*(.79f+shadow*.35f);
      mist=mist+V{.19,.29,.48}*(.67f*sunnear+.28f)*expf(-4.7f*grazing);
      V cloud=ler(earth,mist,opacity*shadow*.91f);
      V amber=ler(V{1,.56,.23},V{1,.875,.666},ss(.32f,1,lights0)*.75f);
      float power=powf(lights0,1.29f)*(.95f-.81f*opacity)+lit*(.37f+.32f*opacity);
      power*=ss(.016,.27,grazing)*.83f*ss(0,200.f,min({x,y,21600.f-x,13200.f-y}));
      c=cloud+amber*power+V{.11,.155,.29}*twilight;
      c=c+V{.55,.29,.116}*(sunup*hot*.56f*expf(-grazing*7.7f))*(.6f+.65f*cl);
      c=c+V{.18,.11,.054}*(lit*.55f)*ss(.09,.32,grazing);
    }
    c=ler(c,V{.114,.170,.29}*(.35f+.65f*sunnear),ss(-14.f,0.f,z)*ss(17.f,0.f,z));
    float b=z<0?z*.43f:z;
    float h=ss(-55,0,b);
    float band=.33f+.60f*sunnear+.19f*hot;
    V atm=V{.056,.196,.48}*(g((b-34)*.031f)*band)+V{.036,.086,.21}*(g((b-57)*.017f)*(.42f+.53f*sunnear));
    atm=atm+V{.30,.51,.74}*(g((b-19)*.066f)*(.055f+.51f*sunnear));
    atm=atm+V{1.f,.36,.119}*((.094f+sunnear*.63f)*g((b-6.4f)*.091f));
    atm=atm+V{.46,.57,.43}*(g((b-85)*.073f)*(.054f+.07f*sunnear));
    atm=atm+V{.43,.23,.13}*(g((b-3)*.026f)*hot);
    c=c+atm*ss(227,135,z)*ss(-140,-6,z);
    V glow=V{.982,.58,.34}*(.079f*sunnear+.27f*hot)*(.49f+sunup*1.15f);
    V disk=V{1,.83,.53}*(2.6f*ss(.0054f,.00423f,ang)+1.26f*g(ang*116)+.58f*g(ang*44)+.20f*g(ang*22));
    c=c+glow+disk*(ss(-24,7,z)*ss(-20,8,alt));
    return c;
  }
};
