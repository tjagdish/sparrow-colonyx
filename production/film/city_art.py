"""Four facades, eight bays by eight floors, abandoned: glass, blinds, holes, stains. Writes site/nyc/f0..3_{col,rgh,hgt}.png"""
import numpy as np, os; from PIL import Image, ImageFilter, ImageDraw
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site/nyc/'); N=1536; r=np.random.default_rng(4)
def nz(n,m=None): return np.asarray(Image.fromarray(r.integers(0,255,(m or n,n),np.uint8)).resize((N,N),Image.BICUBIC)).astype(np.float32)/255
kinds=[((.46,.38,.30),.50,.58,.10),((.38,.27,.21),.42,.56,.10),((.52,.50,.46),.46,.62,.09),((.10,.13,.15),.88,.80,.02)]       # stone, brick, limestone, glass wall
for k,(wall,ww,wh,_) in enumerate(kinds):
    B=N//8; col=np.ones((N,N,3),np.float32)*np.array(wall); col*=(.72+.36*nz(9)[...,None])*(.86+.28*nz(200)[...,None]); rgh=np.full((N,N),.85,np.float32)-.1*nz(60); h=np.full((N,N),.62,np.float32)
    if k==1:
        yy=np.arange(N); br=((yy%6)<1).astype(np.float32); col*=(1-.22*br[:,None,None]); h-=.05*br[:,None]
    im=Image.fromarray((np.clip(col,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); ro=Image.fromarray((rgh*255).astype(np.uint8)); dr=ImageDraw.Draw(ro); hi=Image.fromarray((h*255).astype(np.uint8)); dh=ImageDraw.Draw(hi)
    for i in range(8):
        for j in range(8):
            x0=int(i*B+B*(1-ww)/2); x1=int(x0+B*ww); y0=int(j*B+B*(1-wh)*.45); y1=int(y0+B*wh); q=r.random(); g=(int(18+r.integers(0,16)),int(24+r.integers(0,18)),int(28+r.integers(0,20)))
            fr=tuple(int(255*c*.55) for c in wall) if k<3 else (46,50,52); d.rectangle([x0-5,y0-5,x1+5,y1+9],fill=fr); dh.rectangle([x0-5,y0-5,x1+5,y1+5],fill=140); dh.rectangle([x0-7,y1+4,x1+7,y1+11],fill=215)
            d.rectangle([x0,y0,x1,y1],fill=g); dr.rectangle([x0,y0,x1,y1],fill=int(r.integers(8,34))); dh.rectangle([x0,y0,x1,y1],fill=92)
            if q<.20: d.rectangle([x0,y0,x1,y1],fill=(3,3,4)); dr.rectangle([x0,y0,x1,y1],fill=235); dh.rectangle([x0,y0,x1,y1],fill=10)                       # glass gone
            elif q<.40: f=r.random(); d.rectangle([x0,y0,x1,int(y0+(y1-y0)*f)],fill=tuple(int(v*(.5+.4*r.random())) for v in (150,138,112)))                       # a blind left down
            mx=(x0+x1)//2; d.rectangle([mx-2,y0,mx+2,y1],fill=fr);
            if k<3: my=(y0+y1)//2; d.rectangle([x0,my-2,x1,my+2],fill=fr)
            if r.random()<.5 and k<3:
                for _ in range(4): sx=int(r.integers(x0,x1)); L=int(B*r.uniform(.3,1.1)); s=Image.new('RGBA',(10,L)); a=(np.linspace(1,0,L)[:,None]*np.hanning(10)[None]*r.uniform(40,110)).astype(np.uint8); s=Image.fromarray(np.dstack([np.full_like(a,24),np.full_like(a,20),np.full_like(a,16),a]),'RGBA'); im.paste(s,(sx,y1+8),s)     # rust and soot below the sills
    im.save(D+f'f{k}_col.png'); ro.save(D+f'f{k}_rgh.png'); hi.filter(ImageFilter.GaussianBlur(1)).save(D+f'f{k}_hgt.png')
print('facades ok')
