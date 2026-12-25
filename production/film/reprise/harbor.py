from pathlib import Path
# Keep the original plates, camera, and type animation. Run before the fade.
src=Path('film/v9/light.cpp').read_text().replace('"lettering.h"','"../v9/lettering.h"')
h=Path('film/v6/hudson.cpp').read_text()
s=Path('film/v6/smoke.h').read_text()
s=s[:s.index('const Plume all[]')] + '''const Plume all[]={
      {{586,23,38},290,47,-212,.53},
      {{460,162,76},146,64,-250,.23},
      {{370,289,20},145,121,-255,.20},
      {{304,630,34},231,77,-290,.31}
    };
    '''+s[s.index('vector<Layer> frames;'):]
s=s.replace('int index=314','int index=694').replace('V{.052,.055,.064}','V{.102,.080,.088}').replace('V{.495,.315,.197}','V{.423,.304,.201}').replace('V wind=Across*(secs*2.6f)-Z*(secs*3.7f);','V wind=Across*(secs*5.8f)-Z*(secs*5.2f);')
s=s.replace('pic.rgb[j]=pic.rgb[j]*(1-a.x)+ash*a.x+edge*a.y;', 'pic.rgb[j]=rgb(vec(pic.rgb[j])*(1-a.x)+(ash*a.x+edge*a.y)*255.f);')
s=s.replace('void smoke(Image&pic,','void smoke(Pixels&picture,').replace('w=pic.w,h=pic.h','w=W,h=H').replace('pic.rgb[j]','picture[j]')
src=src.replace('void newyork(',h[h.index('struct Image'):h.index('struct Ripple')]+s+'\n#include "wrack.h"\nvoid newyork(')
src=src.replace('im[i]=rgb(col+diff*(hold*rise));\n }','im[i]=rgb(col+diff*(hold*rise));\n }\n wrack(im,c,depth,f); smoke(im,depth,c,f/24.f);')
src=src.replace('if(argc<5)return 2;','if(argc<4)return 2;').replace('last=atoi(argv[3]),offset=atoi(argv[4]);','last=atoi(argv[3])+255,offset=-256;first+=256;')
Path('out/reprise/newyork.cpp').write_text(src)
