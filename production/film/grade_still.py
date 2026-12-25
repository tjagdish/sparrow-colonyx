import sys; A=sys.argv[1:]; sys.argv=['x','final']; sys.path.insert(0,'film')
from edit import *
# g1.py out.jpg shot frame path [shot frame path ...] : any still, in the film's own grade
o=A[0]; L=[A[i:i+3] for i in range(1,len(A),3)]; S=Image.new('RGB',(1440,600*len(L)))
for k,(s,f,p) in enumerate(L): im=Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS); S.paste(Image.fromarray((np.clip(finish(np.asarray(im).astype(np.float32)/255,s,int(f)),0,1)*255).astype(np.uint8)).resize((1440,600),Image.LANCZOS),(0,600*k))
S.save(o,quality=92)
