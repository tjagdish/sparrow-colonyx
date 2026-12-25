#include "grade.h"
// Map each camera ray back to the top of the inscribed rock in mm using
// the taking lens of mineral.cpp. A child stands out of the early light.
void inscription(Pixels&im,int f){
 float t=(f+26.f)/191.f, u=1-powf(1-sat(t*1.083f),1.98f),v=1-sq(1-t);
 float tx=ler(-143.f,8.f,u)+9.f*(v-t),ty=ler(76.f,-26.f,v*.18f+u*.82f);
 float dis=(336+u*681+t*103)*1.324f,lens=W*1.324f;
 float ss=sinf(.845f+.178f*v),cc=cosf(.845f+.178f*v);
 float move=sstep(13,69,f),leave=sstep(47,101,f);
 float pace=3.4f*sinf(.136f*f)+1.4f*sinf(.318f*f);
 float wind=sstep(21,74,f)*sstep(115,87,f);
 SkyFill fill(im);
 #pragma omp parallel for
 for(int j=0;j<H;j++){
    float q=(H*.5f-j-.5f)/lens;
    float Y=ty+(dis*q-3.5f*(cc+q*ss))/(ss-q*cc);
    float depth=dis+cc*(Y-ty)-ss*3.5f;
    for(int i=0;i<W;i++){
      V c=vec(im[j*W+i]);
      float X=tx+depth*(i+.5f-W*.5f)/lens;
      float a=.484f*X+.875f*Y;
      float b=.875f*X-.484f*Y;
      float u=a+40+move*238+leave*200+pace;
      float b1=b-147+move*76;
      // Umbra of the leaning figure and the edge of a sleeve. Only the
      // last name is in shadow. Keep the writing visible in cool skylight.
      float pen=26.f+.042f*abs(b1);
      float head=1-sstep(89-pen,89+pen,hypotf(u,b1*.58f));
      float shoulder=1-sstep(142-pen,142+pen,hypotf(u-9,(b1+236)*.44f));
      float shade=max(head,shoulder);
      float edge=sstep(243,368,abs(a-25+40*sinf(.025f*f)));
      float lit=sstep(-120,0,b)*sstep(-24,-88,Y)*sstep(258,170,X);
      float detail=sstep(21,90,Y709(c)-Y709(fill.at(i,j)));
      V cool=c*V{.51,.606,.765}+V{3,4,7};
      c=ler(c,cool,.9f*shade+.095f*edge);
      c=c+V{24,18,9}*(lit*detail*(1-shade));
      float d=(X-f*13.f)*.009f,h=(Y-X*.117f)*.045f;
      float dust=wind*sat(.35f+.64f*noise(d,h)+.24f*noise(d*2.6f,h*3.7f))*.105f;
      im[j*W+i]=rgb(ler(c,V{220,178,123},dust*(1-.72f*shade)));
    }
 }
}
int main(int argc,char**argv){
 string shot=argv[1];
 ifstream table("out/reprise/art/lines");Reveal c;vector<Reveal>titles;int m;
 while(table>>c.a>>c.end>>c.top>>c.size>>c.kind>>c.rise>>c.fade>>c.width>>m){
  c.beats.resize(m);for(auto&p:c.beats)table>>p.first>>p.second;
  titles.push_back(c);
 }
 Pixels im(W*H);int start=shot=="S12"?960:shot=="S14"?1024:1176;
 for(int f=atoi(argv[2]);f<atoi(argv[3]);f++){
   int F=f+start;char path[160];
   if(shot=="S12"&&f>=32){
      snprintf(path,sizeof path,"out/reprise/rabbit/1440-%02d.png",f-32);
      Frame img(path);scale(im,img.px.data(),img.w,img.h);
      #pragma omp parallel for
      for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        auto&p=im[j*W+i]; V a=vec(p);
        float x=(i+.5f)/W,y=(j+.5f)/H;
        float lens=1.f-.93f*sq(x-.5f)-.65f*sq(y-.51f);
        float shadow=1-.27f*sstep(.20f,.60f,x+.13f*y-.28f)*sstep(.49f,.08f,y);
        float rise=.85f+.15f*sstep(32,39,f);
        p=rgb(a*V{1.033f,1.005f,1}*(lens*shadow*rise));
      }
   }else if(shot=="S14"&&f>=120)fill(im.begin(),im.end(),Pixel{});
   else if(shot=="S13"){
      snprintf(path,sizeof path,"out/v10/clean/pad13_%03d.png",f);
      Frame img(path);if(img.w!=W||img.h!=H)return 7;swap(img.px,im);
   }else{
      snprintf(path,sizeof path,"out/v5/render/%s/%04d.png",shot.c_str(),shot=="S14"?f+26:f);
      Frame img(path);scale(im,img.px.data(),img.w,img.h);
      if(shot=="S14"){
         finish(im,shot,60);family(im,f+26);inscription(im,f);
         if(f>=102)for(auto&p:im)p=rgb(vec(p)*smooth((120.f-f)/18.f));
      }else{finish(im,shot,f);tracks(im,f);}
   }
   if(shot=="S12"){
     // Keep the words in the folds of the blanket, clear of the toy's eyes.
     Pixels work=im;
     int offset=875;
     for(int y=0;y<H;y++)memcpy(&work[y*W+offset],&im[y*W],(W-offset)*3);
     for(bool light:{false,true})for(auto&cue:titles)cue.expose(work,F,light);
     for(int y=0;y<H;y++)memcpy(&im[y*W],&work[y*W+offset],(W-offset)*3);
   }else for(bool light:{false,true})for(auto&cue:titles)cue.expose(im,F,light);
   if(fwrite(im.data(),3,im.size(),stdout)!=im.size())return 9;
 }
}
