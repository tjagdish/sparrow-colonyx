#include "grade.h"
// Follow the lower-right lettering as the camera rises. A broad raking
// reflection is strongest on the pale cut edges, not on the sand or shadow.
void promise(Pixels&im,int f){
    float n=f-26.f;
    float gain=sstep(21,68,n)*sstep(124,95,n);
    if(gain<.0001f)return;
    SkyFill diffuse(im);
    float t=clamp(n/100.f,0.f,1.f);
    float cx=.859f-.388f*t+.157f*t*t+.071f*(sstep(35,92,n)-.54f);
    float cy=1.005f-.788f*t+.418f*t*t;
    #pragma omp parallel for
    for(int y=H/2;y<H;y++)for(int x=W/3;x<W;x++){
        float u=x/float(W),v=y/float(H);
        float align=v-cy+(u-cx)*.16f;
        float spot=expf(-sq((u-cx)/.181f)-sq(align/.103f))*sstep(.47f,.55f,v);
        if(spot<.001f)continue;
        auto&p=im[y*W+x];V q=vec(p);float l=Y709(q);
        float ridge=sstep(14,58,l-Y709(diffuse.at(x,y)))*sstep(78,144,l);
        float light=gain*spot*(4.3f+43.f*ridge)*sstep(255,181,max(q.x,q.y));
        p=rgb(q+V{1.f,.93f,.78f}*light);
    }
}
int main(int argc,char**argv){
 if(argc<5)return 2;
 string shot=argv[1];int first=atoi(argv[2]),last=atoi(argv[3]),offset=atoi(argv[4]);
 ifstream table("out/v10/art/lines");Reveal c;vector<Reveal>titles;int m;
 while(table>>c.a>>c.end>>c.top>>c.size>>c.kind>>c.rise>>c.fade>>c.width>>m){
  c.beats.resize(m);for(auto&p:c.beats)table>>p.first>>p.second;
  titles.push_back(c);
 }
 if(titles.empty())return 4;
 Pixels im(W*H);
 for(int F=first;F<=last;F++){
    int f=F+offset;
    if(shot=="S14"&&F>=1144)fill(im.begin(),im.end(),Pixel{});
    else if(shot=="S13"){
       char path[128];snprintf(path,sizeof path,"out/v10/clean/pad13_%03d.png",f);
       Frame img(path);if(img.w!=W||img.h!=H)return 7;swap(img.px,im);
    }else if(shot=="S14"||shot=="S12"){
       char path[128];snprintf(path,sizeof path,"out/v5/render/%s/%04d.png",shot.c_str(),f);
       Frame img(path);scale(im,img.px.data(),img.w,img.h);
       if(shot=="S14"){
           finish(im,shot,60);family(im,f);promise(im,f);
           if(F>=1126)for(auto&p:im)p=rgb(vec(p)*smooth((1144.f-F)/18.f));
       }else{finish(im,shot,f);tracks(im,f);}
    }else if(shot=="S06"){
       if(f<64){
           if(fread(im.data(),3,im.size(),stdin)!=im.size())return 8;
           if(f>=56)for(auto&p:im)p=rgb(vec(p)*((63.f-f)/8));
       }else fill(im.begin(),im.end(),Pixel{});
    }else if(shot=="S03"||shot=="SH"||shot=="MW"||shot=="SP"){
       char path[128];snprintf(path,sizeof path,"out/v10/clean/%s/%04d.rgb",shot.c_str(),shot=="MW" ? 31-f:f);
       Pixels src(1920*800);
       ifstream file(path,ios::binary);if(!file.read((char*)src.data(),src.size()*3))return 5;
       if(shot=="MW"||shot=="SP"){
           // One resample from camera colour. Place each light at (.453, .734).
           // The downward tilt finds the lantern. The flock continues forwards.
           int left=shot=="MW"?124:37,top=shot=="MW"?90:11;
           constexpr int w=1704,h=710;
           Pixels gate(w*h+64);
           for(int y=0;y<h;y++)copy_n(src.data()+(y+top)*1920+left,w,gate.data()+y*w);
           scale(im,gate.data(),w,h);
       }else scale(im,src.data(),1920,800);
    }else return 6;
    for(bool light:{false,true})for(auto&cue:titles)cue.expose(im,F,light);
    if(fwrite(im.data(),3,im.size(),stdout)!=im.size())return 9;
    if(F%16==0)fprintf(stderr,"%d ",F);
 }
}
