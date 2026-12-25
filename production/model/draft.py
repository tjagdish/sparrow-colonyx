"""Draft pictures: draft.py <scene> name:x,y,z:az,el:lens:ev[:w,h] ..."""
import sys; sys.path.insert(0,'model'); from common import *
import time; a=sys.argv[1:]; bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/out/{a[0]}.blend'); setup(int(os.environ.get('S','40')),.05)
for q in a[1:]:
    t=time.time(); f=q.split(':'); p=[float(v) for v in f[1].split(',')]; az_,el=[float(v) for v in f[2].split(',')]; w,h=[int(v) for v in f[5].split(',')] if len(f)>5 else (900,506)
    cam=camera(p,None,float(f[3]) if f[3]!='pano' else 20,az_,el)
    if f[3]=='pano': cam.data.type='PANO'; cam.data.panorama_type='EQUIRECTANGULAR'
    shot(f'{ROOT}/out/d_{f[0]}.png',w,h,float(f[4])); print(f[0],round(time.time()-t,1),'s',flush=True)
