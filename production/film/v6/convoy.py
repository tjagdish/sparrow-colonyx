"""S11: the convoy under attack (ch 112, 113). Thirty school buses in the dust; far behind, "a rolling ball of smoke and fire"."""
from bus import *;import motor; from gasvol import gasvol; import re
shot, args = sys.argv[1], sys.argv[2:]; r = random.Random(113); reset(['site', 'land', 'fx', 'lights', 'hidden', 'furn', 'craft', 'bus', 'road']); C['hidden'].hide_render = True; src = open(f'{W}/film/road.py').read()
for d in ('ground', 'air', 'world', 'beam', 'drive'): exec(re.search(rf'^def {d}\(.*?(?=^\S)', src, re.S | re.M).group(0))
n = 40; stage(.16, 120, .015,.43); dust = (.80, .47, .25); h = ground((.33, .185, .105), (.44, .26, .155)); asp = over(scan('asp', 'asphalt_02', 3.4, .03, (.60, .56, .52), coord='World'), (.34, .21, .125), .47, .62, .22, .75, .95, stretch=(.35, 1, 1)); box('tarmac', (-900, -3.7, -.05), (900, 3.7, .0), asp, 'land'); paint = over(pm('pt', (.50, .37, .13), .8), (.30, .19, .11), .40, .60, 2.0, .9) if False else vary(pm('paint', (.55, .42, .16), .8), (.25, .17, .09), (.60, .46, .18), 2); boxes('dash', [((x, 0, .004), (3, .11, .006), 0) for x in range(-600, 600, 12)], paint, 'land'); [box('edge', (-900, s * 3.4 - .05, .003), (900, s * 3.4 + .05, .006), paint, 'land') for s in (-1, 1)]
# scrub, grass and stones, thickest near the camera
def on(x, y): return h(x, y) if callable(h) else 0.0
def spread(me, cnt, x0, x1, y0, y1, a, b, nm):
    P = [];
    while len(P) < cnt:
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if abs(y) > 5.2: P.append((x, y, on(x, y) - .02))
    scatter(nm, P, [r.uniform(0, 6.28) for _ in P], [r.uniform(a, b) for _ in P], me, 'land')
for i in range(6): me = bush(i, 1.0, 80, 34); spread(me, 9, 8, 46, -26, -5.4, .55, 1.15, 'bushn'); spread(me, 60, -140, 40, -120, 90, .7, 1.5, 'bushf')
for i in range(3): me = tuft(i); spread(me, 130, 20, 48, -16, -4.4, .5, 1.25, 'tuftn')
st = scan('stn', 'red_laterite_soil_stones', 1.2, .01, (.85, .75, .68)); q_ = np.random.default_rng(3)
for i in range(5):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=.06); o = bpy.context.object; me = o.data; co = np.array([v.co for v in me.vertices]); k = q_.normal(0, 1, (5, 3)); co *= (1 + .22 * np.sin(co @ k.T * 38 + q_.uniform(0, 6, 5)).mean(1))[:, None] * np.array([1.2, .9, .62]); me.vertices.foreach_set('co', co.ravel().astype(np.float32)); me.materials.append(st); [setattr(p, 'use_smooth', True) for p in me.polygons]; bpy.data.objects.remove(o); spread(me, 90, 24, 48, -14, -4.2, .25, 1.5, 'stone')
B_ = busmats(1.0); lead = schoolbus('b0', B_); second = schoolbus('b1', B_, False); B = [lead, second] + [twin(lead, f'c{i}') for i in range(13)]; V = 1.065; GAP = 18.4
for i,b in enumerate(B[:5]):
    motor.wear(b,B_,i+1,i<3)
    if i<5:motor.wheels(b,lambda f:V*f,n)
motor.dust_flecks(1450,-22,72,3.2,1.04,19)
wd = world((.43, .25, .14), .092); ar = air((900, 500, 90), .0072, dust, (0, 0, 42))
for i, e in enumerate(B): drive(e, 30.0 - i * GAP - (3.1 if i==1 else 0) - .76*math.sin(1.7*i), V, n, -1.87+.19*math.sin(i*3.76)); [beam(e, 4.95, s * .86, 1.0, (1700,1240,1640)[i] if i < 3 else 2600, 30) for s in ((-1, 1) if i < 4 else (1,))]
for i,e in enumerate(B):
    yaw=math.radians(r.uniform(-.38,.38))
    for f in range(-1,n+1,2):
        e.rotation_euler=(.006*math.sin(.37*f+2*i),.0016*math.sin(.42*f-i),yaw+.002*math.sin(i+.145*f))
        e.keyframe_insert('rotation_euler',frame=f)
    lin(e)
# the blast: simulated burning gas, 162 metres back, and its light through the dust
g_ = gasvol('blast', 'blast', (-119, -17, 0), 1.32, .4, -10, 1.0, 1.25, (.022, .018, .016), float(os.environ.get('HE', '1.5')), .215, [(0, (.30, .010, 0)), (.30, (1, .085, .004)), (.65, (1, .24, .022)), (1, (1, .46, .11))], 2.0)
for f, hid in ((-1, True), (9, True), (10, False)): g_.hide_render = hid; g_.keyframe_insert('hide_render', frame=f)
P = [(-1, 0), (9, 0), (10, 1.2), (12, 1.6), (15, 1.05), (18, .62), (20, .74), (24, .50), (27, .60), (32, .42), (36, .50), (n, .38)]; bl = point('blast', (-108, -11, 15), 1, 6, (1, .30, .06)); key(bl.data, 'energy', [(f, float(os.environ.get('BP', '4.4e5')) * v) for f, v in P]); lin(bl.data); LC = bpy.data.collections.new('notgas'); LC.objects.link(g_); LC.collection_objects[0].light_linking.link_state = 'EXCLUDE'; bl.light_linking.receiver_collection = LC if os.environ.get('EXC') else None      # (off: it left a seam where the gas box ends) the flash lights the desert, not its own smoke
sp = [emit(f'spark{i}', (1, .42, .10), v) for i, v in enumerate((60, 160))]
for m in sp: m.cycles.emission_sampling = 'NONE'
for i in range(130):
    a = r.uniform(0, 6.28); v_ = Vector((math.cos(a) * r.uniform(.2, 1.5), math.sin(a) * r.uniform(.2, 1.5), r.uniform(.5, 2.1))); o = ball('sp', (0, 0, 0), r.uniform(.03, .10), sp[i % 2], 'land', 8); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=9); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=10)
    for f in range(10, n + 2, 2): u = f - 10; o.location = Vector((-116, -14, 3)) + v_ * u - Vector((0, 0, .026 * u * u)); o.keyframe_insert('location', frame=f)
c_ = bpy.context.scene.cycles; c_.volume_biased = True; c_.volume_step_rate = 1.6; c_.volume_max_steps = 160; c_.volume_bounces = 1
key_ = area('skyfill', (34, -26, 22), 1800, 16, (1, .66, .39), rot=(math.radians(48), 0, math.radians(10))); key_.visible_glossy = True

# Fine scrub and gravel continue to the shoulder. The near bushes interrupt the straight strip of tarmac.
for k in range(3):
    me=bush(120+k,.78,36,24)
    spread(me,24,4,52,-20,-5.35,.7,1.7,'broom')
    spread(tuft(140+k),160,2,52,-10,-5.32,.32,.66,'seed')
rim=area('sun through dust', (11,5,13),2750,14,(1,.58,.27),rot=(-.56,0,-.35));rim.visible_glossy=True
edge=area('cool glass', (43,-5,11),460,12,(.78,.84,1.),rot=(.11,0,0));edge.visible_glossy=True

# Reference points in world space. Dust crosses the line of sight. Vehicles,
# wheel rotations and parented lights advance through the frame together.
for x in range(-100,55,8):
    box('shoulder stud',(x,-3.46,.004),(x+.129,-3.364,.019),B_['steel'],'road',.004)
    box('cat eye',(x+.128,-3.45,.009),(x+.132,-3.37,.023),B_['amb'],'road',.002)
def shoulder(t,f):
    pos=(43.,-7.62,1.29)
    impact=math.exp(-max(0,f-11)/5.25)*(f>=11)
    v=shake(f,.002+.092*impact)
    return dict(pos=tuple(a+b for a,b in zip(pos,v)),to=(-67,16.3,6.55),roll=-1.1+.8*impact*math.sin((f-10)*1.36))
fly(n,shoulder,lens=28.0)
roll_film(shot,n,args)
