// Volume between eye and the first solid. Sample the same shadow atlas as the
// facade shaders so that shafts stop and start at the real silhouette.
void scattered(Image&pic,const Screen&hit,const Cam&cam){
   int step=max(pic.w/840,1),w=pic.w/step,h=pic.h/step;
   Image grid(w,h),tmp(w,h),smoothGrid(w,h);
   #pragma omp parallel for schedule(dynamic,4)
   for(int y=0;y<h;y++)for(int x=0;x<w;x++){
      V r=cam.ray((x+.5f-.5f*w)/w,(y+.5f-.5f*h)/w);
      float end=min(1720.f,1.f/max(1e-6f,hit.buf[(y*step+step/2)*pic.w+x*step+step/2].z));
      V dir=norm(r);float angle=dot(dir-Sun,dir-Sun);
      float amt=.055f+.34f*expf(-5.75f*angle)+.35f*expf(-76.f*angle);
      float sum=0;
      for(float a=7.5f;a<end;a+=15.f){
         V p=cam.eye+r*a;
         float e=expf(-.00123f*a-.0035f*max(0.f,p.z-138.f));
         sum+=e*sm->visibility(p,-1,.45f);
      }
      float light=(sum*.0225f)*amt;
      grid.rgb[y*w+x]=V{1,.535,.227}*light;
   }
   for(int c=0;c<2;c++){
      box(c?smoothGrid.rgb:grid.rgb,tmp.rgb,w,h,2,false);
      box(tmp.rgb,smoothGrid.rgb,w,h,2,true);
   }
   #pragma omp parallel for schedule(dynamic,10)
   for(int y=0;y<pic.h;y++)for(int x=0;x<pic.w;x++){
      int j=y*pic.w+x;
      float u=(x+.5f)/step-.5f,v=(y+.5f)/step-.5f;
      float dim=.22f+.78f*sstep(.00023f,.00056f,hit.buf[j].z);
      pic.rgb[j]=pic.rgb[j]+smoothGrid.sample(u,v)*dim;
   }
}
