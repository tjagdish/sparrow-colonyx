"""Hobbs. Shot-sized cloud field, ridges, service road and detail for a fast flank pass."""
from kit import *
def sky(moon):
    # Several coupled scales in a backlit layer of cloud. Sky radiance computed once in world space.
    from scipy.ndimage import map_coordinates
    rng=np.random.default_rng(149)
    h,w=1024,3072
    y,x=np.mgrid[:h,:w].astype('f')
    x=(x/w-.5)*2.82;y=(y/h-.33)*.80
    def band(freq,elong):
        return map_coordinates(rng.standard_normal((200,480)).astype('f'),
             [y*freq*elong+72,x*freq+128],order=3,mode='wrap')
    x += .023*band(4,1.6)
    y += .013*band(6,1.8) + .018*x
    cloud=sum(band(4*2**j,2.25)*(.64**j) for j in range(8))
    rho=(x*x+(y-.171)**2)**.5
    t=np.clip((cloud+.68)*.40,0,1)
    luma=(.039+.045*np.exp(-abs(y)*16)+.24*np.exp(-rho*9)+.16*np.exp(-rho*35))
    luma*=(.23+.77*(1-t)**1.28)
    luma*=.60+.32*np.exp(-abs(y)*5)
    a=np.empty((h,w,4),'f')
    a[...,0]=luma*.47+.009*np.exp(-abs(y)*11)
    a[...,1]=luma*.69+.006*np.exp(-abs(y)*14)
    a[...,2]=luma
    a[...,3]=1.
    im=bpy.data.images.new('backlit stratus',w,h,float_buffer=True)
    im.pixels.foreach_set(a.ravel()); im.pack()
    m=emit('night',(.14,.17,.3),.72)
    m.cycles.emission_sampling='NONE'
    nt=m.node_tree;ti=nt.nodes.new('ShaderNodeTexImage');ti.image=im
    src0=nt.nodes.new('ShaderNodeEmission');nt.links.new(ti.outputs[0],src0.inputs[0]);nt.links.new(src0.outputs[0],next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL').inputs[0])
    def quad(name,y0,sz,r,ma):
        o=quads(name,[([(cx+dx*y0,y0,cz+dz*y0) for dx,dz in [(-sz,-r),(sz,-r),(sz,r),(-sz,r)]],(0,0,1,1))],ma,'land')
        o.visible_shadow=o.visible_diffuse=o.visible_glossy=False
        return o
    # Moon offset and clouds registered to the same line of sight.
    cx=-.362*3000;cz=.136*3000
    quad('cloudbank',3000,1.41,.4,m)
    moon.location=(0,0,0)
    moon.scale=(.293,)*3
    # World centre of a plane whose vertices were authored at 5000 m.
    v=sum((v.co for v in moon.data.vertices),Vector((0.,0.,0.)))/4*.293
    moon.location=Vector((-.362*2200,2200,.171*2200))-v
    mo=moon.data.materials[0];nt=mo.node_tree
    src=next(q for q in nt.nodes if q.type=='EMISSION')
    src.inputs[1].default_value=.62
    # Attenuate the lunar disk itself where the layers cross.
    xx=np.linspace(-.0119,.0119,256); gx,gy=np.meshgrid(xx,xx)
    density=map_coordinates(t,[(gy+.171)/.8*h+.33*h,(gx/2.82+.5)*w],mode='nearest')
    mask=np.ones((256,256,4),'f')
    mask[:,:,:3]=np.clip(.70-density[:,:,None]*.65,.05,1)
    im=bpy.data.images.new('veil',256,256,float_buffer=True);im.pixels.foreach_set(mask.ravel());im.pack()
    ti=nt.nodes.new('ShaderNodeTexImage');ti.image=im;ti.interpolation='Cubic'
    old=next(q for q in nt.nodes if q.type=='MIX_SHADER').inputs[0]
    nt.links.new(math_node(nt,'MULTIPLY',old.links[0].from_socket,ti.outputs[0]),old)
    for k in range(3):
        rng=np.random.default_rng(900+k)
        N=3200; X=np.linspace(-1750,1300,N);Y=420+220*k
        Z=sum(np.interp(X,np.linspace(-1750,1300,j),rng.normal(size=j))*(36/j)**.72 for j in (16,62,190,610,1250,2400))
        Z=(12+10*k+4.4*Z)*.56
        V=[(x,Y,z) for x,hz in zip(X,Z) for z in (-9,hz)]
        np_mesh('distant hills',V,[(i,i+2,i+3,i+1) for i in range(0,len(V)-2,2)],emit('haze',(.008+.003*k,.013+.004*k,.021+.006*k),.76),'land')
def detail(trains,dk,st,scan,rod):
    # Truck springs, brake hoses, conduit and grab irons catch only fractions of the sidelight.
    add=trains.append
    ivory=pm('aged reflective paint',(.59,.48,.32),.62,.12)
    amber=pm('reflective tabs',(.90,.42,.065),.42,.21)
    oil=pm('grease',(.024,.021,.019),.35,.32)
    for k in range(5):
        X=-28-16.2*k
        add(boxes('reflector',[((X+dx,-1.548,1.21),(.29,.01,.085),0) for dx in (-6.6,-4.3,-2.7,2.7,4.3,6.6)],amber,'train'))
        for zz in (1.72,1.84,2.02):
            add(boxes('load limits',[((X-5.2+ll*.10,-1.536,zz),(.065,.01,.065),0) for ll in range(11) if ll%4!=1],ivory,'train'))
        for z in [3.4,3.16]:
            add(boxes('reporting marks',[((X-5.5+j*.16,-1.536,z),(.094,.01,.165),0) for j in range(7) if j!=3],ivory,'train'))
        add(rod([(X-6.82,-1.49,1.064),(X+6.74,-1.49,1.064)],.019,st))
        for bx in (X-5.3,X+5.3):
            for x in (bx-.88,bx+.88):
                add(rod([(x,-1.21,.84),(x,-1.27,.84)],.123,oil))
            add(boxes('springpack',[((bx,-1.13,.54+.055*j),(.48,.055,.018),0) for j in range(8)],st,'train'))
    add(boxes('deck-edge',[((-9.38,-1.52,1.407),(19.7,.025,.062),0)],ivory,'train'))
    add(boxes('tread',[((-18.9+.255*j,-1.534,1.345),(.11,.014,.026),0) for j in range(75)],amber,'train'))
    add(rod([(-18,-1.29,1.21),(-15,-1.29,1.21),(-13.3,-1.42,.68),(-9.5,-1.42,.68),(-8.2,-1.29,1.21),(-4.4,-1.29,1.21)],.032,oil))
    for z in (2.98,3.95):
        add(rod([(-4.86,-1.533,z),(-2.24,-1.533,z)],.031,dk))
    for x in (-4.52,-3.59,-2.726):
        add(rod([(x,-1.53,3.15),(x,-1.53,3.94)],.024,dk))
    for x in (-14.5,-6.25):
        add(rod([(x,-1.42,1.48),(x,-1.35,3.20),(x+.62,-.96,3.84)],.028,st))
    for x in (-15.6,-4.3):
        for q in (-1.7,0,1.7):
            add(rod([(x+q,-1.16,.84),(x+q,-1.29,.84)],.15,oil))
    for y in (-1.1,1.1):
        add(rod([(.4,y,1.45),(.41,y,2.4),(.42,.67*y,2.5),(.41,.4*y,2.5)],.03,ivory))
        for p in (.22,.44,.66):
            add(rod([(.58,y*p,1.27),(.91,y*p,.76),(.70,y*p,.62)],.032,oil))
    for y in (-.9,.9):add(rod([(-2.31,y+.25,3.3),(-2.31,y-.15,3.78)],.021,dk))
def landscape(h,scan,bush,tuft):
    rng=random.Random(151)
    # Scrub clumps broken up by the maintenance road. Thicker tufts occupy its depressed verge.
    for k in range(5):
        me=bush(101+k,.63,42,20)
        pts=[]
        for j in range(95):
            x=rng.uniform(-78,52);y=rng.choice([rng.uniform(-13,-8),rng.uniform(-26,-23),rng.uniform(7,48)])
            pts.append((x,y,h(x,y)-.04))
        scatter('saltbush',pts,[rng.random()*6.28 for p in pts],[rng.uniform(.42,1.6) for p in pts],me,'land')
    for k in range(3):
        me=tuft(k)
        pts=[]
        for j in range(680):
            x=rng.uniform(-55,48);y=rng.choice([-rng.uniform(2.5,4.1),-rng.uniform(8.9,12.6)])
            pts.append((x,y,h(x,y)-.02))
        scatter('verge',pts,[rng.random()*6.28 for p in pts],[rng.uniform(.35,1.18) for p in pts],me,'land')
    box('service road',(-320,-8.8,-.23),(320,-4.1,-.004),scan('macadam','asphalt_02',4.6,.032,(.34,.36,.41),rough=.63,coord='World'),'land')
    for x in (-26,13,46):
        cyl('post',(x,-8.82),.033,-.12,.84,pm('sunbleached',(.26,.26,.26),.6),'land',10)
        box('delineator',(x-.028,-8.85,.74),(x+.028,-8.79,.82),emit('reflector',(.82,.38,.08),.29),'land')
def flare(root):
    # Small forward cone of dust. Only the beam volume is shaded.
    import bmesh
    m=bpy.data.materials.new('low haze')
    m.use_nodes=True;nt=m.node_tree
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    nt.links.remove(out.inputs['Surface'].links[0])
    v=nt.nodes.new('ShaderNodeVolumeScatter');v.inputs['Density'].default_value=.007
    v.inputs['Color'].default_value=(.82,.82,.84,1);v.inputs['Anisotropy'].default_value=.46
    gc=nt.nodes.new('ShaderNodeTexCoord');sp=nt.nodes.new('ShaderNodeSeparateXYZ');nt.links.new(gc.outputs['Generated'],sp.inputs[0])
    mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs['From Max'].default_value=.68;mr.inputs['To Min'].default_value=.005;mr.inputs['To Max'].default_value=.0
    nt.links.new(sp.outputs[0],mr.inputs[0]);nt.links.new(mr.outputs[0],v.inputs['Density'])
    nt.links.new(v.outputs[0],out.inputs['Volume'])
    o=box('headlight haze',(-.20,-7,.03),(50,7,10),m,'train')
    o.parent=root
