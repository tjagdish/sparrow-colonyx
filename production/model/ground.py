"""Prepares the ground's pictures: colour lifted from the washed-out imagery, tyre tracks and road painted in, shrub places found."""
import numpy as np, json, math, sys
from PIL import Image, ImageFilter, ImageDraw
sys.path.insert(0,'model'); from plan import *
S='site/'; rng=np.random.default_rng(7)
def albedo(a):
    a=(np.asarray(a).astype(np.float32)/255); l=a.mean(2,keepdims=True); a=l+(a-l)*1.12; a=np.clip((a-0.06)*1.12,0,1)
    return np.clip(a*np.array([1.05,0.985,0.90]),0,1)
near=Image.open(S+'img_near.jpg').convert('RGB'); PX=near.size[0]/1400.0      # px per metre
def P(x,y): return ((x+SHIFT[0]+700)*PX,(700-(y+SHIFT[1]))*PX)
def tracks(size,ppm,toP,wide):
    m=Image.new('L',size,0); d=ImageDraw.Draw(m)
    road=[(20,-42),(-30,-46),(-90,-44),(-150,-30),(-225,14),(-400,104),(-700,255),(-1080,440),(-1470,654),(-2200,960),(-2940,1308),(-5900,2300)]
    pts=[]
    for (x0,y0),(x1,y1) in zip(road,road[1:]):
        n=max(2,int(math.hypot(x1-x0,y1-y0)/6)); pts+=[(x0+(x1-x0)*k/n,y0+(y1-y0)*k/n) for k in range(n)]
    pts=np.array(pts); k=np.ones(15)/15; sm=np.stack([np.convolve(np.pad(pts[:,i],7,'edge'),k,'valid') for i in (0,1)],1)
    base=Image.new('L',size,0); ImageDraw.Draw(base).line([toP(*q) for q in sm],fill=150,width=max(2,int(wide*ppm)))
    if ppm>1.5:
        for b in range(30):                                             # thirty buses went out this way
            off=rng.normal(0,1.3); wob=np.cumsum(rng.normal(0,.05,len(sm))); wob-=np.linspace(wob[0],wob[-1],len(sm)); s=off+wob
            t=np.gradient(sm,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); nrm=np.stack([-t[:,1],t[:,0]],1)
            for g in (-1.0,1.0): d.line([toP(*q) for q in sm+nrm*(s+g)[:,None]],fill=int(rng.uniform(60,140)),width=max(1,int(.3*ppm)))
        for b in range(26):                                             # turning on the lot
            x=rng.uniform(-30,34); y0=rng.uniform(-66,-40); r=rng.uniform(9,16); a0=rng.uniform(0,360)
            for g in (-1.0,1.0): c=toP(x,y0); q=(r+g)*ppm; d.arc([c[0]-q,c[1]-q,c[0]+q,c[1]+q],a0,a0+rng.uniform(50,130),fill=int(rng.uniform(50,120)),width=max(1,int(.3*ppm)))
    return np.asarray(base.filter(ImageFilter.GaussianBlur(1.2*ppm if ppm>1 else .8))).astype(np.float32)/255,np.asarray(m.filter(ImageFilter.GaussianBlur(.6))).astype(np.float32)/255
A=albedo(near)
# shrubs: dark, green-leaning spots in the picture, one point a clump
small=np.asarray(near.resize((1400,1400),Image.BOX)).astype(np.float32); g=small[...,1]-(small[...,0]+small[...,2])/2; lum=small.mean(2)
loc=np.asarray(Image.fromarray(lum.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))).astype(np.float32); dark=np.clip((loc-lum)/22,0,1)*np.clip((g+4)/9,.25,1)
pts=[]; d2=dark.copy()
for _ in range(9000):
    k=int(np.argmax(d2)); y,x=divmod(k,1400); v=d2[y,x]
    if v<.34: break
    r=1
    while r<4 and dark[max(0,y-r):y+r+1,max(0,x-r):x+r+1].mean()>.33: r+=1
    d2[max(0,y-r-1):y+r+2,max(0,x-r-1):x+r+2]=0; pts.append((x-700+.5-SHIFT[0],700-y-.5-SHIFT[1],float(r)))
pts=np.array(pts); np.save(S+'shrubs.npy',pts); print('shrubs',len(pts),'mean r',pts[:,2].mean())
soft,tr=tracks(near.size,PX,P,7.5); sand=np.array([.60,.475,.345],np.float32)
# graded pad round the buildings
yy,xx=np.mgrid[0:near.size[1],0:near.size[0]].astype(np.float32); X=xx/PX-700-SHIFT[0]; Y=700-yy/PX-SHIFT[1]
pad=np.clip((1.0-np.maximum(np.abs(X+18)/72,np.abs(Y+2)/74))*6,0,1)
for (cx,cy),r in DOMES: pad=np.maximum(pad,np.clip((r+7-np.hypot(X-cx,Y-cy))/4,0,1))
n1=np.asarray(Image.fromarray(rng.integers(0,255,(500,500),np.uint8)).resize(near.size,Image.BICUBIC)).astype(np.float32)/255
n2=np.asarray(Image.fromarray(rng.integers(0,255,(90,90),np.uint8)).resize(near.size,Image.BICUBIC)).astype(np.float32)/255
padcol=sand*(.80+.16*n1+.16*n2)[...,None]; A=A*(1-pad[...,None]*.92)+padcol*pad[...,None]*.92
rs=np.clip(soft*1.7,0,1)[...,None]; A=A*(1-rs)+sand*np.array([1.22,1.26,1.30],np.float32)*(.90+.16*n1)[...,None]*rs; A=A*(1-.46*tr[...,None])
Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)).save(S+'near.jpg',quality=93)
Image.fromarray((np.maximum(pad,soft)*255).astype(np.uint8)).resize((1400,1400)).save(S+'pad.png')
mid=Image.open(S+'img_mid.jpg').convert('RGB'); pm=mid.size[0]/12000.0
soft,_=tracks(mid.size,pm,lambda x,y:((x+SHIFT[0]+6000)*pm,(6000-(y+SHIFT[1]))*pm),7.0); M=albedo(mid); rs=np.clip(soft*1.6,0,1)[...,None]; M=M*(1-rs)+sand*np.array([1.2,1.24,1.28],np.float32)*rs
Image.fromarray((np.clip(M,0,1)*255).astype(np.uint8)).save(S+'mid.jpg',quality=93)
Image.fromarray((albedo(Image.open(S+'img_far.jpg').convert('RGB'))*255).astype(np.uint8)).save(S+'far.jpg',quality=93)
for n in ('near','mid','far'): np.save(S+f'dem_{n}.npy',np.array(Image.open(S+f'dem_{n}.tif')).astype(np.float32))

# the lot, close: 4 cm to the pixel over 170 m, with its own cover
Q=4096; q=Q/170.0; X0,Y0=-103.0,-88.0; T=lambda x,y:((x-X0)*q,Q-(y-Y0)*q); rng=np.random.default_rng(12)
def field(n): return np.asarray(Image.fromarray(rng.integers(0,255,(n,n),np.uint8)).resize((Q,Q),Image.BICUBIC)).astype(np.float32)/255
yy,xx=np.mgrid[0:Q,0:Q].astype(np.float32); X=xx/q+X0; Y=(Q-yy)/q+Y0; f1,f2,f3=field(24),field(140),field(900)
edge=np.maximum(np.abs(X+18)/72,np.abs(Y+2)/74)+(f1-.5)*.16+(f2-.5)*.06; cover=np.clip((1.0-edge)*9,0,1)
for (cx,cy),r in DOMES[:2]: cover=np.maximum(cover,np.clip((r+6-np.hypot(X-cx,Y-cy)+(f2-.5)*3)/3,0,1))
col=sand*(.74+.20*f1+.20*f2+.14*f3)[...,None]
m=Image.new('L',(Q,Q),0); d=ImageDraw.Draw(m); road=np.array([(38,-44),(14,-47),(-8,-47),(-36,-46.5),(-64,-45.5),(-90,-44),(-104,-42)],float); t=np.linspace(0,1,240); xs=np.interp(t,np.linspace(0,1,7),road[:,0]); ys=np.interp(t,np.linspace(0,1,7),road[:,1]); k=np.ones(31)/31; ys=np.convolve(np.pad(ys,15,'edge'),k,'valid')
def track(px,py,a,w=.27):
    tx,ty=np.gradient(px),np.gradient(py); L=np.hypot(tx,ty)+1e-6; nx,ny=-ty/L,tx/L
    for g in (-1.02,1.02): d.line([T(u,v) for u,v in zip(px+nx*g,py+ny*g)],fill=a,width=int(w*q))
for b in range(30):
    o=rng.normal(0,1.5); wob=np.convolve(np.pad(np.cumsum(rng.normal(0,.09,240)),20,'edge'),np.ones(41)/41,'valid'); st=int(rng.uniform(0,110)); track(xs[st:],(ys+o+wob-wob[-1])[st:],int(rng.uniform(70,190)))
for b in range(34):
    cx,cy=rng.uniform(-36,38),rng.uniform(-70,-34); r=rng.uniform(8,17); a=np.radians(np.linspace(0,rng.uniform(50,170),60)+rng.uniform(0,360)); track(cx+r*np.cos(a),cy+r*np.sin(a),int(rng.uniform(50,150)))
tr=np.asarray(m.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32)/255; tr*=(.55+.75*f3)
m=Image.new('L',(Q,Q),0); d=ImageDraw.Draw(m)                          # where twelve hundred people walked out to the buses
for b in range(5200):
    s_=rng.random(); x=4+rng.normal(0,1.5+7*s_)+(-16+34*rng.random())*s_; y=-20.5-24*s_; c=T(x,y); a=rng.normal(0,.35); l=.15*q; d.line([(c[0]-math.sin(a)*l,c[1]-math.cos(a)*l),(c[0]+math.sin(a)*l,c[1]+math.cos(a)*l)],fill=int(rng.uniform(60,170)),width=int(.10*q))
ft=np.asarray(m.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32)/255
m=Image.new('L',(Q,Q),0); d=ImageDraw.Draw(m)
for b in range(70): c=T(rng.uniform(-34,40),rng.uniform(-68,-30)); r=rng.uniform(.1,.7)*q; d.ellipse([c[0]-r,c[1]-r*rng.uniform(.5,1),c[0]+r,c[1]+r*.8],fill=int(rng.uniform(50,150)))
oil=np.asarray(m.filter(ImageFilter.GaussianBlur(7))).astype(np.float32)/255
col=col*(1-.40*tr[...,None])*(1-.34*ft[...,None])*(1-.5*oil[...,None])
Image.fromarray((np.dstack([np.clip(col,0,1),cover])*255).astype(np.uint8),'RGBA').save(S+'lot.png')
Image.fromarray(np.clip(128-90*tr-70*ft+24*(f3-.5),0,255).astype(np.uint8)).save(S+'lot_h.png')
