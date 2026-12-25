// World coordinates in metres. The surface of the flood is Z=0, +X east, +Y north.
#include "optic.h"
#include <fstream>
#include <cassert>
#include <memory>
#include <numeric>
constexpr float pi=3.14159265359f,rad=pi/180;
const V Z{0,0,1},X{1,0,0},Y{0,1,0},white{1,1,1};
float len(V v){return sqrtf(dot(v,v));}
float unit(int i){return .5f+.5f*hash1(i);}
int mixid(int i,int j){return int(uint32_t(i)*48271u+uint32_t(j)*391843u);}
float hashf(int i,int j){return unit(mixid(i,j));}
float frac(float x){return x-floorf(x);}
float wave(float x){return abs(frac(x)-.5f)*2;}
float sstep(float a,float b,float x){return smooth((x-a)/(b-a));}
float gauss(float x){return expf(-x*x);}
V rot(float a){return {cosf(a),sinf(a),0};}
V azim(float a){return {sinf(a),cosf(a),0};}
mt19937 mt(7924);
float R(){return float(mt()>>8)/16777216.f;}
float rf(float x,float y){return ler(x,y,R());}
enum Mat{TEN,BRICK,GRANITE,CURTAIN,GRID,TWIST,ROOF,MECH,METAL,COPPER,DARK,CASEMENT,BASE,ROCK,CAP,TILE,TIMBER,TREE,LEAF,PIN,PIER,GLASS,LAMP,CHAIN};
struct Tri{V a,b,c,n;int mat,id;float value;};
vector<Tri> tris;
void triangle(V a,V b,V c,int m,int id=0,float v=1){
   V n=cross(b-a,c-a);if(dot(n,n)<1e-11f)return;
   tris.push_back({a,b,c,norm(n),m,id,v});
}
void quad(V a,V b,V c,V d,int m,int id=0,float v=1){triangle(a,b,c,m,id,v);triangle(a,c,d,m,id,v);}
void wall(V a,V b,float low,float high,int m,int id=0,float v=1){
   quad(a+Z*low,b+Z*low,b+Z*high,a+Z*high,m,id,v);
}
void box(V p,float a,float b,float h,float angle,int m,int id=0,float val=1,int rm=ROOF){
   V x=rot(angle)*(a*.5f),y=rot(angle+.5f*pi)*(b*.5f);
   V q[]={p-x-y,p+x-y,p+x+y,p-x+y};
   for(int i=0;i<4;i++)wall(q[i],q[(i+1)%4],0,h,m,id,val);
   V u=Z*h;quad(q[0]+u,q[1]+u,q[2]+u,q[3]+u,rm,id,val);
}
void rod(V a,V b,float r,float rt,int m,int k=6,float val=1){
   if(len(a-b)<.0001f)return;
   V d=norm(b-a),up=abs(d.z)<.9f?Z:Y,u=norm(cross(up,d)),v=cross(d,u);
   V t=u;
   for(int i=1;i<=k;i++){float z=i*2*pi/k;V n=u*cosf(z)+v*sinf(z);quad(a+t*r,a+n*r,b+n*rt,b+t*rt,m,0,val);t=n;}
}
void stick(V a,V b,float r,int mat){rod(a,b,r,r,mat,5);}
void antenna(V p,float a,int m,int n=6){
   for(int k=0;k<n;k++){
      float z=a*(.88f+.36f*k/n);V q=p+X*(rf(-.5f,.5f)*a*.33f)+Y*(rf(-.5f,.5f)*a*.33f);
      rod(q,q+Z*z,.22f,.12f,m,4);
   }
}
void tower(){
   // One World Trade Center. Eight alternating triangular faces align with
   // the square podium below and the smaller 45-degree rotated parapet.
   V o{304.5,1063,0};
   float a=-.51f;
   int id=104;
   box(o-Z*5,63,63,59,a,BASE,id);
   V L[4],U[4];
   for(int i=0;i<4;i++){
       L[i]=o+rot(a+(i+.5f)*.5f*pi)*44.4f+Z*54;
       U[i]=o+rot(a+(i+1)*.5f*pi)*32.f+Z*415;
   }
   for(int i=0;i<4;i++){
      int n=(i+1)%4;
      triangle(L[i],L[n],U[i],TWIST,7400+i,1);
      triangle(U[i],L[n],U[n],TWIST,7404+i,.965);
      rod(L[i],U[i],.52,.42,METAL);
      rod(L[n],U[i],.52,.42,METAL);
      stick(U[i],U[n],.68,METAL);
   }
   box(o+Z*413,44,44,3,a+pi*.25f,MECH);
   for(int s=0;s<4;s++) {
      float z=418+s*4.1f;
      for(int j=0;j<24;j++){
          V p=o+rot(j*pi/12)*19+Z*z,q=o+rot((j+1)*pi/12)*19+Z*z;
          stick(p,q,.48,METAL);
          if(j%2==0)stick(p-Z*4.1f,p,.42,METAL);
          if(s==0&&j%3==0)stick(p,o+Z*z,.55,METAL);
      }
   }
   rod(o+Z*414,o+Z*436,5.5,3,METAL,12);
   rod(o+Z*436,o+Z*507,2.55,1.92,METAL,16);
   rod(o+Z*507,o+Z*528,1.85,1.1,METAL,12);
   rod(o+Z*528,o+Z*540,1.5,.72,METAL,10);
   for(int j=0;j<10;j++)rod(o+Z*(452.f+j*6),o+Z*(453.f+j*6),2.95,2.85,DARK);
   for(int j=0;j<8;j++)stick(o+rot(j*pi/4)*21+Z*419,o+Z*488,.22,METAL);
}
void city(){
   ifstream file("out/v6/nyc/geometry",ios::binary);assert(file);
   int n,t,id;
   while(file.read((char*)&n,4)){
     float h;file.read((char*)&t,4);file.read((char*)&id,4);file.read((char*)&h,4);
     vector<V>p(n);for(auto&a:p)file.read((char*)&a,8);
     vector<array<int,3>>tri(t);file.read((char*)tri.data(),12*t);assert(file);
     V c{};float area=0,ax=0,dist=0;
     for(int i=0;i<n;i++){
        V a=p[i],b=p[(i+1)%n];c=c+a;area+=cross(a,b).z*.5f;
        if(len(b-a)>dist){ax=atan2f(b.y-a.y,b.x-a.x);dist=len(b-a);}
     }
     c=c*(1.f/n);float d=len(c);
     if(d<156||h<.3f)continue;
     float u=R();
     int m=(h>190&&R()<.54f)?CURTAIN:u<.25f?BRICK:u<.53f?TEN:u<.77f?GRANITE:u<.88?GRID:CURTAIN;
     if(id==1082634||id==1000021||id==1088795||id==1088797||id==1090832||id==1090192)m=CURTAIN;
     if(id==1000042||id==1000043||id==1000044||id==1000045||id==1001018)m=GRANITE;
     if(id==1085492)m=BRICK;
     float sz=sqrtf(abs(area));float tone=rf(.69,1.18);
     float cap=1;auto layer=[&](float z,float zt,float scale,int mat,float t1){
         auto P=[&](int j){return c+(p[j]-c)*scale;};
         for(int i=0;i<n;i++)wall(P(i),P((i+1)%n),z,zt,mat,id,t1*tone);
         for(auto f:tri)triangle(P(f[0])+Z*zt,P(f[1])+Z*zt,P(f[2])+Z*zt,ROOF,id,tone);
     };
     bool crown=id==1001021||id==1001007||id==1001018||id==1000830;
     if(crown){
         bool pine=id==1001007,green=id==1001021;
         float w=pine?32:green?28:39;
         float ledge=pine?175.f:green?186.f:175.f,tip=pine?278.f:green?248.f:h-15;
         layer(-2,ledge*.38f,1,GRANITE,1.08f);
         layer(ledge*.38f,ledge*.51f,.884f,GRANITE,.90f);
         layer(ledge*.51f,ledge*.86f,.712f,GRANITE,1.05f);
         int slab=pine?12:9;
         for(int j=0;j<slab;j++){
            float z=ler(ledge*.76f,tip,j/float(slab));
            float width=w*(1.10f-.66f*powf(j/float(slab),3.f));
            box(c+Z*z,width,width*.88f,(tip-ledge*.76f)/slab+1.f,ax,GRANITE,id,1.14f);
            for(int k=0;k<4;k++)for(int col=-3;col<=3;col++){
                V q=c+Z*z+rot(ax+k*pi*.5f)*(width*((k%2==0)?.50f:.44f))+rot(ax+(k+1)*pi*.5f)*(width*col*.115f);
                box(q,.47f,1.32f,(tip-ledge*.76f)/slab+1.46f,ax+k*pi*.5f,MECH,id,1.52f);
            }
         }
         if(green){
            V t=c+Z*tip,u=t+Z*28;
            for(int k=0;k<4;k++)triangle(t+rot(ax+(k+.5f)*pi*.5f)*15,t+rot(ax+(k+1.5f)*pi*.5f)*15,u,COPPER);
            stick(u,u+Z*7,.54f,METAL);
         }else if(pine){
            rod(c+Z*tip,c+Z*288,7.3f,1.8f,MECH,8);
            stick(c+Z*287,c+Z*289,.88f,METAL);
         }else{
            for(int j=0;j<3;j++)box(c+Z*(tip+4.f*j),21-4*j,20-4*j,4.4f,ax,MECH,id,1.4f);
         }
         continue;
     }
     if(m<=GRANITE&&h>75&&sz>23&&R()<.74f){
        float z=rf(.48,.78)*h,top=h*rf(.84,.958);
        layer(-2,z,1,m,1);layer(z,top,.855,m,1.04f);layer(top,h,.635,m,.98f);
        layer(top-1.6f,top,.88,MECH,.77f);layer(z-1.4f,z,1.022f,MECH,.80f);
        sz*=.64f;cap=.635f;
     }else layer(-2,h,1,m,1);
     if(h>28&&sz>18&&d<2300){
        layer(h-.68f,h+.26f,cap*1.013f,MECH,.87);
        float hh=rf(2.0f,6.2f);
        box(c+Z*h,.33f*sz,.27f*sz,hh,ax,MECH,id,.7f);
        if(h>65&&R()<.59f)antenna(c+Z*(h+hh),rf(2.8f,13),METAL,int(rf(1,6)));
        for(int i=0;i<5&&d<1450;i++){
           V q=c+rot(ax)*(rf(-.34f,.34f)*sz)+rot(ax+pi*.5f)*(rf(-.29f,.29f)*sz)+Z*h;
           box(q,rf(1.4f,4.1f),rf(2.2f,5.2f),rf(1.1f,3.4f),ax,MECH,id,rf(.4f,.9f));
        }
        if(m<=GRANITE&&R()<.53&&d<1450){
            V q=c+rot(ax)*(.28f*sz)+Z*h;
            for(int j=0;j<4;j++){
                V l=q+rot(j*pi/2)*1.6;
                stick(l,l+Z*3,.135f,DARK);
            }
            rod(q+Z*2.8,q+Z*8,2.18,2.19,TIMBER,10);
            rod(q+Z*8,q+Z*9.7,2.55,.08,DARK,12);
        }
     }
     // A broken parapet, a few empty window bays and exposed structural steel.
     if((id==1000029||id==1000045||id==1000849||id==1001004||id==1000821||id==1000042||id==1087954)){
        for(int j=0;j<31;j++){
           V q=c+rot(ax)*rf(-sz*.33f,sz*.34f)+rot(ax+pi/2)*rf(-sz*.21f,sz*.21f)+Z*h;
           rod(q,q+Z*rf(3,14)+V{rf(-4,3),rf(-3,3),0},rf(.13f,.6f),rf(.12f,.3f),DARK,4);
        }
     }
   }
   tower();
   // The opposite banks are lost in sea mist. Low distant silhouettes behind both rivers.
   for(int j=0;j<2100;j++){
      bool east=j%2;float t=rf(0,1),d=rf(0,1);
      V p=east? V{2600+1100*t+rf(-100,580),-1950+5200*d,0}:V{-1350+rf(0,2250),3570+2250*d,0};
      float maxh=20+138*gauss((d-(east?.545f:.39f))*5);
      float h=rf(12,62)+(j%6==0?rf(14,maxh):0);
      box(p-Z*2,rf(20,72),rf(19,61),h,rf(-.4f,.4f),TEN,510000+j,.63f);
   }
}
void fort(){
   V p{.4f,4.f,0};
   // Flooded brownstone battery with the outer casemates just above water.
   const int steps=28;float first=1.83f,last=first+5.18f;
   float top=3.12f;
   for(int i=0;i<steps;i++){
      float az=ler(first,last,(i+.5f)/steps),da=(last-first)/steps*.5f;
      auto P=[&](float t,float r){return p+rot(az+t*da)*r;};
      for(int j=0;j<6;j++){
         float a=-1+j/3.f,b=a+1/3.f;
         bool slot=j==2||j==3;
         float z0=slot?.44f:-2.f;
         wall(P(a,30.55),P(b,30.55),z0,top,ROCK,1);
         wall(P(a,28.15),P(b,28.15),-2,top,ROCK,1);
         if(slot){
            wall(P(a,30.1),P(b,30.1),-2,z0,CASEMENT);
            wall(P(a,30.55),P(a,30.1),-2,z0,ROCK);
            wall(P(b,30.55),P(b,30.1),-2,z0,ROCK);
         }
         wall(P(a,30.61),P(b,30.61),top-.05f,top+.13f,CAP);
         quad(P(a,30.61)+Z*(top+.13f),P(b,30.61)+Z*(top+.13f),P(b,29.7)+Z*(top+.13f),P(a,29.7)+Z*(top+.13f),CAP);
         quad(P(a,29.7)+Z*(top+.13f),P(b,29.7)+Z*(top+.13f),P(b,21.55)+Z*1.64f,P(a,21.55)+Z*1.64f,TILE);
         wall(P(a,21.55),P(b,21.55),1.46f,1.66f,TIMBER);
         if(j==0){
            stick(P(a,29.7)+Z*3.25f,P(a,21.55)+Z*1.66f,.043f,METAL);
            if(i%2==0)rod(P(a,22.1)-Z,P(a,22.1)+Z*1.78f,.34f,.34f,ROCK,10);
         }
      }
   }
   V a=p+rot(first)*30.55f,b=p+rot(last)*30.55f;
   wall(a,b,-1,top,ROCK);stick(a+Z*top,b+Z*top,.105,CAP);
   quad(a+Z*top,b+Z*top,p+(b-p)*.71f+Z*1.64f,p+(a-p)*.71f+Z*1.64f,TILE);
   for(int i:{-1,1}){
       V o=p+rot(.935f)*11+rot(.935f+pi*.5f)*float(i*9);
       rod(o-Z,o+Z*.63,4.8,4.8,ROCK,12);rod(o+Z*.63,o+Z*2.55,5.28,.24,TILE,12);
       rod(o+Z*2.5,o+Z*2.98,.30,.10,COPPER,8);
   }
   V u=p+V{-3,1,0};
   rod(u-Z,u+Z*12,.096,.053,METAL);
   stick(u+Z*12,u+V{.13,.12,.12},.012,DARK);
}
void branch(V p,V dir,float l,float thick,int level,int seed){
   V d=norm(dir),bend=V{rf(-.28,.28),rf(-.28,.28),rf(-.03,.14)},q=p+norm(d+bend)*(l*.56f),b=q+d*(l*.44f);
   float val=rf(.48,1);
   rod(p,q,thick,thick*.81f,TREE,level<2?3:5,val);
   rod(q,b,thick*.815f,thick*.59f,TREE,level<2?3:5,val);
   if(level==0){
      if(seed%4==0&&R()<.8){
          for(int k=0;k<9;k++){
            V o=b+V{rf(-1,1),rf(-1,1),rf(-.6,.6)}*.67f;V t=rot(R()*6.28f)*.64f;
            triangle(o-t,o+t,o+V{rf(-.2,.2),rf(-.2,.2),rf(.3,1.04)},LEAF,seed,rf(.55f,1));
          }
      }
      return;
   }
   int children=level==4?5:R()<.48f?3:2;
   float start=R()*pi*2;
   for(int j=0;j<children;j++){
      V next=norm(d*(j==0?1.62f:.65f)+rot(start+2.4f*j)*rf(.47f,1.23f)+Z*rf(-.32f,.57f));
      branch(ler(q,b,j==0?1.f:R()),next,rf(.52,.79)*l,thick*rf(.43,.68),level-1,seed);
   }
}
void park(){
    fort();
    for(int j=0;j<200;j++){
        float angle=rf(-.95f,2.38f);V p=rot(angle)*rf(39.f,187);
        if(p.y< -14&&p.x<74||p.x< -30&&p.y<28||p.y< -71&&p.x>123)continue;
        if(p.x>130&&p.y>69)continue;
        float h=rf(2.55f,6.25f);
        branch(p-Z*2.26f,V{rf(-.29f,.29f),rf(-.18f,.18f),1},h,h*.074f,j%4==0?4:3,j);
    }
    // The drowned waterfront edge, missing rails, remnants of park lights.
    for(int k=-9;k<=9;k++){
        float th=3.92f+.38f*k;V p=rot(th)*36.75f+Y*4.f;
        if(p.x> -9&&p.y> -31)continue;
        float h=rf(1.05f,2.46f);
        V top=p+Z*h+V{rf(-.19,.19),rf(-.18,.18),0};
        rod(p-Z,top,.092,.063,DARK);
        rod(top,top+Z*.09f,.102,.242,DARK);
        rod(top+Z*.09f,top+Z*.54f,.21,.32,GLASS);
        for(int i=0;i<6;i++){V q=rot(i*pi/3);stick(top+q*.21f+Z*.09f,top+q*.32f+Z*.54f,.021,DARK);}
        rod(top+Z*.54f,top+Z*.72f,.38,.05,DARK);
        rod(top+Z*.72f,top+Z*.82f,.06,.012,DARK);
    }
    for(int row=0;row<3;row++)for(int j=0;j<10;j++){
        V p=V{-102.f-j*5,71.f+row*6.f-j*2.12f,-1.2};
        float h=rf(1.34f,2.22f);
        rod(p,p+Z*h,.32,.285,PIER);
    }
    // Partly submerged chain link around the edge of the park.
    for(int j=0;j<34;j++){
        float a=2.82f+.079f*j, b=a+.079f;
        V u=rot(a)*45.f+Y*4.f,v=rot(b)*45.f+Y*4.f;
        float h=.7f+.41f*sinf(j*.63f),h2=.7f+.41f*sinf((j+1)*.63f);
        V a1=u+Z*h+X*(.29f*sinf(j*.86f)),b1=v+Z*h2+X*(.29f*sinf((j+1)*.86f));
        if((j>=7&&j<=12)||j==21)continue;
        rod(u-Z,a1+Z*.06f,.045,.04,METAL);stick(a1,b1,.027,METAL);
        for(int r=0;r<22;r++){
            float f=float(r)/22,df=.046f;
            V s=ler(a1,b1,f);
            stick(s,s-Z*1.32f+(b1-a1)*.24f,.0064,DARK);
            stick(s,s-Z*1.32f-(b1-a1)*.24f,.0064,DARK);
        }
    }
    for(int k=0;k<440;k++){
        V p=rot(rf(2.34,5.75))*rf(35,112)+Y*4.f;
        float size=rf(.04f,.54f);
        box(p-Z*.19f,size*3,size,.195f+size*.28f,rf(-2,2),R()<.55?TIMBER:CAP,k,R()*.8f+.13f,TIMBER);
    }
    // The last shallow line of the park. Lampposts pick out the drowned paths.
    for(int j=0;j<29;j++){
        float a=j*.102f-.44f; V u=rot(a)*(159.f+16.f*sinf(a*3))+Y*4;
        if(u.x< -50||R()<.21f)continue;
        V tip=u+Z*rf(1.1f,2.72f)+rot(a-.3f)*rf(-.28f,.43f);
        rod(u-Z,tip,.108f,.078f,DARK);
        rod(tip,tip+Z*.17f,.14f,.31f,DARK);
        rod(tip+Z*.17f,tip+Z*.8f,.27f,.36f,GLASS,6);
        for(int k=0;k<5;k++){
            V step=rot(1.257f*k);
            stick(tip+Z*.17f+step*.27f,tip+Z*.8f+step*.36f,.025f,DARK);
        }
        rod(tip+Z*.8f,tip+Z*1.07f,.413f,.028f,DARK);
    }
    // Matted flood debris against the submerged fencing. Individual bent sheets,
    // fragments of timber, splintered branches. Current piles them at the posts.
    for(int j=0;j<850;j++){
        float a=rf(2.85f,5.42f);
        if(a>3.34f&&a<3.84f)continue;
        float jam=.36f+.26f*cosf(a*21.f)+.26f*sinf(a*33.f);
        V p=rot(a)*rf(44.85f,45.4f+jam*2)+Y*4;
        p.z=rf(-.16f,.025f)+jam*.13f;
        float sz=rf(.09f,.40f);
        V d=rot(a+rf(1.15f,2.03f))*sz,e=rot(a+rf(-.40f,.40f))*sz*.46f;
        int mat=j%9==2?MECH:j%7==3?DARK:j%14==0?CAP:TIMBER;
        float val=rf(.32f,1.17f);
        if(j%4==0)rod(p-d*2,p+d*3+Z*.08f,.057f,.034f,TREE,4,val);
        else quad(p-d-e,p+d-e+Z*.101f,p+d+e+Z*rf(.0f,.17f),p-d+e,mat,0,val);
    }
    for(int j=0;j<460;j++){
        float a=rf(-.55f,2.61f);
        V c=rot(a)*rf(80.f,269.f)+Y*8;
        if(c.y<-24.f&&c.x<60.f)continue;
        int num=int(rf(2,11));
        for(int k=0;k<num;k++){
           V p=c+rot(rf(0,6.28f))*rf(0.f,4.8f)+V{rf(-3.f,3.f),rf(-.8f,.8f),0};
           float s=rf(.14f,.94f);V q=rot(rf(-1.f,.78f))*s;
           rod(p-q,p+q+Z*rf(.02f,.245f),.139f,.066f,k%5==0?MECH:TIMBER,4,rf(.43,1.08));
        }
    }

}
