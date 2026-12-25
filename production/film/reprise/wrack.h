// Driftwood and loose timbers on the Battery. Retain the depth buffer and the
// precise shutter path. Integrate the near pieces over part of the exposure.
void wrack(Pixels &im,const Cam&cam,const Screen&buf,int f){
    mt19937 rng(2584);
    auto u=[&](){return (rng()>>8)/16777216.f;};
    float t=f/24.f;
    Cam before(f-.23f),after(f+.23f);
    auto lens=[](V a){return V{W*(.5f+a.x)-.5f,H*.5f+W*a.y-.5f,a.z};};
    for(int n=0;n<180;n++){
        float a=-465+960*u(),b=-130+430*u();
        V base=Across*a+Along*b;
        float sweep=u()*pi,span=6+35*u();
        for(int m=0;m<10;m++){
            float phase=u()*6.28f,L=.46f+sq(u())*4.8f,R=(.065f+.33f*u())*min(1.f,L);
            float angle=sweep+1.3f*(u()-.5f)+.13f*sinf(phase+t*1.3f);
            V p=base+Across*((u()-.5f)*span-.61f*t)+Along*((u()-.5f)*span*.38f-.17f*t);
            float salt=u(),kh=u();
            p.z=R*.47f+.032f*sinf(t*2.8f+phase);
            V c=lens(cam.proj(p));
            if(c.z<=0||c.z>.017f||c.x<-80||c.y<0||c.x>W+80||c.y>H+80)continue;
            V g=lens(cam.proj(p+rot(angle)*(L*.5f)))-c;
            float length=max(.5f,hypotf(g.x,g.y));
            float fat=W*cam.focal*R*c.z*.91f;
            float w=max(.72f,fat);
            float alpha=sstep(.017f,.007f,c.z)*sstep(.00043f,.0013f,c.z)*min(1.f,fat/.77f);
            if(alpha<.01f)continue;
            V drift=lens(after.proj(p))-lens(before.proj(p));
            V nrm={-g.y/length,g.x/length,0};
            if(nrm.y<0)nrm=nrm*(-1);
            float across=abs(dot(drift,nrm))*.32f;
            alpha*=w/(w+across);w+=across;
            float extent=1.5f+w*2;
            V br=ler(V{30,28,31},V{177,135,95},sq(salt)*.67f);
            float glint=solar(p)*(.12f+.88f*kh);
            for(int y=max(0,int(c.y-abs(g.y)-extent));y<min(H,int(c.y+abs(g.y)+extent+1));y++)
            for(int x=max(0,int(c.x-abs(g.x)-extent));x<min(W,int(c.x+abs(g.x)+extent+1));x++){
                int i=y*W+x;
                if(buf.buf[i].z>=c.z)continue;
                V rel=V{float(x)-c.x,float(y)-c.y,0};
                float dx=abs(dot(rel,g))/length,dy=dot(rel,nrm);
                float fall=sstep(length+.87f,max(0.f,length-.85f),dx);
                float mask=sstep(w+.72f,max(0.f,w-.72f),abs(dy))*fall;
                V v=vec(im[i]);
                V edge=V{.99,.8,.62}*((31+glint*98)*sstep(.04f,-.66f,dy/w));
                v=ler(v,v*.69f,alpha*fall*gauss((dy-.94f*w)/w));
                im[i]=rgb(ler(v,br+edge,mask*alpha*.88f));
            }
        }
    }
}
