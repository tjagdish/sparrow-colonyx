"""S23, the last shot: every lamp is out, the moon finds the survivor's clover, and it opens. The bloom is modelled on wood sorrel (Oxalis), the real
   plant nearest to the one in the book: five broad petals, furled in the bud like an umbrella, lilac with a pale throat and dark veins."""
from kit import *
from PIL import Image; from scipy.ndimage import gaussian_filter
args = sys.argv[2:]; R = np.random.default_rng(12)
def petal_art():
    N = 1024; v = (np.arange(N) / (N - 1) * 2 - 1)[None]; u = 1 - (np.arange(N) / (N - 1))[:, None]; wob = lambda s, a: gaussian_filter(R.standard_normal((N, N)), s) * s * 3.5 * a      # row 0 is the tip
    lo, mid, tip = (np.array(c) for c in ((.70, .78, .40), (.93, .88, .95), (.70, .47, .84))); k1 = np.clip((u - .08) / .20, 0, 1) ** .8; k2 = np.clip((u - .22) / .62, 0, 1) ** .9; k2 = np.clip(k2 + .22 * np.abs(v) ** 2 * u, 0, 1); a = lo + (mid - lo) * k1[..., None] + (tip - mid) * k2[..., None]
    a = np.broadcast_to(a, (N, N, 3)) * (1 + .05 * wob(40, 1) + .03 * wob(6, 1))[..., None]; w = v + .016 * wob(60, 1) + .004 * wob(14, 1); V = np.zeros((N, N))
    for c in np.linspace(-.92, .92, 13):
        s = .0085 * (1 - .55 * u); V = np.maximum(V, np.exp(-((w - c) / s) ** 2) * (1 - .55 * u))
        for sgn in (-1, 1): st = .30 + .22 * ((c * 7.3) % 1) + .06 * sgn; q = np.clip((u - st) / (1 - st), 0, 1); V = np.maximum(V, np.exp(-((w - c - sgn * .062 * q ** .7) / (.0050)) ** 2) * (q > 0) * .55 * (1 - .6 * q))
        for j in range(5): st = .25 + .14 * j + .03 * ((c * 11 + j) % 1); q = np.clip((u - st) / .10, 0, 1.4); V = np.maximum(V, np.exp(-((w - c - .115 * q) / .0035) ** 2) * (q > 0) * (q < 1.3) * .28)
    V = V * np.clip((u - .03) / .10, 0, 1); a = a * (1 - V[..., None] * (1 - np.array([.60, .34, .74]))); g = np.clip(a, 0, 1)
    h = .5 - .5 * V + .06 * gaussian_filter(R.standard_normal((N, N)), 1.3) * 3; Image.fromarray((g * 255).astype(np.uint8)).save(f'{W}/site/petal.png'); Image.fromarray((np.clip(h, 0, 1) * 255).astype(np.uint8)).save(f'{W}/site/petal_h.png')
petal_art()
bpy.ops.wm.open_mainfile(filepath=f'{W}/out/dome.blend'); n = 192; stage(1.0, 120, .012); M_ = bpy.data.materials; C['hero'] = bpy.data.collections.get('hero') or bpy.context.scene.collection
for k in ('led', 'arch', 'hall', 'deskled'): glow(M_[k], [(-1, 0)])
for m in M_:
    if m.name.startswith('screenm') or m.name in ('ok', 'win', 'yardl', 'beacon'):
        for q in m.node_tree.nodes:
            for s_ in ('Strength', 'Emission Strength'):
                if s_ in q.inputs: q.inputs[s_].default_value = 0
L_, W_ = .0235, .0205; TIP = Vector((-.147, -17.245, 1.312)); AX = Vector((.05, -.80, .62)).normalized(); Q0 = Vector((0, 0, 1)).rotation_difference(AX); NU, NV = 44, 30
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def petal(i, t, u, v):
    """Where the point (u along, v across) of petal i is when it is t open, in the flower's own frame."""
    g = np.linspace(0, 1, 121); s = float(sm(t)); a0, a1 = np.radians(1.5 + 17 * s), np.radians(-3 + 74 * s); ang = a0 + (a1 - a0) * sm(g ** .85) + np.radians(20) * s * g ** 7; dl = L_ / 120
    rr = .0008 + np.concatenate([[0], np.cumsum(np.sin((ang[1:] + ang[:-1]) / 2)) * dl]); zz = np.concatenate([[0], np.cumsum(np.cos((ang[1:] + ang[:-1]) / 2)) * dl]); v = np.asarray(v, float); u = np.asarray(u, float)
    uu = np.clip(u - (.034 * np.exp(-(v / .26) ** 2) - .030 * v * v) * u ** 9, 0, 1); r, z, an = np.interp(uu, g, rr), np.interp(uu, g, zz), np.interp(uu, g, ang)
    wd = np.where(u < .66, .15 + .85 * np.sin(np.pi / 2 * np.clip(u / .66, 0, 1)) ** 1.55, np.sqrt(np.clip(1 - ((u - .66) / .345) ** 2, 0, 1)) ** .92) * W_ / 2
    kc = 1 / (np.maximum(r, 0) + .0017 + .0010 * np.sin(np.pi * np.clip(u, 0, 1))); k = kc * (1 - s) + (1 / .030) * s * (1 - .35 * u); al = np.clip(v * wd * k, -2.9, 2.9); lat = np.sin(al) / k; inn = (1 - np.cos(al)) / k; r = r * 1.0 + (1 - s) * (.0014 + .0010 * np.sin(np.pi * np.clip(u, 0, 1)))
    off = .00042 * v * (1 - .45 * s) + .00005 * i + s * (.00080 * u ** 2 * np.abs(v) ** 1.3 * np.sin(6.5 * v + 2.1 * i + 3.5 * u) + .00035 * u * np.sin(3.1 * v + 1.7 * i)); ph = math.tau * i / 5 + 1.9 * (1 - s) * u ** 1.2
    cr, sr = np.cos(ph), np.sin(ph); nx, nz_ = np.cos(an), -np.sin(an); a_ = r + (off - inn) * nx; b_ = z + (off - inn) * nz_; return np.stack([a_ * cr - lat * sr, a_ * sr + lat * cr, b_], -1)
T_OPEN = lambda f, i: ease((f - 66 - 3.2 * i) / 92) * (.97 + .03 * math.sin(i * 2.3))
pet = pm('petal', (.7, .5, .84), .46, Sheen_Weight=.35, Sheen_Roughness=.4); nt = pet.node_tree; b = nt.nodes['Principled BSDF']; out = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{W}/site/petal.png'); th = nt.nodes.new('ShaderNodeTexImage'); th.image = bpy.data.images.load(f'{W}/site/petal_h.png'); th.image.colorspace_settings.name = 'Non-Color'
bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .00016; nt.links.new(th.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); nt.links.new(ti.outputs[0], b.inputs['Base Color']); tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(ti.outputs[0], tl.inputs[0]); nt.links.new(bp.outputs[0], tl.inputs['Normal']); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .46; nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(tl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
U = np.sin(np.linspace(0, 1, NU + 1) * np.pi / 2) ** 1.0; V = np.linspace(-1, 1, NV + 1); UU, VV = np.meshgrid(U, V, indexing='ij'); ix = np.arange((NU + 1) * (NV + 1)).reshape(NU + 1, NV + 1); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); KT = (0, .12, .24, .36, .48, .60, .72, .86, 1.0)
def seat(o): o.location = TIP; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Q0; return o
for i in range(5):
    P = [petal(i, k, UU, VV).reshape(-1, 3).astype(np.float32) for k in KT]; o = seat(np_mesh(f'petal{i}', P[0], F, pet, 'hero', uv=np.stack([VV.ravel() * .5 + .5, UU.ravel()], 1), smooth=True)); o.shape_key_add(name='shut'); ks = []
    for j in range(1, len(KT)): q = o.shape_key_add(name=f'k{j}'); q.data.foreach_set('co', P[j].ravel()); ks.append(q)
    for f in range(-1, n + 1):
        t = T_OPEN(f, i)
        for j, q in enumerate(ks): j1 = j + 1; val = (t - KT[j1 - 1]) / (KT[j1] - KT[j1 - 1]) if KT[j1 - 1] <= t <= KT[j1] else ((KT[j1 + 1] - t) / (KT[j1 + 1] - KT[j1]) if j1 + 1 < len(KT) and KT[j1] < t < KT[j1 + 1] else 0.0); q.value = val; q.keyframe_insert('value', frame=f)
    lin(o.data.shape_keys)
fil = pm('fil', (.82, .88, .66), .5); ant = pm('ant', (.90, .74, .30), .75); sg = pm('stig', (.52, .70, .30), .5); core = seat(bpy.data.objects.new('core', None)); C['hero'].objects.link(core)
for i in range(10):
    long_ = i % 2 == 0; a = math.tau * i / 10 + .2; sp = math.radians(11 if long_ else 19); ln = .0108 if long_ else .0074; e = Vector((math.cos(a) * math.sin(sp), math.sin(a) * math.sin(sp), math.cos(sp))); p1 = e * ln; q = tube(f'fil{i}', [Vector((math.cos(a) * .0006, math.sin(a) * .0006, 0)), p1 * .5 + Vector((0, 0, .0006)), p1], .00013, fil, 'hero', 8); q.parent = core; w = ball(f'ant{i}', (0, 0, 0), .00052, ant, 'hero', 16, 1.7); w.parent = core; w.location = p1; w.rotation_euler = (R.uniform(-.7, .7), R.uniform(-.7, .7), R.uniform(0, 3))
for i in range(5): a = math.tau * i / 5; q = tube(f'sty{i}', [Vector((0, 0, 0)), Vector((math.cos(a) * .0007, math.sin(a) * .0007, .0088))], .00014, sg, 'hero', 6); q.parent = core; w = ball(f'stg{i}', (0, 0, 0), .00030, sg, 'hero', 10); w.parent = core; w.location = (math.cos(a) * .0007, math.sin(a) * .0007, .0089)
for f in range(-1, n + 1, 3): g = mix(.72, 1, T_OPEN(f, 2)); core.scale = (g * g, g * g, g); core.keyframe_insert('scale', frame=f)
sep = pm('sepal', (.22, .30, .12), .5); nt = sep.node_tree; tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (.40, .52, .16, 1); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .3; o_ = [q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'][0]; nt.links.new(nt.nodes['Principled BSDF'].outputs[0], mx.inputs[1]); nt.links.new(tl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o_.inputs['Surface'])
for i in range(5):
    us, vs = np.meshgrid(np.linspace(0, 1, 14), np.linspace(-1, 1, 9), indexing='ij'); wd = .0016 * np.sin(np.pi * np.clip(us * .80 + .20, 0, 1)) ** .8; r = .0010 + .0021 * np.sin(us * 2.2); al = np.clip(vs * wd / np.maximum(r, .001), -1.2, 1.2); ph = math.tau * (i + .5) / 5 + al; ii = np.arange(14 * 9).reshape(14, 9); seat(np_mesh(f'sepal{i}', np.stack([r * np.cos(ph), r * np.sin(ph), us * .0078 - .0006], -1).reshape(-1, 3), np.stack([ii[:-1, :-1], ii[:-1, 1:], ii[1:, 1:], ii[1:, :-1]], -1).reshape(-1, 4), sep, 'hero', smooth=True)).modifiers.new('t', 'SOLIDIFY').thickness = .00022
stem = vary(pm('fstem', (.30, .15, .17), .42, Subsurface_Weight=.2), (.26, .11, .14), (.34, .27, .15), 260, detail=3); p0, p1, p2, p3 = Vector((-.118, -17.196, 1.155)), Vector((-.124, -17.190, 1.245)), TIP - AX * .030 + Vector((0, .004, .006)), TIP - AX * .0004; bz = lambda t: p0 * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3; tube('fstem', [bz(k / 47) for k in range(48)], .00088, stem, 'hero', 20)
HV = []; HF = []
for _ in range(1500):                                         # the down on the stem, which is what the moon catches first
    t = R.uniform(.25, .995); c = bz(t); d = (bz(min(1, t + .01)) - bz(t - .01)).normalized(); a = d.orthogonal().normalized(); a.rotate(Matrix.Rotation(R.uniform(0, 6.28), 3, d)); s = d.cross(a) * .000016; l = R.uniform(.0004, .0011); k = len(HV); q = c + a * .00086; e = q + a * l + d * l * R.uniform(-.2, .5); HV += [q - s, q + s, e]; HF.append((k, k + 1, k + 2))
np_mesh('down', np.array([tuple(v) for v in HV]), np.array(HF), pm('down', (.85, .84, .86), .5), 'hero')
dew = glass('dew', (1, 1, 1), 1.33)
for k, (i, u, v, r_) in enumerate(((0, .80, -.35, .00062), (0, .62, .42, .00040), (1, .86, .20, .00052), (2, .74, -.10, .00070), (2, .90, .45, .00036), (3, .70, .30, .00046), (4, .83, -.42, .00058), (4, .58, .10, .00034), (1, .55, -.5, .00036), (3, .88, -.28, .00042))):
    o = ball(f'dew{k}', (0, 0, 0), r_, dew, 'hero', 28, .72)
    for f in range(-1, n + 1, 2):
        t = T_OPEN(f, i); c, cu, cv = petal(i, t, u, v), petal(i, t, u + .02, v), petal(i, t, u, v + .03); nn = np.cross(cv - c, cu - c); nn = nn / np.linalg.norm(nn); nn = nn * (-1 if nn[2] < 0 and t > .5 else 1); N_ = Q0 @ Vector(nn); o.location = TIP + Q0 @ Vector(c) + N_ * r_ * .45; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(N_); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_quaternion', frame=f)
    lin(o)
for k in range(30):                                           # wet racks far behind, each drop a small moon out of focus
    z = R.uniform(.7, 4.0); mt = emit(f'bk{k}', tuple(np.array((.55, .72, 1)) * (1 - .25 * R.random()) + np.array((.2, .1, 0)) * R.random()), 1); mt.cycles.emission_sampling = 'NONE'; glow(mt, [(-1, 0), (12 + 40 * R.random(), 0), (96 + 40 * R.random(), (e_ := 11 * z ** 2 * R.uniform(.15, 1) ** 2)), (n, e_)]); o = ball(f'bk{k}', (-.15 - .22 * z + R.normal(0, .26 * z), -17.24 + z, 1.31 - .10 * z + R.normal(0, .11 * z)), .0017, mt, 'hero', 10); o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
def lamp_(nm, p, e_, size, col, ks): l = bpy.data.lights.new(nm, 'AREA'); l.shape = 'DISK'; l.size = size; l.color = col; o = bpy.data.objects.new(nm, l); bpy.context.scene.collection.objects.link(o); o.location = p; o.rotation_euler = (TIP - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); key(l, 'energy', [(f, e_ * v) for f, v in ks]); lin(l)
lamp_('moonbeam', (.85, -16.70, 2.35), 15, .12, (.74, .85, 1), [(-1, 0), (4, 0), (66, .85), (n, 1.1)]); lamp_('rim', (-1.0, -16.75, 1.85), 7, .10, (.62, .74, 1), [(-1, 0), (22, 0), (88, 1), (n, 1)]); lamp_('face', (.30, -18.15, 1.75), 1.7, .35, (.98, .88, .82), [(-1, 0), (56, 0), (130, 1), (n, 1.1)])
def cam(t, f): k = soft(t); p = TIP + Vector(mix((.150, -.300, .010), (.045, -.262, .078), k)); to = TIP + Vector(mix((.012, -.002, .001), (.011, -.006, .0012), k)); return dict(pos=p, to=to, focus=(p - (TIP + AX * mix(.012, .0085, k))).length, roll=mix(-4, 1, ease(t)))
c_ = fly(n, cam, lens=78, dof=6.3); c_.data.dof.aperture_blades = 0; roll_film('S23', n, args)
