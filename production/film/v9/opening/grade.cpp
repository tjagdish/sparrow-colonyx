// Repeat the original exposure, curve and bloom using the v6 typography masks,
// with no rounding between the 16-bit source, grade, resize, titles and YCbCr.
// This avoids spreading 8-bit contours across the soft background on enlargement.
#include "reveal.inc"
#include <cassert>
constexpr int w=W/2,h=H/2,n=w*h,u=w/4,v=h/4,p=u*v;
constexpr V white={1,1,1};
struct Optical{
    vector<V> diffuse,red,streak;
    Optical(vector<V>&image):diffuse(p),red(p),streak(p){
        vector<V>hot(p),tmp(p);
        for(int y=0;y<v;y++){
           for(int x=0;x<u;x++){
              V c{};
              for(int j=0;j<4;j++)for(int i=0;i<4;i++)c=c+image[(4*y+j)*w+4*x+i];
              c=c*.0625f;float l=max({c.x,c.y,c.z});
              int k=y*u+x;
              hot[k]=c*sat((l-.8f)*5);
              red[k]=V{.075f,.018f,.004f}*sat((l-.86f)/.14f);
              c=c*sat((l-.955f)/.045f);
              streak[k]=V{.55f,.78f,1.25f}*((c.x+c.y+c.z)*(.15f*.75f/3.f));
           }
        }
        auto blur=[&](vector<V>&arr,int r,int y){
           for(int i=0;i<3;i++){
              box(arr,tmp,u,v,r-(i==0),false);
              box(tmp,arr,u,v,y-(i==0),true);
           }
        };
        for(int r:{4,13,40}){
           auto buf=hot;blur(buf,r,r);
           float factor=(r==40?.55f:.45f)*.55f*.62f;
           for(int j=0;j<p;j++)diffuse[j]=diffuse[j]+buf[j]*factor;
        }
        blur(red,7,7);blur(streak,95,1);
    }
    V at(int x,int y,V c)const{
        float dx=clamp((x-1.5f)*.25f,0.f,u-1.001f),dy=clamp((y-1.5f)*.25f,0.f,v-1.001f);
        int j=int(dy)*u+int(dx);
        auto get=[&](const vector<V>&a){
           float fx=dx-int(dx),fy=dy-int(dy);
           return ler(ler(a[j],a[j+1],fx),ler(a[j+u],a[j+u+1],fx),fy);
        };
        c=bound(c);c=c+(white-c)*bound(get(diffuse));
        c=c+(white-c)*get(red);
        return c+get(streak);
    }
};
float mean(V c){return (c.x+c.y+c.z)/3.f;}
float luma(V c){return dot(c,V{.2126f,.7152f,.0722f});}
void grade(vector<V>&buffer,int f){
    char path[180];snprintf(path,sizeof path,"out/v9/opening/render/%04d.hi",f);
    FILE* file=fopen(path,"rb");assert(file);
    vector<uint16_t> raw(n*3);assert(fread(raw.data(),2,n*3,file)==n*3);fclose(file);
    static const vector<float> lut=[](){
       vector<float>a(65536);
       for(int i=0;i<65536;i++)a[i]=powf(i/65535.f,.8f);
       return a;
    }();
    vector<V> linear(n);
    for(int j=0;j<n;j++)linear[j]={lut[raw[3*j]]*1.10f,lut[raw[3*j+1]]*1.17f,lut[raw[3*j+2]]*1.24f};
    Optical light(linear);
    float fade=f<40?powf(f/40.f,1.4f):f>247?(255-f)*.125f:1.f;
    // A single field of exposure follows both lines of the second sentence.
    // Luminosity compression lets white rails travel through the field without
    // a hard patch around each word or a sudden change on the first letter.
    const float a=smooth((f-142.f)/18.f)*smooth((247.f-f)/17.f);
    const float b=smooth((f-161.f)/20.f)*smooth((247.f-f)/17.f);
    const float crossing=smooth((f-156.f)/16.f)*smooth((231.f-f)/23.f);
    #pragma omp parallel for schedule(static)
    for(int y=0;y<h;y++){
        for(int x=0;x<w;x++){
           int i=y*w+x;
           V c=bound(light.at(x,y,linear[i]));
           float m=mean(c);
           c=bound(ler(white*m,c,1.24f));
           c=ler(c,V{smooth(c.x),smooth(c.y),smooth(c.z)},.17f*3.2f);
           float lum=mean(c);
           c=c+V{-.004f,.001f,.010f}*powf(1-lum,3.f)+V{.010f,.002f,-.012f}*sq(lum);
           float vig=1.f-.4f*1.9f*(sq((x/float(w)-.5f)*1.15f)+sq((y/float(h)-.5f)*.95f));
           if(a>0.f){
               float dx=fabsf(x+.5f-w*.5f);
               float yt=y+.5f;
               float head=a*expf(-sq(dx/420.f)-sq((yt-348.f)/127.f));
               float tail=b*expf(-sq(sq(dx/732.f))-sq((yt-454.f)/137.f));
               float hold=head+tail-head*tail;
               float l=luma(c);
               float shoulder=hold*(.62f+.27f*crossing);
               float pass=(1.f-.29f*hold)/(1.f+shoulder*l);
               c=c*pass;
           }
           linear[i]=bound(c*vig)*(255.f*fade);
        }
    }
    // Twice the source resolution, phase-matched Mitchell/Catmull compromise.
    // No artificial chromatic shift at the extremes of the lens.
    auto interpolate=[](V a,V b,V c,V d){
        return a*(-.05625f)+b*.85625f+c*.21875f-d*.01875f;
    };
    vector<V>mid(W*h);
    #pragma omp parallel for schedule(static)
    for(int y=0;y<h;y++){
        for(int x=0;x<w;x++){
           auto at=[&](int j){return linear[y*w+clamp(j,0,w-1)];};
           int j=y*W+2*x;
           mid[j]=interpolate(at(x+1),at(x),at(x-1),at(x-2));
           mid[j+1]=interpolate(at(x-1),at(x),at(x+1),at(x+2));
        }
    }
    #pragma omp parallel for schedule(static)
    for(int y=0;y<h;y++){
        for(int x=0;x<W;x++){
           auto at=[&](int j){return mid[clamp(j,0,h-1)*W+x];};
           int j=2*y*W+x;
           buffer[j]=interpolate(at(y+1),at(y),at(y-1),at(y-2));
           buffer[j+W]=interpolate(at(y-1),at(y),at(y+1),at(y+2));
        }
    }
}
void write420(vector<V>&buf,vector<uint8_t>&data){
    const int plane=2160*3840;
    auto dst=data.data()+280*W;
    auto cb=data.data()+plane+140*w,cr=cb+plane/4;
    #pragma omp parallel for schedule(static)
    for(int y=0;y<H;y+=2){
        for(int x=0;x<W;x+=2){
           int j=y*W+x;
           V sum{};
           for(int k:{j,j+1,j+W,j+W+1}){
              V c=bound(buf[k]*div255);
              dst[k]=to8(16.f+219.f*luma(c));
              sum=sum+c;
           }
           V c=sum*.25f;float l=luma(c);
           int t=(y/2)*w+x/2;
           cb[t]=to8(128.f+112.f*(c.z-l)/(1.f-.0722f));
           cr[t]=to8(128.f+112.f*(c.x-l)/(1.f-.2126f));
        }
    }
    assert(fwrite(data.data(),1,data.size(),stdout)==data.size());
}
int main(int argc,char**argv){
    ifstream table("out/v6/typography/lines");Reveal c;vector<Reveal>titles;int m;
    while(table>>c.a>>c.end>>c.top>>c.size>>c.kind>>c.rise>>c.fade>>c.width>>m){
      c.beats.resize(m);for(auto&p:c.beats)table>>p.first>>p.second;
      if(c.a<256)titles.push_back(c);
    }
    assert(titles.size()==4);
    vector<V>buffer(W*H);vector<uint8_t>data(W*2160*3/2,128);
    fill_n(data.begin(),W*2160,16);
    int a=argc>1?atoi(argv[1]):0,b=argc>2?atoi(argv[2]):256;
    double t=omp_get_wtime();
    for(int f=a;f<b;f++){
        grade(buffer,f);
        for(bool light:{false,true})for(auto&cue:titles)
            if(light||cue.a<146)cue.expose(buffer,f,light);
        write420(buffer,data);
        if(f%24==23||f==b-1)fprintf(stderr,"Composite %d / %d in %.1fs\n",f+1,b,omp_get_wtime()-t);
    }
}
