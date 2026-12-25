"""Traces the title lettering from Dan's cover into outlines, so it can be cut in metal. Writes site/title.json"""
import numpy as np, json; from PIL import Image; from skimage import measure, filters
im=Image.open('site/covers/New-Sparrow-Cover-2.png').convert('RGB'); W,H=im.size
def trace(box,up,out):
    a=im.crop(box); a=a.resize((a.size[0]*up,a.size[1]*up),Image.LANCZOS); g=np.asarray(a).astype(float); v=g.min(2); v=filters.gaussian(v,up*.55); t=filters.threshold_otsu(v)*.80; m=np.pad(v,4); C=measure.find_contours(m,t); R=[]
    for c in C:
        p=measure.approximate_polygon(c[:-1] if np.allclose(c[0],c[-1]) else c,.34*up); area=.5*np.sum(p[:,1]*np.roll(p[:,0],1)-p[:,0]*np.roll(p[:,1],1))
        if abs(area)>up*up*14 and len(p)>3: R.append([[round((q[1]-4)/up,2),round(-(q[0]-4)/up,2)] for q in p])
    out['w']=box[2]-box[0]; out['h']=box[3]-box[1]; out['loops']=R; print(len(R),'loops',sum(len(r) for r in R),'points',a.size)
o={}; o['title']={}; trace((70,480,965,612),4,o['title']); json.dump(o,open('site/title.json','w'))
S=Image.new('L',(1790,264),0); from PIL import ImageDraw
d=ImageDraw.Draw(S)
for r in o['title']['loops']: d.line([(x*2,-y*2) for x,y in r+[r[0]]],fill=255,width=2)
c=im.crop((70,480,965,612)).resize((1790,264)); T=Image.new('RGB',(1790,528)); T.paste(c,(0,0)); T.paste(S.convert('RGB'),(0,264)); T.save('out/film/trace.png')
e=Image.open('site/covers/Sparrow-Emblem-only.png').convert('RGB'); a=np.asarray(e).astype(float)/255; l=a.min(2); k=np.clip((l-.20)/.30,0,1); k=filters.gaussian(k,1.0); Image.fromarray((np.dstack([a,k])*255).astype(np.uint8),'RGBA').save('site/emblem.png')
