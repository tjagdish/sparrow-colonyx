"""tile.py out.png width cols img img ... : a contact sheet"""
import sys; from PIL import Image
o,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); I=[Image.open(p).convert('RGB') for p in sys.argv[4:]]; I=[i.resize((w,round(i.size[1]*w/i.size[0])),Image.LANCZOS) for i in I]; h=max(i.size[1] for i in I); r=-(-len(I)//c); S=Image.new('RGB',(w*c,h*r))
for k,i in enumerate(I): S.paste(i,((k%c)*w,(k//c)*h))
S.save(o)
