"""SP: sparrows, "small social birds known to build communities wherever they go" (prologue), going up over the desert at sunset. Real terrain and sky from the tower scene, seen away from the domes."""
from craft import *; from bpy_extras.object_utils import world_to_camera_view as w2c; import json
shot, args = sys.argv[1], sys.argv[2:]; bpy.ops.wm.open_mainfile(filepath=f'{W}/out/tower_film.blend'); s = bpy.context.scene; r = random.Random(12)
for c in ('birds', 'craft'): q = bpy.data.collections.new(c); s.collection.children.link(q); C[c] = q
for c in bpy.data.collections: C.setdefault(c.name, c)
stage(float(os.environ.get('EV', '-.30')), 110, .015, .5); n = 40; PX, PY = [float(v) for v in os.environ.get('AT', '-420,330').split(',')]; dg = bpy.context.evaluated_depsgraph_get(); AZ = Vector((-.870, .492, 0)).normalized()
def gz(x, y): ok, p, *_ = s.ray_cast(dg, Vector((x, y, 400)), Vector((0, 0, -1))); return p.z if ok else 0.0
Z0 = gz(PX, PY); print('ground', round(Z0, 2)); fw = AZ; rt = Vector((fw.y, -fw.x, 0)); loc = lambda a, b, c: Vector((PX, PY, Z0)) + rt * a + fw * b + Vector((0, 0, c))
# one bird, 15 cm, nose at +x: a smooth body, short bill, notched tail; each wing its own piece, so it beats and blurs as wings do
def plumage(name, col, thru=0.0):
    m = pm(name, col, .72); nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexNoise'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (60, 260, 120); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], wv.inputs[0]); wv.inputs['Detail'].default_value = 4; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(wv.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*[c * .35 for c in col], 1); mx.inputs[7].default_value = (*[c * 1.5 for c in col], 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    if thru: out = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(mx.outputs[2], tl.inputs[0]); ms = nt.nodes.new('ShaderNodeMixShader'); ms.inputs[0].default_value = thru; nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tl.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs['Surface'])
    return m
pl, wg = plumage('plum', (.16, .095, .050)), plumage('wingm', (.24, .135, .065), .45); bill = pm('bill', (.06, .05, .045), .5)
body = loft('bd', [(.066, .003, -.004, .004, .9), (.060, .011, -.010, .012, .95), (.047, .0165, -.015, .0175, 1.0), (.030, .0185, -.021, .0165, 1.0), (.005, .0215, -.026, .0145, 1.0), (-.022, .0185, -.021, .0125, 1.0), (-.045, .0105, -.010, .0095, 1.0), (-.058, .005, -.002, .006, 1.0)], pl, 'birds', 26, 18)[0]; bm = body.data; bpy.data.objects.remove(body)
def tail(): V = [(-.045, y * .3, .004) for y in (-.016, -.008, 0, .008, .016)] + [(-.108 - .006 * abs(y) / .024, y, .002) for y in (-.024, -.012, 0, .012, .024)]; V[7] = (-.100, 0, .002); return np_mesh('tl', np.array(V), np.array([(i, i + 1, i + 6, i + 5) for i in range(4)]), wg, 'birds')
o = tail(); tm = o.data; bpy.data.objects.remove(o); o = lathe('bl', (0, 0, 0), [(.0042, 0), (.0028, .006), (.0003, .0125)], bill, 'birds', 10); lm = o.data; bpy.data.objects.remove(o)
def wing(sd):
    V, F_ = [], []; NS, NC = 14, 7
    for i in range(NS):
        u = i / (NS - 1); y = .012 + .108 * u; lead = .030 + .010 * math.sin(u * 2.2) - .050 * max(0, u - .55) ** 1.2 * 1.9; ch = .062 * (1 - .10 * u) * (1 - max(0, u - .62) ** 1.7 * 3.6); ch = max(ch, .006); ser = .006 * (i % 2) * (u > .45)
        for j in range(NC): v = j / (NC - 1); V.append((lead - v * (ch - (ser if j == NC - 1 else 0)), sd * y, .006 * math.sin(math.pi * min(1, v * 1.25)) * (1 - .5 * u) + .004 * u))
    for i in range(NS - 1): F_ += [(i * NC + j, i * NC + j + 1, i * NC + NC + j + 1, i * NC + NC + j) for j in range(NC - 1)]
    o = np_mesh('wg', np.array(V), np.array(F_), wg, 'birds', smooth=True); me = o.data; bpy.data.objects.remove(o); return me
WM = [wing(1), wing(-1)]
def bird(path, phase, rate, size):
    """path(f) -> place; it banks into its turns and beats, with short pauses"""
    e = bpy.data.objects.new('b', None); C['birds'].objects.link(e); e.rotation_mode = 'XYZ'; e.scale = (size,) * 3; kids = [bpy.data.objects.new('bd', bm), bpy.data.objects.new('tl', tm), bpy.data.objects.new('bl', lm)]; kids[2].location = (.062, 0, 0); kids[2].rotation_euler = (0, math.radians(97), 0); ws = [bpy.data.objects.new('w', q) for q in WM]
    for k in kids + ws: C['birds'].objects.link(k); k.parent = e
    for f in range(-1, n + 1):
        p, q = path(f), path(f + .6); d = (q - p); h = math.atan2(d.y, d.x); p2 = path(f + 2.6) - path(f + 2); turn = (math.atan2(p2.y, p2.x) - h + math.pi) % math.tau - math.pi; e.location = p; e.rotation_euler = (max(-1.1, min(1.1, -turn * 2.2)), -math.atan2(d.z, math.hypot(d.x, d.y)) * .8, h); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
        a = math.sin(phase + f * rate); a = (.78 * a + .10) * (1 if math.sin(phase * 3 + f * .11) > -.72 else .15); [(setattr(w, 'rotation_euler', (g * a, 0, g * (.10 - .16 * abs(a)))), w.keyframe_insert('rotation_euler', frame=f)) for w, g in zip(ws, (1, -1))]
    [lin(q) for q in [e] + ws]
def stream(a, b, c, ph, sp):
    """the flock comes up out of the scrub on the right, folds once over the camera's view and pours toward the sun"""
    def p(f): t = f / 24 * sp + ph; u = t; return loc(a + 5.0 * math.cos(u * 1.05 + b * .05) + 1.2 * math.sin(u * 2.3 + c), b + 5.2 * u + 1.6 * math.sin(u * 1.4 + a * .3), c + 2.4 * math.sin(u * .9 + a * .12 + .6) + 1.1 * u + .35 * math.sin(u * 3.1 + b))
    return p
NB = int(os.environ.get('NB', '620'))
for i in range(NB):
    near = i < NB * .20; b = r.uniform(3.2, 13) if near else r.uniform(14, 95) ** 1.0; a = r.gauss(1.2, 2.8 if near else 4 + b * .22); c = max(.8, r.gauss(2.9 + b * .060, .9 + b * .055)); bird(stream(a, b, c, r.uniform(-.9, .9), r.uniform(.85, 1.2)), r.uniform(0, 6.28), r.uniform(2.1, 2.8), r.uniform(.92, 1.15) * (1.35 if near else 1.75))
# near scrub and grass against the light
from bus import bush, tuft
def spread(me, cnt, a0, a1, b0, b1, s0, s1, nm):
    P = []
    for _ in range(cnt): p = loc(r.uniform(a0, a1), r.uniform(b0, b1), 0); P.append((p.x, p.y, gz(p.x, p.y) - .03))
    scatter(nm, P, [r.uniform(0, 6.28) for _ in P], [r.uniform(s0, s1) for _ in P], me, 'birds')
for i in range(5): me = bush(i, 1.0, 80, 36); spread(me, 5, -9, 9, 4.5, 13, .45, .95, 'bn'); spread(me, 60, -60, 60, 13, 120, .7, 1.5, 'bf')
for i in range(3): spread(tuft(i), 130, -10, 10, 3, 22, .7, 1.6, 'tn')
fly(n, lambda t, f: dict(pos=tuple(loc(mix(-.5, .5, ease(t)), 0, mix(2.6, 3.0, ease(t)))), to=tuple(loc(mix(.6, 1.4, t), 40, mix(9.4, 11.4, ease(t)))), roll=mix(-1.5, 1.0, t)), lens=30)
SD = [l for l in bpy.data.worlds[0].node_tree.nodes if l.type == 'TEX_SKY']; w = s.world.node_tree; sk = [q for q in w.nodes if q.type == 'TEX_SKY'][0]; el, az = sk.sun_elevation, sk.sun_rotation; sun = Vector((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))); pos = []
for f in range(n): s.frame_set(f); c = w2c(s, s.camera, s.camera.matrix_world.translation + sun * 1000); pos.append([round(c.x * 1920, 1), round((1 - c.y) * 800, 1)])
json.dump(pos, open(f'{W}/film/sun_{shot}.json', 'w')); print('sun on screen', pos[0], pos[-1])
roll_film(shot, n, args)
