// Static title-page camera. Geocentric distances in km. Local sky, city and cloud atlases.
#include "optic.h"
constexpr float pi=3.14159265f,deg=pi/180;
struct Map{
  vector<Pixel> px;int w,h;
  Map(string file){
    FILE*f=fopen(("site/earth/"+file+".jpg").c_str(),"rb");if(!f)exit(2);
    jpeg_decompress_struct s;jpeg_error_mgr err;
    s.err=jpeg_std_error(&err);jpeg_create_decompress(&s);jpeg_stdio_src(&s,f);jpeg_read_header(&s,TRUE);
    s.out_color_space=JCS_RGB;jpeg_start_decompress(&s);w=s.output_width;h=s.output_height;
    px.resize(w*h);while(s.output_scanline<s.output_height){JSAMPROW row=(uchar*)(px.data()+w*s.output_scanline);jpeg_read_scanlines(&s,&row,1);}
    jpeg_finish_decompress(&s);jpeg_destroy_decompress(&s);fclose(f);
  }
};
struct Stars {
    vector<_Float16>a;
    Stars(){
       FILE*f=fopen("site/galaxy.npy","rb");if(!f)exit(2);fseek(f,128,SEEK_SET);
       a.resize(6144*3072*3);
       if(fread(a.data(),2,a.size(),f)!=a.size())exit(3);fclose(f);
    }
    V at(int x,int y){
       size_t j=((x+6144)%6144+6144*clamp(y,0,3071))*3;
       return {float(a[j]),float(a[j+1]),float(a[j+2])};
    }
    V sample(float x,float y){
       int i=int(x),j=int(y);
       return ler(ler(at(i,j),at(i+1,j),x-i),ler(at(i,j+1),at(i+1,j+1),x-i),y-j);
    }
};
V tex(const vector<Pixel>&p,V n){
    float u=4096*(1+atan2f(n.y,n.x)/pi),v=2048*(1-2*asinf(clamp(n.z,-1.f,1.f))/pi);
    int x=clamp(int(u),0,8190),y=clamp(int(v),0,4094),i=x+8192*y;
    return ler(ler(vec(p[i]),vec(p[i+1]),u-x),ler(vec(p[i+8192]),vec(p[i+8193]),u-x),v-y)*(1.f/255);
}
V geo(float lat,float lon){lat*=deg;lon*=deg;return {cosf(lat)*cosf(lon),cosf(lat)*sinf(lon),sinf(lat)};}
float fall(float x,float scale){return expf(-abs(x)/scale);}
int main(int argc,char**argv){
    int w=argc>1?atoi(argv[1]):3840,h=w*9/16;
    float lon=argc>2?atof(argv[2]):-96,lat=argc>3?atof(argv[3]):16.f;
    Stars stars;
    Frame clouds("site/earth/clouds.png");Map night("night"),day("day");
    vector<Pixel> pic(w*h);
    float dist=8850,R=6371,F=.79f*w,below=acosf(R/dist);
    V Z=geo(lat,lon),X=geo(0,lon+90),Y=cross(Z,X);
    float tilt=below-atanf(.237f*h/F);
    V dir=Y*cosf(tilt)-Z*sinf(tilt),up=Y*sinf(tilt)+Z*cosf(tilt);
    V eye=Z*dist;
    #pragma omp parallel for schedule(dynamic,16)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
       float u=(x+.5f)/w-.5f,v=(y+.5f)/h-.5f;
       V a=norm(dir*F+up*(-v*h)+X*(u*w));
       float t=-dot(a,eye);
       V tangent=eye+a*t;
       float alt=sqrtf(dot(tangent,tangent))-R;
       float dx=u,dy=(v-.2345f)*9.f/16;
       float d=hypotf(dx,dy),near=fall(dx,.164f);
       V col={};
       if(alt>0){
          V s=stars.sample(2960+u*1580+v*330,1536+u*744-v*720+203);
          float fog=smooth(.15f+abs(u)*1.1f+abs(v)*.67f);
          s=s*ler(V{.45f,.58f,.91f},V{.76f,.82f,.98f},fog);
          col=V{4,7,13}+V{sqrtf(s.x),sqrtf(s.y),sqrtf(s.z)}*(80+fog*28)+s*82.f;
          col=col*(.45f+.60f*fog);
          col=col+V{12,16,23}*expf(-alt/550.f);
       }else{
          V n=norm(eye+a*(t-sqrtf(-alt*(alt+2*R))));
          V sun=Y*cosf(below)-Z*sinf(below);
          V light=tex(night.px,n);
          V ground=tex(day.px,n),cloud=tex(clouds.px,n);
          float c=cloud.x;
          float depth=dot(n,a)*-1;
          float shadow=expf(-depth*3.58f);
          V city=V{1,.705f,.40f}*(336*powf(light.x,2.2f)*(.92f-.46f*c));
          V earth=V{4,10,19}+ground*V{18,24,35}+V{38,52,76}*powf(c,1.48f);
          col=earth*(.59f+.95f*shadow)+city*(.94f-.75f*shadow);
          col=col+V{17,43,82}*(.88f*shadow);
          col=col+V{90,66,48}*(expf(-depth*5.f)*near*(.42f+1.46f*c));
       }
       // Optical path through the edge of the atmosphere and the solar aureole.
       float blu=expf(-fabsf(alt-17.f)/(alt<17?35.f:26.f));
       col=col+V{48,114,188}*(blu*(.82f+.34f*near));
       col=col+V{105,46,20}*(expf(-fabsf(alt-2)/39.f)*near*2.18f);
       col=col+V{202,120,51}*(fall(alt,9.1f)*fall(dx,.27f));
       float flare=3.8f*fall(d,.008f)+.95f*fall(d,.036f)+.49f*fall(d,.118f)+.4f*fall(d,.035f)*powf(abs(cosf(atan2f(dy,dx)*4.01f)),67.f);
       col=col+V{238,152,79}*(flare*(alt>0?1.f:.85f));
       col=col+V{90,114,150}*(fall(dy,.00092f)*fall(dx,.138f)*.86f);
       float visibility=(1-.55f*sq(2*u)-.14f*sq(2*v));
       float grain=hash1(y*w+x)*.87f;
       pic[y*w+x]=rgb(col*visibility+V{grain,grain,grain});
    }
    save("out/v5/qc/orbit.png",pic,w,h);
}
