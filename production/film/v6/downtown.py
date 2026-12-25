"""Geographic context for chapter 79. Positions in metres east/north of Castle Clinton."""
import bpy,sys,glob,json,math
from pathlib import Path
import numpy as np
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
folder=Path('out/v6/nyc')
buildings=[];seen=set()
for f in sorted(folder.glob('b*.json')):
    for q in json.load(f.open()):
        id=int(q['bin'])
        if id in (1088469,1077335,1089252,1090973,1090974):continue
        g=.3048*float(q.get('ground_elevation') or 7)
        h=.3048*float(q.get('height_roof') or 0)
        for ring in q['the_geom']['coordinates']:
            P=(np.asarray(ring[0][:-1])[:,:2]-[-74.01678,40.70343])*[84440.,110963.]
            mx,my=P.mean(axis=0)
            if not (-1700<mx<3350 and -900<my<4400):continue
            if h<4 or (h<38 and mx*mx+my*my>1720**2) or (h<77 and mx*mx+my*my>2700**2):continue
            area=np.sum(P[:,0]*np.roll(P[:,1],-1)-P[:,1]*np.roll(P[:,0],-1))/2
            if abs(area)<53:continue
            if area<0:P=P[::-1]
            key=(id,int(mx*10),int(my*10))
            if key in seen:continue
            seen.add(key)
            if len(P)>30:
                keep=np.hypot(*(P-np.roll(P,1,axis=0)).T)>.55
                if sum(keep)>4:P=P[keep]
            ts=tessellate_polygon([[Vector((x,y,0)) for x,y in P]])
            # Ground in the park is about three metres below the story's water surface.
            buildings.append((np.float32(P),np.array(ts,np.int32),id,h+g-5.95))
buildings.sort(key=lambda b:np.linalg.norm(b[0].mean(axis=0)))
with (folder/'geometry').open('wb') as g:
    for P,T,i,h in buildings:
        np.int32([len(P),len(T),i]).tofile(g);np.float32([h]).tofile(g);P.tofile(g);T.tofile(g)
print('Building footprints',len(buildings),'tallest',max(b[3] for b in buildings),flush=True)
