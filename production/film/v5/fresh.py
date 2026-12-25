"""Thirty buses on the run to Roswell. Reuse only the sky of the simulated storm, on the far plane."""
from bus import *
from motor import wear, wheels, dust_flecks
import re
shot,args=sys.argv[1],sys.argv[2:]
n=56
r=random.Random(111)
reset(['site','land','fx','lights','hidden','furn','craft','bus','road'])
C['hidden'].hide_render=True
stage(-.30,42,.022,.30)
source=open(f'{W}/film/road.py').read()
for k in ('world','air','beam'):
    exec(re.search(rf'^def {k}\(.*?(?=^\S)',source,re.S|re.M).group(0))
world((.58,.47,.35),.64)
sunlamp((.26,-.92,.48),4.3,(1,.74,.50),7.5)
m=pm('sky',(.2,.2,.2))
m.cycles.emission_sampling='NONE';nt=m.node_tree
ti=nt.nodes.new('ShaderNodeTexImage')
skyim=bpy.data.images.load(f'{W}/out/film/HB/0006.png')
skyim.source='SEQUENCE';ti.image=skyim
ti.image_user.frame_duration=44;ti.image_user.frame_start=6;ti.image_user.frame_offset=5;ti.image_user.use_auto_refresh=True
ti.interpolation='Cubic'
em=nt.nodes.new('ShaderNodeEmission');em.inputs[1].default_value=1.20
nt.links.new(ti.outputs[0],em.inputs['Color'])
nt.links.new(em.outputs[0],next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL').inputs['Surface'])
sky=quads('skyline',[([(1040,1100,-5),(1040,-1500,-5),(1040,-1500,369),(1040,1100,369)],(.025,.385,.99,.99))],m,'land')
sky.visible_diffuse=sky.visible_glossy=sky.visible_shadow=sky.visible_volume_scatter=False
# Underlying relief from the local USGS survey, worn down into a crowned road and two dry ditches.
from scipy.ndimage import map_coordinates
dem=np.load(f'{W}/site/dem_near.npy').astype('f')
ox=dem[394,381]
def height(x,y):
    u=np.clip(381+x*.70,2,996);v=np.clip(394-y*.70,2,996)
    z=map_coordinates(dem,[v,u],order=1)-ox
    a=np.abs(y)
    z=.9*z+.15*np.sin(.26*x+.12*y)*np.cos(.14*y)+.041*np.sin(.71*x+.145*y)*np.sin(.48*y)
    return z*np.clip((a-5)/89,0,1)*np.clip((670-x)/310,0,1)-.065-.24*np.exp(-((a-7)/2.2)**2)+.14*np.sin(x*.056+.72*y)*np.clip((a-6)/8,0,1)
xs=np.r_[np.linspace(-56,150,510,endpoint=False),np.linspace(150,930,210)]
ys=np.r_[-np.geomspace(2,1000,180)[::-1],np.geomspace(2,1000,180)]
X,Y=np.meshgrid(xs,ys);Z=height(X,Y);I=np.arange(X.size).reshape(X.shape)
F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
soil=over(scan('iron-rich soil','red_laterite_soil_stones',3.12,.036,(.82,.74,.61),far=.44,coord='World'),(.30,.195,.119),.37,.71,.094,.74,.82,stretch=(1,.7,1))
np_mesh('dry wash',np.c_[X.ravel(),Y.ravel(),Z.ravel()],F,soil,'land',smooth=True)
rng=np.random.default_rng(112)
for k in range(6):
    x=rng.uniform(-25,315,2540);y=rng.uniform(-144,135,2540);a=np.abs(y)
    ok=(a>4.73)&(np.sin(.056*x+np.cos(.31*y))*.30+.30+.33*np.exp(-((a-7)/2)**2)>rng.random(x.size)*.68)
    x=x[ok];y=y[ok];z=height(x,y)
    shape=bush(80+k,.9,38,21) if k%2==0 else tuft(k+51,.55,53)
    scatter('creosote',np.c_[x,y,z-.05],rng.uniform(0,6.28,x.size),rng.uniform(.56,1.94,x.size),shape,'land')
asp=over(scan('asphalt','asphalt_02',5.23,.024,(.53,.49,.46),coord='World',far=.22),(.38,.217,.109),.457,.674,.18,.79,.82,stretch=(.19,.93,1))
box('highway',(-88,-3.82,-.10),(910,3.82,.0),asp,'road')
pale=pm('pale',(.53,.466,.35),.83);ochre=pm('faded stripe',(.52,.345,.071),.72)
boxes('centre',[((i*12,0,.002),(3.4,.114,.003),0) for i in range(-7,76)],ochre,'road')
for k in (-1,1):
    box('side',(-80,3.54*k-.054,.001),(910,3.54*k+.054,.004),pale,'road')
    for x in range(8,632,50):
        cyl('marker',(x,4.85*k),.032,-.35,.97,pale,'road',8)
        box('cap',(x-.05,4.85*k-.042,.77),(x+.05,4.85*k+.042,.98),ochre,'road')
B=busmats(.42)
a=schoolbus('tail',B)
b=schoolbus('red panel',B,True)
fleet=[a,b]+[twin(a,f'coach {j}') for j in range(2,30)]
speed=lambda f:.88*(f-6)-.00081*(f-6)**2
x0=0
for i,e in enumerate(fleet):
    if i<7:wear(e,B,i+1,True);wheels(e,speed,n)
    if i==1:
        patch=box('old red panel',(-2.69,1.204,.71),(-.55,1.216,1.617),B['red'],'bus',.012)
        patch.parent=e
    phase=r.random()*6.28
    for f in range(-1,n+1):
        p=speed(f)+x0
        e.location=(p,-1.74+.148*math.sin(phase+.026*p),.002+.009*math.sin(p*.8+phase))
        e.rotation_euler=(.006*math.sin(p*.48+phase),.0023*math.cos(.8*p+phase),.0041*math.cos(phase+.026*p))
        e.keyframe_insert('location',frame=f);e.keyframe_insert('rotation_euler',frame=f)
    lin(e)
    x0+=r.uniform(21,27)
dust_flecks(3700,-34,224,2.1,1.48,31)
# Aerial perspective. Distance extinction matches the forward edge of the storm.
for m in list(bpy.data.materials):
    if not m.use_nodes or m.name=='sky':continue
    nt=m.node_tree;op=next((q for q in nt.nodes if q.type=='OUTPUT_MATERIAL'),None)
    if not op or not op.inputs['Surface'].links:continue
    inp=op.inputs['Surface'].links[0].from_socket
    dist=nt.nodes.new('ShaderNodeCameraData').outputs['View Distance']
    mixer=nt.nodes.new('ShaderNodeMixShader')
    glow=nt.nodes.new('ShaderNodeEmission');glow.inputs['Color'].default_value=(.51,.295,.152,1);glow.inputs[1].default_value=.77
    amount=math_node(nt,'SUBTRACT',1.,math_node(nt,'EXPONENT',math_node(nt,'MULTIPLY',dist,-.0057)))
    nt.links.new(amount,mixer.inputs[0]);nt.links.new(inp,mixer.inputs[1]);nt.links.new(glow.outputs[0],mixer.inputs[2]);nt.links.new(mixer.outputs[0],op.inputs['Surface']);m.cycles.emission_sampling='NONE'
import gusts
gusts.airborne()
def chase(t,f):
    t=(f-6)/43
    pos=mix((-18.1,4.03,3.88),(70.3,12.8,10.5),t)
    # A low overtaking pass rising to reveal the column.
    p=tuple(a+b for a,b in zip(pos,shake(f,.013)))
    return dict(pos=p,to=(p[0]+64.,p[1]-13.1+2*t,p[2]-1.45-4.50*t),roll=mix(-1.46,1.38,t))
fly(n,chase,lens=25)
roll_film(shot,n,args)
