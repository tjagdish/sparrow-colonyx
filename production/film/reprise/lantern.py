from pathlib import Path
import subprocess as sp
d=Path('out/reprise')
src=Path('film/v5/mineral.cpp').read_text()
src=src.replace('t=frame/191.f;','t=frame/31.f;').replace('tx=ler(-143.f,8.f,u)+9.f*(v-t);','tx=ler(99.f,129.f,.63f*t+.37f*u);').replace('ty=ler(76.f,-26.f,v*.18f+u*.82f);','ty=ler(-101.f,-94.f,t);').replace('dis=(336+u*681+t*103)*1.324f;','dis=(371+u*31+t*22)*1.324f;').replace('float th=.845f+.178f*v;','float th=.819f+.134f*v;')
src=src.replace('float focus=cam.dis+3-9*(1-smooth(cam.t*2.f));','float focus=cam.dis-7-5*smooth(cam.t);')
src=src.replace('V L=V{.78f,.866f,1.065f}*ciel+V{1.12f,.899f,.60f}*sun;','''// The open sky is the only fill. The lamp is just beyond the left shoulder.
    float x=(i-.5f*N)*pitch,y=(j-.5f*M)*pitch;
    float radius=1.f/(1+.000012f*(sq(x+43)+sq(y-26)));
    V L=V{.143f,.245f,.428f}*ciel+V{2.14f,1.36f,.633f}*(sun*radius);
    L=L+V{.55,.268,.08}*(radius*ciel);''')
src=src.replace('V{18.f,14.f,10.f}*(vis*p.grey/255.f)','V{72.f,43.f,20.f}*((.65f+.35f*vis)*p.grey/255.f)')
src=src.replace('float dust=0;', '''float glint=.947f+.018f*sinf(11*sec)+.005f*sinf(23*sec)+.03f*sinf(sec*6.55f);
        float shadeL=smooth(sat(.83f-1.8f*abs(dy-.028f+.13f*dx)));
        float side=1-.18f*smooth(sat(.6f+dx-t*.66f));
        p=p*V{glint,glint,1.02}*(side*(.6f+.53f*shadeL));
        p=p+V{16,9,3}*expf(-9*(sq(dx+.54f)+sq(dy+.18f)));
        float dust=0;''')
src=src.replace('if(frame>47)','if(frame>=0)').replace('float amount=.118f*expf(-21.f*(t-.74f)*(t-.74f));','float amount=.115f*expf(-14.f*(t-.71f)*(t-.71f));')
src=src[:src.index('    char path[120];snprintf(path,sizeof path,"out/v5')] + '''    if(fwrite(img.data(),3,w*h,stdout)!=w*h)exit(6);
}
int main(int argc,char**argv){
  relief();light();
  for(int i=atoi(argv[2]);i<atoi(argv[3]);i++)render(i,3840,false);
}
'''
(d/'lantern.cpp').write_text(src)
cmd=next(l for l in Path('film/reprise/build.sh').read_text().splitlines() if l.startswith('clang++')).split(' film/reprise/')[0].split()
sp.run(cmd+['out/reprise/lantern.cpp','-o','out/reprise/lantern'],check=True)
