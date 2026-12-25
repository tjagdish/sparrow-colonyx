"""Generate type masks and word onsets for the animation compositor. No backgrounds."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import os
W,H=3840,1600
p=Path('out/v6/typography');p.mkdir(exist_ok=True,parents=True)
fontfile='/System/Library/Fonts/Avenir Next.ttc'
# Out, baseline, type size, face, tracking in em, key, exposure length, hold, word entries.
# The perspective and blur curves are shared across each group of lines.
lines=[
 (133,756,151,5,.024,'prose',14,13,[(16,'In the timeline'),(43,'of the cosmos,')]),
 (133,984,187,5,.035,'prose',13,13,[(69,'we were'),(83,'a flicker.')]),
 (247,739,146,5,.026,'prose',14,14,[(146,'And yet,')]),
 (247,960,175,5,.025,'prose',13,14,[(169,'what a mark'),(188,'we made.')]),
 (349,713,117,2,.226,'place',9,13,[(265,'EARTH, 2126')]),
 (349,934,154,5,.025,'prose',10,13,[(279,'This world is'),(292,'beyond repair.')]),
 (475,1136,153,5,.025,'prose',11,12,[(397,'Beneath the'),(408,'New Mexico desert,')]),
 (572,754,159,5,.02,'prose',11,10,[(479,'2,000'),(488,'people are training')]),
 (572,986,180,5,.027,'prose',10,10,[(518,'to leave Earth.')]),
 (638,861,169,2,.196,'card',7,7,[(588,'ONE WAY OUT')]),
 (701,856,143,2,.15,'card',5,8,[(640,'FOUR MONTHS TO LAUNCH')]),
 (832,855,141,2,.128,'card',6,4,[(777,'AND A TRAITOR'),(783,'AMONG THEM')]),
 (1242,759,169,5,.045,'vow',10,12,[(1135,'Either we all fly')]),
 (1242,979,169,5,.045,'vow',9,12,[(1180,'or none of us do.')])]
def update(path,data):
    if not path.exists() or path.read_bytes()!=data:path.write_bytes(data)
def build():
    rows=[]
    for b,baseline,px,ix,tracking,kind,rise,fade,groups in lines:
        start=groups[0][0];S=3
        face=os.getenv('STYLE','smallcaps')
        role=kind in ('prose','vow')
        path=fontfile
        px0=px
        if role:
            if face=='smallcaps':
                path='/System/Library/Fonts/Optima.ttc'
                ix=0;tracking=.122;px=round(px*.844)
                groups=[(f,s.upper()) for f,s in groups]
            elif face=='roman':
                path='/System/Library/Fonts/Supplemental/Baskerville.ttc'
                ix=0;px=round(px*1.11);tracking=.038
            elif face=='spaced':
                px=round(px*.93);ix=7;tracking=.081
        ft=ImageFont.truetype(path,px*S,index=ix);track=px*S*tracking
        text=' '.join(t for _,t in groups)
        starts=[]
        for date,clause in groups:
            for j,word in enumerate(clause.split()):
                starts.append(date+j*(2.2 if kind in ('prose','vow') else .55))
        widths=[ft.getlength(c)+(ft.getlength(c+n)-ft.getlength(c)-ft.getlength(n) if n else 0) for c,n in zip(text,text[1:]+' ')]
        size=sum(widths)+(len(text)-1)*track
        print(start,b,text,int(size/S))
        assert size<.885*W*S
        hi=Image.new('L',(W*S,400*S))
        hand=ImageDraw.Draw(hi);x=(W*S-size)/2
        edges=[]
        for ch,d in zip(text,widths):
            if ch==' ':edges.append(round((x+.5*d)/S))
            hand.text((x,262*S),ch,font=ft,fill=255,anchor='ls',stroke_width=3 if role and face=='smallcaps' else 0)
            x+=d+track
        edges.append(W);assert len(edges)==len(starts)
        alpha=hi.resize((W,400),Image.Resampling.LANCZOS)
        silk=alpha.filter(ImageFilter.GaussianBlur(5.2))
        shadow=alpha.filter(ImageFilter.GaussianBlur(19.5))
        update(p/f'line-{start}.raw',b''.join(x.tobytes() for x in [alpha,silk,shadow]))
        timing=' '.join(f'{end} {tick:.1f}' for end,tick in zip(edges,starts))
        rows.append(f'{start} {b} {baseline-262} {px} {kind} {rise} {fade} {int(size/S)} {len(edges)} {timing}')
    update(p/'lines', ('\n'.join(rows)+'\n').encode())
if __name__=='__main__':build()
