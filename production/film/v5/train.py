"""S12: the freight train to Houston under the moon (ch 146 to 149), twelve hundred people in its boxcars."""
from bus import *; import rail_extra as more; import re
shot, args = sys.argv[1], sys.argv[2:]; r = random.Random(149); reset(['site', 'land', 'fx', 'lights', 'hidden', 'furn', 'craft', 'bus', 'train', 'road']); C['hidden'].hide_render = True; _src = open(f'{W}/film/road.py').read()
for d in ('ground', 'air', 'world', 'beam'): exec(re.search(rf'^def {d}\(.*?(?=^\S)', _src, re.S | re.M).group(0))
def SKY():
    w = world((0, 0, 0)); nt = w.node_tree; bg = nt.nodes['Background']; a = np.load(f'{W}/site/galaxy.npy').astype(np.float32)[::-1]; hh, wd = a.shape[:2]; im = bpy.data.images.new('stars', wd, hh, float_buffer=True); px = np.ones((hh, wd, 4), np.float32); px[..., :3] = a; im.pixels.foreach_set(px.ravel()); im.pack(); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = im; e.interpolation = 'Cubic'; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(28), math.radians(-12), math.radians(float(os.environ.get('RZ', '118')))); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); sc = nt.nodes.new('ShaderNodeMixRGB'); sc.blend_type = 'MULTIPLY'; sc.inputs[0].default_value = 1; sc.inputs[2].default_value = (.30, .32, .37, 1); nt.links.new(e.outputs[0], sc.inputs[1]); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); cr = nt.nodes.new('ShaderNodeValToRGB'); el = cr.color_ramp.elements; el[0].position = 0; el[0].color = (.0085, .0115, .0195, 1); el[1].position = .55; el[1].color = (.0014, .0032, .0090, 1); nt.links.new(sp.outputs[2], cr.inputs[0]); ad = nt.nodes.new('ShaderNodeMixRGB'); ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; nt.links.new(sc.outputs[0], ad.inputs[1]); nt.links.new(cr.outputs[0], ad.inputs[2]); nt.links.new(ad.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1
def PLANTS(h):
    def spread(me, cnt, x0, x1, y0, y1, a, b, nm):
        P = []
        while len(P) < cnt:
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if abs(y) > 5: P.append((x, y, h(x, y) - .03))
        scatter(nm, P, [r.uniform(0, 6.28) for _ in P], [r.uniform(a, b) for _ in P], me, 'land')
    for i in range(6): me = bush(i, 1.0, 85, 40, lc=(.10, .105, .05)); spread(me, 14, -26, 50, -84, -52, .7, 1.5, 'bushn'); spread(me, 130, -110, 130, -56, 90, .7, 1.7, 'bushf')
    for i in range(3): spread(tuft(i), 240, -20, 48, -86, -50, .7, 1.7, 'tuftn')
def rod(P_, rad_, m): return tube('rod', P_, rad_, m, 'train', 6)
def bogie(T, x, dk, st, axles=2, base=1.8, wr=.46):
    for s in (-1, 1): T.append(box('sf', (x - base * .5 * (axles - 1) - .55, s * 1.02 - .10, .52), (x + base * .5 * (axles - 1) + .55, s * 1.02 + .10, .86), dk, 'train', .05)); [T.append(cyl('ax', (0, 0), .15, -.09, .09, dk, 'train', 16)) or [setattr(T[-1], 'rotation_euler', (math.pi / 2, 0, 0)), setattr(T[-1], 'location', (x + (k - (axles - 1) / 2) * base, s * 1.12, .84))] for k in range(axles)]
    T.append(box('bol', (x - .30, -1.1, .66), (x + .30, 1.1, 1.0), dk, 'train', .04))
    for k in range(axles):
        for s in (-1, 1): o = lathe('tw', (0, 0, 0), [(.02, -.05), (.30, -.03), (wr - .05, -.05), (wr, -.05), (wr, .05), (wr + .03, .055), (wr + .03, .08), (wr - .05, .08), (.02, .04)], st, 'train', 40); o.rotation_euler = (math.pi / 2 if s < 0 else -math.pi / 2, 0, 0); o.location = (x + (k - (axles - 1) / 2) * base, s * .74, .84); T.append(o)
warm = emit('warm', (1, .50, .18), 0.0)
def car(x, m, k):
    T.append(box('box', (x - 7.3, -1.46, 1.15), (x + 7.3, 1.46, 4.35), m, 'train', .03)); V = [(x + s * 7.35, y, z) for s in (-1, 1) for y, z in ((-1.52, 4.33), (-.8, 4.50), (0, 4.56), (.8, 4.50), (1.52, 4.33))]; T.append(np_mesh('roof', np.array(V), np.array([(i, i + 1, i + 6, i + 5) for i in range(4)]), m, 'train')); T.append(boxes('rr', [((x - 7.2 + i * 1.03, 0, 4.545), (.06, 1.7, .05), 0) for i in range(15)], m, 'train')); T.append(boxes('walk', [((x, 0, 4.66), (14.4, .55, .03), 0)] + [((x - 6.8 + i * 1.7, 0, 4.60), (.06, .5, .10), 0) for i in range(9)], dk, 'train'))
    dx = (.0, .6, -.5)[k % 3]; T.append(boxes('ribs', [((x - 7.05 + i * .78, s * 1.485, 2.75), (.075, .06, 3.1), 0) for i in range(19) for s in (-1, 1) if abs(x - 7.05 + i * .78 - x - dx) > 1.75], m, 'train', .012)); T.append(boxes('sill', [((x, s * 1.50, z), (14.6, .07, .14), 0) for s in (-1, 1) for z in (1.20, 4.28)], m, 'train', .015))
    for s in (-1, 1):
        T.append(box('door', (x + dx - 1.45, min(s * 1.50, s * 1.57), 1.32), (x + dx + 1.38, max(s * 1.50, s * 1.57), 4.12), m, 'train', .015)); T.append(boxes('dr', [((x + dx - 1.2 + i * .60, s * 1.585, 2.72), (.07, .04, 2.7), 0) for i in range(5)], m, 'train', .01)); T.append(boxes('trk', [((x + dx + .8, s * 1.56, z), (5.0, .09, .07), 0) for z in (1.26, 4.18)], dk, 'train')); T.append(rod([(x + dx - 1.1, s * 1.63, 1.4), (x + dx - 1.1, s * 1.63, 4.0)], .018, dk)); T.append(boxes('light', [((x + dx + 1.44, s * 1.515, 2.55), (.003, .003, r.uniform(1.4, 2.3)), 0), ((x + dx - .2, s * 1.515, 1.305), (2.3, .012, .014), 0)], warm, 'train'))
        for ex in (-1, 1): X_ = x + ex * 7.12; [T.append(rod([(X_ + q, s * 1.56, 1.0), (X_ + q, s * 1.56, 4.2 if ex * s > 0 else 2.4)], .014, dk)) for q in (-.21, .21)]; T.append(boxes('rung', [((X_, s * 1.56, 1.1 + i * .36), (.42, .02, .02), 0) for i in range(9 if ex * s > 0 else 4)], dk, 'train'))
    T.append(box('fr', (x - 7.5, -.42, .82), (x + 7.5, .42, 1.15), dk, 'train')); T.append(boxes('coup', [((x + s * 7.85, 0, .90), (.75, .20, .24), 0) for s in (-1, 1)], dk, 'train', .04)); T.append(boxes('gear', [((x - 2.2, .55, .82), (1.0, .5, .5), 0), ((x + 1.2, -.5, .78), (1.7, .42, .42), 0)], dk, 'train', .08)); [bogie(T, x + bx, dk, st) for bx in (-5.3, 5.3)]
def LOCO(T):
    body = soften(over(scan('lk', 'green_metal_rust', 3.0, .012, (.42, .46, .44), metal=.2, sat=.7), (.045, .035, .028), .5, .68, .9, .7, .9, stretch=(1, 1, .35)), .01); a = T.append; bx = lambda n, p, q, m, bv=.03: a(box(n, p, q, m, 'train', bv))
    bx('deck', (-19.3, -1.50, 1.32), (.55, 1.50, 1.50), dk); bx('hood', (-18.6, -.92, 1.50), (-4.9, .92, 3.98), body, .10); a(boxes('hdoor', [((-18.1 + i * .82, s * .935, 2.72), (.74, .03, 2.1), 0) for i in range(16) for s in (-1, 1)], body, 'train', .012)); a(boxes('lat', [((-18.1 + i * .82 + .27, s * .958, 2.8), (.05, .02, .16), 0) for i in range(16) for s in (-1, 1)], dk, 'train')); a(boxes('louv', [((-16.4 + i * .09, s * .955, 3.55), (.05, .03, .62), 0) for i in range(34) for s in (-1, 1)], dk, 'train')); bx('flare', (-18.5, -1.30, 3.30), (-14.6, 1.30, 4.05), body, .22)
    for x in (-17.9, -16.6, -15.3): a(cyl('fan', (x, 0), .60, 4.02, 4.26, dk, 'train', 40, .03)); a(cyl('fanr', (x, 0), .50, 4.255, 4.275, st, 'train', 40))
    bx('dyn', (-13.4, -.78, 3.98), (-9.4, .78, 4.24), body, .08); a(cyl('stack', (-8.3, 0), .26, 3.98, 4.38, dk, 'train', 28, .02)); bx('air', (-7.4, -.80, 3.98), (-5.2, .80, 4.16), body, .06)
    bx('cab', (-4.9, -1.49, 1.50), (-2.35, 1.49, 4.28), body, .07); V = [(x, y, z) for x in (-5.05, -2.15) for y, z in ((-1.56, 4.22), (-1.1, 4.46), (0, 4.54), (1.1, 4.46), (1.56, 4.22))]; a(np_mesh('croof', np.array(V), np.array([(i, i + 1, i + 6, i + 5) for i in range(4)]), body, 'train')); a(np_mesh('cend', np.array(V), np.array([(5, 6, 7), (5, 7, 8), (5, 8, 9), (0, 2, 1), (0, 3, 2), (0, 4, 3)]), body, 'train'))
    glo = emit('cabw', (1, .53, .23), .102); a(boxes('cw', [((-3.62 + q, s * 1.497, 3.55), (.86, .02, .74), 0) for s in (-1, 1) for q in (-.48, .48)], glo, 'train', .02)); a(boxes('cwf', [((-3.62, s * 1.505, 3.55), (.07, .03, .80), 0) for s in (-1, 1)], dk, 'train')); a(boxes('ws', [((-2.34, y, 3.62), (.02, .78, .62), 0) for y in (-.92, .92)], glo, 'train', .02)); a(box('nb', (-2.30, -.50, 4.12), (-2.10, .50, 4.40), dk, 'train', .03))
    bx('nose', (-2.35, -.88, 1.50), (-.35, .88, 3.05), body, .16); bx('pilot', (.30, -1.48, .38), (.56, 1.48, 1.42), dk, .04); a(np_mesh('plow', np.array([(.56, -1.4, 1.0), (.56, 1.4, 1.0), (1.05, 0, .30), (.62, -1.5, .26), (.62, 1.5, .26), (.9, 0, .95)]), np.array([(0, 3, 2, 5), (5, 2, 4, 1)]), dk, 'train')); a(box('coup', (.5, -.12, .78), (1.25, .12, 1.04), dk, 'train', .05))
    a(ball('eye', (-.274, 0, 2.86), .13, emit('eye', (1, .88, .68), 420), 'train', 20)); [a(ball('ditch', (.60, s * 1.05, 1.58), .085, bpy.data.materials['eye'], 'train', 16)) for s in (-1, 1)]; a(tube('horn', [(-3.6, .3, 4.5), (-3.6, .3, 4.72), (-3.0, .3, 4.74)], .05, st, 'train', 10)); a(tube('antl', [(-4.4, -.4, 4.5), (-4.4, -.4, 5.15)], .012, dk, 'train', 6)); bx('tank', (-13.6, -1.36, .46), (-8.2, 1.36, 1.26), dk, .22)
    for s in (-1, 1):
        for x0, x1 in ((-19.1, -5.0), (-2.2, .4)): a(rod([(x0, s * 1.44, 2.55), (x1, s * 1.44, 2.55)], .019, st)); a(rod([(x0, s * 1.44, 2.05), (x1, s * 1.44, 2.05)], .013, st)); k = max(2, int((x1 - x0) / 1.6) + 1); [a(rod([(x, s * 1.44, 1.5), (x, s * 1.44, 2.56)], .019, st)) for x in np.linspace(x0, x1, k)]
        a(boxes('step', [((x, s * 1.40, z), (.62, .28, .04), 0) for x in (-19.0, .10) for z in (.55, .88, 1.2)], dk, 'train'))
    bogie(T, -15.6, dk, st, 3, 1.7, .50); bogie(T, -4.3, dk, st, 3, 1.7, .50)
if shot == 'S12':
    n = 64; stage(.98,80,.02,.30); world((.020,.037,.075),.54)
    h = ground((.17, .145, .12), (.24, .205, .17), 900, .5, 5); more.landscape(h,scan,bush,tuft); D = Vector((-.10, .985, .054)).normalized(); s = bpy.data.lights.new('moon', 'SUN'); s.energy = .22; s.color = (.66,.80,1.0); s.angle = math.radians(.6); o = bpy.data.objects.new('moon', s); C['lights'].objects.link(o); o.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); mm = bpy.data.materials.new('moonf'); mm.use_nodes = True; nt = mm.node_tree; mm.cycles.emission_sampling = 'NONE'; out = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{W}/site/moon.png'); ti.interpolation = 'Cubic'; ti.extension = 'CLIP'; em = nt.nodes.new('ShaderNodeEmission'); tint = nt.nodes.new('ShaderNodeMixRGB'); tint.blend_type = 'MULTIPLY'; tint.inputs[0].default_value = 1; tint.inputs[2].default_value = (1, .80, .56, 1); nt.links.new(ti.outputs[0], tint.inputs[1]); nt.links.new(tint.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.5; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ti.outputs[1], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    rgt = Vector((D.y, -D.x, 0)).normalized(); up_ = rgt.cross(D).normalized(); q0, R_ = D * 5000, 5000 * math.tan(math.radians(2.3)); mo = quads('moonb', [([q0 - rgt * R_ - up_ * R_, q0 + rgt * R_ - up_ * R_, q0 + rgt * R_ + up_ * R_, q0 - rgt * R_ + up_ * R_], (0, 0, 1, 1))], mm, 'land'); mo.visible_diffuse = mo.visible_glossy = mo.visible_shadow = mo.visible_volume_scatter = False; more.sky(mo)
    st = vary(pm('rail', (.42, .40, .38), .28, .9), (.25, .20, .16), (.55, .53, .50), 1); tie = scan('tie', 'weathered_planks', 1.6, .02, (.55, .48, .42), coord='World'); [box('railb', (-700, s * .72 - .035, .22), (700, s * .72 + .035, .38), st, 'land') for s in (-1, 1)]; boxes('ties', [((x * .6, 0, .16), (.24, 2.5, .16), 0) for x in range(-450, 450)], tie, 'land'); np_mesh('bed', np.array([(-700, -2.6, -.1), (700, -2.6, -.1), (700, -1.5, .16), (-700, -1.5, .16), (700, 1.5, .16), (-700, 1.5, .16), (700, 2.6, -.1), (-700, 2.6, -.1)]), np.array([(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)]), scan('gravel', 'rocks_ground_05', 2.0, .09, (.62, .60, .58), coord='World'), 'land')
    rust = [over(scan(f'rust{k}', t_, 4.0, .02, c, metal=.25), (.10, .05, .03), .48, .64, .7, .6, .9, stretch=(1, 1, .3)) for k, (t_, c) in enumerate((('rusty_metal_02', (.42,.29,.22)), ('container_side', (.28,.19,.12)), ('green_metal_rust', (.35,.4,.4))))]; dk = pm('tdk', (.03, .03, .03), .6); root = bpy.data.objects.new('train', None); C['train'].objects.link(root); T = []
    for i in range(8): car(-28 - i * 16.2, rust[r.randrange(3)], i)
    LOCO(T); more.detail(T,dk,st,scan,rod); lb = beam(root, -.13, 0, 2.86, 17500, 17); lb.rotation_euler = (0, math.radians(-87.5), 0)
    for o in T: o.parent = root
    for f in range(-1,n+1): root.location = (-13.7 + .83*f + .00276*f*f,0,.0); root.keyframe_insert('location', frame=f)
    lin(root)
    for x in range(-420, 420, 42): z = h(x, 13); cyl('polew', (x, 13), .12, z, z + 7.5, tie, 'land', 8); box('arm', (x - .06, 11.9, z + 6.7), (x + .06, 14.1, z + 6.85), tie, 'land')

    for m in [*rust, bpy.data.materials["lk"]]:
        nt=m.node_tree
        for nd in list(nt.nodes):
            if nd.type=='NEW_GEOMETRY':
                co=nt.nodes.new('ShaderNodeTexCoord')
                for link in list(nd.outputs['Position'].links):nt.links.new(co.outputs['Object'],link.to_socket)
    fl_=area('edge', (-19,-12,12),600,21,(.46,.68,1.),rot=(math.radians(49),0,0))
    fl_.visible_glossy=True
    rim=area("sodium", (19,-9,6),248,6,(1,.54,.265),rot=(math.radians(52),0,.54));rim.visible_glossy=True
    fl_=area('skylight',(6,6,14),3070,16,(.46,.69,1.));fl_.visible_glossy=True
    more.flare(root)
    # Darken the upper panes with the cab visor. Unequal framing breaks the two flat rectangles.
    for j in (-1,1):
        visor=box('visor',(-4.8,min(1.5*j,1.79*j),3.965),(-2.46,max(1.5*j,1.79*j),4.016),dk,'train',.012)
        visor.parent=root
        b=boxes('slats',[((-3.6,1.52*j,3.92-k*.057),(2.04,.022,.025),0) for k in range(5)],dk,'train');b.parent=root
    for x in range(-280,200,42):
        for y in (12.3,13.5):
            tube('sagging line',[(x+42*u-14,y,6.7-1.8*u*(1-u)) for u in np.linspace(0,1,17)],.016,dk,'land',5)
    def move(t,f):
        p=mix((17,-34,1.42),(19,-20.8,1.23),t)
        v=shake(f,.012+.011*math.exp(-((f-29)/10)**2))
        return dict(pos=tuple(a+b for a,b in zip(p,v)),to=mix((-5,0,3.78),(11,0,2.69),t),roll=.46-.74*t)
    fly(n,move,lens=39)
roll_film(shot,n,args)
