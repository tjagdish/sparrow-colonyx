"""Hull plating: panels cut again and again into smaller ones, with seams, rivets, hatches and wear. Writes site/hull_{col,rgh,hgt}.png, body_*.png (rocket)"""
import numpy as np, os; from PIL import Image, ImageDraw, ImageFilter
S=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'site/')
def nz(r,n,N): return np.asarray(Image.fromarray(r.integers(0,255,(n,n),np.uint8)).resize((N,N),Image.BICUBIC)).astype(np.float32)/255
def plates(seed,N,least,spread,rivets,name,base,streak):
    r=np.random.default_rng(seed); col=Image.new('RGB',(N,N)); d=ImageDraw.Draw(col); h=Image.new('L',(N,N),128); dh=ImageDraw.Draw(h); g=Image.new('L',(N,N),120); dg=ImageDraw.Draw(g); L=[(0,0,N,N)]; out=[]
    while L:
        x,y,w,q=L.pop()
        if (w>least*2.2 or q>least*2.2) and (r.random()<.93 or max(w,q)>N/5):
            f=float(r.choice((.33,.5,.5,.62,.4)))
            if w>q*float(r.uniform(.8,1.3)): k=int(w*f); L+=[(x,y,k,q),(x+k,y,w-k,q)]
            else: k=int(q*f); L+=[(x,y,w,k),(x,y+k,w,q-k)]
        else: out.append((x,y,w,q))
    for x,y,w,q in out:
        v=float(np.clip(r.normal(1,spread),.62,1.3)); t=r.random(); c=np.array(base)*v; c=c*np.array([.93,.97,1.02]) if t<.18 else c*np.array([1.03,1.0,.94]) if t<.36 else c; lv=int(np.clip(r.normal(132,16),90,185)); d.rectangle([x,y,x+w,y+q],fill=tuple(int(np.clip(z*255,0,255)) for z in c)); dh.rectangle([x,y,x+w,y+q],fill=lv); dg.rectangle([x,y,x+w,y+q],fill=int(np.clip(r.normal(118,26),60,190)))
        if w>least*1.3 and q>least*1.3 and r.random()<.42:                          # a hatch, a vent, a box let into the plate
            a,b=int(w*r.uniform(.22,.55)),int(q*r.uniform(.22,.55)); u,z=int(x+r.uniform(.12,.8)*(w-a)),int(y+r.uniform(.12,.8)*(q-b)); k=r.random(); dk=tuple(int(255*z2*(.55 if k<.3 else .86)) for z2 in c); d.rectangle([u,z,u+a,z+b],fill=dk); dh.rectangle([u,z,u+a,z+b],fill=lv+(34 if k>.5 else -46));
            if k<.3: [d.line([u+3,z+j,u+a-3,z+j],fill=(24,25,27),width=2) for j in range(4,b-2,7)]
        s=(int(52*base[0]/.6),int(53*base[1]/.6),int(55*base[2]/.6)); d.rectangle([x,y,x+w,y+q],outline=s,width=2); dh.rectangle([x,y,x+w,y+q],outline=52,width=3)
        if rivets and w>40 and q>40: [ (d.ellipse([a-1.6,b-1.6,a+1.6,b+1.6],fill=s), dh.ellipse([a-2,b-2,a+2,b+2],fill=lv+44)) for a in range(x+9,x+w-6,15) for b in (y+9,y+q-9)]
    c=np.asarray(col).astype(np.float32)/255; c*=(.80+.36*nz(r,7,N))[...,None]*(.90+.20*nz(r,160,N))[...,None]; st=np.asarray(Image.fromarray(r.integers(0,255,(10,N//5),np.uint8)).resize((N,N),Image.BICUBIC)).astype(np.float32)/255; c*=(1-streak*np.clip(st-.55,0,1)*2)[...,None]; ro=np.asarray(g).astype(np.float32)/255*(.8+.45*nz(r,60,N)); hh=np.asarray(h.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)+6*(nz(r,500,N)-.5)
    for a,z in ((c,'col'),(ro,'rgh'),(hh/255,'hgt')): Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(f'{S}{name}_{z}.png')
    print(name,len(out),'plates')
plates(3,3072,46,.11,True,'hull',(.60,.60,.59),.25); plates(8,2048,150,.05,True,'body',(.74,.735,.715),.55)
