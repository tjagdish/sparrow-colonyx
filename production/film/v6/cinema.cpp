// Reuse the optical pass and scalers. Lettering in this cut has its own compositor.
#define main original
#include "../v5/cinema.cpp"
#undef main
struct Reveal{
   int a,end,top,size,rise,fade,width;string kind;
   vector<pair<int,float>>beats;
   vector<uchar>mask;
   void load(){
       mask.resize(400*W*3);
       ifstream input("out/v6/typography/line-"+to_string(a)+".raw",ios::binary);
       if(!input.read((char*)mask.data(),mask.size()))exit(72);
   }
   void expose(vector<Pixel>&image,int f,bool light){
       if(f<a||f>=end)return;
       if(mask.empty())load();
       // Subtle continuous push. All words keep their final positions from the
       // first frame. Onsets follow the breaths of a line, not a typing cadence.
       bool card=kind=="card",place=kind=="place";
       float time=float(f-a)/(end-a),zoom=card?.955f+.055f*time:.979f+.035f*time;
       float exitGain=smooth((end-f)/float(fade)),pos=1.f/zoom;
       float y0=262.f-size*.35f;
       const int near=400*W,far=near*2;
       int l=max(2,int(W*.5f-width*.53f-560)),r=W-l;
       struct Motion{float gain,dx,dy,focus,glow;int col;};
       vector<Motion>mot(W);int id=0;
       for(int x=l;x<r;x++){
           float u=(x-W*.5f)*pos+W*.5f;
           while(id+1<beats.size()&&u>beats[id].first)id++;
           float tick=f+1-beats[id].second;
           float settle=smooth(tick/rise);
           float g=smooth(tick/(rise*.9f))*exitGain;
           float flare=expf(-sq((tick-rise*.69f)/(.43f*rise)));
           mot[x]={g,u-floorf(u),-sq(1-settle)*(card?4:8),settle,flare,int(floorf(u))};
       }
       int center=top+int(y0);
       int extent=int(size*.63f)+255;
       // Shape the exposure behind just the lettering. Keep the corners and
       // faces of the shot uncovered. This first pass has no word-boundary seams.
       float hold=exitGain*smooth((f-a+1)/float(rise));
       float dim=hold*(card?.60f:place?.30f:.455f);
       if(!light){
       #pragma omp parallel for schedule(static)
       for(int y=max(0,center-extent);y<min(H,center+extent);y++){
           float v=(y-center)/(extent*.99f);
           float amount=dim*sq(max(.0f,1.f-v*v));
           for(int x=l;x<r;x++){
              float exposure=amount*(1-smooth((abs(x-W*.5f)-width*.36f)/(width*.15f+425.f)));
              if(exposure<.003f)continue;
              Pixel&c=image[y*W+x];
              c=rgb(vec(c)*(1-exposure));
           }
       }
       return;
       }
       #pragma omp parallel for schedule(static)
       for(int y=0;y<400;y++){
          float v=(y-y0)*pos+y0;
          float line=sat((262.f-v)/(.71f*size));
          float striation=1.f-.122f*sq(2*line-.87f)+.046f*smooth((line-.40f)*8);
          V silver=card?ler(V{200,214,234},V{255,253,246},.23f+.77f*line):V{255,251,240};
          if(place)silver={251,243,223};
          silver=silver*(card?striation:1-.066f*(1-line));
          for(int x=l;x<r;x++){
             auto M=mot[x];if(M.gain<.001f||M.col<0||M.col>W-2)continue;
             float py=v+M.dy;
             int row=int(py);if(py<0||row>=399)continue;
             int j=M.col+row*W;float fv=py-row;
             auto lookup=[&](int z){
                const auto*m=mask.data()+z;
                return ler(ler(float(m[0]),float(m[1]),M.dx),ler(float(m[W]),float(m[W+1]),M.dx),fv)*div255;
             };
             float aura=lookup(j+far),soft=lookup(j+near),hard=lookup(j);
             if(aura+soft+hard<.001f)continue;
             float coverage=ler(soft,hard,M.focus)*M.gain;
             float glow=aura*M.gain;
             Pixel&c=image[(y+top)*W+x];
             V under=vec(c)*(1-min(.67f,glow*1.75f));
             V hue=card?V{136,177,255}:V{255,216,151};
             under=under+hue*((.067f+.35f*M.glow+(card?.23f:0))*glow);
             // The letters pick up a passing reflection from the same side as the logo.
             float grazing=(x-W*.5f+(y-220)*.62f)/width;
             float shine=expf(-sq((grazing-1.12f*time+.54f)*8.4f));
             V face=silver*ler(.91f,1.04f,line)+hue*(.075f*shine+.16f*M.glow);
             if(hard>.01f&&row>2&&row<396){
                float slope=(lookup(j+2*W+1)-lookup(j-2*W-1));
                face=face+V{1,.99f,.95f}*(slope*(card?62.f:38.f)*M.focus);
             }
             under=under+hue*(shine*.165f*glow);
             c=rgb(ler(under,face,coverage));
          }
       }
   }
};
int main(int argc,char**argv){
   if(argc<6)return 1;
   string shot=argv[1];int start=atoi(argv[2]),first=atoi(argv[3]),count=atoi(argv[4]);string mode=argv[5];
   ifstream table("out/v6/typography/lines");Reveal c;vector<Reveal>titles;int m;
   while(table>>c.a>>c.end>>c.top>>c.size>>c.kind>>c.rise>>c.fade>>c.width>>m){
       c.beats.resize(m);for(auto&p:c.beats)table>>p.first>>p.second;
       titles.push_back(c);
   }
   if(titles.size()!=14)return 4;
   vector<Pixel>dst(W*H),incoming(1920*1080);
   for(int i=0;i<count;i++){
       int f=first+i,F=start+i;
       if(mode=="standard"){
           if(fread(incoming.data(),3,incoming.size(),stdin)!=incoming.size())return 8;
           scale(dst,incoming.data()+140*1920,1920,800);
       }else if(shot=="S14"&&F>=1144){
           fill(dst.begin(),dst.end(),Pixel{});
       }else{
           bool earlier=shot=="S12"||shot=="S14";
           char path[256];snprintf(path,sizeof path,"out/v%d/%s/%s/%04d.png",earlier?5:6,mode.c_str(),shot.c_str(),f);
           Frame source(path);scale(dst,source.px.data(),source.w,source.h);
           if(shot=="NY"){
              if(f<14)for(auto&p:dst)p=rgb(vec(p)*powf(f/14.f,.8f));
           }else if(shot=="S14"){
              finish(dst,shot,60);
              if(F>=1126)for(auto&p:dst)p=rgb(vec(p)*smooth((1144.f-F)/18.f));
           }else finish(dst,shot,f);
       }
       for(bool light:{false,true})for(auto&cue:titles)cue.expose(dst,F,light);
       if(fwrite(dst.data(),3,dst.size(),stdout)!=dst.size())return 9;
   }
   return 0;
}
