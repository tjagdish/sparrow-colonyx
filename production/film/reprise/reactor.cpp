#include "../v9/lettering.h"
int main(int argc,char**argv){
 ifstream table("out/v6/typography/lines");Reveal c;vector<Reveal>titles;int m;
 while(table>>c.a>>c.end>>c.top>>c.size>>c.kind>>c.rise>>c.fade>>c.width>>m){
  c.beats.resize(m);for(auto&p:c.beats)table>>p.first>>p.second;
  titles.push_back(c);
 }
 vector<Pixel>im(W*H);
 for(int f=atoi(argv[2]);f<atoi(argv[3]);f++){
   if(f<32){
      char path[120];snprintf(path,sizeof path,"out/film/RE/%04d.png",f+4);
      Frame a(path);scale(im,a.px.data(),a.w,a.h);
      // Bring down the blue light as the accusation comes into focus.
      float drop=1.f-smooth(sat((f-25.f)/7.f));
      float curtain=smooth(sat((f-9.f)/11.f));
      #pragma omp parallel for
      for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        V p=vec(im[j*W+i]);
        float u=(i-W*.5f)/W,v=(j-H*.5f)/H;
        float cool=1.f-.55f*curtain*expf(-sq(u*5.5f)-sq(v*4.8f));
        im[j*W+i]=rgb(p*(cool*drop));
      }
   }else fill(im.begin(),im.end(),Pixel{});
   for(bool light:{false,true})for(auto&cue:titles)cue.expose(im,768+f,light);
   if(fwrite(im.data(),3,im.size(),stdout)!=im.size())return 9;
 }
}
