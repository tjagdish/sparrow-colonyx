// Base mesh is evaluated by the Blender pad scene, in original metre coordinates.
enum Material{BODY,SKIRT,BAND,FIN,BELL,RACE,CLIP,RCS,JET,DOOR,STEP,TAG,PORT,GANT,DIA,GL,TOP,MAST,ARM,MOUNT,
  POST=32,PAINT,LIGHT,PIPE,CABLE,GRATE,PLATE,AMBER,GUARD,GOLD,BEACON,RUBBER,VENT,CONCRETE,TANK,WALL,BUILD,SOOT,RIM};
struct Mesh{int mat,id;vector<V> verts;vector<array<int,3>> index;};
vector<Mesh> mesh;
int cut,frameid;float tt,seconds,altitude,ignition,up,weight;
const V metal{.61,.7,.78},steel{.31,.36,.4},whitepaint{.96,.93,.86},sodium{1,.4,.11},arc{.65,.79,1};
V center(int i){return V{46.f*i,30.f*abs(i),0};}
V active(int i){return center(i)+Z*(i==0?altitude:2.4f);}
void geometry(){
    ifstream m("out/v7/launch/mesh.bin",ios::binary);assert(m);
    int n,b;Mesh a;
    while(m.read((char*)&n,4)){
        m.read((char*)&b,4);m.read((char*)&a.mat,4);m.read((char*)&a.id,4);
        a.verts.resize(n);a.index.resize(b);m.read((char*)a.verts.data(),n*12);m.read((char*)a.index.data(),b*12);
        assert(m);mesh.push_back(a);
    }
}
void block(V p,float a,float b,float h,float angle,int m,float v=1){
    box(p,a,b,h,angle,m,0,v,m);
    V x=rot(angle)*(a*.5f),y=rot(angle+.5f*pi)*(b*.5f);
    quad(p+x-y,p-x-y,p-x+y,p+x+y,m,0,v*.47f);
}
void railing(V a,V b,float radius=.028f,int m=GUARD){
    int c=max(1,int(len(a-b)/1.05f+.5f));
    for(int j=0;j<=c;j++){V p=ler(a,b,float(j)/c);stick(p,p+Z*1.05f,radius,m);}
    for(float z:{.43f,1.05f})stick(a+Z*z,b+Z*z,radius,m);
    stick(a+Z*.08f,b+Z*.08f,.064f,PIPE);
}
void line(V a,V b,float sag,float radius,int mat){
    V f=a;
    for(int j=1;j<=9;j++){
        float u=j/9.f;V p=ler(a,b,u)-Z*(sag*4*u*(1-u));
        stick(f,p,radius,mat);f=p;
    }
}
void truss(V a,V b,float wid,float h,int col){
    V side=norm(cross(Z,b-a))*(wid*.5f);
    int n=max(2,int(len(a-b)/h+.5f));
    for(float s:{-1.f,1.f}){
        V p=a+side*s,q=b+side*s;
        for(float z:{.0f,h})stick(p+Z*z,q+Z*z,.099f,col);
        for(int j=0;j<n;j++){
            V u=ler(p,q,j*1.f/n),v=ler(p,q,(j+1.f)/n);
            stick(u,u+Z*h,.057f,col);
            stick(u+Z*((j%2)*h),v+Z*(((j+1)%2)*h),.072f,col);
        }
        railing(p+Z*h,q+Z*h);
        stick(p+Z*(h*.32f)-side*(s*.4f),q+Z*(h*.32f)-side*(s*.4f),.15f,PIPE);
    }
    stick(a+Z*h,b+Z*h,.24f,GRATE);
}
void tower_detail(V origin,int k){
    V p=origin+V{12.5,3,0};
    for(int i=0;i<12;i++){
        float z=4.14f+4.6f*i;
        V a=p+V{-3.75f,-4.02f,z},b=a+X*7.5f,c=p+V{-3.75f,3.72f,z};
        block(p+Z*(z-.27f),7.7,8,.27,0,GRATE);
        railing(a,b);railing(a,c);railing(b,c+X*7.5f);
        V s=a+V{.67f,1,0},t=b+V{-.67f,1,0};
        if(i%2)swap(s,t);
        for(int j=0;j<18;j++){
            V q=ler(s,t,j/18.f)+Z*(4.6f*j/18.f);
            block(q,.47,1.55,.1,0,GRATE);
            if(j%4==0)stick(q-Y*.7f,q-Y*.7f+Z*.91f,.04f,GOLD);
        }
        for(float y:{.7f,-.7f})stick(s+Y*y+Z*.9f,t+Y*y+Z*5.5f,.045f,GUARD);
        for(float x:{.8f,4.9f}){
            V u=a+X*x+Y*1.f+Z*3.86f;
            block(u,1.7f,.26f,.21f,0,PIPE);
            block(u-Y*.136f+Z*.04f,1.55,.08,.095,0,i%3==0?AMBER:LIGHT,rf(.44f,1.65f));
        }
        if(i%2==0)block(c+X*5.1f-Y*2.f,2.8f,2.75f,2.22f,0,PLATE);
    }
    // Highest service landing, seen in close view when the camera tilts up.
    if(cut==16){
        V a=p+V{-3.75f,-4.02f,59.26f};
        block(a+V{3.76f,3.81f,-.24f},7.8,7.82,.24,0,GRATE);
        railing(a,a+X*7.5f); railing(a,a+Y*7.68f);
        railing(a+X*7.5f,a+X*7.5f+Y*7.68f);
        for(int j=0;j<4;j++){
            V b=a+V{.29f+float(j%2)*6.96f,.38f+float(j/2)*6.82f,0};
            stick(b-Z*.24f,b-Z*4.91f,.22f,POST);
            block(b-Z*.32f,.83,.81,.11,0,PLATE);
        }
        block(a+V{5.26f,4.91f,0},2.6,2.2,1.74,0,PLATE);
        block(a+V{5.26f,3.76f,1.54f},1.05,.13,.11,0,AMBER,.61f);
    }
    for(int j=0;j<11;j++){
        V a=p+X*(3.8f+(.5f*(j%2)))+Y*(-2.75f+.61f*j);
        float h=rf(38,58),r=rf(.09f,.34f);
        rod(a,a+Z*h,r,r,PIPE,8,rf(.3f,1.1f));
        for(float z=.62;z<h;z+=2.30f)rod(a+Z*z,a+Z*(z+.13f),r+.06f,r+.06f,POST);
    }
    for(int j=0;j<8;j++){
        V a=p+Y*(-4.18f)+X*(.89f+j*.253f);
        stick(a,a+Z*54.f,.064f,j%3?CABLE:PIPE);
    }
    for(float h:{20.f,36.f,48.f}){
        float f=(k==0&&cut!=13?1.f:smooth((tt-.31f)*1.68f))*(h<40?1.f:.35f);
        V o=p+V{-2.2f,-3,h};
        V l=o+rot(pi-f*1.26f)*(h<40?4.58f:6.3f);
        truss(o,l,1.7f,1.8f,PAINT);
        stick(o+Z*6.8f,l+Z*1.9f,.067f,PIPE);
        line(o+Z*2,l+Z*.6f,2.f,.125f,CABLE);
        block(l,1.24,1.16,1.77,0,PLATE);
        block(l-Y*.6f+Z*1.5f,.74,.17,.12,0,AMBER,.8);
    }
    for(int i=-1;i<=1;i++){
        V q=p+X*(i*2.f)+Y*2.f+Z*58;
        float h=6.8f-abs(i)*2.1f;
        rod(q,q+Z*h,.17,.065,PIPE,6);
        stick(q+Z*h,q-X*(i*2.f)+Z*3,.045f,PIPE);
    }
    // Deluge pipe feed, segmented launch table, flame trench supports and shielding.
    for(int i=0;i<36;i++){
        float phi=i*2*pi/36.f; V d=rot(phi),e=rot(phi+pi*.5f);
        V q=origin+d*8.f+Z*2.24f;
        if(abs(d.x)<.94f){
            block(q-Z*1.90f,1.4,1.14,.44f,phi,POST);
            stick(q-Z*2.15f+e*.6f,q-e*.6f,.17f,POST);
            stick(q-Z*2.15f-e*.6f,q+e*.6f,.17f,POST);
        }
        block(q-Z*.16f,.9f,1.39f,.33f,phi,PLATE,rf(.53f,1.f));
        V t=origin+d*6.11f+Z*2.35f;
        if(i%3==0){
           block(t,.94f,1.1f,1.f,phi,POST);
           V h=t+d*.17f+Z*1.1f;
           stick(h,t-d*1.55f+Z*.64f,.17f,GUARD);
           stick(h-e*.53f,h+e*.53f,.082f,PIPE);
        }
        if(i%2==0)block(q+d*.5f-Z*.1f,.11,.37,.13f,phi,i%4?AMBER:LIGHT);
        V prev=origin+rot(phi+2*pi/36.f)*8.58f;
        for(float z:{.65f,.98f,1.92f})stick(origin+d*8.58f+Z*z,prev+Z*z,.10,PIPE);
        for(float y:{-.43f,.43f}){
            V s=q+e*y;stick(s,s+Z*.16,.064f,GUARD);
        }
    }
    for(int i=-1;i<=1;i++){
        V a=origin+V{3.6f+i*.50f,-7.4f,1.72f};
        V b=origin+V{9.f+i*.50f,-11.5f,1.f};
        V c=origin+V{22.f,-11.5f+i*.50f,1.f};
        stick(a,b,.173,PIPE);stick(b,c,.173,PIPE);
        stick(c,c+Y*15,.17,PIPE);
    }
    for(int j=0;j<11;j++){
        V b=origin+V{8.9f+j*1.26f,-11.5f,0};
        block(b,.23f,2.1,1.11,0,POST);
    }
}
void fittings(V p,int k){
    // Narrow ribs, riveted fairings, ring stiffeners, cabling bundles and cooling pipes.
    for(float i:{-1.f,1.f}){
        V a=p+V{i*.89f,-5.58f,28.79f};
        stick(a,a+Z*2.76f,.055f,PIPE);
        for(float z:{.07f,2.77f}){
           V b=a+Z*z;
           stick(b,b-X*(.85f*i),.053f,PIPE);
           block(b,.154,.18,.19,0,POST);
        }
        for(int j=0;j<5;j++){
           V q=a+Z*(j*.48f+.27f);
           block(q,.14f,.19f,.075f,0,j%2?GOLD:POST);
        }
        block(a-X*(.34f*i)+Z*1.54f,.28,.21,.63,0,VENT);
        block(a-X*(.34f*i)+Z*2.72f,.18,.19,.078,0,AMBER,.64f);
    }
    for(int j=0;j<28;j++){
        float a=j*pi/14;V d=rot(a),e=cross(Z,d);
        V b=p+d*5.51f;
        for(float z:{7.15f,14.3f,24.f,33.05f}){
            V q=b+Z*z;
            block(q,.15,.17,.43f,a,PLATE,.66);
        }
        for(int r:{0,1,2}){
            V q=b+Z*(2.66f+r*1.55f)+d*.07f;
            stick(q,q+Z*1.45,.034f,VENT);
        }
        if(j%7==3){
            for(int i=0;i<4;i++){
                V q=b+e*(i*.147f)+d*.12f+Z*6.91f;
                rod(q,q+Z*26.f,.052f,.052f,PIPE,7,.77);
                for(int f=1;f<18;f+=2)block(q+Z*(f*1.32f),.28,.19,.072,a,POST);
            }
        }
    }
    for(int j=0;j<7;j++){
        V c=p+(j==6?V{}:rot(j*pi/3)*3.2f);
        for(int z=0;z<7;z++){
            float h=.21f+z*.28f,r=1.17f-h*.343f;
            rod(c+Z*h,c+Z*(h+.06f),r+.062f,r+.056f,RIM,32,.65);
        }
        for(int i=0;i<10;i++){
           V a=rot(i*pi*.2f);
           stick(c+a*1.17f+Z*.16f,c+a*.47f+Z*2.41f,.033f,RIM);
           stick(c+a*.55f+Z*2.15f,c+a*1.11f+Z*3.19f,.08f,PIPE);
        }
        rod(c+Z*.22f,c+Z*.23f,1.076f,.0f,SOOT,40);
    }
}
void flood(V a,float angle,float h,float scale=1){
    V d=rot(angle),e=cross(Z,d),b=a+Z*h;
    rod(a,b,.15f*scale,.09f*scale,PIPE,7);
    block(b-d*.21f,1.25f*scale,2.72f*scale,.17f,angle,GRATE);
    for(int i=-1;i<=1;i++)for(int j=0;j<2;j++){
        V q=b+(e*(i*.72f)+Z*(j*.58f+.19f))*scale;
        block(q,.52f*scale,.65f*scale,.53f*scale,angle,POST);
        if(cosf(angle)<.75f)block(q+d*(.275f*scale)+Z*.05f,.055f,.54f*scale,.37f*scale,angle,LIGHT,rf(1.3,3.2));
        else block(q+d*(.27f*scale),.055,.54f*scale,.37f*scale,angle,LIGHT,rf(.2,.5));
    }
}
void environment(){
   for(int i=0;i<415;i++){
       float a=rf(-1.44,1.44); V b=azim(a)*rf(490,2100);
       float h=rf(4,24)*(R()>.96?4.f:1.f);
       float w=rf(12,53);
       block(b,w,w*.78f,h,-a,BUILD,rf(.26,.92));
       if(R()>.47){
            float l=rf(.5f,1.92f)*h;
            V p=b+Z*h;stick(p,p+Z*l,.48,PIPE);stick(p+Z*l,p+Z*(l+1.8f),.89,BEACON);
       }
   }
   for(int i=0;i<42;i++){
       V a=azim(rf(-1.95,1.95))*rf(115,410);
       float h=rf(3.8f,11.f);
       float ang=rf(-1,1),w=rf(12,53);
       if(R()>.38){
          block(a,w,rf(6,18),h,ang,WALL,rf(.25f,.94f));
          for(int j=0;j<7;j++){
              V q=a+rot(ang)*rf(-w*.44f,w*.44f)+Z*h;
              block(q,rf(.9f,2),1,rf(.9,2),ang,PLATE);
              if(R()>.63f)block(q+Z*1.96f,.3,.3,.35f,0,AMBER,1.23);
          }
       }
       else {
          for(int j=0;j<4;j++){
              V q=a+rot(ang)*j*9.7f;
              rod(q,q+Z*h,4,4,TANK,32);rod(q+Z*h,q+Z*(h+1.3f),4,.32f,TANK,32);
              for(int m=0;m<4;m++)rod(q+Z*(m*h*.25f),q+Z*(m*h*.25f+.21f),4.1f,4.1f,PIPE,24);
          }
       }
       flood(a,4.31f,rf(10,22));
   }
   for(int s:{1,-1}){
       for(int j=0;j<3;j++){
           V a=V{float(s*(66+8*j)),-11.f+72*j,0};float h=rf(70,123);
           for(int i=0;i<3;i++){
              V b=a+rot(i*2*pi/3)*1.2f;
              stick(b,b+Z*h,.18,POST);
              for(float z=2;z<h-3.f;z+=3.f){
                 stick(b+Z*z,a+rot((i+1)*2*pi/3)*1.2f+Z*(z+3),.055,PIPE);
              }
           }
           V top=a+Z*h;stick(top,top+Z*7,.18f,PIPE);stick(top+Z*7,top+Z*7.63f,.34f,BEACON);
           line(top,a+X*(s*41.f)+Y*31,5,.055f,CABLE);
           line(top,a+X*(s*25.f)-Y*63,4,.045f,CABLE);
       }
       flood({s*32.f,-32,0},-1.6,24,1.1);
       flood({s*19.f,9,0},-1.86,13.f,.63);
       flood({s*62.f,-21.f,0},-2.6,21.f);
       for(int j=0;j<12;j++){
           V a=V{float(s*(22+3.94*j)),-21,0};
           block(a,1.88f,.85f,.9f,0,CONCRETE);
           if(j%2==0)block(a+Z*.92f,.16,.16,.19,0,AMBER,.72f);
           for(int m=0;m<4;m++)stick(a+Y*(.44f+m*.24f)+Z*.61f,a+X*(s*4)+Y*(.44f+m*.24f)+Z*.61f,.11,PIPE);
       }
   }
}
void set(){
   tris.clear(); mt.seed(932);
   for(auto &t:mesh){
       if(t.mat==ARM)continue;
       if(cut==17&&(t.mat>PORT||t.id!=0))continue;
       V shift=t.mat<=PORT?active(t.id):center(t.id);
       for(auto f:t.index){
            V v=t.verts[f[0]];
            if(t.mat==STEP&&v.z>25.72f)continue;
            triangle(v+shift,t.verts[f[1]]+shift,t.verts[f[2]]+shift,t.mat,t.id);
       }
   }
   for(int i=-1;i<=1;i++){
       if(cut==17&&i!=0)continue;
       fittings(active(i),i);
       if(cut!=17)tower_detail(center(i),i);
   }
   if(cut!=17)environment();
}
