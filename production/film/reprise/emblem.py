from pathlib import Path
import subprocess as sp
src=Path('film/v7/finale/title.cpp').read_text()
src=src.replace("float imprint=win(56,81,f);","float imprint=win(56,81,f)*(1-win(192,232,f));").replace("float name=win(81,110,f);","float name=win(81,110,f)*(1-win(206,248,f));")
src=src.replace('c=ler(c,p,w);','c=ler(c,p,w*(1-win(225,277,f)));')
src=src.replace('float height=298+118*g;','''float lift=win(260,344,f);
        float height=ler(298+118*g,800.f,lift);''')
src=src.replace('1-.229f*g,height','1-.229f*g+.61f*win(260,356,f),height')
src=src.replace('float fall=1-', 'float fall=1-').replace('+.97f*atmos','+.97f*atmos+2.65f*win(215,343,f)')
src=src.replace('if(near&&abs(hx)<5.75f)','if(f<277&&near&&abs(hx)<5.75f)')
src=src.replace('for(int i=0;i<(argc>1?argc-1:384);i++){','for(int i=0;i<(argc>1?argc-1:193);i++){').replace('atoi(argv[1+i]):i;','atoi(argv[1+i]):191+i;')
src=src.replace('        for(int y=0;y<H;y++){','        #pragma omp parallel for schedule(static)\n        for(int y=0;y<H;y++){')
Path('out/reprise/emblem.cpp').write_text(src)
line=next(s for s in Path('film/v7/finale/build.sh').read_text().splitlines() if s.startswith('clang++'))
sp.run(line.split('"')[0].split()+['out/reprise/emblem.cpp','-o','out/reprise/emblem'],check=True)
