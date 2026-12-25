"""Renee's dome at night: glowing arches, stacked beds half cleared, her narrow desk, and the clover she could not take."""
from common import *
S_ = f'{ROOT}/site/'

class Grow:
    """Collects quads with skins: leaves, stems and fruit for one plant."""
    def __init__(s): s.V, s.F, s.U, s.M = [], [], [], []
    def leaf(s, p, d, up, L, W, m, droop=.6, fold=.25, ruff=0.0, freq=20, tip=.8, nu=8, nv=4, ph=0.0, wide=.42):
        p = Vector(p); d = Vector(d).normalized(); side = d.cross(Vector(up)); side = side.normalized() if side.length > 1e-4 else d.orthogonal().normalized(); n = side.cross(d).normalized(); k = len(s.V); c = p.copy(); q = d.copy()
        for i in range(nu + 1):
            u = i / nu; w = W / 2 * (math.sin(math.pi * min(1, u ** (math.log(.5) / math.log(wide)))) ** tip if 0 < u < 1 else .02)
            nn = side.cross(q).normalized()
            for j in range(nv + 1):
                v = j / nv * 2 - 1; r = ruff * W * abs(v) ** 1.6 * math.sin(freq * u + ph + (2.1 if v > 0 else 0)) * min(1, u * 4); s.V.append(c + side * (v * w) + nn * (abs(v) * w * fold + r)); s.U.append((v * .5 + .5, u))
            c = c + q * (L / nu); q = (q - n * (droop / nu) * (0.4 + u * 1.2)).normalized()
        for i in range(nu):
            for j in range(nv): a = k + i * (nv + 1) + j; s.F.append((a, a + 1, a + nv + 2, a + nv + 1)); s.M.append(m)
    def stem(s, pts, r0, r1, m, n=6):
        k = len(s.V); N = len(pts)
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized(); a = t.orthogonal().normalized(); b = t.cross(a); r = r0 + (r1 - r0) * i / (N - 1)
            for j in range(n): s.V.append(p + (a * math.cos(math.tau * j / n) + b * math.sin(math.tau * j / n)) * r); s.U.append((.5, .5))
        for i in range(N - 1):
            for j in range(n): s.F.append((k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j)); s.M.append(m)
    def fruit(s, c, r, m, sq=.86):
        k = len(s.V); R_, G = 7, 10
        for i in range(R_ + 1):
            t = math.pi * i / R_
            for j in range(G): a = math.tau * j / G; s.V.append(Vector(c) + Vector((math.sin(t) * math.cos(a) * r, math.sin(t) * math.sin(a) * r, math.cos(t) * r * sq))); s.U.append((.5, .5))
        for i in range(R_):
            for j in range(G): s.F.append((k + i * G + j, k + (i + 1) * G + j, k + (i + 1) * G + (j + 1) % G, k + i * G + (j + 1) % G)); s.M.append(m)
    def mesh(s, name, mats, coll=None, loc=(0, 0, 0)):
        o = np_mesh(name, np.array([tuple(v) for v in s.V]), np.array(s.F), None, coll, np.array(s.U), smooth=True); me = o if coll is None else o.data
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', np.array(s.M, np.int32))
        if coll: o.location = loc
        return o

def skin(name, through=.32, rough=.42, tint=(1, 1, 1), bs=.35):
    """A leaf: its own picture, veins raised, and light coming through it."""
    m = image_mat('leaf.' + name, f'{S_}leaf_{name}.png', 1, rough, f'{S_}leaf_{name}_h.png', bs); nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; col = b.inputs['Base Color'].links[0].from_socket
    oi = nt.nodes.new('ShaderNodeObjectInfo'); hv = nt.nodes.new('ShaderNodeHueSaturation'); nt.links.new(col, hv.inputs['Color']); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .72; mr.inputs['To Max'].default_value = 1.18; nt.links.new(oi.outputs['Random'], mr.inputs[0]); nt.links.new(mr.outputs[0], hv.inputs['Value']); nt.links.new(hv.outputs[0], b.inputs['Base Color'])
    t = nt.nodes.new('ShaderNodeBsdfTranslucent'); br = nt.nodes.new('ShaderNodeVectorMath'); br.operation = 'MULTIPLY'; br.inputs[1].default_value = (1.5 * tint[0], 1.6 * tint[1], .9 * tint[2]); nt.links.new(hv.outputs[0], br.inputs[0]); nt.links.new(br.outputs[0], t.inputs[0]); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = through; nt.links.new(b.outputs[0], x.inputs[1]); nt.links.new(t.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs['Surface']); return m

def crops():
    r = random.Random(7); st = pm('stem.g', (.22, .34, .12), .55); red = pm('tom.r', (.62, .045, .02), .16); org = pm('tom.o', (.70, .25, .03), .18); grn = pm('tom.g', (.26, .40, .09), .22); K = {}
    def rv(z=0.0): a = r.uniform(0, math.tau); return Vector((math.cos(a), math.sin(a), z))
    for nm, sk, n, L, W, ruff, up, cnt in (('lettuce', 'lettuce', 26, .15, .135, .16, .55, 3), ('red', 'red', 24, .14, .12, .17, .55, 2), ('kale', 'kale', 15, .30, .13, .20, 1.5, 3)):
        m = skin(sk)
        for k in range(cnt):
            g = Grow()
            for i in range(n):
                t = i / n; a = i * 2.39996 + r.uniform(-.2, .2); el = up * (.35 + 1.5 * t) + r.uniform(-.1, .1); d = Vector((math.cos(a), math.sin(a), el)); l = L * (1.05 - .5 * t) * r.uniform(.85, 1.1); g.leaf((math.cos(a) * .012, math.sin(a) * .012, .01 + .02 * t), d, (0, 0, 1), l, W * (1.05 - .45 * t), 0, droop=r.uniform(.7, 1.3), fold=.35, ruff=ruff, freq=r.uniform(17, 24), tip=.6, nu=12, nv=6, ph=r.uniform(0, 6), wide=.62)
            K.setdefault(nm, []).append(g.mesh(f'{nm}{k}', [m]))
    tm = skin('tomato', through=.28)
    for k in range(3):
        g = Grow(); h = r.uniform(1.75, 2.0); pts = [Vector((math.sin(i * .9 + k) * .025, math.cos(i * .7) * .025, h * i / 18)) for i in range(19)]; g.stem(pts, .007, .004, 1)
        for i in range(24):
            z = .28 + (h - .30) * i / 24; a = i * 2.4 + r.uniform(-.4, .4); p = pts[min(18, int(z / h * 18))]; p = Vector((p.x, p.y, z)); L = r.uniform(.20, .30) * (1 - .45 * i / 24); d = Vector((math.cos(a), math.sin(a), .35)).normalized(); q = p.copy(); sp = [q.copy()]
            for s in range(6): q = q + d * L / 6; d = (d + Vector((0, 0, -.16))).normalized(); sp.append(q.copy())
            g.stem(sp, .0026, .0012, 1, 4); sd = d.cross(Vector((0, 0, 1))).normalized(); g.leaf(sp[-1], d, (0, 0, 1), L * .42, L * .24, 0, .8, .3, .05, 26, .7, 8, 4)
            for s, sz in ((2, .30), (3, .34), (4, .36), (5, .30)):
                for y in (-1, 1): g.leaf(sp[s], d * .45 + sd * y + Vector((0, 0, r.uniform(-.2, .12))), (0, 0, 1), L * sz * r.uniform(.8, 1.1), L * sz * .56, 0, .9, .3, .06, 24, .7, 6, 4, r.uniform(0, 6))
        for i in range(5):
            z = .42 + .27 * i; a = r.uniform(0, 6.28); b = Vector((math.cos(a) * .05, math.sin(a) * .05, z)); g.stem([Vector((0, 0, z + .03)), b, b + Vector((math.cos(a) * .04, math.sin(a) * .04, -.10))], .003, .002, 1, 4)
            for f in range(4): g.fruit(b + Vector((math.cos(a) * .035 + r.uniform(-.028, .028), math.sin(a) * .035 + r.uniform(-.028, .028), -.025 - .034 * f)), r.uniform(.022, .031), 2 if i < 2 else (3 if i < 3 and f < 2 else 4))
        K.setdefault('tomato', []).append(g.mesh(f'tomato{k}', [tm, st, red, org, grn]))
    bn = skin('bean', through=.36)
    for k in range(2):
        g = Grow(); h = 1.0
        for s in range(3):
            pts = [Vector((math.cos(i * 1.1 + s * 2) * .02 + (s - 1) * .07, math.sin(i * 1.1 + s * 2) * .02, h * i / 16)) for i in range(17)]; g.stem(pts, .003, .0015, 1, 4)
            for i in range(9):
                p = pts[2 + int(i * 1.6)]; a = r.uniform(0, 6.28); d = Vector((math.cos(a), math.sin(a), .4)).normalized(); e = p + d * r.uniform(.05, .09); g.stem([p, e], .0014, .001, 1, 4); sd = d.cross(Vector((0, 0, 1))).normalized()
                for w in (d, d * .2 + sd, d * .2 - sd): g.leaf(e, w + Vector((0, 0, -.25)), (0, 0, 1), r.uniform(.055, .08), .055, 0, .9, .2, .03, 12, .7, 6, 4)
        K.setdefault('bean', []).append(g.mesh(f'bean{k}', [bn, st]))
    g = Grow()
    for i in range(7): a = i * 2.4; g.leaf((0, 0, .012), (math.cos(a), math.sin(a), .8), (0, 0, 1), .045, .026, 0, .8, .25, .03, 12, .7, 5, 4)
    K['seedling'] = [g.mesh('seedling', [skin('bean')])]; return K

def clover(at):
    """Long and spindly, oval leaves, deep purple veins (ch 37)."""
    r = random.Random(21); m = skin('clover', through=.42, rough=.36, tint=(1.05, .95, 1.1), bs=.45); st = pm('clover.stem', (.26, .13, .16), .5); g = Grow()
    def tri(p, d, L):
        sd = d.cross(Vector((0, 0, 1))).normalized(); base = Vector((d.x, d.y, 0)).normalized()
        for w, s in ((base * 1.0, 1.08), (base * .16 + sd, 1), (base * .16 - sd, 1)): g.leaf(p, w + Vector((0, 0, r.uniform(-.05, .16))) + Vector((0, -.10, 0)), (0, -.35, 1), L * s * r.uniform(.94, 1.05), L * .70, 0, r.uniform(.35, .75), r.uniform(.14, .30), .012, 9, .62, 12, 8, r.uniform(0, 6), .52)
    #        lean az, lean, height, leaves
    for a, ln, h, n in ((-.6, .24, .47, 7), (2.3, .40, .36, 5), (4.1, .50, .28, 4), (.9, .55, .25, 3), (3.2, .18, .40, 5), (5.3, .62, .19, 3), (1.7, .74, .15, 2), (3.7, .85, .12, 2), (4.8, .30, .31, 3)):
        d = Vector((math.cos(a) * ln, math.sin(a) * ln, 1)).normalized(); p = Vector((math.cos(a) * .008, math.sin(a) * .008, 0)); pts = [p.copy()]; N = 22
        for i in range(N): d = (d + Vector((r.gauss(0, .035), r.gauss(0, .035), .012)) + Vector((-math.cos(a), -math.sin(a), 0)) * .012 * (i > 9)).normalized(); p = p + d * h / N; pts.append(p.copy())
        g.stem(pts, .0021, .0010, 1, 8); tri(pts[-1], (d + Vector((math.cos(a), math.sin(a), 0)) * .8).normalized(), .050 * r.uniform(.9, 1.12))
        for i in range(n):
            q = pts[int(6 + (N - 8) * i / max(1, n))]; b = a + 2.4 * i + 1.1; e = Vector((math.cos(b), math.sin(b), .62)).normalized(); l = r.uniform(.035, .062); c1 = q + e * l * .55; c2 = q + e * l + Vector((0, 0, .006)); g.stem([q, c1, c2], .0011, .0008, 1, 6); tri(c2, e, .046 * r.uniform(.8, 1.12))
    return g.mesh('clover', [m, st], 'hero', at)

def drops(m, scale, strength):
    """Condensation: small round beads standing on a surface."""
    nt = m.node_tree; b = [n for n in nt.nodes if n.type == 'BSDF_GLOSSY'][0]; tc = nt.nodes.new('ShaderNodeTexCoord'); v = nt.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; nt.links.new(tc.outputs['Object'], v.inputs['Vector']); mr = nt.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs['From Min'].default_value = .05; mr.inputs['From Max'].default_value = .42; mr.inputs['To Min'].default_value = 1; mr.inputs['To Max'].default_value = 0; nt.links.new(v.outputs['Distance'], mr.inputs[0]); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = .004; nt.links.new(mr.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    for n in nt.nodes:
        if n.type == 'FRESNEL': nt.links.new(bp.outputs[0], n.inputs['Normal'])
    return m

def night():
    w = bpy.data.worlds.new('night'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; a = np.load(S_ + 'stars.npy').astype(np.float32)[::-1]; h, wd = a.shape[:2]; im = bpy.data.images.new('stars', wd, h, float_buffer=True); px = np.ones((h, wd, 4), np.float32); px[..., :3] = np.roll(a, wd // 4 + 0, 1); im.pixels.foreach_set(px.ravel()); im.pack()
    e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = im; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); r_ = nt.nodes.new('ShaderNodeValToRGB'); q = r_.color_ramp.elements; q[0].position = .0; q[0].color = (.020, .024, .036, 1); q[1].position = .7; q[1].color = (.0042, .0072, .017, 1); nt.links.new(sp.outputs[2], r_.inputs[0]); ad = nt.nodes.new('ShaderNodeVectorMath'); ad.operation = 'ADD'; nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(r_.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.0
    d = Vector((*[c * math.cos(math.radians(MOON_EL)) for c in az(MOON_AZ)], math.sin(math.radians(MOON_EL)))); l = bpy.data.lights.new('moon', 'SUN'); l.energy = .16; l.color = (.74, .84, 1.0); l.angle = math.radians(.53); o = bpy.data.objects.new('moon', l); C['lights'].objects.link(o); o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    mm = emit('moonface', (1.0, .95, .86), 7); mm.cycles.emission_sampling = 'NONE'; ball('moonball', tuple(d * 4000), 4000 * math.tan(math.radians(.30)), mm, 'out', 40)

def build():
    reset(['shell', 'beds', 'crops', 'hero', 'desk', 'out', 'lights', 'hidden', 'furn']); C['hidden'].hide_render = True; night(); r = random.Random(4); R = 20.0
    alu = soften(vary(pm('alu', (.60, .61, .61), .36, .9), (.50, .51, .52), (.68, .69, .69), 3, detail=5), .002); frame = pm('frame', (.66, .67, .66), .38, .35); white = soften(vary(pm('tray', (.70, .71, .69), .42), (.60, .61, .58), (.76, .77, .75), 2.6, detail=6), .003); soil = vary(bump(pm('soil', (.045, .032, .022), .95), 120, 1.0, dist=.008), (.028, .020, .014), (.085, .062, .042), 40, detail=6); blk = pm('blk', (.022, .022, .024), .5); conc = vary(bump(pm('floor', (.20, .195, .185), .55), 60, .3, dist=.002), (.115, .112, .105), (.27, .262, .245), .7, detail=9); led = emit('led', (1.0, .80, .73), 15); arch = emit('arch', (1.0, .62, .32), 17); wood = soften(streaks(pm('crate', (.40, .28, .17), .75), (.30, .20, .12), (.52, .38, .24), 2), .002); hose = pm('hose', (.02, .02, .02), .4)
    b = conc.node_tree.nodes['Principled BSDF']; nz = conc.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 8; tc = conc.node_tree.nodes.new('ShaderNodeTexCoord'); conc.node_tree.links.new(tc.outputs['Object'], nz.inputs[0]); mr = conc.node_tree.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .44; mr.inputs['From Max'].default_value = .60; mr.inputs['To Min'].default_value = .09; mr.inputs['To Max'].default_value = .62; conc.node_tree.links.new(nz.outputs[0], mr.inputs[0]); conc.node_tree.links.new(mr.outputs[0], b.inputs['Roughness'])
    # shell
    P, F, E, rim = geodesic(R, 6); Pn = np.array([tuple(p) for p in P]); clad = drops(film('clad', (.90, .95, .97), milky=.46, rough=.20), 34, .16); Fd = np.array([f for f in F if not (abs(sum(P[i].x for i in f) / 3) < 1.7 and sum(P[i].y for i in f) > 0 and sum(P[i].z for i in f) / 3 < 2.4)]); np_mesh('clad', Pn, Fd, clad, 'shell'); struts('frame', P, E, .050, frame, 'shell', 8)
    used = sorted({i for e in E for i in e}); V = [];
    hub = bpy.data.meshes.new('hub'); import bmesh; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=.105); [setattr(f, 'smooth', True) for f in bm.faces]; bm.to_mesh(hub); hub.materials.append(alu); scatter('hubs', Pn[used], [0] * len(used), [1] * len(used), hub, 'shell')
    cyl('floor', (0, 0), R + .3, -.3, 0, conc, 'shell', 120); lathe('kerb', (0, 0, 0), [(R - .32, 0), (R - .32, .34), (R + .1, .38), (R + .1, 0)], pm('kerb', (.42, .40, .37), .8), 'shell', 120)
    for k in range(5):     # the glowing arches
        a = math.radians(36 + 72 * k); pts = [Vector((math.sin(a) * math.cos(t) * (R - .20), math.cos(a) * math.cos(t) * (R - .20), math.sin(t) * (R - .20))) for t in np.linspace(.03, math.pi / 2 - .075, 48)]; tube('arch', pts, .021, arch, 'shell', 8); tube('archback', [p * 1.0035 for p in pts], .036, alu, 'shell', 8)
    lathe('oculus', (0, 0, 0), [(1.45, R - .30), (1.55, R - .24), (1.45, R - .18), (1.35, R - .24), (1.45, R - .30)], alu, 'shell', 48); tube('oculed', [(math.cos(t) * 1.40, math.sin(t) * 1.40, R - .36) for t in np.linspace(0, math.tau, 60, endpoint=False)], .018, arch, 'shell', 8, close=True)
    duct = pm('duct', (.74, .75, .74), .7)
    for sx in (-1, 1):
        cylp = [(sx * 3.0, y, 4.9) for y in np.linspace(-9.0, 15.0, 40)]; tube('duct', cylp, .29, duct, 'shell', 24); ball('dcap', (sx * 3.0, -9.0, 4.9), .288, duct, 'shell', 28); [tube('dring', [(sx * 3.0 + math.cos(t) * .295, y, 4.9 + math.sin(t) * .295) for t in np.linspace(0, math.tau, 24, endpoint=False)], .012, alu, 'shell', 6, close=True) for y in np.arange(-9, 15.2, 2.4)]
        [tube('dwire', [(sx * 3.0, y, 5.19), (sx * 3.0, y, math.sqrt(max(1, R * R - 9 - y * y)) - .1)], .004, alu, 'shell', 4) for y in np.arange(-8.8, 15.2, 4.8)]
    # floor: poured bays, and a drain down the aisle
    joint = pm('joint', (.03, .03, .03), .8); boxes('joints', [((0, y, .001), (38, .008, .002), 0) for y in np.arange(-16.4, 17, 3.05)] + [((x, 0, .001), (.008, 38, .002), 0) for x in (-1.1, 1.1, -3.0, 3.0)], joint, 'shell'); boxes('drain', [((0, y, .002), (.15, .010, .004), 0) for y in np.arange(-15.2, 17, .032)], alu, 'shell'); boxes('dedge', [((sx * .082, .9, .003), (.014, 32.2, .006), 0) for sx in (-1, 1)], alu, 'shell'); box('dwell', (-.075, -15.2, .0005), (.075, 17, .001), joint, 'shell')
    # beds
    K = crops(); put = {k: [[] for _ in v] for k, v in K.items()}
    def plant(kind, x, y, z, s=1.0): i = r.randrange(len(K[kind])); put[kind][i].append((x, y, z, r.uniform(0, 6.28), s))
    trays = []; soils = []; posts = []; bars = []; lq = []; drips = []; lips = []
    kinds = {-1.62: ('tomato',), 1.62: ('kale', 'lettuce', 'red'), -4.3: ('lettuce', 'kale', 'red'), 4.3: ('bean', 'lettuce', 'kale'), -7.0: ('kale', 'bean', 'lettuce'), 7.0: ('red', 'kale', 'lettuce'), -9.7: ('bean', 'lettuce', 'kale'), 9.7: ('lettuce', 'kale', 'red'), -12.4: ('kale', 'red', 'lettuce'), 12.4: ('bean', 'kale', 'lettuce'), -15.0: ('lettuce', 'kale', 'red'), 15.0: ('kale', 'lettuce', 'red')}
    for x, ks in kinds.items():
        lim = math.sqrt(17.9 ** 2 - x * x) if abs(x) < 17 else 0; y0 = -min(lim, 14.2); n = int((lim - y0 - .3) / 3.05); W = .84
        for b_ in range(n):
            ya, yb = y0 + b_ * 3.05, y0 + b_ * 3.05 + 2.95; ym = (ya + yb) / 2; far = b_ > 5; tom = ks[0] == 'tomato'; tiers = [.42] if tom else [.40, 1.36, 2.32]; sh = 0 if tom else r.choice((0, .10, -.08, .16)); H = 2.95 if tom else 3.22
            for sx in (-1, 1): posts += [((x + sx * (W / 2 + .03), y, H / 2), (.045, .045, H), 0) for y in (ya + .02, yb - .02)]
            posts += [((x, y, H), (W + .10, .045, .045), 0) for y in (ya + .02, yb - .02)] + [((x + sx * (W / 2 + .03), ym, H), (.045, 2.95, .045), 0) for sx in (-1, 1)]
            for t, z in enumerate(tiers):
                z += sh; kind = ks[t % len(ks)]; bare = (not tom) and r.random() < (.36 if b_ > 0 else .0) or (abs(x - 1.62) < .1 and b_ == 1 and t == 0)
                trays.append(((x, ym, z), (W, 2.86, .13), 0)); soils.append(((x, ym, z + .066), (W - .05, 2.81, .012), 0)); lips += [((x + sx * W / 2, ym, z + .075), (.022, 2.88, .035), 0) for sx in (-1, 1)] + [((x, y, z + .075), (W, .022, .035), 0) for y in (ym - 1.43, ym + 1.43)]
                for sx in (-.2, .2): drips.append(((x + sx, ym, z + .088), (.014, 2.8, .014), 0))
                top = 2.88 if tom else z + .84
                for sx in ((0,) if tom else (-.2, .2)):
                    bars.append(((x + sx, ym, top), (.055, 2.8, .032), 0)); on = not (bare and r.random() < .9) and not (abs(x) > 2 and r.random() < .16)
                    if on: zz = top - .0165; lq.append(([(x + sx - .019, ym + 1.38, zz), (x + sx + .019, ym + 1.38, zz), (x + sx + .019, ym - 1.38, zz), (x + sx - .019, ym - 1.38, zz)], (0, 0, 1, 1)))
                zs = z + .07
                if tom:
                    for y in np.arange(ya + .35, yb - .2, .52): plant('tomato', x + r.uniform(-.06, .06), y, zs, r.uniform(.92, 1.06))
                elif bare:
                    for _ in range(r.randrange(0, 7)): plant('seedling', x + r.uniform(-.34, .34), r.uniform(ya + .2, yb - .2), zs + .004, r.uniform(.6, 1.3))
                else:
                    dx, dy = dict(kale=(.30, .33), lettuce=(.25, .26), red=(.25, .26), bean=(.36, .30))[kind]; xs = np.arange(-W / 2 + .13, W / 2 - .06, dx)
                    for u in xs:
                        for y in np.arange(ya + .18, yb - .1, dy):
                            if r.random() < .93: plant(kind, x + u + r.uniform(-.02, .02), y + r.uniform(-.02, .02), zs, r.uniform(.82, 1.12) * (.72 if kind == 'bean' else 1))
    boxes('trays', trays, white, 'beds', .006); boxes('lips', lips, white, 'beds'); boxes('soil', soils, soil, 'beds'); boxes('posts', posts, alu, 'beds'); boxes('drip', drips, hose, 'beds'); boxes('bars', bars, alu, 'beds'); quads('leds', lq, led, 'beds')
    for k, v in put.items():
        for i, a in enumerate(v):
            if a: a = np.array(a); scatter(f'{k}.{i}', a[:, :3], a[:, 3], a[:, 4], K[k][i], 'crops')
    [tube('string', [(-1.62 + r.uniform(-.05, .05), y, .5), (-1.62, y, 2.9)], .0018, white, 'beds', 4) for y in np.arange(-13.85, -4, .52)]
    [tube('main', [(x + .52 * (1 if x > 0 else -1), -14.3, .06), (x + .52 * (1 if x > 0 else -1), 12, .06)], .028, hose, 'beds', 8) for x in kinds if abs(x) < 10]
    # name tags the boys hung on their two vines (they learned to trim here, ch 2)
    for nm, y, z in (('jeff', -13.86, 1.18), ('rob', -13.33, 1.02)):
        x = -1.17; panel('tag', (x, y, z), .125, .045, math.radians(28), print_mat('t.' + nm, f'{S_}tag_{nm}.png', .6), 'beds'); tube('tagline', [(x, y, z + .022), (x - .08, y, z + .12), (-1.45, y, z + .20)], .0012, white, 'beds', 4)
    # crates in the aisle: half the harvest is already on its way
    for x, y, z, a in ((.62, -8.3, .17, .12), (.60, -8.95, .17, -.06), (.63, -8.6, .51, .3), (-.55, -3.2, .17, .1), (.3, 6.0, .17, .5)):
        ca, sa = math.cos(a), math.sin(a)
        for k in range(3):
            for s in (-1, 1): obox('slat', (x - s * sa * -.20, y + s * ca * .20 * -1, z - .11 + k * .11), (.58, .014, .092), a, wood, 'beds', .002); obox('slat', (x + s * ca * .285, y + s * sa * .285, z - .11 + k * .11), (.014, .40, .092), a, wood, 'beds', .002)
        obox('cbase', (x, y, z - .16), (.56, .38, .012), a, wood, 'beds')
    # the way out, left open, with the corridor light still on
    por = pm('portal', (.62, .62, .60), .45); warm = emit('hall', (1.0, .74, .46), 26); cw = vary(pm('hallw', (.62, .59, .54), .6), (.55, .52, .47), (.68, .65, .60), 1.0)
    for sx in (-1, 1): box('jamb', (sx * 1.25 - .16, 17.2, 0), (sx * 1.25 + .16, 20.4, 2.72), por, 'shell', .02); box('hwall', (sx * 1.18 - .04, 17.9, 0), (sx * 1.18 + .04, 34, 2.5), cw, 'shell')
    box('lintel', (-1.41, 17.2, 2.42), (1.41, 20.4, 2.78), por, 'shell', .02); box('hceil', (-1.2, 17.9, 2.42), (1.2, 34, 2.5), cw, 'shell'); box('hfloor', (-1.2, 17.6, .002), (1.2, 34, .012), pm('hfl', (.30, .29, .27), .3), 'shell'); box('hend', (-1.2, 33.9, 0), (1.2, 34, 2.5), cw, 'shell'); quads('hlamps', [([(-.45, y, 2.415), (.45, y, 2.415), (.45, y - .16, 2.415), (-.45, y - .16, 2.415)], (0, 0, 1, 1)) for y in np.arange(19.5, 34, 2.6)], warm, 'shell'); obox('leaf', (-1.62, 16.62, 1.2), (1.12, .07, 2.36), math.radians(68), por, 'shell', .01)
    desk(alu, white, blk, led, wood); corner(alu, white, blk); outside(P, E)

def desk(alu, white, blk, led, wood):
    x0, y0 = DESK; zt = .755; top = soften(vary(bump(pm('desktop', (.33, .335, .33), .38, .5), 45, .15, dist=.001), (.26, .265, .26), (.42, .425, .415), 3.0, detail=7), .002); paper = pm('page', (.78, .73, .62), .9); leather = soften(vary(bump(pm('leather', (.16, .085, .05), .55), 180, .35, dist=.001), (.10, .052, .03), (.24, .14, .085), 14, detail=6), .002); terra = soften(vary(bump(pm('terra', (.50, .25, .15), .85), 160, .4, dist=.0012), (.40, .19, .11), (.62, .38, .27), 12, detail=7), .0015); soil = bpy.data.materials['soil']; foil = pm('foil', (.70, .70, .68), .28, .85); fab = bump(pm('fabric', (.075, .095, .115), .95), 420, .6, dist=.001)
    obox('top', (x0, y0, zt - .015), (1.56, .50, .03), 0, top, 'desk', .003); obox('rim', (x0, y0 + .245, zt + .012), (1.56, .010, .024), 0, alu, 'desk', .001)
    for sx in (-1, 1):
        for sy in (-1, 1): obox('leg', (x0 + sx * .755, y0 + sy * .225, (zt - .03) / 2), (.035, .035, zt - .03), 0, alu, 'desk', .002)
        tube('gant', [(x0 + sx * .755, y0 + .225, zt), (x0 + sx * .755, y0 + .225, 2.12), (x0 + sx * .755, y0 + .10, 2.20)], .011, alu, 'desk', 12)
    obox('bar', (x0, y0 + .10, 2.20), (1.56, .055, .022), 0, alu, 'desk', .002); m = emit('deskled', (1.0, .80, .60), 125); quads('dled', [([(x0 - .74, y0 + .115, 2.188), (x0 + .74, y0 + .115, 2.188), (x0 + .74, y0 + .087, 2.188), (x0 - .74, y0 + .087, 2.188)], (0, 0, 1, 1))], m, 'desk')
    # drawer, a little open, with the last ration pouch in it
    obox('case', (x0 + .50, y0 + .03, zt - .10), (.44, .42, .14), 0, white, 'desk', .003)
    dy = y0 - .26; obox('dfront', (x0 + .50, dy - .02, zt - .10), (.44, .016, .13), 0, white, 'desk', .002); obox('dbase', (x0 + .50, dy + .11, zt - .155), (.40, .26, .006), 0, white, 'desk'); [obox('dside', (x0 + .50 + s * .20, dy + .11, zt - .115), (.006, .26, .085), 0, white, 'desk') for s in (-1, 1)]; obox('pull', (x0 + .50, dy - .036, zt - .075), (.14, .018, .008), 0, alu, 'desk', .002)
    obox('pouch', (x0 + .47, dy + .05, zt - .138), (.17, .10, .018), .16, foil, 'desk', .008); obox('pouch2', (x0 + .55, dy + .09, zt - .122), (.16, .085, .014), -.3, foil, 'desk', .006)
    # screen, readings still scrolling
    sc = Vector((x0 + .42, y0 + .10, zt + .215)); rz = -.36; ex = Vector((math.cos(rz), math.sin(rz), 0)); panel('screen', tuple(sc), .54, .31, rz, emit_image('screenm', f'{S_}screen.png', 1.25), 'desk', tilt=84); n_ = Vector((math.sin(rz), -math.cos(rz), 0)); lean = math.radians(6); up = Vector((0, 0, math.cos(lean))) - n_ * math.sin(lean); nn = (n_ * math.cos(lean) + Vector((0, 0, math.sin(lean)))); v = [sc + ex * u * .277 + up * w * .162 - nn * t for t in (.004, .016) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; obj_from('sback', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], blk, 'desk')
    tube('sstem', [tuple(sc - n_ * .035 + Vector((0, 0, -.02))), tuple(sc - n_ * .055 + Vector((0, 0, -.13))), tuple(sc - n_ * .05 + Vector((0, 0, -.21)))], .012, alu, 'desk', 12); f = sc - n_ * .04; cyl('sfoot', (f.x, f.y), .085, zt, zt + .010, alu, 'desk', 48, .003)
    # the clover, and the notebook whose lining carried its seed (ch 37)
    px, py = x0 - .20, y0 + .015; lathe('pot', (px, py, zt), [(.001, .004), (.036, .004), (.037, 0), (.041, .004), (.054, .078), (.059, .079), (.060, .097), (.055, .098), (.052, .084), (.001, .084)], terra, 'hero', 72); lathe('saucer', (px, py, zt), [(.001, .002), (.055, .002), (.064, .010), (.066, .009), (.056, 0), (.001, 0)], terra, 'hero', 64); cyl('potsoil', (px, py), .0525, zt + .083, zt + .086, soil, 'hero', 48); clover((px, py, zt + .086))
    nx, ny, na = x0 - .50, y0 - .035, .22; obox('ncover', (nx, ny, zt + .003), (.150, .212, .003), na, leather, 'desk', .001); obox('npages', (nx + .002, ny, zt + .012), (.142, .204, .016), na, paper, 'desk', .001); obox('ncover2', (nx, ny, zt + .0215), (.150, .212, .003), na, leather, 'desk', .001); ca, sa = math.cos(na), math.sin(na); obox('nband', (nx + ca * .052, ny + sa * .052, zt + .0236), (.006, .2135, .0012), na, blk, 'desk'); tube('pencil', [(nx - .11, ny - .10, zt + .004), (nx - .06, ny + .07, zt + .004)], .0035, pm('pencil', (.62, .40, .10), .5), 'desk', 6)
    # pruning snips, a spray bottle, seed envelopes
    for s in (-1, 1): tube('snip', [(x0 + .03 + s * .016, y0 - .16, zt + .008), (x0 + .03 + s * .010, y0 - .10, zt + .008), (x0 + .03, y0 - .065, zt + .008), (x0 + .03 - s * .006, y0 - .015, zt + .008)], .0042, blk if s > 0 else alu, 'desk', 8)
    bx, by = x0 - .66, y0 + .13; lathe('spray', (bx, by, zt), [(.001, 0), (.036, .001), (.038, .008), (.038, .12), (.030, .15), (.014, .165), (.014, .178)], film('bottle', (.86, .93, .92), milky=.35, rough=.12), 'desk', 40); obox('nozzle', (bx, by - .012, zt + .20), (.022, .062, .030), 0, white, 'desk', .005); tube('trig', [(bx, by - .02, zt + .19), (bx, by - .032, zt + .158)], .004, white, 'desk', 8)
    # her chair, pushed back; her jacket over it
    cx, cy = x0 + .78, y0 - 1.05; cyl('cseat', (cx, cy), .21, .44, .49, fab, 'desk', 48, .02); cyl('cpost', (cx, cy), .025, .08, .44, alu, 'desk', 20)
    for k in range(5): a = k * math.tau / 5; tube('cfoot', [(cx, cy, .10), (cx + math.cos(a) * .27, cy + math.sin(a) * .27, .06)], .014, alu, 'desk', 8); ball('castor', (cx + math.cos(a) * .27, cy + math.sin(a) * .27, .03), .028, blk, 'desk', 14)
    tube('cback', [(cx + .14, cy - .13, .47), (cx + .20, cy - .19, .66), (cx + .20, cy - .19, .78)], .012, alu, 'desk', 10); obox('cpad', (cx + .19, cy - .18, .86), (.36, .05, .24), math.radians(47), fab, 'desk', .025)

def corner(alu, white, blk):
    # what stands along the wall behind her: nutrient tanks and pumps, stacked empty trays, a hose, buckets
    r = random.Random(8); tank = soften(vary(pm('tank', (.70, .72, .70), .35), (.60, .62, .60), (.78, .79, .77), 2, detail=6), .003); green = pm('liq', (.10, .22, .12), .4); blue = pm('blue', (.10, .19, .28), .5); hose = bpy.data.materials['hose']; yel = pm('yel', (.62, .42, .06), .45); ok = emit('ok', (.3, 1, .45), 5)
    for i, (x, y) in enumerate(((3.55, -17.55), (4.75, -17.15), (5.95, -16.55))):
        lathe('tank', (x, y, 0), [(.001, .02), (.50, .02), (.52, .06), (.52, 1.32), (.48, 1.42), (.20, 1.52), (.20, 1.58), (.001, 1.58)], tank, 'desk', 56); [lathe('hoop', (x, y, z), [(.519, 0), (.532, .01), (.532, .05), (.519, .06)], alu, 'desk', 56) for z in (.30, 1.05)]; a = math.atan2(-17.98 - y, -x); obox('gauge', (x + math.cos(a) * .525, y + math.sin(a) * .525, .72), (.012, .05, .72), a, green if i < 2 else blk, 'desk')
        tube('tpipe', [(x, y, 1.55), (x, y, 1.75), (x - .2, y + .75, 1.75), (x - .2, y + .75, .06), (x - .2, -14.95 + .09 * i, .06), ((2.14, 4.82, 7.52)[i], -14.95 + .09 * i, .06), ((2.14, 4.82, 7.52)[i], -14.2, .06)], .024, white, 'desk', 10); obox('pump', (x - .42, y + .55, .14), (.36, .20, .24), a, blue, 'desk', .02); obox('plamp', (x - .42 + math.cos(a) * .19, y + .55 + math.sin(a) * .19, .20), (.008, .014, .014), a, ok, 'desk')
    for k in range(9): obox('stack', (-3.35 + r.uniform(-.012, .012), -17.35 + r.uniform(-.012, .012), .07 + k * .075), (1.30, .62, .055), .20 + r.uniform(-.015, .015), white, 'desk', .008)
    for k in range(5): obox('stack', (-4.75 + r.uniform(-.012, .012), -16.65 + r.uniform(-.012, .012), .07 + k * .075), (1.30, .62, .055), .42 + r.uniform(-.015, .015), white, 'desk', .008)
    for x, y, m in ((-2.25, -18.35, yel), (-1.90, -18.60, blue)): lathe('bucket', (x, y, 0), [(.001, .004), (.115, .004), (.145, .27), (.152, .27), (.152, .285), (.140, .285), (.110, .012), (.001, .012)], m, 'desk', 48)
    tube('coil', [(-1.55 + math.cos(t) * (.20 + .010 * math.sin(3 * t)), -18.35 + math.sin(t) * (.20 + .012 * math.cos(2 * t)), .016 + .0045 * t) for t in np.linspace(0, math.tau * 5, 220)], .0125, yel, 'desk', 8)
    # a rail on the wall with her spare jacket hooks and hand tools
    a1, a2 = math.radians(150), math.radians(166); tube('wrail', [(math.sin(a) * 19.25, math.cos(a) * 19.25, 1.50) for a in np.linspace(a1, a2, 12)], .014, alu, 'desk', 10)
    for a, L in ((152, .55), (155, .48), (158, .62)): t = math.radians(a); x, y = math.sin(t) * 19.2, math.cos(t) * 19.2; tube('tool', [(x, y, 1.50), (x, y, 1.50 - L)], .012, pm('haft', (.45, .31, .17), .6), 'desk', 8); obox('blade', (x, y, 1.50 - L - .06), (.085, .012, .15), -t, alu, 'desk', .003)

def outside(P, E):
    sand = vary(bump(pm('sand', (.26, .20, .145), .95), 3, .6, dist=.1), (.20, .15, .105), (.33, .26, .19), .3, detail=8); cyl('desert', (0, 0), 3000, -.9, -.45, sand, 'out', 64)
    glow = film('glowclad', (.9, .92, .92), milky=.55, rough=.3); gl = emit('glow', (1.0, .74, .62), 1.1); fr = pm('fr2', (.5, .5, .5), .5); Pn = np.array([tuple(p) for p in P])
    for x, y in ((52, 66), (-58, 40)):
        for o in (struts('f2', P, E, .07, fr, 'out', 5),): o.location = (x, y, -.4)
        for k in range(-5, 6): L = math.sqrt(17 ** 2 - (k * 3.1) ** 2); box('g', (x + k * 3.1 - .5, y - L, .8), (x + k * 3.1 + .5, y + L, .84), gl, 'out')
    dk = pm('bldg', (.22, .21, .20), .9); box('main', (-70, -8, -.5), (-34, -60, 7.1), dk, 'out'); box('shaft', (-54, -30, 7), (-50.6, -26.6, 22), dk, 'out'); cyl('deck', (-52.3, -28.3), 4.4, 22, 25, dk, 'out', 8); w = emit('win', (1.0, .70, .38), 9); red = emit('beacon', (1.0, .10, .05), 60); r = random.Random(3)
    boxes('wins', [((-33.95, -12 - 5 * i, 4.6), (.06, 1.5, .55), 0) for i in range(10) if r.random() < .6], w, 'out'); boxes('wins2', [((-66 + 5 * i, -7.95, 4.6), (1.5, .06, .55), 0) for i in range(7) if r.random() < .6], w, 'out'); ball('beacon', (-52.3, -28.3, 26.2), .28, red, 'out', 12); boxes('yard', [((x, y, 6.2), (.5, .3, .1), 0) for x, y in ((-24, -36), (6, -48), (34, -40), (52, -12))], emit('yardl', (1.0, .80, .55), 70), 'out'); [cyl('ypole', (x, y), .06, -.5, 6.2, dk, 'out', 8) for x, y in ((-24, -36), (6, -48), (34, -40), (52, -12))]
    rr = random.Random(12); g = Grow()
    for i in range(60): a = rr.uniform(0, 6.28); g.leaf((rr.uniform(-.1, .1), rr.uniform(-.1, .1), .0), (math.cos(a) * .7, math.sin(a) * .7, 1), (0, 0, 1), rr.uniform(.5, 1.1), .05, 0, .5, .1, 0, 1, .5, 5, 2)
    sh = g.mesh('scrub', [pm('scrubn', (.12, .12, .07), .9)]); q = [(math.cos(t) * d, math.sin(t) * d) for t, d in ((rr.uniform(0, 6.28), 24 + 60 * rr.random() ** 1.3) for _ in range(420))]; scatter('scrub', [(x, y, -.46) for x, y in q], [rr.uniform(0, 6) for _ in q], [rr.uniform(.5, 1.3) for _ in q], sh, 'out')

if __name__ == '__main__':
    import time; t = time.time(); build(); print('built', round(time.time() - t, 1)); bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/out/dome.blend', compress=False)
