"""The desert, Sparrow's surface buildings and Cam's lookout, at sunset on the evening they left."""
from common import *
import json

def terrain():
    N, M, F_ = (np.load(f'{ROOT}/site/dem_{n}.npy') for n in ('near', 'mid', 'far')); pad = None
    def samp(a, half, x, y):
        n = a.shape[0]; u = np.clip((x + SHIFT[0] + half) / (2 * half) * n - .5, 0, n - 1.001); v = np.clip((half - (y + SHIFT[1])) / (2 * half) * n - .5, 0, n - 1.001)
        i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j; return (a[j, i] * (1 - fu) + a[j, i + 1] * fu) * (1 - fv) + (a[j + 1, i] * (1 - fu) + a[j + 1, i + 1] * fu) * fv
    z0 = float(samp(N, 700, np.array([-20.]), np.array([0.]))[0])
    def h(x, y):
        r = np.hypot(x + SHIFT[0], y + SHIFT[1]); z = np.where((np.abs(x + SHIFT[0]) < 690) & (np.abs(y + SHIFT[1]) < 690), samp(N, 700, x, y), np.where((np.abs(x + SHIFT[0]) < 5900) & (np.abs(y + SHIFT[1]) < 5900), samp(M, 6000, x, y), samp(F_, 70000, x, y))) - z0
        flat = np.clip((1.0 - np.maximum(np.abs(x + 18) / 82, np.abs(y + 2) / 84)) * 5, 0, 1)
        for (cx, cy), q in DOMES: flat = np.maximum(flat, np.clip((q + 14 - np.hypot(x - cx, y - cy)) / 9, 0, 1))
        flat = flat * flat * (3 - 2 * flat); return z * (1 - flat) - (x ** 2 + y ** 2) / (2 * 6371000) * .87
    def grid(name, half, n, img, hole=None, drop=0.0, warp=1.0, detail=False):
        t = np.linspace(-1, 1, n); t = np.sign(t) * np.abs(t) ** warp * half; X, Y = np.meshgrid(t, t); x, y = X.ravel(), Y.ravel(); z = h(x, y)
        if hole: ins = (np.abs(x) < hole) & (np.abs(y) < hole); z = z - np.where(ins, drop, 0)
        ix = np.arange(n * n).reshape(n, n); Q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
        if hole: c = np.maximum(np.abs(x[Q].mean(1)), np.abs(y[Q].mean(1))); Q = Q[c > hole * .97]
        S = dict(near=700, mid=6000, far=70000)[img]; uv = np.stack([(x + SHIFT[0] + S) / (2 * S), (y + SHIFT[1] + S) / (2 * S)], 1)
        m = image_mat('ground.' + img, f'{ROOT}/site/{img}.jpg', 1, .95); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = .15
        tex = b.inputs['Base Color'].links[0].from_socket; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = .56; hs.inputs['Value'].default_value = 1.12; nt.links.new(tex, hs.inputs['Color']); tex = hs.outputs[0]
        def noisemul(sc, lo, hi, prev):
            nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = sc; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = .62; nt.links.new(_obj(nt), nz.inputs['Vector'])
            mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .3; mr.inputs['From Max'].default_value = .7; mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi; nt.links.new(nz.outputs[0], mr.inputs[0])
            mm = nt.nodes.new('ShaderNodeVectorMath'); mm.operation = 'SCALE'; nt.links.new(prev, mm.inputs[0]); nt.links.new(mr.outputs[0], mm.inputs[3]); return mm.outputs[0], nz.outputs[0]
        if img == 'near':
            mp = nt.nodes.new('ShaderNodeMapping'); mp.vector_type = 'POINT'; mp.inputs['Location'].default_value = (103 / 170, 88 / 170, 0); mp.inputs['Scale'].default_value = (1 / 170,) * 3; nt.links.new(_obj(nt), mp.inputs[0])
            def lot(f, cs): ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(f'{ROOT}/site/{f}'); ti.extension = 'CLIP'; ti.image.colorspace_settings.name = cs; nt.links.new(mp.outputs[0], ti.inputs[0]); return ti
            lt, lh = lot('lot.png', 'sRGB'), lot('lot_h.png', 'Non-Color'); mxl = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(lt.outputs['Alpha'], mxl.inputs[0]); nt.links.new(tex, mxl.inputs[1]); nt.links.new(lt.outputs['Color'], mxl.inputs[2])
            c, n1 = noisemul(.55, .86, 1.12, mxl.outputs[0]); c, n2 = noisemul(5.0, .80, 1.18, c); nt.links.new(c, b.inputs['Base Color'])
            if os.environ.get('FILM'):                        # grains and stones, laid over the satellite's colours
                g_ = nt.nodes.new('ShaderNodeNewGeometry')
                for sz_, k_, tx_ in ((3.1, .75, 'gravelly_sand'), (13.7, .5, 'red_laterite_soil_stones')):
                    m_ = nt.nodes.new('ShaderNodeMapping'); m_.inputs['Scale'].default_value = (1 / sz_,) * 3; nt.links.new(g_.outputs['Position'], m_.inputs[0]); t_ = nt.nodes.new('ShaderNodeTexImage'); t_.image = bpy.data.images.load(f'{ROOT}/site/scan/{tx_}_col.jpg', check_existing=True); nt.links.new(m_.outputs[0], t_.inputs[0]); w_ = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(t_.outputs[0], w_.inputs[0]); r_ = nt.nodes.new('ShaderNodeMapRange'); r_.inputs['From Min'].default_value = .08; r_.inputs['From Max'].default_value = .55; r_.inputs['To Min'].default_value = 1 - .55 * k_; r_.inputs['To Max'].default_value = 1 + .50 * k_; nt.links.new(w_.outputs[0], r_.inputs[0]); v_ = nt.nodes.new('ShaderNodeVectorMath'); v_.operation = 'SCALE'; nt.links.new(c, v_.inputs[0]); nt.links.new(r_.outputs[0], v_.inputs[3]); c = v_.outputs[0]
                nt.links.new(c, b.inputs['Base Color'])
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .10; nt.links.new(n2, bp.inputs['Height']); b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .7; nt.links.new(n1, b2.inputs['Height']); nt.links.new(bp.outputs[0], b2.inputs['Normal']); b3 = nt.nodes.new('ShaderNodeBump'); b3.inputs['Strength'].default_value = .8; b3.inputs['Distance'].default_value = .12; nt.links.new(lh.outputs[0], b3.inputs['Height']); nt.links.new(b2.outputs[0], b3.inputs['Normal']); nt.links.new(b3.outputs[0], b.inputs['Normal'])
        else:
            c, n1 = noisemul(.05 if img == 'mid' else .004, .85, 1.12, tex); nt.links.new(c, b.inputs['Base Color']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .4; bp.inputs['Distance'].default_value = 3 if img == 'mid' else 30; nt.links.new(n1, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
        haze(m); return np_mesh(name, np.stack([x, y, z], 1), Q, m, 'land', uv, smooth=True)
    def _obj(nt): tc = nt.nodes.new('ShaderNodeTexCoord'); return tc.outputs['Object']
    grid('near', 520, 760, 'near', warp=1.25); grid('mid', 5700, 900, 'mid', hole=505, drop=3, warp=1.0); grid('far', 69000, 900, 'far', hole=5600, drop=25, warp=1.35)
    return h

def mesas(h):
    # the mesas that stand at the edge of sight like sentinels (ch 13)
    m = pm('mesa', (.42, .27, .18), .95); nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.0012, .0012, .045); nt.links.new(tc.outputs['Object'], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1; n.inputs['Detail'].default_value = 6; nt.links.new(mp.outputs[0], n.inputs[0]); r_ = nt.nodes.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position = .3; r_.color_ramp.elements[1].position = .7; r_.color_ramp.elements[0].color = (.26, .14, .09, 1); r_.color_ramp.elements[1].color = (.52, .37, .26, 1); nt.links.new(n.outputs[0], r_.inputs[0]); nt.links.new(r_.outputs[0], b.inputs['Base Color']); haze(m)
    for k, (a, dist, R, H, ecc) in enumerate(((265, 14000, 520, 300, 1.5), (274, 19500, 620, 400, 1.5), (283.5, 16500, 430, 330, 1.35), (288.6, 24000, 330, 430, 1.1), (302.5, 12800, 230, 300, 1.1), (308, 15500, 560, 350, 1.6), (319, 9400, 200, 215, 1.2), (328, 17000, 760, 400, 1.7), (345, 11500, 380, 240, 1.4), (3, 18000, 900, 390, 1.9), (250, 17000, 700, 390, 1.6), (238, 12000, 300, 260, 1.3), (214, 19000, 900, 450, 1.8), (64, 18000, 800, 360, 1.9), (82, 13500, 260, 260, 1.1), (104, 15500, 560, 300, 1.6), (140, 20000, 900, 440, 1.7))):
        r = np.random.default_rng(40 + k); d = az(a); cx, cy = d[0] * dist, d[1] * dist; nA = 420; th = np.linspace(0, math.tau, nA, endpoint=False); e = np.ones(nA)
        for f in range(2, 60): e += r.normal(0, .23 / f ** 1.05) * np.cos(f * th + r.uniform(0, 6.28))
        prof = [(1.75, -.25), (1.42, .06), (1.24, .24), (1.12, .42), (1.055, .56), (1.045, .74), (1.02, .78), (1.012, .97), (.985, 1.0), (.6, 1.012), (.0, 1.02)]; V = []; ta = d[1], -d[0]
        gu = np.ones(nA)
        for f in range(20, 110): gu += r.normal(0, .10 / (f / 20) ** .6) * np.cos(f * th + r.uniform(0, 6.28))
        for q, zz in prof:
            g = 1 + (gu - 1) * .09 * (1 if .97 < q < 1.5 else 0); rr = R * q * (e * (.62 + .38 * min(1, 1 / max(q, .4))) + (1 - (.62 + .38 * min(1, 1 / max(q, .4))))) * g; u, v = rr * np.cos(th) * ecc, rr * np.sin(th) * .8
            V.append(np.stack([cx + ta[0] * u + d[0] * v, cy + ta[1] * u + d[1] * v, np.full(nA, zz * H) + (r.normal(0, H * .012, nA) if .5 < zz < .99 else 0)], 1))
        V = np.concatenate(V); base = float(h(np.array([cx]), np.array([cy]))[0]); V[:, 2] += base; F = np.array([(i * nA + j, i * nA + (j + 1) % nA, (i + 1) * nA + (j + 1) % nA, (i + 1) * nA + j) for i in range(len(prof) - 1) for j in range(nA)]); np_mesh(f'mesa{k}', V, F, m, 'land')

def bush(seed, h=1.0, spread=.9, leaves=900, stems=16, dry=0.0):
    r = random.Random(seed); V = []; F = []; mi = []
    def tri(a, b, c, k): i = len(V); V.extend((a, b, c)); F.append((i, i + 1, i + 2)); mi.append(k)
    tips = []
    for s in range(stems):
        a = r.uniform(0, math.tau); lean = r.uniform(.15, 1.0) * spread; p = Vector((r.uniform(-.05, .05), r.uniform(-.05, .05), 0)); d = Vector((math.cos(a) * lean, math.sin(a) * lean, 1)).normalized(); L = h * r.uniform(.7, 1.1) / 5; w = .014
        for k in range(5):
            q = p + d * L; u = d.orthogonal().normalized() * w; v = d.cross(u); tri(p - u, p + u, q + u * .7, 0); tri(p - v, p + v, q + v * .7, 0); p = q; w *= .72
            d = (d + Vector((r.uniform(-.3, .3), r.uniform(-.3, .3), r.uniform(-.02, .28)))).normalized(); tips.append((p.copy(), k)) if k > 0 else None
    for _ in range(int(leaves)):
        t, k = r.choice(tips); c = t + Vector((r.gauss(0, .10), r.gauss(0, .10), r.gauss(.01, .08))) * h; c.z = max(.02, c.z); d = Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-.4, 1))).normalized(); u = d.orthogonal().normalized(); s = r.uniform(.018, .045) * h ** .4; tri(c - u * s * .5, c + d * s * 1.9, c + u * s * .5, 1)
    return V, F, mi
def veg_mats():
    st = haze(pm('stem', (.19, .15, .12), .9)); out = [st]
    for n, a, b in (('mesq', (.085, .105, .045), (.17, .165, .075)), ('creo', (.13, .135, .055), (.21, .19, .09)), ('dry', (.42, .34, .21), (.55, .46, .30)), ('grey', (.25, .235, .19), (.34, .31, .25))): out.append(haze(vary(pm(n, a, .8), a, b, 3)))
    return out
def vegetation(h):
    rng = np.random.default_rng(3); st, mesq, creo, dry, grey = veg_mats(); S = np.load(f'{ROOT}/site/shrubs.npy'); pad = np.asarray(bpy_img(f'{ROOT}/site/pad.png'))
    def clear(x, y): i = np.clip(((x + SHIFT[0] + 700)).astype(int), 0, 1399); j = np.clip((700 - (y + SHIFT[1])).astype(int), 0, 1399); return pad[j, i] < .12
    def mk(name, args, leafm): V, F, mi = bush(**args); me = np_mesh(name, np.array([tuple(v) for v in V]), np.array(F), None, None); me.materials.append(st); me.materials.append(leafm); me.polygons.foreach_set('material_index', np.array(mi, np.int32)); return me
    kinds = [mk('mesq0', dict(seed=1, h=1.5, spread=1.3, leaves=2600, stems=22), mesq), mk('mesq1', dict(seed=2, h=1.25, spread=1.5, leaves=2200, stems=20), mesq), mk('creo0', dict(seed=3, h=1.2, spread=.8, leaves=1100, stems=20), creo), mk('creo1', dict(seed=4, h=1.0, spread=.9, leaves=900, stems=18), grey)]
    lim = 505; x, y, r = S.T; ok = (np.abs(x) < lim) & (np.abs(y) < lim) & clear(x, y); x, y, r = x[ok], y[ok], r[ok]; k = np.where(r > 2.6, rng.integers(0, 2, len(x)), rng.integers(1, 4, len(x)))
    ex = rng.uniform(-lim, lim, 26000); ey = rng.uniform(-lim, lim, 26000); ok = clear(ex, ey) & (rng.random(26000) < .9); ex, ey = ex[ok], ey[ok]
    for i, me in enumerate(kinds):
        q = k == i; scatter(f'shrub{i}', np.stack([x[q], y[q], h(x[q], y[q]) - .05], 1), rng.uniform(0, 6.28, q.sum()), np.clip(r[q] * .42 * rng.uniform(.8, 1.25, q.sum()), .5, 2.1), me, 'land')
        if i >= 2: q = rng.integers(2, 4, len(ex)) == i; scatter(f'small{i}', np.stack([ex[q], ey[q], h(ex[q], ey[q]) - .03], 1), rng.uniform(0, 6.28, q.sum()), rng.uniform(.28, .75, q.sum()), me, 'land')
    r_ = random.Random(5); V = []; F = []
    for b in range(70):
        a = r_.uniform(0, 6.28); l = r_.uniform(.25, .5); p = Vector((r_.gauss(0, .07), r_.gauss(0, .07), 0)); d = Vector((math.cos(a) * .5, math.sin(a) * .5, 1)).normalized(); u = d.orthogonal().normalized() * .006; i = len(V); V += [p - u, p + u, p + d * l * .6 + Vector((0, 0, 0)), p + d * l + Vector((math.cos(a) * .1, math.sin(a) * .1, -.05))]; F += [(i, i + 1, i + 2), (i + 1, i + 3, i + 2)]
    g = np_mesh('grass', np.array([tuple(v) for v in V]), np.array(F), dry, None); n = 60000; gx = rng.normal(0, 130, n); gy = rng.normal(0, 130, n); ok = clear(gx, gy) & (np.abs(gx) < lim) & (np.abs(gy) < lim); gx, gy = gx[ok], gy[ok]
    scatter('grass', np.stack([gx, gy, h(gx, gy) - .02], 1), rng.uniform(0, 6.28, len(gx)), rng.uniform(.6, 1.5, len(gx)), g, 'land')
    # desert willows by the wash; no flowers this year (ch 13)
    V, F, mi = bush(seed=11, h=4.2, spread=.55, leaves=2600, stems=9); me = np_mesh('willow', np.array([tuple(v) for v in V]), np.array(F), None, None); me.materials.append(st); me.materials.append(grey); me.polygons.foreach_set('material_index', np.array(mi, np.int32))
    w = np.array([(-118, -34), (-139, -52), (-171, -46), (-62, -92), (-205, -66), (44, -96), (-122, 44), (-108, 104)], float); scatter('willow', np.stack([w[:, 0], w[:, 1], h(w[:, 0], w[:, 1])], 1), rng.uniform(0, 6, len(w)), rng.uniform(.8, 1.2, len(w)), me, 'land')
def bpy_img(p): im = bpy.data.images.load(p); w, h_ = im.size; a = np.empty(w * h_ * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(h_, w, 4)[::-1, :, 0]

def tunnel(a, b, m, rib, r=1.65):
    a, b = Vector((*a, 0)), Vector((*b, 0)); d = (b - a).normalized(); s_ = Vector((-d.y, d.x, 0)); L = (b - a).length; n = 20; prof = [(-r, 0)] + [(-r * math.cos(math.pi * i / n), 1.15 + r * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(r, 0)]
    def loft(nm, x0, x1, g, mt): V = [a + d * x + s_ * (u * g) + Vector((0, 0, v * g)) for x in (x0, x1) for u, v in prof]; k = len(prof); np_mesh(nm, np.array([tuple(v) for v in V]), np.array([(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]), mt, 'site', smooth=True)
    loft('tunnel', 0, L, 1, m); x = .6
    while x < L: loft('trib', x, x + .12, 1.045, rib); x += 1.5

def road(h):
    # the way the buses went: graded, paler than the desert, worn into ruts
    R_ = np.array([(-90, -44), (-120, -38), (-150, -28), (-225, 14), (-310, 58), (-400, 104), (-700, 255), (-1080, 440), (-1470, 654), (-2200, 960), (-2940, 1308), (-3600, 1580)], float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(R_, axis=0).T))]; t = np.r_[np.arange(0, 1500, 3.0), np.arange(1500, L[-1], 12.0)]; k = np.ones(21) / 21
    x, y = (np.convolve(np.pad(np.interp(t, L, R_[:, i]), 10, 'edge'), k, 'valid') for i in (0, 1)); tx, ty = np.gradient(x), np.gradient(y); q = np.hypot(tx, ty); nx, ny = -ty / q, tx / q; z = h(x, y); zs = np.maximum(np.convolve(np.pad(z, 10, 'edge'), k, 'valid'), z); prof = [(-6.4, -.5), (-4.6, .20), (-3.9, .34), (3.9, .34), (4.6, .20), (6.4, -.5)]; V = []; U = []
    for o, dz in prof: V.append(np.stack([x + nx * o, y + ny * o, np.maximum(zs + dz * np.clip(t / 40, 0, 1), h(x + nx * o, y + ny * o) + (.05 if abs(o) < 5 else -.4))], 1)); U.append(np.stack([np.full(len(t), o), t], 1))
    n = len(t); F = np.array([(a * n + i, a * n + i + 1, (a + 1) * n + i + 1, (a + 1) * n + i) for a in range(len(prof) - 1) for i in range(n - 1)])[:, ::-1]; m = pm('road', (.62, .54, .43), .95); nt = m.node_tree; b = nt.nodes['Principled BSDF']; uv = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.15, .012, 1); nt.links.new(uv.outputs['UV'], mp.inputs[0]); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 5; nt.links.new(mp.outputs[0], nz.inputs[0]); r_ = nt.nodes.new('ShaderNodeValToRGB'); e = r_.color_ramp.elements; e[0].position = .38; e[0].color = (.36, .285, .20, 1); e[1].position = .56; e[1].color = (.66, .575, .455, 1); nt.links.new(nz.outputs[0], r_.inputs[0]); nt.links.new(r_.outputs[0], b.inputs['Base Color']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .10; nt.links.new(nz.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); haze(m); np_mesh('road', np.concatenate(V), F, m, 'land', np.concatenate(U), smooth=True)

def compound(h):
    FILM = os.environ.get('FILM')
    conc = haze(vary(bump(pm('concrete', (.50, .455, .40), .88), 9, .35, dist=.01), (.43, .385, .335), (.57, .52, .455), .55, detail=6)); roof = haze(vary(bump(pm('roof', (.46, .43, .39), .95), 40, .5, dist=.02), (.36, .335, .30), (.56, .52, .46), .35, detail=7))
    metal = haze(vary(pm('metal', (.55, .54, .52), .45, .6), (.42, .40, .38), (.62, .60, .57), 1.2, detail=6)); dark = haze(pm('dark', (.05, .05, .055), .35)); white = haze(vary(pm('white', (.72, .70, .66), .5), (.60, .57, .52), (.78, .76, .72), .8, detail=5)); rust = haze(vary(pm('rust', (.35, .2, .12), .8), (.28, .15, .08), (.45, .33, .24), 2.2, detail=6)); wood = haze(pm('wood', (.45, .33, .21), .8)); pv = haze(pm('pv', (.015, .02, .045), .12)); lamp = haze(emit('lamp', (1, .72, .42), 9))
    if FILM:                                                 # the trailer flies close: scanned surfaces in place of painted ones
        sys.path.insert(0, ROOT + '/film'); from scan import scan, over
        conc = haze(over(scan('conc.f', 'concrete_layers_02', 13.0, .05, (1.05, .92, .78), gain=1.05, far=.5, sat=.6), (.40, .275, .185), .46, .70, .16, .55, stretch=(1, 1, .5))); roof = haze(over(scan('roof.f', 'concrete_layers_02', 6, .04, (.98, .88, .76)), (.42, .29, .19), .44, .62, .22, .8)); metal = haze(over(scan('metal.f', 'metal_plate_02', 2.4, .01, (.95, .90, .82), metal=.35), (.36, .24, .155), .48, .66, .6, .6)); white = haze(over(scan('white.f', 'blue_metal_plate', 3.6, .012, (1.0, .95, .88), sat=.06, gain=1.75), (.40, .26, .165), .47, .66, .55, .62, stretch=(1, 1, .4))); rust = haze(scan('rust.f', 'rusty_metal_02', 3, .015, (.95, .85, .78))); wood = haze(scan('wood.f', 'weathered_planks', 1.6, .015, (.95, .82, .68)))
    # main building, with the tower standing on its roof
    box('main', (-22, -20, -1), (30, 17, ROOF - .5), conc, 'site'); box('main.roof', (-21.6, -19.6, ROOF - .5), (29.6, 16.6, ROOF - .42), roof, 'site')
    for a, b in (((-22, -20), (30, -19.6)), ((-22, 16.6), (30, 17)), ((-22, -20), (-21.6, 17)), ((29.6, -20), (30, 17))): box('parapet', (*a, ROOF - .5), (*b, ROOF + .35), conc, 'site')
    items = [((x, -20.03, 4.6), (1.5, .08, .55), 0) for x in range(-18, 29, 5)] + [((-22.03, y, 4.6), (.08, 1.5, .55), 0) for y in range(-16, 16, 5)] + [((x, 17.03, 4.6), (1.5, .08, .55), 0) for x in range(-18, 29, 5)]; boxes('slits', items, dark, 'site')
    boxes('joints', [((x, -20.02, 3.3), (.05, .06, 7.6), 0) for x in np.arange(-17, 30, 5.2)] + [((-22.02, y, 3.3), (.06, .05, 7.6), 0) for y in np.arange(-15, 17, 5.2)], dark, 'site')
    r = random.Random(2)
    for x, y, w, d, t in ((-15, 9, 4, 2.4, 1.7), (-15, 3.5, 4, 2.4, 1.7), (-14, -13, 3, 3, 1.4), (12, 10, 5, 2.6, 1.9), (19, 10, 5, 2.6, 1.9), (14, -12, 3.2, 2.2, 1.5), (23, -6, 2.4, 2.4, 1.3)):
        box('hvac', (x - w / 2, y - d / 2, ROOF - .3), (x + w / 2, y + d / 2, ROOF - .3 + t), metal, 'site', .03); [cyl('fan', (x + k * w * .25, y), .55, ROOF - .3 + t, ROOF - .1 + t, dark, 'site', 20) for k in (-1, 1)]
    for p in ([(-13, 9, ROOF + .1), (-6, 9, ROOF + .1), (-6, -2, ROOF + .1), (-3, -2, ROOF + .1)], [(-13, 3.5, ROOF + .15), (-7, 3.5, ROOF + .15), (-7, -13, ROOF + .15), (-12, -13, ROOF + .15)], [(12, 8.5, ROOF + .1), (12, -10.5, ROOF + .1)]): tube('pipe', p, .11, metal, 'site')
    for i in range(3): box('skylight', (6 + i * 5, -5, ROOF - .42), (9.4 + i * 5, 4, ROOF - .05), metal, 'site', .02); box('skyglass', (6.15 + i * 5, -4.85, ROOF - .05), (9.25 + i * 5, 3.85, ROOF), dark, 'site')
    lathe('dish', (-17.5, -6, ROOF + 2.4), [(.05, 0), (.7, .12), (1.25, .42), (1.55, .8), (1.5, .8), (1.2, .46), (.6, .18), (.04, .06)], white, 'site', 40).rotation_euler = (math.radians(38), 0, math.radians(140)); cyl('dish.leg', (-17.5, -6), .14, ROOF - .4, ROOF + 2.45, metal, 'site', 12)
    # tower shaft: a concrete stair core with a steel frame
    box('core', (-1.7, -1.7, ROOF - .6), (1.7, 1.7, DECK - .5), conc, 'site')
    for sx in (-1, 1):
        for sy in (-1, 1): tube('leg', [(sx * 2.9, sy * 2.9, ROOF - .5), (sx * 2.3, sy * 2.3, DECK - .4)], .13, metal, 'site', 10)
    # domes: frames, cladding, and what grows inside seen through it
    P, F, E, rim = geodesic(20.0, 6); frame = haze(pm('frame', (.62, .62, .60), .4, .5)); clad = haze(film('clad', (.90, .92, .90), milky=.30, rough=.16)); patch = haze(pm('patch', (.50, .47, .42), .6, .3)); green = haze(bump(vary(pm('green', (.07, .15, .04), .7), (.03, .085, .02), (.14, .27, .07), 1.1, detail=8), 2.2, 1.0, dist=.35)); led = emit('led', (1.0, .74, .80), 22); base = conc
    Pn = np.array([tuple(p) for p in P]); rp = random.Random(9); mi = np.array([1 if rp.random() < .009 else 0 for _ in F], np.int32); cl = np_mesh('clad', Pn, np.array(F), clad, None); cl.materials.append(patch); cl.polygons.foreach_set('material_index', mi); fr = struts('frame', P, E, .075, frame, 'hidden').data
    for i, ((cx, cy), q) in enumerate(DOMES):
        for me, nm in ((cl, 'clad'), (fr, 'frame')): o = bpy.data.objects.new(f'{nm}{i}', me); C['site'].objects.link(o); o.location = (cx, cy, .55); o.rotation_euler = (0, 0, i * .7)
        lathe('ring', (cx, cy, 0), [(19.5, -1), (19.5, .7), (20.5, .7), (20.7, .5), (20.7, -1)], base, 'site', 90)
        it = []; bars = []; lq = []
        for k in range(-5, 6):
            L = math.sqrt(max(0, 18 ** 2 - (k * 3.1) ** 2)) - 1.5; x = cx + k * 3.1
            for t in (0.7, 1.95, 3.2):
                it.append(((x, cy, t + .55), (1.9, 2 * L, .62), 0)); bars.append(((x, cy, t + 1.62), (.16, 2 * L, .05), 0)); lq.append(([(x - .07, cy + L, t + 1.59), (x + .07, cy + L, t + 1.59), (x + .07, cy - L, t + 1.59), (x - .07, cy - L, t + 1.59)], (0, 0, 1, 1)))
        boxes('rows', it, green, 'site'); boxes('bars', bars, metal, 'site'); quads('leds', lq, led, 'site')
        a = math.atan2(0 - cy, -22 - cx); L = math.hypot(cx + 22, cy) - 20 - (0 if i < 2 else 0)
        cyl('dfloor', (cx, cy), 19.4, -.5, .58, roof, 'site', 80)
        if i < 2: tunnel((cx + math.cos(a) * 19.2, cy + math.sin(a) * 19.2), (-21.5 , cy + math.tan(a) * (-21.5 - cx)), white, metal)
    tunnel((-71.6, 94.8), (-82.4, 127.2), white, metal)
    # quarantine unit, garage, utility shed, tanks, containers, solar field
    box('quarantine', (-6, 30, -1), (22, 42, 3.8), white, 'site', .04); box('garage', (36, 24, -1), (62, 44, 5.6), metal, 'site', .04); box('utility', (-60, -34, -1), (-47, -25, 3.4), conc, 'site')
    boxes('gdoors', [((35.97, 28 + 6 * i, 2.1), (.1, 4.4, 4.1), 0) for i in range(3)], dark, 'site'); [cyl('tank', (-36 + 7 * i, -27), 2.6, -1, 4.8, white, 'site', 40) for i in range(2)]
    for i, (x, y, a) in enumerate(((8, -46, .1), (17, -50, .12), (-14, -55, 1.2))): obox('container', (x, y, 1.3), (6.1, 2.4, 2.6), a, (rust, white, metal)[i], 'site', .03)
    boxes('crates', [((r.uniform(-24, 30), r.uniform(-60, -42), z + .4), (r.uniform(.8, 1.2), r.uniform(.8, 1.2), .8), r.uniform(0, 3)) for z in (0, 0, 0) for _ in range(9)], wood, 'site', .01); boxes('pallets', [((r.uniform(-26, 32), r.uniform(-62, -40), .08), (1.2, 1.0, .14), r.uniform(0, 3)) for _ in range(22)], wood, 'site')
    it = []; leg = []
    for j in range(9):
        for i in range(7): it.append((face((-26 + i * 9.2, 62 + j * 6.2, 1.55), 8.4, 3.6, 0, 32), (0, 0, 1, 1))); leg += [((-29 + i * 9.2 + k * 6, 62 + j * 6.2, .7), (.1, .1, 1.6), 0) for k in (0, 1)]
    o = quads('pv', it, pv, 'site'); boxes('pvlegs', leg, metal, 'site')
    # service trucks still parked
    for x, y, a in ((-66, -42, .3), (-58, -45, .25), (-40, -44, 1.5), (46, 16, .02), (52, 16.5, -.05)):
        ca, sa = math.cos(a), math.sin(a); at = lambda u, v, z: (x + u * ca - v * sa, y + u * sa + v * ca, z)
        obox('van', at(-.6, 0, 1.45), (4.1, 2.05, 1.9), a, white, 'site', .16); obox('cab', at(2.1, 0, 1.05), (1.7, 1.95, 1.15), a, white, 'site', .22); obox('screen', at(1.62, 0, 1.85), (.9, 1.8, .7), a, dark, 'site', .15)
        for u in (-1.8, 2.0):
            for v in (-1, 1): w = cyl('wheel', (0, 0), .42, -.14, .14, dark, 'site', 22); w.rotation_euler = (math.pi / 2, 0, a); w.location = at(u, v * .95, .42)
    box('lotdoor', (-1, -20.12, 0), (9, -19.9, 4.4), metal, 'site'); boxes('doorribs', [((4, -20.16, .3 + .42 * i), (9.9, .05, .05), 0) for i in range(10)], dark, 'site'); box('canopy', (-2.4, -23.4, 4.7), (10.4, -20, 4.95), metal, 'site', .02); letters('sparrow', 'SPARROW', 2.0, (-13.2, -20.05, 5.9), 0, dark, 'site', depth=.03)
    # yard lamps, a few still on
    for i, (x, y) in enumerate(((-26, -30), (0, -34), (26, -34), (-44, 6), (-44, 40), (34, 0), (-120, 30), (10, 50))):
        z = float(h(np.array([x * 1.]), np.array([y * 1.]))[0]); cyl('pole', (x, y), .07, z, z + 6.2, metal, 'site', 10); box('head', (x - .3, y - .12, z + 6.1), (x + .3, y + .12, z + 6.22), metal, 'site');
        if i in (1, 3, 4, 6): box('bulb', (x - .22, y - .08, z + 6.06), (x + .22, y + .08, z + 6.1), lamp, 'site')
    # fences one and two miles out
    for d in FENCES:
        n = int(2 * math.pi * d / 7); t = np.linspace(0, math.tau, n, endpoint=False); x, y = np.sin(t) * d, np.cos(t) * d; z = h(x, y); me = np_mesh('post', np.array([(-.09, -.09, 0), (.09, -.09, 0), (.09, .09, 0), (-.09, .09, 0), (-.09, -.09, 3.4), (.09, -.09, 3.4), (.09, .09, 3.4), (-.09, .09, 3.4)]), np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]), metal, None)
        scatter(f'fence{int(d)}', np.stack([x, y, z], 1), -t, np.full(n, 1.3), me, 'land'); V = []; Fq = []
        mesh = haze(sheer('mesh', (.45, .43, .40), .74)); X = np.append(x, x[0]); Y = np.append(y, y[0]); Z = np.append(z, z[0]); V = np.concatenate([np.stack([X, Y, Z], 1), np.stack([X, Y, Z + 3.9], 1)]); k = len(X); Fq = np.array([(i, i + 1, k + i + 1, k + i) for i in range(k - 1)]); np_mesh('wire', V, Fq, mesh, 'land')
    gx, gy = GATE; z = float(h(np.array([gx]), np.array([gy]))[0]); obox('gatehouse', (gx + 9, gy + 12, z + 2), (9, 7, 5), .42, white, 'land'); [cyl('gp', (gx + s * 3.2, gy + s * 7), .35, z, z + 8, metal, 'land', 10) for s in (-1, 1)]

def lookout():
    steel = soften(vary(bump(pm('steel', (.235, .245, .24), .5, .35), 60, .12, dist=.002), (.18, .19, .188), (.30, .305, .295), 2.0, detail=7), .004); wall = soften(vary(bump(pm('panel', (.47, .455, .42), .62), 35, .10, dist=.002), (.41, .39, .355), (.53, .515, .475), 1.3, detail=6), .005); floor = vary(bump(pm('deckfloor', (.26, .245, .22), .48), 90, .4, dist=.002), (.20, .185, .165), (.275, .25, .215), 9, detail=9); worn = soften(vary(pm('rail', (.52, .46, .36), .28, .9), (.33, .31, .29), (.70, .64, .54), 5, stretch=(1, 1, 1), detail=6), .002); blk = pm('blk', (.03, .03, .032), .45); ceil = soften(vary(pm('ceil', (.60, .58, .53), .75), (.52, .50, .455), (.68, .655, .60), .9), .004); paper = pm('paper', (.80, .76, .66), .85); enamel = soften(vary(pm('mug', (.80, .79, .74), .22), (.74, .72, .66), (.84, .83, .79), 9), .002); coffee = pm('coffee', (.022, .011, .005), .08); mark = pm('mark', (.86, .80, .66), .6)
    a0 = 294.0; cs = [az(a0 + 22.5 + 45 * k) for k in range(8)]; O = lambda r, z: [(c[0] * r, c[1] * r, z) for c in cs]; z = DECK; R = R_DECK
    def ring(name, r0, z0, r1, z1, t, m, bevel=0):
        """Eight panels between two octagons, t thick inward."""
        A, B, A2, B2 = O(r0, z0), O(r1, z1), O(r0 - t, z0), O(r1 - t, z1)
        for k in range(8): j = (k + 1) % 8; v = [A[k], A[j], B[j], B[k], A2[k], A2[j], B2[j], B2[k]]; obj_from(name, v, [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 1, 5, 4), (3, 2, 6, 7)[::-1], (0, 4, 7, 3)[::-1], (1, 2, 6, 5)[::-1]], m, 'deck')
    prism('floor', [(p[0] * R, p[1] * R) for p in cs[::-1]], z - .35, z, floor, 'deck')
    ring('wall', R, z - .35, R, z + .87, .12, wall); ring('kick', R - .12, z, R - .12, z + .14, .015, blk); ring('cap', R + .06, z + .87, R + .06, z + .905, .42, steel)
    top = z + 2.72; Rt = R + .36
    for k in range(8):   # posts at the corners, raked with the glass
        c = cs[k]; tube('post', [(c[0] * (R - .07), c[1] * (R - .07), z + .9), (c[0] * (Rt - .07), c[1] * (Rt - .07), top + .05)], .055, steel, 'deck', 14)
    ring('head', Rt + .02, top - .07, Rt + .03, top + .10, .20, steel); ring('gasket', R - .10, z + .905, R - .10, z + .925, .04, blk)
    prism('ceil', [(p[0] * (Rt + .02), p[1] * (Rt + .02)) for p in cs[::-1]], top + .06, top + .12, ceil, 'deck'); prism('roofslab', [(p[0] * (Rt + .42), p[1] * (Rt + .42)) for p in cs[::-1]], top + .12, top + .30, steel, 'deck')
    for k in range(8): c = cs[k]; tube('rib', [(c[0] * .5, c[1] * .5, top + .03), (c[0] * (Rt - .2), c[1] * (Rt - .2), top + .03)], .032, steel, 'deck', 8)
    # glass, a little dusty, dustier toward its foot
    g = thin_glass('pane', sheen=.35); nt = g.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs['Surface'].links[0].from_socket
    du = nt.nodes.new('ShaderNodeBsdfTranslucent'); du.inputs[0].default_value = (.80, .68, .52, 1); dd = nt.nodes.new('ShaderNodeBsdfDiffuse'); dd.inputs[0].default_value = (.62, .52, .40, 1); dm = nt.nodes.new('ShaderNodeMixShader'); dm.inputs[0].default_value = .4; nt.links.new(du.outputs[0], dm.inputs[1]); nt.links.new(dd.outputs[0], dm.inputs[2])
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = z + .91; mr.inputs['From Max'].default_value = z + 1.75; mr.inputs['To Min'].default_value = .085; mr.inputs['To Max'].default_value = .010; nt.links.new(sp.outputs[2], mr.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .66; mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .45); nt.links.new(tc.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs[0]); n2 = nt.nodes.new('ShaderNodeMapRange'); n2.inputs['From Min'].default_value = .36; n2.inputs['From Max'].default_value = .70; n2.inputs['To Min'].default_value = .35; n2.inputs['To Max'].default_value = 2.0; nt.links.new(nz.outputs[0], n2.inputs[0])
    fac = math_node(nt, 'MULTIPLY', mr.outputs[0], n2.outputs[0]); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(fac, mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(dm.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    A, B = O(R - .11, z + .91), O(Rt - .11, top); V = A + B
    for t in (0, .018): obj_from('glass', [Vector(v) * 1 - Vector((v[0], v[1], 0)).normalized() * t for v in V], [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)], g, 'deck') if t == 0 else None
    # the railing Cam grips (ch 86): bright where hands have worn it
    q = O(R - .55, z + 1.0); tube('rail', q, .021, worn, 'deck', 16, close=True); tube('rail2', O(R - .55, z + .60), .012, steel, 'deck', 10, close=True)
    for k in range(8):
        a, b = Vector(q[k]), Vector(q[(k + 1) % 8])
        for t in (.02, .5): p = a.lerp(b, t); tube('stanch', [(p.x, p.y, z), (p.x, p.y, z + 1.0)], .015, steel, 'deck', 10); cyl('foot', (p.x, p.y), .045, z, z + .012, steel, 'deck', 18)
    # bearings stencilled on the sill, as lookouts have them
    for k in range(8):
        b = (a0 + 45 * k) % 360; d = az(b); rr = R * math.cos(math.radians(22.5)) - .17
        letters('brg', f'{int(b):03d}°', .055, (d[0] * rr, d[1] * rr, z + .9065), -math.radians(b), mark, 'deck', depth=.0006, upright=False)
        if k == 0: letters('gate', 'GATE 1.0 MI', .032, (d[0] * rr + d[1] * 1.0, d[1] * rr - d[0] * 1.0, z + .9065), -math.radians(b), mark, 'deck', depth=.0006, upright=False)
    # his coffee, left on the sill
    d = az(a0); rt = az(a0 + 90); rr = R * math.cos(math.radians(22.5)) - .20; mx_, my = d[0] * rr + rt[0] * .52, d[1] * rr + rt[1] * .52; zc = z + .905
    lathe('mug', (mx_, my, zc), [(.034, 0), (.039, .006), (.040, .085), (.0405, .087), (.0365, .086), (.0355, .012), (.001, .010)], enamel, 'deck', 56); cyl('coffee', (mx_, my), .0355, zc + .034, zc + .035, coffee, 'deck', 40)
    tube('handle', [(mx_ + rt[0] * (.038 + .026 * math.sin(math.pi * t)), my + rt[1] * (.038 + .026 * math.sin(math.pi * t)), zc + .072 - .052 * t) for t in np.linspace(0, 1, 11)], .0045, enamel, 'deck', 10)
    bx, by = d[0] * rr - rt[0] * .60, d[1] * rr - rt[1] * .60; ax = Vector((d[0] * .94 + rt[0] * .34, d[1] * .94 + rt[1] * .34, 0)).normalized(); sd = Vector((-ax.y, ax.x, 0)); rub = soften(bump(pm('rubber', (.028, .030, .026), .62), 500, .4, dist=.0006), .002); lens = pm('lens', (.02, .01, .035), .04)
    for s_ in (-1, 1):
        o_ = Vector((bx, by, zc + .031)) + sd * s_ * .036
        for u0, u1, r0, r1, mt in ((-.075, -.045, .017, .019, blk), (-.045, .01, .024, .026, rub), (.01, .075, .026, .030, rub), (.075, .078, .027, .027, lens)):
            k = 28; e2 = Vector((0, 0, 1)); V = [o_ + ax * u + (sd * math.cos(math.tau * i / k) + e2 * math.sin(math.tau * i / k)) * q for u, q in ((u0, r0), (u1, r1)) for i in range(k)]; obj_from('bino', V, [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], mt, 'deck')
    obox('bridge', (bx, by, zc + .036), (.05, .03, .02), math.atan2(sd.y, sd.x), blk, 'deck', .004); st_ = [Vector((bx, by, zc + .03)) - ax * .03 + sd * .06 + (sd * math.cos(t) * .09 - ax * math.sin(t) * .055) * (1 + .12 * math.sin(3 * t)) - Vector((0, 0, .026)) for t in np.linspace(0, 5.6, 40)]; tube('strap', [tuple(q) for q in st_], .0035, blk, 'deck', 6)
    # guards' post on the far side: desk, radio, open log, stools
    e = az(a0 + 180); s = az(a0 + 90); T = lambda u, v, zz: (e[0] * u + s[0] * v, e[1] * u + s[1] * v, z + zz); ry = -math.radians(a0 + 180)
    obox('desk', T(3.2, 0, .74), (2.3, .55, .035), ry, steel, 'deck', .006); [obox('dleg', T(3.2, v, .37), (.04, .5, .74), ry, steel, 'deck', .004) for v in (-1.08, 1.08)]
    obox('radio', T(3.3, .72, .86), (.42, .28, .20), ry, blk, 'deck', .012); led_ = emit('rled', (.25, 1, .35), 6); obox('rl', T(3.155, .60, .90), (.012, .004, .012), ry, led_, 'deck'); obox('log', T(3.15, -.15, .768), (.44, .30, .02), ry + .12, paper, 'deck', .003); obox('spine', T(3.15, -.15, .779), (.006, .30, .004), ry + .12, blk, 'deck'); tube('pen', [T(3.05, .12, .768), T(3.12, .24, .768)], .004, blk, 'deck')
    for v, u in ((-.45, 2.45), (.62, 2.3)):
        c = T(u, v, 0); cyl('seat', c, .17, z + .62, z + .66, blk, 'deck', 36, .01); [tube('sleg', [(c[0] + math.cos(t) * .06, c[1] + math.sin(t) * .06, z + .62), (c[0] + math.cos(t) * .21, c[1] + math.sin(t) * .21, z)], .011, steel, 'deck') for t in (.4, 1.97, 3.54, 5.11)]
    # the stair down, on the north side
    n_ = az(a0 + 90); H = lambda u, v, zz: (n_[0] * u + d[0] * v, n_[1] * u + d[1] * v, z + zz)
    hx = -math.radians(a0); plate = vary(bump(pm('plate', (.30, .30, .29), .42, .7), 70, .8, dist=.004), (.20, .20, .195), (.42, .40, .37), 2.2, detail=7); obox('hatch', H(2.35, -.9, .014), (.92, 1.84, .024), hx, plate, 'deck', .004)
    for u, v, w, l in ((1.86, -.9, .05, 1.96), (2.84, -.9, .05, 1.96)): obox('hframe', H(u, v, .012), (w, l, .030), hx, steel, 'deck', .003)
    for v in (-1.86, .06): obox('hframe', H(2.35, v, .012), (1.03, .05, .030), hx, steel, 'deck', .003)
    for v in (-1.4, -.4): obox('hinge', H(2.80, v, .032), (.07, .16, .02), hx, blk, 'deck', .004)
    tube('ring', [H(1.99 + .05 * math.cos(t), -.9 + .06 * math.sin(t), .036) for t in np.linspace(0, math.tau, 20, endpoint=False)], .007, worn, 'deck', 8, close=True)
    for v in (-1.9, .1): tube('hrail', [H(1.85, v, 0), H(1.85, v, 1.0), H(2.85, v, 1.0), H(2.85, v, 0)], .018, steel, 'deck', 10)
    fl = strip('fill', (0, 0, top - .12), 80, 2.4, 2.4, (1, 0, 0), (0, 0, -1), (1.0, .82, .66), coll='lights')
    for o in C['lights'].objects: o.visible_glossy = False; o.visible_camera = False
    for k in range(8):      # ceiling and floor plates, and the glazing bars at mid pane
        c, c2 = cs[k], cs[(k + 1) % 8]; tube('fseam', [(c[0] * .3, c[1] * .3, z + .001), (c[0] * (R - .2), c[1] * (R - .2), z + .001)], .004, blk, 'deck', 4)
        boxes('rivets', [((c[0] * q + (c2[0] - c[0]) * .02, c[1] * q + (c2[1] - c[1]) * .02, z + .002), (.018, .018, .004), 0) for q in np.arange(.6, R - .3, .3)], steel, 'deck')
    for q in (1.5, 2.9): tube('fring', O(q, z + .001), .004, blk, 'deck', 4, close=True); tube('cring', O(q, top + .05), .010, steel, 'deck', 6, close=True)
    # overhead: a dead light, a speaker, a run of conduit
    cyl('lampbase', (0, 0), .20, top - .02, top + .06, steel, 'deck', 40, .004); lathe('lens', (0, 0, top - .09), [(.02, 0), (.12, .02), (.17, .07)], pm('opal', (.78, .76, .70), .3), 'deck', 40); c = cs[2]; tube('conduit', [(0, 0, top + .035), (c[0] * 1.5, c[1] * 1.5, top + .035), (c[0] * (Rt - .25), c[1] * (Rt - .25), top + .035), (c[0] * (R - .15), c[1] * (R - .15), z + 1.0)], .013, steel, 'deck', 8)

def build():
    reset(['land', 'site', 'deck', 'lights', 'hidden', 'furn', 'shell']); C['hidden'].hide_render = True; world_sky(); h = terrain(); mesas(h); vegetation(h); road(h); compound(h); lookout(); return h
if __name__ == '__main__':
    import time; t = time.time(); a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; build(); print('built', round(time.time() - t, 1)); bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/out/tower{'_film' if os.environ.get('FILM') else ''}.blend", compress=False); print('saved', round(time.time() - t, 1))
