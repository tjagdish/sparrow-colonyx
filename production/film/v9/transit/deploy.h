// S19 sees the Eagle from the side while all twenty hinged segments
// unfold. Rasterize the Blender mesh in every view to distinguish the
// foreground pods, the moving spokes and the changing radiator planes.
struct Pose {
 float m[3][4];
 V row(int i)const{return {m[i][0],m[i][1],m[i][2]};}
 V translation()const{return {m[0][3],m[1][3],m[2][3]};}
 V world(V local)const{
   return V{dot(row(0),local),dot(row(1),local),dot(row(2),local)}+translation();
 }
 V local(V world)const{
   V q=world-translation();
   return row(0)*q.x+row(1)*q.y+row(2)*q.z;
 }
};
struct Face{V p,q,r;};
struct Sight{float inv=0;int group=-1;};
constexpr int groups=23,frames=64;
struct Mesh{
 Pose pose[frames][groups];
 array<vector<Face>,groups> faces;
 Mesh(){
   static_assert(sizeof(Face)==36&&sizeof(Pose)==48);
   FILE* f=fopen("out/v9/transit/eagle.bin","rb");assert(f);
   assert(fread(pose,sizeof(Pose),frames*groups,f)==frames*groups);
   for(auto& group:faces){
     int count;assert(fread(&count,4,1,f)==1);
     assert(count>0 && count<200000);group.resize(count);
     assert(fread(group.data(),sizeof(Face),count,f)==count);
   }
   assert(fgetc(f)==EOF);fclose(f);
 }
};
V project(const Lens& cam,V pos,int w,int h){
 V d=pos-cam.origin;
 float z=1.f/dot(cam.fwd,d),s=cam.f*w*z;
 return V{dot(d,cam.right)*s+.5f*w-.5f,dot(d,cam.down)*s+.5f*h-.5f,z};
}
struct Key {
 Plate plate;
 Picture<Sight> depth;
 Key(string name,const Lens& cam,const Mesh& mesh,int frame):
   plate(name),depth(plate.w,plate.h){
   const int w=plate.w,h=plate.h;
   for(int id=0;id<groups;id++){
     const auto& pose=mesh.pose[frame][id];
     for(const Face& tri:mesh.faces[id]){
       V a=project(cam,pose.world(tri.p),w,h);
       V b=project(cam,pose.world(tri.q),w,h);
       V c=project(cam,pose.world(tri.r),w,h);
       int x0=max(0,int(ceilf(min({a.x,b.x,c.x})))),x1=min(w-1,int(floorf(max({a.x,b.x,c.x}))));
       int y0=max(0,int(ceilf(min({a.y,b.y,c.y})))),y1=min(h-1,int(floorf(max({a.y,b.y,c.y}))));
       if(x0>x1||y0>y1)continue;
       V u=b-a,v=c-a;
       float area=u.x*v.y-u.y*v.x;
       if(abs(area)<1.e-7f)continue;
       float invArea=1.f/area;
       for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
          float t=((i-a.x)*v.y-(j-a.y)*v.x)*invArea;
          float s=((j-a.y)*u.x-(i-a.x)*u.y)*invArea;
          if(min(t,s)<0||s+t>1.f)continue;
          float z=a.z+t*u.z+s*v.z;
          auto& hit=depth.at(i,j);
          if(z>hit.inv)hit={z,id};
       }
     }
   }
 }
};
struct Deployment {
 Mesh mesh;
 vector<Lens> camera;
 string path;
 array<unique_ptr<Key>,frames> sequence;
 Picture<Exposure> stable;
 Deployment(string dir,vector<Lens> c):camera(c),path(dir){assert(c.size()==frames);}
 void expose(int frame){
   int radius=3;
   for(int i=0;i<frames;i++){
      if(abs(frame-i)>radius){sequence[i].reset();continue;}
      if(!sequence[i]){
        char n[24];snprintf(n,24,"/%04d.png",i);
        sequence[i]=make_unique<Key>(path+n,camera[i],mesh,i);
      }
   }
   auto& current=*sequence[frame];
   const auto& lens=camera[frame];
   int w=current.plate.w,h=current.plate.h;
   stable=Picture<Exposure>(w,h);
   int opaque=0,matched=0;
   #pragma omp parallel for schedule(dynamic,6) reduction(+:opaque,matched)
   for(int j=0;j<h;j++)for(int i=0;i<w;i++){
      Exposure orig=sample(current.plate.d[i+j*w]);
      if(orig.alpha==0)continue;
      stable.at(i,j)=orig;
      if(orig.alpha>.96f)opaque++;
      auto hit=current.depth.at(i,j);
      if(hit.group<0)continue;
      if(orig.alpha>.96f)matched++;
      V view=lens.fwd+(lens.right*(i+.5f-.5f*w)+lens.down*(j+.5f-.5f*h))*(1.f/(w*lens.f));
      V pos=lens.origin+view*(1.f/hit.inv);
      V loc=mesh.pose[frame][hit.group].local(pos);
      Exposure sum=orig;
      float den=1.f;
      for(int f=max(0,frame-radius);f<=min(frames-1,frame+radius);f++){
         if(f==frame)continue;
         auto& neighbor=*sequence[f];
         V pt=mesh.pose[f][hit.group].world(loc);
         V p=project(camera[f],pt,w,h);
         if(p.x<0||p.x>=w-1||p.y<0||p.y>=h-1)continue;
         Sight prev=neighbor.depth.at(int(p.x+.5f),int(p.y+.5f));
         // Never mix a crossing spoke or an eclipsed piece of the ring
         // into another body, even when their RGB values are identical.
         if(prev.group!=hit.group || abs(prev.inv-p.z)>p.z*.013f)continue;
         Exposure tap=read(neighbor.plate,p.x,p.y);
         V delta=tap.c-orig.c;
         float aa=1-ss(.055f,.235f,abs(tap.alpha-orig.alpha));
         float reject=dot(delta,delta);
         float gain=hit.group==1||hit.group==2?10.f:19.f;
         float decay[]={0,.95f,.61f,.28f};
         float weight=decay[abs(frame-f)]*aa/(1.f+gain*reject);
         sum=sum+tap*weight;
         den+=weight;
      }
      stable.at(i,j)=sum*(1.f/den);
   }
   if(!(frame%8))fprintf(stderr,"S19 %d geometry registered %.3f%% of opaque pixels\n",frame,100.f*matched/opaque);
   assert(opaque>0&&matched>opaque*.94f);
 }
 V over(float x,float y,V bg)const{
   Exposure p=stable.sample((x+.5f)*stable.w-.5f,y*stable.w+.5f*stable.h-.5f);
   return bg*(1.f-p.alpha)+p.c;
 }
};
