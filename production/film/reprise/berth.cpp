#include "grade.h"
#include <filesystem>
int main(int argc,char**argv){
  Pixels im(W*H);
  vector<int> available; char path[240];
  for(int j=0;j<32;j++){
    snprintf(path,sizeof path,"out/reprise/rabbit/1440-%02d.png",j);
    if(filesystem::exists(path))available.push_back(j);
  }
  if(!getenv("OFFLINE")&&available.size()!=32)return 7;
  for(int f=atoi(argv[2]);f<atoi(argv[3]);f++){
    if(fread(im.data(),3,im.size(),stdin)!=im.size())return 8;
    if(f>=68){
      int k=f-68;
      int use=*min_element(available.begin(),available.end(),[&](int a,int b){return abs(a-k)<abs(b-k);});
      snprintf(path,sizeof path,"out/reprise/rabbit/1440-%02d.png",use);
      Frame img(path);scale(im,img.px.data(),img.w,img.h);
      #pragma omp parallel for
      for(int j=0;j<H;j++)for(int i=0;i<W;i++){
        auto&p=im[j*W+i]; V a=vec(p);
        float x=(i+.5f)/W,y=(j+.5f)/H;
        float lens=1.f-.98f*sq(x-.5f)-.65f*sq(y-.51f);
        float shadow=1-.27f*sstep(.20f,.60f,x+.13f*y-.28f)*sstep(.49f,.08f,y);
        float dim=sstep(0,6,k)*.28f+.72f;
        float cut=sstep(32,27,k);
        p=rgb(a*V{1.022f,1.005f,1}*(lens*shadow*dim*cut));
      }
    }
    if(fwrite(im.data(),3,im.size(),stdout)!=im.size())return 4;
  }
}
