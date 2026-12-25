"""The title cues are drawn once at twice UHD resolution, for the animation compositor.
Uses the same Avenir Next faces and tracking as the first film."""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from cut import WORDS
out=Path('out/v5/typography')
out.mkdir(parents=True,exist_ok=True)
W,H=3840,1600
styles=dict(say=(46,5,.022,.845), low=(34,2,.36,.860), card=(66,2,.235,.535),sub1=(27,2,.46,.68),sub2=(40,2,.34,.775))
def build():
    cues=[]
    for a,b,text,kind,*override in WORDS:
        px,ix,tr,y=styles[kind]
        if override:y=override[0]
        if a==2118:px=43
        S=2
        ft=ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc',int(px*2*S),index=ix)
        widths=[ft.getlength(c) for c in text]
        space=tr*px*2*S*1.03
        tw=sum(widths)+space*(len(text)-1)
        assert tw<=W*S*.91,(text,int(tw/S))
        hi=Image.new('L',(W*S,400*S))
        pen=ImageDraw.Draw(hi);x=(W*S-tw)*.5
        for c,d in zip(text,widths):
            pen.text((x,250*S),c,font=ft,fill=255,anchor='ls')
            x+=d+space
        fill=hi.resize((W,400),Image.Resampling.LANCZOS)
        if kind in ('say','low','card'):shadow=fill.filter(ImageFilter.GaussianBlur(30 if kind=='card' else 14))
        else:shadow=Image.new('L',fill.size)
        (out/f'{a}.dat').write_bytes(fill.tobytes()+shadow.tobytes())
        cues.append(f'{a} {b} {kind} {round(y*H)-250}')
        print(a,b,kind,round(tw/S))
    (out/'cues').write_text('\n'.join(cues)+'\n')
if __name__=='__main__':build()
