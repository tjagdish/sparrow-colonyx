// Distance field around submerged structures. Small wind waves break and foam
// at the walls. Below an overhang, the occluded sky darkens the river.
struct Shoals:Screen {
   static constexpr float pitch=.75f,dx=530,dy=330;
   V project(V p){return {(p.x+dx)/pitch,(p.y+dy)/pitch,p.z+3.f};}
   Shoals():Screen(2336,2656){
      for(auto&t:tris){
         if(t.a.z>8&&t.b.z>8&&t.c.z>8)continue;
         if(t.mat!=TREE&&t.mat!=ROCK&&t.mat>TWIST)continue;
         V a=project(t.a),b=project(t.b),c=project(t.c);
         auto edge=[&](V u,V v){
            int n=int(len((u-v)*V{1,1,0})*1.2f+1);
            for(int j=0;j<n;j++){
                V p=ler(u,v,(j+.5f)/n);int x=int(p.x),y=int(p.y);
                if(x>1&&y>1&&x<w-2&&y<h-2)buf[y*w+x].id=1;
            }
         };
         edge(a,b);edge(b,c);edge(a,c);
      }
      for(auto&v:buf)v.z=v.id==1?0:500;
      for(int k=0;k<2;k++)for(int j=0;j<h*w;j++){
          int x=k?w*h-1-j:j;if(x<w||x>=w*(h-1))continue;
          int s=k?1:-1;
          buf[x].z=min({buf[x].z,min(buf[x+s].z,buf[x+s*w].z)+pitch,min(buf[x+s*w+1].z,buf[x+s*w-1].z)+1.414f*pitch});
      }
   }
   float sample(V p){
       V u=project(p);
       if(u.x<1||u.x>w-2||u.y<1||u.y>h-2)return 300;
       int id=int(u.x)+w*int(u.y);
       return ler(ler(buf[id].z,buf[id+1].z,frac(u.x)),ler(buf[id+w].z,buf[id+w+1].z,frac(u.x)),frac(u.y));
   }
};
unique_ptr<Shoals> shoals;
