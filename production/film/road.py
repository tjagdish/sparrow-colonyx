"""S09 the convoy from the air in the storm, S10 a bus passes, S11 the blast at the tail, S12 the freight train by moonlight."""
from scan import *
shot, args = sys.argv[1], sys.argv[2:]; reset(['road', 'bus', 'land', 'lights', 'hidden', 'furn', 'train']); C['hidden'].hide_render = True; r = random.Random(4)
def world(col, power=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = power; return w
def air(size, density, col, centre=(0, 0, 0), aniso=.45):
    """Dust or mist in the air, so lamps throw beams."""
    m = bpy.data.materials.new('air'); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(n) for n in list(nt.nodes) if n.type != 'OUTPUT_MATERIAL']; out = nt.nodes[0]; v = nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value = (*col, 1); v.inputs['Density'].default_value = density; v.inputs['Anisotropy'].default_value = aniso; nt.links.new(v.outputs[0], out.inputs['Volume']); o = box('air', tuple(c - s / 2 for c, s in zip(centre, size)), tuple(c + s / 2 for c, s in zip(centre, size)), m, 'land'); return o, v
def ground(col1, col2, half=900, amp=.35, seed=2):
    n = 260; t = np.linspace(-1, 1, n); t = np.sign(t) * np.abs(t) ** 1.8 * half; X, Y = np.meshgrid(t, t); g = np.random.default_rng(seed); Z = sum(a * np.sin(X * fx + p) * np.cos(Y * fy + q) for a, fx, fy, p, q in ((amp, .021, .017, 1, 2), (amp * .6, .05, .043, 3, 1), (amp * .3, .13, .11, 2, 5))); Z = Z * np.clip((np.abs(Y) - 7) / 16, 0, 1); ix = np.arange(n * n).reshape(n, n); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    k_ = [q / .36 for q in col1]; m = over(scan('dirt', 'gravelly_sand', 3.2, .05, tuple(min(1.3, q * 1.05) for q in k_) if max(col1) > .3 else (.62, .60, .60), far=.4, coord='World'), tuple(q * .62 for q in col1), .50, .68, .11, .55); np_mesh('ground', np.stack([X.ravel(), Y.ravel(), Z.ravel() - .06], 1), F, m, 'land', smooth=True); return lambda x, y: sum(a * math.sin(x * fx + p) * math.cos(y * fy + q) for a, fx, fy, p, q in ((amp, .021, .017, 1, 2), (amp * .6, .05, .043, 3, 1), (amp * .3, .13, .11, 2, 5))) * min(1, max(0, (abs(y) - 7) / 16)) - .06
def scrub(h, n, half, clear=7, col=((.16, .145, .08), (.25, .21, .12))):
    V = []; F = []; q = random.Random(8)
    for _ in range(320): a = q.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), q.uniform(.4, 1.8))).normalized(); p = Vector((q.gauss(0, .12), q.gauss(0, .12), 0)) + d * q.uniform(.05, .6); u = d.orthogonal().normalized() * q.uniform(.012, .03); k = len(V); V += [p - u, p + u, p + d * q.uniform(.1, .28)]; F.append((k, k + 1, k + 2))
    me = np_mesh('scrub', np.array([tuple(v) for v in V]), np.array(F), vary(pm('scr', col[0], .9), *col, 3), None); P = []
    while len(P) < n:
        x, y = q.uniform(-half, half), q.uniform(-half * .45, half * .45)
        if abs(y) > clear: P.append((x, y, h(x, y)))
    scatter('scrub', P, [q.uniform(0, 6) for _ in P], [q.uniform(.5, 1.9) for _ in P], me, 'land')
def bus(name, first=False, red=False):
    """An old yellow school bus, nose at +x (ch 111: battered, one with a red panel that does not match)."""
    M_ = bpy.data.materials; yel = M_.get('yel') or over(over(scan('yel', 'rusty_painted_metal', 3.6, .004, (1.0, .56, .06), sat=.35, gain=2.6, rough=.7), (.34, .19, .10), .54, .74, 1.1, .5, .9, stretch=(1, 1, 2.4)), (.16, .075, .035), .60, .70, 3.0, .85, .9); blk = M_.get('bblk') or pm('bblk', (.02, .02, .02), .5); gl = M_.get('bgl') or pm('bgl', (.012, .013, .016), .08); rd = M_.get('brd') or vary(pm('brd', (.38, .045, .03), .5), (.30, .03, .02), (.44, .07, .05), 1.5); tyre = M_.get('tyre') or pm('tyre', (.025, .024, .023), .85); chrome = M_.get('chr') or pm('chr', (.55, .53, .5), .35, .8); hl = M_.get('hl') or emit('hl', (1.0, .86, .62), 130); tl = M_.get('tl') or emit('tl', (1, .05, .02), 22); amb = M_.get('amb') or emit('amb', (1, .42, .05), 10)
    e = bpy.data.objects.new(name, None); C['bus'].objects.link(e); O = []
    def add(o): O.append(o); return o
    W2 = 1.22; prof = [(-W2, .62), (-W2, 2.45), (-W2 + .10, 2.72), (-W2 + .36, 2.92), (0, 3.02), (W2 - .36, 2.92), (W2 - .10, 2.72), (W2, 2.45), (W2, .62)]
    V = [(x, y, z) for x in (-5.4, 3.55) for y, z in prof]; k = len(prof); add(np_mesh('body', np.array(V), np.array([(i, i + 1, k + i + 1, k + i) for i in range(k - 1)])[:, ::-1], yel, 'bus')); add(obj_from('bk', [V[i] for i in range(k)], [tuple(range(k))], yel, 'bus')); add(obj_from('ft', [V[k + i] for i in range(k)], [tuple(range(k))[::-1]], yel, 'bus')); add(box('under', (-5.35, -1.1, .55), (5.0, 1.1, .75), blk, 'bus'))
    add(obj_from('hood', [(3.5, -1.0, .62), (5.25, -.92, .62), (5.25, .92, .62), (3.5, 1.0, .62), (3.5, -1.0, 1.72), (5.18, -.82, 1.42), (5.18, .82, 1.42), (3.5, 1.0, 1.72)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], rd if red else yel, 'bus')); add(box('grille', (5.18, -.55, .72), (5.27, .55, 1.28), blk, 'bus')); add(box('bumper', (5.2, -1.15, .48), (5.42, 1.15, .74), chrome if first else blk, 'bus', .02)); add(box('wind', (3.54, -1.02, 1.74), (3.58, 1.02, 2.55), gl, 'bus')); add(box('sign', (3.5, -.75, 2.66), (3.62, .75, 2.92), blk, 'bus', .02))
    for s in (-1, 1):
        add(boxes('win', [((-4.85 + i * 1.02, s * (W2 + .004), 2.12), (.84, .02, .62), 0) for i in range(8)], gl, 'bus')); add(boxes('rub', [((-.92, s * (W2 + .012), z), (8.9, .02, .06), 0) for z in (1.68, 1.28, .86)], blk, 'bus')); add(ball('lamp', (5.27, s * .74, 1.02), .115, hl, 'bus', 14)); add(box('tail', (-5.43, s * .95 - .12, 1.0), (-5.40, s * .95 + .12, 1.22), tl, 'bus')); add(box('mark', (3.58, s * .95 - .07, 2.70), (3.62, s * .95 + .07, 2.80), amb, 'bus')); add(box('mirror', (3.75, s * 1.32 - .05, 1.6), (3.82, s * 1.32 + .12, 2.0), blk, 'bus', .01))
        for x in (-3.55, 4.0): o = cyl('wheel', (0, 0), .50, -.16, .16, tyre, 'bus', 28); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, s * 1.0, .50); add(o); o = cyl('rim', (0, 0), .25, -.165, .165, chrome, 'bus', 18); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, s * 1.0, .50); add(o)
    for o in O: o.parent = e
    return e
def beam(e, x, y, z, power, spot=26):
    l = bpy.data.lights.new('beam', 'SPOT'); l.energy = power; l.color = (1, .84, .62); l.spot_size = math.radians(spot); l.spot_blend = .6; l.shadow_soft_size = .1; o = bpy.data.objects.new('beam', l); C['lights'].objects.link(o); o.location = (x, y, z); o.rotation_euler = (0, math.radians(-86), 0); o.parent = e; return o
def drive(e, x0, v, n, y=0.0, k=0):
    for f in (-1, n): e.location = (x0 + v * f, y, .02); e.keyframe_insert('location', frame=f)
    lin(e)

if shot in ('S09', 'S10', 'S11'):
    dust = (.80, .47, .25); h = ground((.36, .20, .115), (.47, .28, .165)); asp = over(scan('asp', 'asphalt_02', 3.4, .02, (.72, .66, .60), coord='World'), (.34, .21, .125), .47, .62, .22, .75, .95, stretch=(.35, 1, 1)); box('tarmac', (-900, -3.7, -.05), (900, 3.7, .0), asp, 'land'); boxes('dash', [((x, 0, .004), (3, .11, .006), 0) for x in range(-600, 600, 12)], vary(pm('paint', (.55, .42, .16), .8), (.25, .17, .09), (.60, .46, .18), 2), 'land'); [box('edge', (-900, s * 3.4 - .05, .003), (900, s * 3.4 + .05, .006), bpy.data.materials['paint'], 'land') for s in (-1, 1)]; scrub(h, 2600, 420)
    proto = bus('b0', True); protor = bus('b1', False, True); V = .72 if shot != 'S11' else .10; GAP = 17.0; cnt = 30 if shot == 'S09' else 14
    def copy(src, nm):
        e = bpy.data.objects.new(nm, None); C['bus'].objects.link(e)
        for c in src.children: o = bpy.data.objects.new(c.name, c.data); C['bus'].objects.link(o); o.matrix_local = c.matrix_local.copy(); o.location = c.location; o.rotation_euler = c.rotation_euler; o.parent = e
        return e
    B = [proto, protor] + [copy(proto, f'c{i}') for i in range(cnt - 2)]
    if shot == 'S09':
        n = 64; stage(.55, 72, .02); world((.80, .34, .12), .62); air((1500, 700, 90), .0185, dust, (0, 0, 42)); l = area('sky', (0, 0, 0), 1); bpy.data.objects.remove(l); s = bpy.data.lights.new('sun', 'SUN'); s.energy = 1.3; s.color = (1, .62, .34); s.angle = math.radians(12); o = bpy.data.objects.new('sun', s); C['lights'].objects.link(o); o.rotation_euler = (math.radians(58), 0, math.radians(-62))
        for i, e in enumerate(B): drive(e, 60 - i * GAP, V, n); beam(e, 5.5, 0, 1.0, 5200, 30)
        fly(n, lambda t, f: dict(pos=tuple(a + b for a, b in zip(mix((122, -30, 21), (150, -24, 12.5), ease(t)), shake(f, .10))), to=mix((38, 2, 2), (70, 1, 2), ease(t)), roll=mix(-5, 2, t)), lens=24)
    if shot == 'S10':
        n = 40; stage(.55, 72, .02); world((.80, .34, .12), .50); air((900, 500, 60), .026, dust, (0, 0, 28))
        for i, e in enumerate(B): drive(e, -13 - i * GAP, V * 1.05, n, 1.8); beam(e, 5.5, .74, 1.0, 5000, 24); beam(e, 5.5, -.74, 1.0, 5000, 24)
        fly(n, lambda t, f: dict(pos=tuple(a + b for a, b in zip((12.5, -2.9, .62), shake(f, .05 + .10 * max(0, 1 - abs(f - 24) / 9)))), to=(mix(-8, 5, ease(t)), mix(.9, 2.6, t), 1.5), roll=mix(3, -3, t)), lens=20)
    if shot == 'S11':
        n = 40; stage(.45, 72, .02); wd = world((.80, .34, .12), .46); air((900, 500, 90), .0175, dust, (0, 0, 42))
        for i, e in enumerate(B): drive(e, 26 - i * GAP, V, n); beam(e, 5.5, 0, 1.0, 5200, 28)
        P = [(-1, 0), (9, 0), (10, 1.1), (12, 1.6), (15, 1.0), (18, .55), (20, .72), (24, .46), (27, .60), (32, .40), (36, .52), (n, .38)]; bl = point('blast', (-142, 0, 9), 1, 5, (1, .30, .06)); key(bl.data, 'energy', [(f, 4.2e6 * v) for f, v in P]); lin(bl.data)
        sp = emit('spark', (1, .45, .10), 60); sp.cycles.emission_sampling = 'NONE'
        for i in range(110):                                  # burning pieces thrown clear
            a = r.uniform(0, 6.28); v_ = Vector((math.cos(a) * r.uniform(.2, 1.5), math.sin(a) * r.uniform(.2, 1.5), r.uniform(.5, 2.1))); o = ball('sp', (0, 0, 0), r.uniform(.05, .13), sp, 'land', 8); o.scale = (0, 0, 0); o.keyframe_insert('scale', frame=9); o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=10)
            for f in range(10, n + 2, 2): u = f - 10; o.location = Vector((-142, 0, 2)) + v_ * u - Vector((0, 0, .026 * u * u)); o.keyframe_insert('location', frame=f)
        fly(n, lambda t, f: dict(pos=tuple(a + b for a, b in zip(mix((47, -6.4, 2.5), (49, -6.8, 2.7), t), shake(f, .02 + .34 * math.exp(-max(0, f - 11) / 7) * (f >= 11)))), to=(-60, .5, 4.6), roll=mix(1.5, -1, t)), lens=34)
if shot == 'S12':
    n = 64; stage(1.7, 80, .02); a = np.load(f'{W}/site/stars.npy').astype(np.float32)[::-1]; w = world((.004, .007, .016)); nt = w.node_tree; im = bpy.data.images.new('stars', a.shape[1], a.shape[0], float_buffer=True); px = np.ones((*a.shape[:2], 4), np.float32); px[..., :3] = a * .22 + np.array([.0045, .0075, .017], np.float32); im.pixels.foreach_set(px.ravel()); im.pack(); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = im; nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0])
    h = ground((.17, .145, .12), (.24, .205, .17), 900, .5, 5); scrub(h, 3000, 420, 6); D = Vector((-.10, .985, .054)).normalized(); s = bpy.data.lights.new('moon', 'SUN'); s.energy = .022; s.color = (.92, .90, .86); s.angle = math.radians(.6); o = bpy.data.objects.new('moon', s); C['lights'].objects.link(o); o.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); mm = bpy.data.materials.new('moonf'); mm.use_nodes = True; nt = mm.node_tree; mm.cycles.emission_sampling = 'NONE'; out = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{W}/site/moon.png'); ti.interpolation = 'Cubic'; ti.extension = 'CLIP'; em = nt.nodes.new('ShaderNodeEmission'); tint = nt.nodes.new('ShaderNodeMixRGB'); tint.blend_type = 'MULTIPLY'; tint.inputs[0].default_value = 1; tint.inputs[2].default_value = (1, .80, .56, 1); nt.links.new(ti.outputs[0], tint.inputs[1]); nt.links.new(tint.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.5; tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(ti.outputs[1], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    rgt = Vector((D.y, -D.x, 0)).normalized(); up_ = rgt.cross(D).normalized(); q0, R_ = D * 5000, 5000 * math.tan(math.radians(2.3)); mo = quads('moonb', [([q0 - rgt * R_ - up_ * R_, q0 + rgt * R_ - up_ * R_, q0 + rgt * R_ + up_ * R_, q0 - rgt * R_ + up_ * R_], (0, 0, 1, 1))], mm, 'land'); mo.visible_diffuse = mo.visible_glossy = mo.visible_shadow = mo.visible_volume_scatter = False; air((1600, 900, 40), .0040, (.72, .80, 1), (0, 0, 19), .75)
    st = vary(pm('rail', (.42, .40, .38), .28, .9), (.25, .20, .16), (.55, .53, .50), 1); tie = scan('tie', 'weathered_planks', 1.6, .02, (.55, .48, .42), coord='World'); [box('railb', (-700, s * .72 - .035, .22), (700, s * .72 + .035, .38), st, 'land') for s in (-1, 1)]; boxes('ties', [((x * .6, 0, .16), (.24, 2.5, .16), 0) for x in range(-450, 450)], tie, 'land'); np_mesh('bed', np.array([(-700, -2.6, -.1), (700, -2.6, -.1), (700, -1.5, .16), (-700, -1.5, .16), (700, 1.5, .16), (-700, 1.5, .16), (700, 2.6, -.1), (-700, 2.6, -.1)]), np.array([(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7)]), scan('gravel', 'rocks_ground_05', 2.0, .09, (.62, .60, .58), coord='World'), 'land')
    rust = [over(scan(f'rust{k}', t_, 4.0, .02, c, metal=.25), (.10, .05, .03), .48, .64, .7, .6, .9, stretch=(1, 1, .3)) for k, (t_, c) in enumerate((('rusty_metal_02', (.9, .8, .75)), ('container_side', (.75, .62, .55)), ('green_metal_rust', (.8, .85, .8))))]; dk = pm('tdk', (.03, .03, .03), .6); root = bpy.data.objects.new('train', None); C['train'].objects.link(root); T = []
    def car(x, m, k):
        T.append(box('box', (x - 7.3, -1.48, 1.15), (x + 7.3, 1.48, 4.45), m, 'train', .05)); T.append(box('roofw', (x - 7.2, -.3, 4.45), (x + 7.2, .3, 4.55), dk, 'train')); T.append(boxes('ribs', [((x - 6.9 + i * .92, s * 1.5, 2.8), (.10, .07, 3.2), 0) for i in range(16) for s in (-1, 1)], m, 'train')); T.append(boxes('doorc', [((x + (.0 if k % 3 else .55), s * 1.55, 2.75), (2.7, .06, 3.05), 0) for s in (-1, 1)], m, 'train')); T.append(box('fr', (x - 7.4, -1.2, .85), (x + 7.4, 1.2, 1.15), dk, 'train'))
        for bx in (-5.2, 5.2):
            T.append(box('bog', (x + bx - 1.5, -1.05, .55), (x + bx + 1.5, 1.05, .95), dk, 'train'))
            for wx in (-.9, .9):
                for s in (-1, 1): o = cyl('tw', (0, 0), .46, -.07, .07, st, 'train', 24); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x + bx + wx, s * .74, .84); T.append(o)
    for i in range(12): car(-24 - i * 16.2, rust[r.randrange(3)], i)
    T.append(box('loco', (-15.5, -1.45, 1.2), (-1.5, 1.45, 3.6), dk, 'train', .15)); T.append(box('cab', (-6.0, -1.5, 1.2), (-2.2, 1.5, 4.6), rust[2], 'train', .12)); T.append(box('nose', (-2.4, -1.2, 1.2), (.6, 1.2, 2.9), rust[2], 'train', .2)); T.append(box('lf', (-15.6, -1.3, .8), (.4, 1.3, 1.2), dk, 'train')); T.append(ball('eye', (.68, 0, 2.45), .16, emit('eye', (1, .88, .68), 400), 'train', 16)); T.append(box('cabw', (-2.18, -1.1, 3.4), (-2.14, 1.1, 4.1), emit('cabw', (1, .62, .28), 1.2), 'train')); lb = beam(root, .9, 0, 2.45, 60000, 16); lb.rotation_euler = (0, math.radians(-87.5), 0)
    for o in T: o.parent = root
    for f in (-1, n): root.location = (-2 + .52 * f, 0, .0); root.keyframe_insert('location', frame=f)
    lin(root)
    for x in range(-420, 420, 42): z = h(x, 13); cyl('polew', (x, 13), .12, z, z + 7.5, tie, 'land', 8); box('arm', (x - .06, 11.9, z + 6.7), (x + .06, 14.1, z + 6.85), tie, 'land')
    fly(n, lambda t, f: dict(pos=mix((14, -92, 1.7), (19, -90, 1.9), t), to=mix((3, 0, 7.2), (9, 0, 7.4), t)), lens=62)
roll_film(shot, n, args)
