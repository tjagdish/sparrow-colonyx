// Geometry retime. Work in metres in the local space of all 23 groups.
// 25.75 -> 38 over the first 38 frames; speed returns continuously to
// one at ignition. The exposure of Earth and the engine clock do not move.
float phase(float f){
  if(f>=38)return f;
  float u=sat((f-28.f)/10.f);
  return 25.75f+(7.25f/33.f)*f+(1.f-7.25f/33.f)*10.f*u*u*u*(1.f-.5f*u);
}
Lens viewAt(const vector<Lens>& poses,float t){
  int i=min(int(t),62);float dt=t-i;
  Lens a=poses[i],b=poses[i+1];
  return {ler(a.origin,b.origin,dt),norm(ler(a.right,b.right,dt)),norm(ler(a.down,b.down,dt)),norm(ler(a.fwd,b.fwd,dt)),ler(a.f,b.f,dt)};
}
Pose between(const Pose&a,const Pose&b,float u){
  Pose p{};
  for(int i=0;i<3;i++){
    V axis=norm(ler(a.row(i),b.row(i),u));
    p.m[i][0]=axis.x;p.m[i][1]=axis.y;p.m[i][2]=axis.z;
    p.m[i][3]=ler(a.m[i][3],b.m[i][3],u);
  }
  return p;
}
struct Opening {
 Mesh mesh;
 vector<Lens> camera;
 string path;
 array<unique_ptr<Key>,frames> seq;
 Picture<Exposure> stable;
 Opening(string dir,vector<Lens> c):camera(c),path(dir){assert(c.size()==frames);}
 void expose(int f,int resolution){
   const float t=phase(f);
   const Lens cam=viewAt(camera,t);
   int a=min(62,int(t)),b=a+1,lo=max(0,a-2),hi=min(63,b+2);
   for(int i=0;i<frames;i++){
      if(i<lo||i>hi){seq[i].reset();continue;}
      if(!seq[i]){
        char name[24];snprintf(name,24,"/%04d.png",i);
        seq[i]=make_unique<Key>(path+name,camera[i],mesh,i);
      }
   }
   Pose group[groups];
   for(int i=0;i<groups;i++)group[i]=between(mesh.pose[a][i],mesh.pose[b][i],t-a);
   int w=resolution,h=resolution*5/12;
   Raster target(w,h,cam,mesh,group);
   stable=Picture<Exposure>(w,h);
   const int sw=seq[a]->plate.w,sh=seq[a]->plate.h;
   long visible=0,missing=0;
   #pragma omp parallel for schedule(dynamic,8) reduction(+:visible,missing)
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
      const Sight hit=target.depth.at(x,y);
      if(hit.group<0)continue;
      visible++;
      V view=cam.fwd+(cam.right*(x+.5f-.5f*w)+cam.down*(y+.5f-.5f*h))*(1.f/(w*cam.f));
      V p=cam.origin+view*(1.f/hit.inv);
      V local=group[hit.group].local(p);
      V col{};float weights=0;
      for(int k=lo;k<=hi;k++){
         auto&q=*seq[k];
         V uv=project(camera[k],mesh.pose[k][hit.group].world(local),sw,sh);
         if(uv.x<0||uv.x>=sw-1||uv.y<0||uv.y>=sh-1)continue;
         Sight src=q.depth.at(int(uv.x+.5f),int(uv.y+.5f));
         if(src.group!=hit.group||abs(src.inv-uv.z)>.015f*uv.z)continue;
         Exposure tex=read(q.plate,uv.x,uv.y);
         if(tex.alpha<.26f)continue;
         float wt=tex.alpha*g((k-t)*.68f);
         col=col+tex.c*wt;weights+=wt*tex.alpha;
      }
      if(weights<1.e-5f){
          missing++;
          // Disoccluded area. Select the closest visible neighbour of the
          // same rigid piece. No stars, sky or transparent black in the hull.
          for(int k:{a,b}){
             V uv=project(camera[k],mesh.pose[k][hit.group].world(local),sw,sh);
             if(uv.x<3||uv.x>=sw-3||uv.y<3||uv.y>=sh-3)continue;
             int ix=int(uv.x+.5f),iy=int(uv.y+.5f);
             for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){
               auto &q=*seq[k];auto s=q.depth.at(ix+i,iy+j);
               if(s.group!=hit.group||abs(s.inv-uv.z)>.027f*uv.z)continue;
               auto pix=sample(q.plate.d[ix+i+sw*(iy+j)]);
               float wt=1.f/(1.f+i*i+j*j);
               col=col+pix.c*wt;weights+=pix.alpha*wt;
             }
          }
      }
      stable.at(x,y)={weights>1.e-5f?col*(1.f/weights):V{.091,.079,.065},1};
   }
   if(f%4==0)fprintf(stderr,"f%d source %.2f, visible %ld occluded %.3f%%\n",f,t,visible,100.*missing/max(1L,visible));
 }
 V over(float x,float y,V bg)const{
   float xx=(x+.5f)*stable.w-.5f,yy=y*stable.w+.5f*stable.h-.5f;
   Exposure p=stable.sample(xx,yy);
   {
     Exposure edges=stable.sample(xx+.67f,yy)+stable.sample(xx-.67f,yy)+stable.sample(xx,yy+.67f)+stable.sample(xx,yy-.67f);
     p=p*.60f+edges*.10f;
   }
   return bg*(1.f-p.alpha)+p.c;
 }
};
