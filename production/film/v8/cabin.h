// Relate Cycles samples to stationary surfaces in ship coordinates. The glass,
// condensation, sky and moving horizon never participate in the average.
void stabilize(Plate& plate,const vector<Lens>& poses,int frame,const string& dir){
   struct Reference{ Lens lens;unique_ptr<Plate> plate;float weight; };
   vector<Reference> near;
   for(int f=max(frame-3,0);f<=min(frame+3,63);f++){
      if(f==frame) continue;
      char fn[24];snprintf(fn,sizeof fn,"/%04d.png",f);
      if(!ifstream(dir+fn).good())continue;
      near.push_back({poses[f],make_unique<Plate>(dir+fn),.94f-.135f*abs(f-frame)});
   }
   const Lens& here=poses[frame];
   const int w=plate.w,h=plate.h;
   long long tally=0;
   double correction=0;
   #pragma omp parallel for schedule(dynamic,8) reduction(+:correction,tally)
   for(int j=0;j<h;j++) for(int i=0;i<w;i++){
      Pix4& p=plate.d[j*w+i];if(p.a!=255)continue;
      V center{float(p.r),float(p.g),float(p.b)};
      V ray=here.ray((i+.5f-.5f*w)/w,(j+.5f-.5f*h)/w);
      auto project=[&](float y){return here.origin+ray*((y-here.origin.y)/ray.y);};
      V plane=project(0),rim=project(-.088f);
      float r=hypotf(rim.x,rim.z);
      // Estimate reflective lips and fasteners with the real wall profile.
      float depth=r<.565f?-.006f:r<.63f?-.012f-.076f*ss(.565f,.63f,r):
                  r<.76f?-.088f:r<.795f?-.088f*ss(.795f,.76f,r):0.f;
      if(abs(abs(rim.x)-1.1f)<.052f)depth=-.075f;
      if(plane.x>.80f && plane.x<1.25f && plane.z<.37f)
           depth=(plane.x<1.f?-.135f:-.19f)-.20f*(.30f-plane.z);
      V a=project(depth),sum=center*1.1f;
      float weight=1.1f;
      float l=lum(center);
      // Preserve sharp, view-dependent reflections on polished tubes.
      if(l>128.f)continue;
      float tol=9.f+.026f*l;
      for(auto& neighbor:near){
         V uv=neighbor.lens.point(a);
         if(abs(uv.x)>.499f || abs(uv.y)>.207f)continue;
         auto& img=*neighbor.plate;
         int base=(int((uv.y+.5f*h/w)*w))*w+int((uv.x+.5f)*w);
         if(img.d[base].a<255)continue;
         V sample=img.over(uv.x,uv.y,V{})*255.f;
         V diff=center-sample;
         float merit=1.f-dot(diff,diff)/(3.f*tol*tol);
         if(merit<=0)continue;
         float amount=neighbor.weight*merit*merit;
         sum=sum+sample*amount;weight+=amount;
      }
      V out=sum*(1/weight);
      Pixel q=rgb(out);p.r=q.r;p.g=q.g;p.b=q.b;
      tally++;correction+=abs(l-lum(out));
   }
   if(!(frame%12))fprintf(stderr,"Cabin %d, %.2f average luma adjustment in %lld samples\n",frame,correction/max(1LL,tally),tally);
}
