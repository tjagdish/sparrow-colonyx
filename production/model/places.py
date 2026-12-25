import sys, json, math
sys.path.insert(0,'model'); from pack import P, look, far; from plan import *
f=az(294.0); d=[math.cos(math.radians(SUN_EL))*c for c in az(SUN_AZ)]+[math.sin(math.radians(SUN_EL))]; sun=[round(d[0]*f[1]-d[1]*f[0],3),round(d[2],3),round(d[0]*f[0]+d[1]*f[1],3)]
T,D=P['tower'],P['dome']; R=math.pi/180
places=dict(
 tower=dict(name='The watchtower',time='Sunset, the day they left Earth',fov=58,look=dict(yaw=round(-4.5*R,4),pitch=round(-4.5*R,4)),dust=dict(amt=.55,glow=.12,sun=sun,tint=[1,.80,.58]),marks=[
  dict(what='The road out',line='“Thirty battered school buses and a handful of tractor-trailers stand ready like tired sentinels waiting for orders.”',**{'from':'Chapter 110'},at=T['road'],fov=30,dy=2,dp=-.4),
  dict(what='The mesas',line='“…the mesas loom in the distance like stoic sentinels.”',**{'from':'Cam, chapter 13'},at=T['mesas'],fov=26,dy=3,dp=-1),
  dict(what='Where Cam came to think',line='“This view has become my refuge—and my torment.”',**{'from':'Cam, chapter 86'},at=T['cup'],fov=34,dy=-3,dp=2)]),
 dome=dict(name='Renee’s dome',time='Later that night, at her desk',fov=60,look=dict(yaw=0,pitch=round(-9*R,4)),dust=dict(amt=.30,glow=.5,sun=[0,.7,.7],tint=[1,.90,.80]),marks=[
  dict(what='Survivor’s clover',line='“It has no business growing here, and yet it has.”',**{'from':'Renee, chapter 37'},at=D['clover'],fov=36,dy=2,dp=-6),
  dict(what='The notebook that carried the seed',line='“I’d brought the seed with me, tucked into a notebook lining…”',**{'from':'Renee, chapter 37'},at=D['notebook'],fov=34,dy=5,dp=4),
  dict(what='Jeff and Rob’s tomatoes',line='“Even here—under a dome, isolated and uncertain—life still grows.”',**{'from':'Renee, chapter 2'},at=D['tomato'],fov=26,across=24,dy=0,dp=-1),
  dict(what='A message from Lucas, still up',line='“Scaling rationing again is not an option.”',**{'from':'Lucas to Renee, chapter 37'},at=D['screen'],fov=34,across=37,dy=1,dp=-9)]))
open('page/places.js','w').write('// Each place: where you first look, what is marked, and the line of the book behind it. Directions are right, up, ahead.\nconst PLACES = '+json.dumps(places,ensure_ascii=False,indent=1)+';\n'); print(sun, T, D)
