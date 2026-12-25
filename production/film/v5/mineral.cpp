// 90. Direct height-field renderer. Units in millimetres, pinhole camera, fixed world,
// sheared orthographic shadow maps, ambient occlusion and a cloud of windblown sand.
// The lettering is a sequence of distinct gestures, in the order Eric might make them.
#include "optic.h"
constexpr int N=6144,M=4096;
constexpr float pitch=.255f;
constexpr float unit=1.f/pitch;
struct Jpg{
 vector<uchar> px;int w,h;
 Jpg(string name){
   FILE*f=fopen(("site/scan/"+name+".jpg").c_str(),"rb");if(!f){perror(name.c_str());exit(1);}
   jpeg_decompress_struct c;jpeg_error_mgr jerr;
   c.err=jpeg_std_error(&jerr);jpeg_create_decompress(&c);jpeg_stdio_src(&c,f);jpeg_read_header(&c,TRUE);
   c.out_color_space=JCS_RGB;jpeg_start_decompress(&c);w=c.output_width;h=c.output_height;
   px.resize(w*h*3);while(c.output_scanline<c.output_height){JSAMPROW a=px.data()+3*w*c.output_scanline;jpeg_read_scanlines(&c,&a,1);}
   jpeg_finish_decompress(&c);jpeg_destroy_decompress(&c);fclose(f);
 }
 V get(int i,int j){uchar*p=&px[3*((i&(w-1))+w*(j&(h-1)))];return V{float(p[0]),float(p[1]),float(p[2])};}
};
struct Point{float x,y;};
struct Cell{float z;Pixel c;uchar grey;};
static Cell field[N*M];
static float scratch[N*M];
static float loose[N*M];
static mt19937 gen(9003);
float randf(){return (gen()>>8)/16777216.f;}
void mark(float x,float y,float radius,float pressure){
 int u=int(x),v=int(y),k=ceil(radius);
 for(int j=v-k;j<=v+k;j++)for(int i=u-k;i<=u+k;i++){
    float r=sqrtf((i-x)*(i-x)+(j-y)*(j-y))/radius;
    if(r<1){
       int id=j*N+i;
       float q=(1-r)*pressure;scratch[id]=max(scratch[id],q);
       loose[id]=max(loose[id],smooth((1-r)*2.4f)*pressure);
    }
 }
}
void score(initializer_list<Point> points,float weight=1.f,int passes=3){
 vector<Point>p(points);float seed=randf()*100;
 for(int pass=0;pass<passes;pass++){
    float phase=seed+pass*7; float wobble=pass==0?0:(randf()-.5f)*3.7f;
    float pressure=weight*(pass==0?.92f:.34f+.46f*randf());
    for(int k=1;k<(int)p.size();k++){
       Point a=p[k-1],b=p[k];float dx=b.x-a.x,dy=b.y-a.y,L=hypotf(dx,dy),inv=1/L;
       float start=(k==1?-3*randf():0),stop=L+(k==(int)p.size()-1?randf()*2.2f:0);
       for(float s=start;s<stop;s+=.165f){
          float x=a.x+s*inv*dx,y=a.y+s*inv*dy;
          float dev=wobble+.77f*noise(.087f*(x+y),phase)+.39f*noise(.34f*s,phase+4)+.19f*(randf()-.5f);
          float rel=smooth((s-start+.6f)/3.4f)*smooth((stop-s+.1f)/4);
          float effort=pressure*(.66f+.28f*rel+.41f*noise(s*.14f,phase+1)+.22f*(randf()-.5f));
          float base=(.68f+.32f*rel+.24f*noise(s*.49f,phase))*(pass==0?1.59f:1.01f);
          // Chisel deflects on harder seams. Preserve the same winding grain across repeat passes.
          float wx=3.35f*noise(.036f*x+12,.022f*y+20)+1.07f*noise(.079f*x,.061f*y);
          float wy=4.65f*noise(.024f*x,.015f*y)+1.48f*noise(.068f*x+5,.062f*y);
          float U=N*.5f+(x+wx-270-dev*dy*inv)*unit,V=M*.5f+(133-y-wy-dev*dx*inv)*unit;
          mark(U,V,base*unit,effort);
          if(randf()<.12f)mark(U+10*randf()-5,V+10*randf()-5,randf()*3.f,effort*.52f);
       }
    }
 }
}
void write_names(){
 // Eric. Firm verticals, awkward diagonal R, top bar cut twice, slightly upward.
 score({{43,24},{41,49},{42,76}},1.08,4);score({{42,26},{65,23},{74,23}});
 score({{41,52},{64,48}},.82);score({{41,77},{72,74},{79,73}},1,2);
 score({{92,23},{90,75}},1,4);score({{92,24},{109,20},{119,22},{125,29},{123,37},{117,44},{92,49}});
 score({{99,47},{128,74}},1,4);score({{138,20},{160,19}},.8);score({{148,21},{149,70}},1,3);
 score({{138,70},{161,69}},.94);score({{204,26},{197,20},{185,21},{175,33},{172,50},{176,63},{188,70},{203,66}});
 // David. A long second leg on A. Close-lettered after he meets a seam in the face.
 score({{276,27},{275,56},{278,85}},.9);score({{275,28},{294,29},{308,36},{313,50},{308,70},{294,80},{277,83}},.98);
 score({{321,80},{333,45},{337,32}},.93); score({{338,32},{361,83}});score({{327,64},{352,61}},.76,2);
 score({{367,31},{376,58},{386,81},{405,32}},1.02,4);score({{418,31},{420,81}},.94);
 score({{410,34},{427,32}},.63,2);score({{413,82},{429,80}},.82,2);
 score({{442,34},{444,83}},1.14);score({{442,34},{455,34},{469,39},{479,53},{476,66},{462,79},{446,83}},1.);
 // Chelsea. He tries to make the longest name fit across the centre. The two E's have different bars.
 score({{134,112},{123,106},{109,108},{99,122},{97,141},{104,155},{116,161},{133,157}},1.14,4);
 score({{149,105},{147,162}});score({{182,108},{180,159}},1.1,4);score({{145,134},{183,131}},.91);
 score({{197,110},{201,161}});score({{198,111},{229,111}},.9,2);score({{202,136},{224,135}},.82);score({{201,160},{231,157}});
 score({{246,108},{248,135},{250,158},{279,157}},.94,4);
 score({{318,114},{306,109},{296,110},{288,118},{289,127},{296,132},{314,137},{320,145},{317,155},{306,161},{293,159},{287,155}},.98);
 score({{336,115},{335,144},{337,163}});score({{336,116},{366,112}});score({{336,138},{355,136}},.78,2);score({{337,163},{368,161}},.96);
 score({{379,163},{386,138},{399,113},{417,165}},.96,4);score({{383,146},{409,145}},.79,2);
 // Janet. Offset and lighter. A shallower second try on the last cross stroke.
 score({{274,196},{310,192}},.89,3);score({{298,195},{300,225},{298,238},{290,244},{279,242},{274,234}},.9,3);
 score({{314,245},{329,192},{333,190},{346,219},{355,242}},.87);score({{320,224},{349,221}},.81);
 score({{370,242},{367,193},{382,214},{407,242},{403,189}},.88,3);
 score({{420,188},{423,241}},.85);score({{420,190},{452,185}},.85);score({{422,212},{446,209}},.76,2);score({{424,240},{454,236}},.92,2);
 score({{462,188},{488,184},{509,183}},.96);score({{486,186},{491,235}},.79,3);
 score({{464,190},{497,186}},.35,1);
}
void relief(){
 write_names();
 Jpg stone("rock_face_03_col"),rock("rock_boulder_dry_col"),height("rock_face_03_hgt"),rug("sandstone_cracks_hgt"),sand("gravelly_sand_col"),grains("gravelly_sand_hgt");
 #pragma omp parallel for schedule(dynamic,32)
 for(int j=0;j<M;j++)for(int i=0;i<N;i++){
    int k=j*N+i;float x=(i-N*.5f)*pitch,y=(j-M*.5f)*pitch;
    float a=fract(x*.006f+8,y*.006f+12), b=fract(x*.026f,y*.026f+55), c=fract(x*.122f-2,y*.122f);
    float u=fabsf((x+.126f*y-9.f)/421),v=fabsf((y-.058f*x)/286);
    float r=cbrtf(u*u*u+v*v*v)+a*.113f+b*.032f+c*.0075f;
    int X=int(2400+x*4.05f+23*a),Y=int(2740-y*4.05f+12*b);
    float detail=(height.get(X,Y).x-110.f)/255.f;
    float fissure=(rug.get(i+212,j).x-155.f)/255.f;
    float noise0=hash1(k+532),groove=scratch[k],wear=loose[k];
    float rel=151+1.9f*a+1.54f*b+.45f*c+7*detail+2*fissure+x*.009f-y*.016f-.000045f*x*x-.000084f*y*y;
    float falloff=max(0.f,(r-.658f)*2.44f);
    rel-=falloff*falloff*(102+6*b);
    rel+=noise0*.094f-groove*(1.26f+.17f*b+.27f*c+.12f*noise0);
    V col=ler(stone.get(X,Y),rock.get(i,j),.30f)*V{.97f,.91f,.88f};
    col=col*(.86f+.072f*a+.09f*detail+.024f*c+.034f*noise0);
    float chalk=sat(.055f+.99f*wear+.10f*c+.08f*noise0)*sat(7*wear);
    col=ler(col,V{243,216,175}*(.94f+.064f*noise0+.056f*c),chalk);
    int ix=int(i*.95f),jy=int(j*.95f);
    float base=6+14*fract(x*.005f+21,y*.005f+6)+3*b+1.2f*c+grains.get(ix,jy).x*.041f+noise0*.26f;
    V gc=sand.get(ix,jy)*V{.89f,.796f,.705f}*(.91f+a*.084f+b*.07f);
    // A little shard where he left it, with one chipped, pale edge.
    float A=x+157,B=y+97;
    float g=max({-B-13.f,.83f*B-24.f-A*.66f,.66f*A+.6f*B-14.f,A-.19f*B-35.f,-A-.6f*B-31.f})+1.7f*b+1.22f*c;
    float edge=1-smooth((g+5.3f)/9.6f);
    float tip=max(0.f,13-.26f*B-.12f*A+.4f*b+1.3f*c);
    rel+=tip*edge;col=ler(col,rock.get(X*2+33,Y*2+75)*V{.66f,.62f,.58f},edge);
    field[k]={max(rel,base),rgb(ler(gc,col,smooth((rel-base)/4.f))),to8(wear*255)};
 }
 for(int n=0;n<15240;n++){
    float x=randf()*N,y=randf()*M;
    int id=min(M*N-1,int(x)+N*int(y));
    float scale=field[id].z<43?1.f:.071f;
    if(field[id].z>43&&randf()<.86f)continue;
    float rad=(.9f+powf(randf(),5)*52)*scale,sh=randf()*.6f+.5f;
    V stoneCol=V{155,123,96}*(.46f+.75f*randf());
    for(int j=max(0,int(y-rad*1.25f));j<min(M,int(y+rad*1.25f));j++)for(int i=max(0,int(x-rad*1.2f));i<min(N,int(x+rad*1.2f));i++){
       float dx=(x-i)/rad,dy=(y-j)/rad/sh;float r=1-dx*dx-dy*dy+.22f*noise(dx*4+21,dy*4+23);
       if(r>0){
          auto&p=field[j*N+i];p.z+=min(1.f,sqrtf(r))*(rad*.142f);p.c=rgb(stoneCol*(1+hash1(j*N+i)*.085f));
       }
    }
 }
}
void light(){
 // Dawn rim across the grooves. Integrate a soft horizon and several scales of local occlusion.
 #pragma omp parallel for schedule(dynamic,16)
 for(int j=2;j<M-2;j++)for(int i=2;i<N-2;i++){
    int k=j*N+i;auto&p=field[k];
    float nx=(field[k-1].z-field[k+1].z)*unit*.5f,ny=(field[k-N].z-field[k+N].z)*unit*.5f;
    float nz=1/sqrtf(1+nx*nx+ny*ny);
    float dif=max(.0f,(.23f-.849f*nx+.475f*ny)*nz);
    float ao=0;for(int delta:{3,13,49,191}){
      int d=min({i,N-i-1,j,M-1-j,delta});
      for(int q:{-1,1,-N,N})ao+=min(.85f,max(0.f,(field[k+d*q].z-p.z)*unit/d-.023f));
    }
    float vis=1;
    for(int d=2;d<min(i,int(1.795f*(M-j-1)));d+=max(1,d/4)){
       float dip=(field[k-d+N*int(.55f*d)].z-p.z)*unit/d;
       vis=min(vis,smooth((.405f-dip)*4.6f));
       if(vis<.001f||d>=780)break;
    }
    const float mask=smooth((p.z-35.f)/94.f);
    float ciel=(.60f+nz*.27f)*expf(-ao*.127f);
    float sun=vis*sqrtf(dif)*.91f;
    float f=smooth((i-470.f)/2200.f)*.26f+.74f;
    V L=V{.78f,.866f,1.065f}*ciel+V{1.12f,.899f,.60f}*sun;
    V base=vec(p.c)*L*(.82f+.08f*mask)*f;
    base=base+V{18.f,14.f,10.f}*(vis*p.grey/255.f);
    p.c=rgb(base);
 }
}
int main(int argc,char**argv);
struct Camera{
    int w,h;float f,tx,ty,tz,dis,ss,cc,t;
    Camera(int frame,int width):w(width),h(width*5/12){
        t=frame/191.f;
        float u=1-powf(1-sat(t*1.083f),1.98f);
        float v=1-powf(1-t,2);
        tx=ler(-143.f,8.f,u)+9.f*(v-t);
        ty=ler(76.f,-26.f,v*.18f+u*.82f);
        tz=146;f=w*1.324f;
        dis=(336+u*681+t*103)*1.324f;
        float th=.845f+.178f*v;
        ss=sinf(th);cc=cosf(th);
    }
    V project(float x,float y,float z){
       float d=dis+(y-ty)*cc-(z-tz)*ss;
       return {w*.5f+(x-tx)*f/d,h*.5f-((y-ty)*ss+(z-tz)*cc)*f/d,d};
    }
};
void render(int frame,int w, bool test){
    Camera cam(frame,w);int h=cam.h;
    vector<Pixel>img(w*h),raw(w*h),soft(w*h);vector<float>depth(w*h,2000.f);
    // Front-to-back rasterization. Each line of the relief is projected independently with z buffering.
    #pragma omp parallel for schedule(dynamic,1)
    for(int bx=0;bx<w;bx+=64){
       int end=min(w,bx+64);int next[64];float prevY[64],prevD[64];V previous[64];
       for(int i=0;i<64;i++){next[i]=h-1;prevY[i]=h+999;prevD[i]=cam.dis;}
       int start= max(2,int((cam.ty-cam.dis*.43f)*unit+M*.5f));
       for(int j=start;j<M-1;j++){
          bool finished=true;
          float y=(j-M*.5f)*pitch-cam.ty;
          for(int x=bx;x<end;x++){
            int b=x-bx;
            if(next[b]<0)continue;
            finished=false;
            float u=(x+.5f-w*.5f)/cam.f;
            float i=clamp((cam.tx+prevD[b]*u)*unit+N*.5f,1.f,N-2.f);
            Cell*ptr=&field[j*N+int(i)];
            float z=ler(ptr[0].z,ptr[1].z,i-int(i))-cam.tz;
            float d=cam.dis+cam.cc*y-z*cam.ss;
            float i2=clamp((cam.tx+d*u)*unit+N*.5f,1.f,N-2.f);
            ptr=&field[j*N+int(i2)];
            z=ler(ptr[0].z,ptr[1].z,i2-int(i2))-cam.tz;
            d=cam.dis+cam.cc*y-z*cam.ss;
            float fy=h*.5f-cam.f*(cam.ss*y+cam.cc*z)/d-.5f;
            V colour=ler(vec(ptr[0].c),vec(ptr[1].c),i2-int(i2));
            if(fy<=next[b]){
               float inv=1.f/max(.00001f,prevY[b]-fy);
               do{
                  int a=next[b]*w+x;float v=sat((next[b]-fy)*inv);
                  raw[a]=rgb(ler(colour,previous[b],v));depth[a]=ler(d,prevD[b],v);
               }while(--next[b]>=0&&fy<=next[b]);
            }
            prevY[b]=fy;prevD[b]=d;previous[b]=colour;
          }
          if(finished)break;
       }
    }
    // Circle of confusion from focus distance. The pull starts on the first E, settles between the rows.
    float focus=cam.dis+3-9*(1-smooth(cam.t*2.f));
    #pragma omp parallel for schedule(dynamic,32)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int i=y*w+x;
        float f=abs(depth[i]-focus)/max(depth[i],100.f);
        float rad=min(20.f,f*46.f+max(0.f,f-.093f)*50.f)*w/3840;
        int lim=min({x,y,w-1-x,h-1-y});
        V p=vec(raw[i]);
        if(lim>1&&rad>.31f){
            float n=min(float(lim-1),rad);
            int k=int(n),j=min(k+1,lim);
            auto blur=[&](int d){
              if(!d)return p;
              V c=p*2;
              for(int u:{-w-1,-w,-w+1,-1,1,w-1,w,w+1})c=c+vec(raw[i+u*d]);
              return c*.10f;};
            p=ler(blur(k),blur(j),n-k);
        }
        soft[i]=rgb(p);
    }
    float t=cam.t,sec=frame/24.f;
    #pragma omp parallel for schedule(dynamic,32)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        int i=y*w+x; float dx=float(x)/w-.5f,dy=float(y)/h-.5f;
        V p=vec(soft[i]);
        int lim=min({x,y,w-1-x,h-1-y});
        float coc=min(float(lim),abs(depth[i]-focus)/max(depth[i],100.f)*62*w/3840);
        if(lim>1&&coc>1.1f){
            V sum={};int r=max(1,int(min(coc*.65f,16.f)));
            int shift=max(1,r/3);
            int count=0;
            for(int a=-r;a<=r;a+=shift)for(int b=-r;b<=r;b+=shift)if(a*a+b*b<=r*r) {sum=sum+vec(soft[i+a*w+b]);count++;}
            p=ler(p,sum*(1.f/count),sat((coc-1.1f)/1.6f));
        }
        float shade=.965f-.39f*dx*dx-.33f*dy*dy;
        // A broad penumbra of the adjoining rock, with a band of reflected sky.
        float shadow=.36f*(1-smooth((.42f-dy-.22f*dx)*5.f));
        p=p*V{1.06f,1.015f,.98f}*(shade-shadow)+V{.8f,2,5};
        float dust=0;
        if(frame>47){
          float da=dx*1.8f-sec*.82f,db=dy*6.5f-dx*.43f-.05f*sec;
          float amount=.118f*expf(-21.f*(t-.74f)*(t-.74f));
          dust=amount*sat(.43f+noise(da+39,db)*.48f+noise(da*3.5f,db*4.9f)*.21f+noise(da*9.f,db*14.f)*.087f);
        }
        p=ler(p,V{232,191,141},dust);
        img[i]=rgb(p);
    }
    // Light catches small grains in saltation above the stone. No digital erasure.
    if(frame>27){
        for(int n=0;n<2250;n++){
           float a=hash1(n*3471),b=hash1(n*541+14),p=hash1(n*8+73);
           float t=sec+6.f,rate=520+187.f*p;
           float x=fmodf(1600*a+rate*t+5000,1750.f)-875.f;
           float y=b*312.f+7*sinf(t*4.f+7*b)+.14f*x;
           float z=(14+28*(a+.65f))*fabsf(sinf(t*4+5*a))+159.f;
           int id=int(M/2+y*unit)*N+int(N/2+x*unit);
           if(id<0||id>=N*M)continue;
           z=max(z,field[id].z+3);
           auto pos=cam.project(x,y,z);int px=pos.x,py=pos.y;
           float size=.43f+.65f*hash1(521*n+19);
           if(size<0||px<0||py<0||px>=w||py>=h||depth[px+py*w]<pos.z)continue;
           float strength=.40f*size*smooth((sec-1.3f)/3.6f)*smooth((8.f-sec)/1.8f);
           int length=clamp(int(rate*cam.f/pos.z*.015f),3,58);
           for(int j=0;j<length;j++){
             int xx=px+j,yy=py-int(j*.12f);if(xx>=w||yy<0)break;
             Pixel& g=img[xx+yy*w];
             g=rgb(ler(vec(g),V{246,216,156},strength*(1.f-float(j)/length)));
           }
        }
    }
    // Extend the slight overscan into the optical margin.
    for(int y=0;y<h;y++)for(int x=0;x<w;x++)if(x<9||x>=w-9||y<9||y>=h-9)
        img[y*w+x]=img[clamp(y,9,h-10)*w+clamp(x,9,w-10)];
    char path[120];snprintf(path,sizeof path,"out/v5/%s/S14/%04d.png",test?"qc":"render",frame);
    save(path,img,w,h);
}
int main(int argc,char**argv){
   double a=omp_get_wtime();relief();light();
   fprintf(stderr,"relief %.2f s\n",omp_get_wtime()-a);
   bool test=argc>2;int W=argc>1?atoi(argv[1]):3840;
   for(int f=0;f<(test?argc-2:192);f++){
      int k=test?atoi(argv[f+2]):f;
      double b=omp_get_wtime();render(k,W,test);
      if(test||k%8==0)fprintf(stderr,"%03d %.2f s each. %.1f s total\n",k,omp_get_wtime()-b,omp_get_wtime()-a);
   }
}
