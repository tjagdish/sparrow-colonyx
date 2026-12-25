// NASA Black Marble gray tiles. Stitch the two hemispheres across longitude -90,
// applying a sensor curve before integrating the resampling pyramid.
#include "optic.h"
#include <cassert>
int main(){
 int W=240*90,H=240*55;vector<unsigned char> night(W*H);
 for(int k=0;k<2;k++){
    FILE *in=fopen(k==0?"out/v8/A1.jpg":"out/v8/B1.jpg","rb");assert(in);
    jpeg_decompress_struct c;jpeg_error_mgr err;c.err=jpeg_std_error(&err);
    jpeg_create_decompress(&c);jpeg_stdio_src(&c,in);jpeg_read_header(&c,TRUE);
    c.out_color_space=JCS_GRAYSCALE;jpeg_start_decompress(&c);
    assert(c.output_height==21600&&c.output_width==21600);
    vector<uchar> row(21600);int y=0;
    while(c.output_scanline<c.output_height){
        JSAMPROW p=row.data();jpeg_read_scanlines(&c,&p,1);
        if(y>=25*240&&y<(25+55)*240){
            memcpy(&night[(y-25*240)*W+k*W/2],&row[(1-k)*W/2],W/2);
        }y++;
    }
    jpeg_finish_decompress(&c);jpeg_destroy_decompress(&c);fclose(in);
 }
 vector<int>cts(256);
 for(auto i:night)cts[i]++;
 for(int i=0;i<256;i+=5)if(cts[i])fprintf(stderr,"%i:%i ",i,cts[i]);
 FILE *o=fopen("out/v8/bluemarble.dat","wb");
 vector<Pixel> chart;
 for(int level=0;level<7;level++){
    fwrite(&W,4,1,o);fwrite(&H,4,1,o);fwrite(night.data(),1,W*H,o);
    if(level==4){
        for(auto i:night)chart.push_back({i,i,i});
        save("out/v8/qc/lights.png",chart,W,H);
    }
    int w=W/2,h=H/2;
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
      int i=y*2*W+x*2;night[y*w+x]=(night[i]+night[i+1]+night[i+W]+night[i+W+1]+2)/4;
    }
    W=w;H=h;night.resize(w*h);
 }
 fclose(o);
}
