// Use the exact 20-m dome and camera from the establishing take.
void slings(vector<V>&buf,int f){
    if(f<173)return;
    struct Take {V eye,r,d,front;float lens,focus,stop;};
    static vector<Take>poses;
    if(!poses.size()){
        ifstream file("out/v6/poses.txt");
        for(int k=0;k<256;k++){
            Take p;
            for(auto q:{&p.eye,&p.r,&p.d,&p.front})file>>q->x>>q->y>>q->z;
            file>>p.lens>>p.focus>>p.stop;
            poses.push_back(p);
        }
    }
    auto cam=poses[f];
    auto screen=[&](V p){
        V v=p-cam.eye;
        float a=2*cam.lens/dot(v,cam.front);
        return V{W*.5f+a*dot(v,cam.r),H*.5f+a*dot(v,cam.d),a};
    };
    float gain=smooth(sat((f-173.f)/17.f));
    auto wire=[&](V p,V q,float mm,V color,float strength){
        V a=screen(p),b=screen(q);
        float r=mm*.00025f*(a.z+b.z),dx=b.x-a.x,dy=b.y-a.y,n=dx*dx+dy*dy;
        float aa=1.04f+2.5f*(1-smooth(sat((f-180.f)/32.f)));
        int x0=max(0,int(min(a.x,b.x)-r-aa)),x1=min(W,int(max(a.x,b.x)+r+aa+1));
        int y0=max(0,int(min(a.y,b.y)-r-aa)),y1=min(H,int(max(a.y,b.y)+r+aa+1));
        for(int j=y0;j<y1;j++)for(int i=x0;i<x1;i++){
            float x=i+.5f-a.x,y=j+.5f-a.y,m=sat((x*dx+y*dy)/max(n,.0001f));
            float dist=sqrtf(sq(x-dx*m)+sq(y-dy*m));
            float z=smooth(sat((r+aa-dist)/(2*aa)))*min(1.f,r/aa+.31f);
            V&v=buf[j*W+i]; v=v+(color*min(1.f,(255-f)*.125f)-v)*(gain*strength*z);
        }
    };
    for(float x:{-3.f,3.f}){
        for(int k=0;k<5;k++){
            float y=-8.8f+k*4.8f,h=sqrtf(400-x*x-y*y)-.10f;
            wire({x,y,5.17f},{x,y,h},18,{13,18,21},.84f);
            wire({x-.007f,y,5.17f},{x-.007f,y,h},8,{170,172,167},.38f);
            wire({x,y,5.19f},{x,y,5.4f},34,{113,112,99},.91f);
            wire({x,y,5.39f},{x,y,5.45f},43,{29,30,30},.91f);
            // Broad bands on the existing suspended air tubes.
            for(int m=0;m<28;m++){
                auto hoop=[&](int i,float off){
                    float a=i*6.283185f/28;
                    return V{x+cosf(a)*.293f,y+off,4.9f+sinf(a)*.293f};
                };
                V a=hoop(m,0),b=hoop(m+1,0);
                if(dot(cam.eye-a,a-V{x,y,4.9f})<-.08f)continue;
                wire(a,b,36,{35,34,33},.83f);
                wire(hoop(m,.019f),hoop(m+1,.019f),18,{187,181,161},.56f);
            }
        }
        V flange={x,-9.241f,4.9f};
        for(int m=0;m<42;m++){
            auto ring=[&](int i,float r){float a=i*6.283185f/42;return flange+V{r*cosf(a),0,r*sinf(a)};};
            wire(ring(m,.18f),ring(m+1,.18f),17,{133,126,105},.73f);
            wire(ring(m,.164f),ring(m+1,.164f),15,{18,20,21},.84f);
        }
        for(int row=-5;row<=5;row++){
            float z=row*.029f,xw=sqrtf(.162f*.162f-z*z);
            wire(flange+V{-xw,0,z},flange+V{xw,0,z},22,{19,20,21},.91f);
            wire(flange+V{-xw,0,z+.011f},flange+V{xw,0,z+.011f},6,{154,147,122},.52f);
        }
    }
}
