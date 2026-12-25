"""Chapter 107. Chelsea's worn toy under the moving edge of the safety light."""
import os,sys,time,warnings
from pathlib import Path
warnings.simplefilter("ignore",DeprecationWarning)
sys.path[:0]=['film','model']
from kit import *
from mathutils import Euler
from math import sin,cos,pi
reset(['lights','furn'])
s=bpy.context.scene;s.render.engine='CYCLES'
cy=s.cycles
cy.device='CPU';cy.use_denoising=True;cy.denoiser='OPENIMAGEDENOISE';cy.denoising_use_gpu=False
cy.samples=int(os.getenv('SPP','10'));cy.use_adaptive_sampling=True;cy.adaptive_threshold=.048;cy.adaptive_min_samples=5
cy.max_bounces=4;cy.diffuse_bounces=1;cy.glossy_bounces=2;cy.sample_clamp_indirect=3.7
s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('TH','7'));s.render.use_persistent_data=True
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=8
s.render.fps=24
s.world=bpy.data.worlds.new('deep');s.world.color=(.006,.013,.037)
s.render.resolution_x=w=int(os.getenv('WIDE','960'));s.render.resolution_y=w*5//12;s.render.resolution_percentage=100
rng=np.random.default_rng(222)
def fabric(name,c,d,n=185):
 return bump(vary(pm(name,c,.87,Sheen_Weight=.28),c,d,n*.42,detail=5),n*3,.67,3,.0012)
wool=fabric('oatmeal',(.19,.114,.07),(.63,.49,.32))
pink=fabric('inside',(.17,.058,.04),(.52,.268,.184))
cream=fabric('ivory',(.43,.34,.25),(.87,.74,.59))
yarn=fabric('darn',(.036,.012,.009),(.115,.049,.033))
eye=pm('bead',(.009,.004,.002),.255)
cloth=fabric('chambray',(.024,.049,.084),(.092,.17,.249),240)
sheet=fabric('flannel',(.105,.125,.148),(.28,.30,.32))
hair=pm('mohair',(.49,.36,.222),.78,Sheen_Weight=.6)
def grid(u,v):
 a=np.arange((len(u)-1)*(len(v)-1));a=a+a//(len(v)-1)
 return np.array([a,a+1,a+1+len(v),a+len(v)]).T
def v(x):return np.array(x,float)
Z=v([0,0,1]);D=v([0,-.805,.593]);A=v([.837,.593*.547,.805*.547]);R=np.cross(A,D)
def loc(x,y,z):return v([.016,0,.053])+R*x+A*y+D*z
def roundness(p,r):
 x,y,z=p.T
 skin=1+.018*np.sin(x*9+y*4)*np.cos(6*z)+.009*np.sin(y*21+z*13)*np.cos(x*13)
 return p*skin[:,None]*v(r)
def plush(name,c,r,m,orient=None,fur=0,warp=0):
 B=np.array(orient if orient is not None else [R,A,D])
 def surf(n):
  p=roundness(n,r)
  p[:,2]-=warp*(n[:,1]+.3)**2
  return c+p@B
 u=np.linspace(-pi/2,pi/2,69);z=np.linspace(0,pi*2,119)
 a,b=np.meshgrid(u,z,indexing='ij');a=a.ravel();b=b.ravel()
 p=np.stack((np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)),1)
 np_mesh(name,surf(p),grid(u,z),m,'furn',smooth=True)
 if not fur:return
 n=rng.normal(size=(fur,3));n/=np.linalg.norm(n,axis=1)[:,None]
 p=surf(n);g=(n/v(r))@B;g/=np.linalg.norm(g,axis=1)[:,None]
 length=.0018*rng.uniform(.32,1.55,(fur,1))
 tip=p+length*(g*.84-A*.51+rng.normal(size=p.shape)*.33)
 a=rng.normal(size=p.shape);a/=np.linalg.norm(a,axis=1)[:,None];a*=.000149
 pts=np.concatenate((p-a,p+a,tip))
 ids=np.arange(fur);np_mesh(name+' pile',pts,np.stack([ids,ids+fur,ids+2*fur],1),hair,'furn')
plush('head',loc(0,0,0),(.056,.053,.049),wool,fur=95000)
plush('belly',loc(0,-.10,-.02)+Z*.047,(.062,.085,.052),wool,fur=24000)
for side in [-1,1]:
 a=side*.28-.04
 B=[R*cos(a)-A*sin(a),A*cos(a)+R*sin(a),D]
 c=loc(side*.037,.082,.001)
 bend=.024 if side==-1 else .038
 plush('long ear',c,(.018,.065,.010),wool,B,25000,bend)
 plush('lining',c+.008*D,(.012,.054,.004),pink,B,0,bend*.87)
 plush('bead',loc(side*.026,.005,.043),(.0052,.005,.0037),eye)
plush('muzzle',loc(0,-.016,.042),(.027,.021,.013),cream,fur=15000)
plush('embroidered nose',loc(0,-.012,.055),(.006,.0039,.0026),yarn)
for side in [-1,1]:
 tube('smile',[loc(x*side,y,z) for x,y,z in [(0,-.012,.056),(0,-.022,.0553),(.004,-.025,.054),(.009,-.025,.0526)]],.00067,yarn)
for j in range(6):
 a=.46+j*.096
 tube('stitch',[loc(.045*cos(a+d),.042*sin(a+d),.029+b) for d,b in [(-.028,-.002),(0,.002),(.031,-.001)]],.00041,yarn)
plush('paw',[-.062,-.058,.029],(.050,.025,.026),wool,np.eye(3),17000)
plush('other paw',[-.016,.047,.048],(.049,.024,.02),wool,np.eye(3),10000)
def linen(mode):
 u=np.linspace(-.57,.50,340);v=np.linspace(-.64,.64,408)
 y,x=np.meshgrid(u,v,indexing='ij');x=x.ravel();y=y.ravel()
 z=.0028*np.sin(x*99+y*41)+.0031*np.sin(51*y-21*x)+.0013*np.cos(x*49+y*114)+.0006*np.cos(253*x-91*y)
 if mode=='pillow':
  z+=.108/(1+np.exp(-39*(y-.144-.018*np.sin(22*x))))+.006*np.sin(x*71)*np.clip((y-.09)*15,0,1)
 else:
  x=x*.49-.370+.023*np.sin(y*27)+.012*np.sin(y*13)
  edge=np.minimum(1,(.64-(np.meshgrid(u,v,indexing='ij')[1]).ravel())*25)
  z+=.119+.035*np.sin(14*y+7*x)+.019*np.sin(52*x+11*y)+.018*np.cos(y*47-18*x)
  z+=.027*np.exp(-((edge-.61)*3)**2)
  z*=np.sqrt(np.maximum(0,edge))
  z+=.002
 np_mesh(mode,np.stack([x,y,z],1),grid(u,v),sheet if mode=='pillow' else cloth,'furn',smooth=True)
linen('pillow');linen('blanket')
iron=pm('rail',(.025,.038,.06),.31,.58)
box('wall',(-.85,.52,-.5),(.85,.6,.6),iron)
box('light',(-.7,.487,.205),(.7,.496,.21),emit('safety',(.054,.355,1),5))
tube('rail',[(-.8,.26,.145),(.85,.26,.145)],.011,iron)
def lamp(n,power,pos,size,col):
 o=area(n,pos,power*.39,size,col)
 o.rotation_euler=(Vector((.012,0,.044))-o.location).to_track_quat('-Z','Y').to_euler()
 return o
rim=lamp('safety',4.9,(.16,.245,.245),.135,(.093,.40,1))
lamp('bounce',.71,(-.17,-.17,.39),.26,(.20,.31,.57))
door=lamp('door',1.52,(-.26,-.32,.195),.10,(1,.61,.37))
key(door.data,'energy',[(0,.18),(5,.64),(17,1.35),(32,1.02)])
def setupshot(t,f):
 cam=mix((-.055,-.494,.283),(-.010,-.462,.245),t)
 return dict(pos=cam,to=mix((.016,.002,.071),(.012,.004,.074),t),roll=-4.3+1.2*t,focus=(Vector(cam)-Vector(loc(.024,.005,.043))).length)
fly(32,setupshot,45,3.5)
p=Path('out/reprise/rabbit');p.mkdir(exist_ok=True)
for a in sys.argv[1:]:
 f=int(a);tm=time.time()
 s.frame_set(f);s.render.filepath=str((p/f'{w}-{f:02d}.png').resolve());bpy.ops.render.render(write_still=True)
 print('Rendered',f,w,round(time.time()-tm,2),flush=True)
