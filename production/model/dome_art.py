"""Pictures the dome needs: leaf skins, her screen, tags. python3 model/dome_art.py"""
import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site/')
rng=np.random.default_rng(1)
def noise(n,N): return np.asarray(Image.fromarray(rng.integers(0,255,(n,n),np.uint8)).resize((N,N),Image.BICUBIC)).astype(np.float32)/255
def leaf(name,base,edge,vein,veins=9,w=.010,ang=.75,soft=1.0,spread=0.0,N=768):
    v,u=np.mgrid[0:N,0:N].astype(np.float32)/N; u=1-v if False else v; x=(np.mgrid[0:N,0:N][1]/N-.5)*2; y=1-np.mgrid[0:N,0:N][0]/N       # y from stalk (0) to tip (1)
    c=np.array(base)*(1-np.abs(x)[...,None]**2)+np.array(edge)*(np.abs(x)[...,None]**2); c=c*(.80+.4*noise(9,N))[...,None]*(.9+.2*noise(90,N))[...,None]
    m=np.exp(-(np.abs(x)/(w*2.6*(1.25-y)))**2)
    for k in range(veins):
        y0=.04+.86*k/veins
        for s in (-1,1):
            t=np.clip(x*s,0,1); yy=y0+ang*t*.30+.10*t*t+.012*np.sin(9*t+k); d=np.abs(y-yy); m=np.maximum(m,np.exp(-(d/(w*(1.05-.65*t)))**2)*(x*s>0)*(1-.55*t))
    f=np.abs(noise(46,N)-.5)*2; m2=np.exp(-(f/.10)**2)*.28; m=np.clip(np.maximum(m,m2*soft),0,1)
    halo=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(N*.022))).astype(np.float32)/255*spread; a=np.clip(np.maximum(m,halo),0,1)[...,None]
    Image.fromarray((np.clip(c*(1-a)+np.array(vein)*a,0,1)*255).astype(np.uint8)).save(S+f'leaf_{name}.png'); Image.fromarray(np.clip(150-110*m+18*(noise(60,N)-.5),0,255).astype(np.uint8)).save(S+f'leaf_{name}_h.png')
leaf('clover',(.30,.50,.20),(.25,.43,.17),(.33,.06,.32),veins=8,w=.017,spread=1.25,soft=.9)
leaf('kale',(.16,.31,.19),(.20,.36,.20),(.55,.66,.46),veins=8,w=.013)
leaf('lettuce',(.42,.60,.20),(.34,.54,.17),(.66,.76,.42),veins=7,w=.013)
leaf('red',(.30,.36,.16),(.33,.09,.13),(.55,.40,.34),veins=7,w=.012)
leaf('tomato',(.17,.31,.10),(.15,.28,.09),(.36,.48,.22),veins=6,w=.014)
leaf('bean',(.24,.42,.13),(.20,.37,.11),(.42,.56,.26),veins=6,w=.012)
# her screen
F=lambda n,i=0:ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',n,index=i)
W,H=1600,920; im=Image.new('RGB',(W,H),(7,14,17)); d=ImageDraw.Draw(im); ink=(190,226,214); dim=(92,124,118); amb=(240,176,92)
d.text((56,40),'Growth readings',font=F(46,1),fill=ink); d.text((56,100),'Dome One, night cycle',font=F(28),fill=dim); d.text((W-56,48),'07 JUL 2126   22:51',font=F(30),fill=dim,anchor='ra')
rows=[('Zone 1','Kale',+.82,'responding to new light cycle'),('Zone 2','Leafy greens',+.55,'steady'),('Zone 3','Beans',-.10,'stalled'),('Zone 4','Beans',-.16,'stalled'),('Zone 5','Tomatoes',+.34,'steady'),('Zone 6','Modified starch',+.21,'steady')]
r=np.random.default_rng(6)
for i,(z,c,g,n) in enumerate(rows):
    y=170+i*76; d.line([(56,y-10),(W-56,y-10)],fill=(26,42,44),width=2); d.text((56,y+6),z,font=F(30),fill=dim); d.text((210,y+6),c,font=F(32,1),fill=ink); col=ink if g>0 else amb; d.text((520,y+8),n,font=F(27),fill=col)
    q=np.cumsum(r.normal(g*.22,.55,60)); q=(q-q.min())/(np.ptp(q)+1e-6) if g>0 else .45+.12*np.sin(np.arange(60)*.5)+r.normal(0,.05,60); d.line([(1010+k*8.9,y+50-40*float(a)) for k,a in enumerate(q)],fill=col,width=4)
y=650; d.rounded_rectangle([44,y,W-44,H-40],10,fill=(30,26,20)); d.text((76,y+24),'Lucas Johnson',font=F(32,1),fill=amb); d.text((W-76,y+28),'priority',font=F(27),fill=(170,130,80),anchor='ra')
for k,l in enumerate(('FIELDS \u2013 Output from Zones 3 and 4 is below projection.','Need contingency report by 0700. Scaling rationing again','is not an option.')): d.text((76,y+76+k*44),l,font=F(34),fill=(236,222,200))
im.save(S+'screen.png')
def tag(name,text,size,box=(420,150),font='/System/Library/Fonts/Noteworthy.ttc'):
    im=Image.new('RGB',box,(226,222,208)); a=np.asarray(im).astype(np.float32); a*=(.94+.08*np.asarray(Image.fromarray(rng.integers(0,255,(6,12),np.uint8)).resize(box,Image.BICUBIC))/255)[...,None]; im=Image.fromarray(a.astype(np.uint8)); ImageDraw.Draw(im).text((box[0]/2,box[1]/2),text,font=ImageFont.truetype(font,size,index=1),fill=(38,40,62),anchor='mm'); im.save(S+f'tag_{name}.png')
tag('jeff','Jeff',96); tag('rob','Rob',96)
# the sky over New Mexico: faint stars and the Milky Way rising in the south-east
N=(2048,4096); lat=np.radians(90-np.arange(N[0])*180/N[0])[:,None]; az_=np.radians(np.arange(N[1])*360/N[1])[None]; v=np.stack([np.cos(lat)*np.sin(az_),np.cos(lat)*np.cos(az_),np.sin(lat)*np.ones_like(az_)],-1)
p=np.array([-.62,-.18,.76]); p/=np.linalg.norm(p); b=np.arcsin(np.clip(v@p,-1,1)); nz=lambda n:np.asarray(Image.fromarray(rng.integers(0,255,(n,n*2),np.uint8)).resize((N[1],N[0]),Image.BICUBIC)).astype(np.float32)/255
cl=.5*nz(18)+.3*nz(50)+.2*nz(140); mw=np.exp(-(b/.17)**2)*(.35+.9*cl)*(1-.75*np.exp(-((b-.02)/.045)**2)*(nz(30)>.45)); sky=np.zeros((*N,3),np.float32)+mw[...,None]*np.array([.020,.021,.026])
def put(k,lo,hi,dens):
    y=(np.arccos(rng.uniform(-1,1,k))/np.pi*N[0]).astype(int).clip(0,N[0]-1); x=rng.integers(0,N[1],k); ok=rng.random(k)<(dens+(1-dens)*np.clip(mw[y,x]*1.6,0,1)); y,x=y[ok],x[ok]; t=rng.random(len(y)); a=lo*(hi/lo)**(rng.random(len(y))**3); c=np.stack([.82+.35*(1-t),.90+.05*t,.85+.35*t],1)*a[:,None]; np.add.at(sky,(y,x),c)
put(70000,.03,.30,.35); put(2600,.25,6,.8); np.save(S+'stars.npy',sky.astype(np.float16)); print('art ok',sky.max())
