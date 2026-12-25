"""Period school bus details. Local x is travel, forward axle 3.62, rear -3.35. Dimensions in metres."""
from bus import *
def wear(root,B,serial,hero=False):
    rng=random.Random(110+serial); blk=B['blk']; st=B['steel'];cr=B['ring']
    def add(o):o.parent=root;return o
    dull=pm('dimming enamel',(.24,.155,.057),.53,.12)
    yellow=pm('faded bus yellow',(.62,.37,.033),.65,.05)
    chalk=pm('mineral dust',(.40,.326,.219),.53,.15)
    flag=pm('reflective tape',(.73,.56,.088),.4,.45)
    # Each has different chips, panel seams, cab vents and a thin roof repair.
    xx=rng.uniform(-3.8,1.8)
    add(box('patch',(xx,-.36,3.035),(xx+.52,.43,3.083),chalk if serial%2 else dull,'bus',.012))
    for s in (-1,1):
        add(boxes('seams',[((x,s*1.204,1.11),(.013,.008,1.03),0) for x in (-4.81,-3.2,-1.58,.8,1.8,2.56)],dull,'bus'))
        add(boxes('reflectors',[((x,s*1.232,.765),(.195,.018,.041),0) for x in (-4.84,-2.70,-.36,1.75,2.57)],flag,'bus'))
        add(boxes('vent slats',[((-4.73+.023*j,s*1.218,1.46),(.011,.012,.18),0) for j in range(20)],blk,'bus'))
        # Sand-blasted sill, latches, clearance lights, floor mud flap.
        add(boxes('chipped paint',[((rng.uniform(-5.26,2.72),s*1.21,rng.choice([.73,1.36,1.57])+rng.gauss(0,.019)),(rng.uniform(.009,.085),.009,rng.uniform(.004,.016)),0) for _ in range(120)],dull,'bus'))
        add(boxes('flap',[((x,s*.94,.32),(.04,.48,.51),0) for x in (-3.94,3.06)],blk,'bus'))
        add(tube('guard',[(4.94,s*1.02,.58),(4.98,s*1.02,.76),(4.84,s*.96,.89)],.022,cr,'bus',9))
        add(boxes('back lights',[((-5.414,y*s,z),(.034,.16,.13),0) for y,z in ((.83,2.68),(.93,.87))],B['redl'],'bus',.016))
        add(tube('rain gutter',[(-5.31,s*1.231,2.59),(2.73,s*1.231,2.59)],.018,dull,'bus',9))
        if hero:
            add(boxes('rivets',[((x,s*1.212,z),(.012,.019,.012),0) for x in np.arange(-5.2,2.7,.104) for z in (1.59,1.14)],st,'bus'))
            add(tube('grab',[(-5.419,.448*s,.69),(-5.453,.448*s,.78),(-5.453,.448*s,1.32),(-5.419,.448*s,1.40)],.018,st,'bus',9))
    # Enamel letterboard over the windscreen, cast shadow under the hood, 3 separate roof markers.
    add(box('enamel',(3.05,-.549,2.668),(3.061,.549,2.885),yellow,'bus',.007))
    def sign(t,loc,rot,sz,material):
        cu=bpy.data.curves.new('paint','FONT');cu.body=t;cu.size=sz;cu.align_x='CENTER';cu.align_y='CENTER';cu.materials.append(material)
        o=bpy.data.objects.new('fleet number',cu);C['bus'].objects.link(o);o.location=loc;o.rotation_euler=rot;add(o)
    sign('SCHOOL BUS',(3.063,0,2.769),(math.pi/2,0,math.pi/2),.158,blk)
    sign(str(30+serial),(-4.8,-1.214,1.169),(math.pi/2,0,0),.184,blk)
    sign(str(30+serial),(4.997,0,.579),(math.pi/2,0,math.pi/2),.100,blk)
    if hero:
        # Existing split on one front pane.
        for ang in (-1.29,1.21,2.61,3.35,.28):
            y=-.64; z=2.11;pts=[]
            for k in range(8):
                pts.append((3.097-(z-1.70)*.20,y,z));y+=math.cos(ang)*.028+rng.gauss(0,.007);z+=math.sin(ang)*.028+rng.gauss(0,.007)
            add(tube('star crack',pts,.0018,chalk,'bus',4))
    add(boxes('markers',[((2.85,y,3.016),(.07,.069,.04),0) for y in (-.24,0,.24)],B['amb'],'bus',.01))
def wheels(root,travel,n):
    steel=bpy.data.materials.get('bsteel')
    for ch in list(root.children):
        if ch.name.split('.')[0] not in ['ty','rm']: continue
        if ch.name.startswith('rm') and abs(ch.location.y)>.86:
            for i in range(8):
                a=math.tau*i/8
                o=ball('wheel nut',(.14*math.cos(a),.14*math.sin(a),.057),.026,steel,'bus',8);o.parent=ch
        for f in range(-1,n+1,3):
            ch.rotation_euler.z=0
            ch.rotation_euler.y=travel(f)/.50
            ch.keyframe_insert('rotation_euler',frame=f)
        lin(ch)
def dust_flecks(count,x0,span,zmax,speed,limit,group='land'):
    # A gust crossing the frame, kept in 3D so focus and shutter act on each grain.
    rng=np.random.default_rng(117)
    for k,mat in enumerate([pm('sand',(.43,.245,.108),.62),pm('shale',(.145,.076,.026),.91)]):
        V=[];F=[]
        for i in range(count):
            x=x0+rng.random()*span;y=rng.uniform(-limit,limit);z=rng.random()**3*zmax+.16
            a=rng.uniform(-3.14,3.14);q=.004+rng.random()**4*.031;d=len(V)
            V+=[(x,y,z+q),(x+q*math.cos(a),y+q*math.sin(a),z),(x-q*math.cos(a),y-q*math.sin(a),z-q)]
            F.append((d,d+1,d+2))
        o=np_mesh('crosswind',V,F,mat,group)
        for f in (-1,56):
            o.location=(.064*f,(.50+k*.13)*speed*(f-18),f*.002);o.keyframe_insert('location',frame=f)
        lin(o)
