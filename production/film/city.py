"""NY: Midtown under water (ch 79: Pamela shows Sophie the ruined world, New York flooded). Real footprints and roof heights, NYC Open Data."""
from scan import *
import json
from mathutils.geometry import tessellate_polygon
args = sys.argv[2:]; n = 128; reset(['city', 'water', 'fx', 'lights', 'hidden', 'furn']); C['hidden'].hide_render = True; r = random.Random(7)
LAT, LON = 40.74844, -73.98566; KX, KY = 111320 * math.cos(math.radians(LAT)), 110950; A = math.radians(29.0); ca, sa = math.cos(A), math.sin(A)
def loc(lo, la): x, y = (lo - LON) * KX, (la - LAT) * KY; return x * ca - y * sa, x * sa + y * ca        # the avenues now run along y
SEA = 24.0
def facade(k):
    m = bpy.data.materials.new(f'facade{k}'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); D = f'{W}/site/nyc/f{k}_'
    c, ro, h = img(nt, D + 'col.png', box_=None), img(nt, D + 'rgh.png', 'Non-Color', None), img(nt, D + 'hgt.png', 'Non-Color', None); [nt.links.new(tc.outputs['UV'], q.inputs[0]) for q in (c, ro, h)]
    g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], s.inputs[0]); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .12; nz.inputs['Detail'].default_value = 7; nt.links.new(g.outputs['Position'], nz.inputs[0]); w = nt.nodes.new('ShaderNodeMapRange'); w.inputs['From Min'].default_value = SEA + 13; w.inputs['From Max'].default_value = SEA + 1; nt.links.new(math_node(nt, 'ADD', s.outputs[2], math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', nz.outputs[0], .5), 16.0)), w.inputs[0])
    rn = nt.nodes.new('ShaderNodeAttribute'); rn.attribute_name = 'tone'; tn = nt.nodes.new('ShaderNodeMixRGB'); tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1; nt.links.new(c.outputs[0], tn.inputs[1]); nt.links.new(rn.outputs['Color'], tn.inputs[2]); mx = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(math_node(nt, 'MULTIPLY', w.outputs[0], .85), mx.inputs[0]); nt.links.new(tn.outputs[0], mx.inputs[1]); mx.inputs[2].default_value = (.030, .038, .022, 1); nt.links.new(mx.outputs[0], b.inputs['Base Color']); nt.links.new(ro.outputs[0], b.inputs['Roughness']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .35; bp.inputs['Strength'].default_value = .9; nt.links.new(h.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
FM = [facade(k) for k in range(4)]; RM = over(scan('roof', 'concrete_layers_02', 9, .03, (.34, .32, .30), coord='World'), (.05, .065, .03), .44, .60, .05, .9)
def plain(k, tex, tint, size):
    """the wall between the windows: scanned stone or brick, stained down from every sill, green and black where the water has been"""
    m = scan(f'wall{k}', tex, size, .03, tint, coord='World', rough=.95); nt = m.node_tree; b = nt.nodes['Principled BSDF']; src = b.inputs['Base Color'].links[0].from_socket; rn = nt.nodes.new('ShaderNodeAttribute'); rn.attribute_name = 'tone'; tn = nt.nodes.new('ShaderNodeMixRGB'); tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1; nt.links.new(src, tn.inputs[1]); nt.links.new(rn.outputs['Color'], tn.inputs[2]); g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], sp.inputs[0])
    def ns(sc, st, det=7): mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; nt.links.new(g.outputs['Position'], mp.inputs[0]); q = nt.nodes.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value = sc; q.inputs['Detail'].default_value = det; nt.links.new(mp.outputs[0], q.inputs[0]); return q.outputs[0]
    def rmp(v, a, c_): q = nt.nodes.new('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs['From Min'].default_value = a; q.inputs['From Max'].default_value = c_; nt.links.new(v, q.inputs[0]); return q.outputs[0]
    st = math_node(nt, 'MULTIPLY', rmp(ns(1.0, (.9, .9, .035)), .50, .72), .62); lo = math_node(nt, 'ADD', sp.outputs[2], math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', ns(.12, (1, 1, 1)), .5), 22.0)); wet = math_node(nt, 'SUBTRACT', 1.0, rmp(lo, SEA + 1, SEA + 13)); m1 = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(st, m1.inputs[0]); nt.links.new(tn.outputs[0], m1.inputs[1]); m1.inputs[2].default_value = (.045, .037, .030, 1); m2 = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(math_node(nt, 'MULTIPLY', wet, .88), m2.inputs[0]); nt.links.new(m1.outputs[0], m2.inputs[1]); m2.inputs[2].default_value = (.026, .036, .018, 1); nt.links.new(m2.outputs[0], b.inputs['Base Color']); return m
WALL = [plain(0, 'concrete_layers_02', (1.05, .95, .82), 7), plain(1, 'brick_wall_001' if os.path.exists(SC + 'brick_wall_001_col.jpg') else 'concrete_wall_003', (1.0, .72, .56), 5), plain(2, 'concrete_wall_003', (1.10, 1.05, .96), 7)]
PANE = pm('pane', (.018, .022, .026), .035); nt_ = PANE.node_tree; gn_ = nt_.nodes.new('ShaderNodeNewGeometry'); nz_ = nt_.nodes.new('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = .9; nz_.inputs['Detail'].default_value = 8; nt_.links.new(gn_.outputs['Position'], nz_.inputs[0]); nt_.links.new(math_node(nt_, 'ADD', .02, math_node(nt_, 'MULTIPLY', math_node(nt_, 'POWER', nz_.outputs[0], 3.0), 1.1)), nt_.nodes['Principled BSDF'].inputs['Roughness'])
GONE, BLIND, FRAME = pm('gone', (.006, .006, .007), .95), vary(pm('blind', (.24, .21, .16), .9), (.12, .10, .075), (.36, .32, .25), .4), vary(pm('frame', (.085, .080, .072), .7), (.04, .036, .03), (.15, .13, .11), 1.2)
NEAR = lambda P: any(930 < x < 1420 and 585 < y < 790 for x, y in P); gw = np.random.default_rng(11)
class Block:
    def __init__(s): s.V, s.F, s.U, s.M, s.T = [], [], [], [], []; s.XV, s.XM, s.XT = [], [], []
    def prism(s, P, z0, z1, k, tone):
        near = k < 3 and NEAR(P); n_ = len(P); per = 0; b0 = len(s.V); sz = 26.0 if k < 3 else 30.0; off = tone[0] * 7
        for i in range(n_):
            a, b = P[i], P[(i + 1) % n_]
            if near and s.windows(a, b, z0, z1, k, tone): continue
            L = math.hypot(b[0] - a[0], b[1] - a[1]); q = len(s.V); bays = max(1, round(L / (sz / 8))) / 8; s.V += [(a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], z1), (a[0], a[1], z1)]; v0, v1 = z0 / sz + round(off) / 8, z1 / sz + round(off) / 8; s.U += [(0, v0), (bays, v0), (bays, v1), (0, v1)]; s.F.append((q, q + 1, q + 2, q + 3)); s.M.append(k); s.T += [tone] * 4
        for t in tessellate_polygon([[Vector((*p, 0)) for p in P]]): q = len(s.V); s.V += [(*P[i], z1) for i in t] ; s.V.append((*P[t[2]], z1)); s.U += [(0, 0)] * 4; s.F.append((q, q + 1, q + 2, q + 3)); s.M.append(4); s.T += [tone] * 4
    def add(s, Q, m, tone):
        """quads as an (n, 4, 3) array"""
        q = sum(len(a) for a in s.XV) if s.XV else 0; Q = np.asarray(Q, np.float32).reshape(-1, 4, 3); s.XV.append(Q.reshape(-1, 3)); s.XM.append(np.full(len(Q), m, np.int32)); s.XT.append(np.tile(np.array(tone, np.float32), (len(Q) * 4, 1)))
    def windows(s, a, b, z0, z1, k, tone):
        """a wall with real openings: reveals, sills, frames, and panes that no longer sit quite true"""
        a, b = np.array(a), np.array(b); L = np.hypot(*(b - a)); u = (b - a) / L; nrm = np.array([u[1], -u[0]]); zb = max(z0, SEA - 5.0)
        if L < 2.6 or z1 - zb < 4: return False
        nb = max(1, int(round(L / (3.3, 3.0, 3.7)[k]))); nf = max(1, int(round((z1 - zb - 1.4) / (3.7, 3.5, 3.9)[k]))); w, h = L / nb, (z1 - zb - 1.4) / nf; ww, wh = w * (.52, .46, .50)[k], h * (.60, .58, .64)[k]; i, j = [q.ravel() for q in np.meshgrid(np.arange(nb), np.arange(nf))]; S0, Z = i * w, zb + j * h; x0, x1 = S0 + (w - ww) / 2, S0 + (w + ww) / 2; y0, y1 = Z + (h - wh) * .42, Z + (h - wh) * .42 + wh; d = .38
        P_ = lambda s_, z, dp: np.stack([a[0] + u[0] * s_ - nrm[0] * dp, a[1] + u[1] * s_ - nrm[1] * dp, z], -1); O = np.zeros_like(x0); q4 = lambda s0, s1, t0, t1, dp: np.stack([P_(s0, t0, dp), P_(s1, t0, dp), P_(s1, t1, dp), P_(s0, t1, dp)], 1)
        W_ = 5 + k; s.add(np.concatenate([q4(S0, x0, Z, Z + h, O), q4(x1, S0 + w, Z, Z + h, O), q4(x0, x1, Z, y0, O), q4(x0, x1, y1, Z + h, O)]), W_, tone); s.add(q4(np.zeros(1), np.full(1, L), np.full(1, z1 - 1.4), np.full(1, z1), np.zeros(1)), W_, tone); D_ = O + d
        s.add(np.concatenate([np.stack([P_(x0, y0, O), P_(x0, y1, O), P_(x0, y1, D_), P_(x0, y0, D_)], 1)[:, ::-1], np.stack([P_(x1, y0, O), P_(x1, y1, O), P_(x1, y1, D_), P_(x1, y0, D_)], 1), np.stack([P_(x0, y1, O), P_(x1, y1, O), P_(x1, y1, D_), P_(x0, y1, D_)], 1)[:, ::-1], np.stack([P_(x0, y0, O), P_(x1, y0, O), P_(x1, y0, D_), P_(x0, y0, D_)], 1)]), W_, [t * .8 for t in tone])
        n = len(x0); kind = gw.random(n); xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; half = [(x0, xm, y0, ym), (xm, x1, y0, ym), (x0, xm, ym, y1), (xm, x1, ym, y1)]
        for c, (e0, e1, f0, f1) in enumerate(half):               # four lights to a window, each with its own fate
            g_ = gw.random(n); out = (kind < .13) | (g_ < .10); bl = (~out) & (kind > .78) & (f0 >= ym - 1e-6 if c > 1 else gw.random(n) < .45); ok = ~out & ~bl; t = gw.normal(0, .012, (n, 4)); Q = np.stack([P_(e0, f0, D_ + t[:, 0]), P_(e1, f0, D_ + t[:, 1]), P_(e1, f1, D_ + t[:, 2]), P_(e0, f1, D_ + t[:, 3])], 1)
            for mk, mi, dd in ((ok, 8, 0), (bl, 10, 0), (out, 9, 1.2)):
                if mk.any(): s.add(Q[mk] - np.array([nrm[0], nrm[1], 0]) * dd, mi, (1, 1, 1))
        fr = .055; dp = D_ - .05; s.add(np.concatenate([q4(xm - fr, xm + fr, y0, y1, dp), q4(x0, x1, ym - fr, ym + fr, dp), q4(x0, x0 + fr * 1.6, y0, y1, dp), q4(x1 - fr * 1.6, x1, y0, y1, dp), q4(x0, x1, y1 - fr * 1.6, y1, dp), q4(x0, x1, y0, y0 + fr * 1.6, dp)]), 11, (1, 1, 1))
        so = -.20; si = np.stack([P_(x0 - .12, y0, O + so), P_(x1 + .12, y0, O + so), P_(x1 + .12, y0, D_), P_(x0 - .12, y0, D_)], 1); s.add(np.concatenate([si, q4(x0 - .12, x1 + .12, y0 - .22, y0, O + so)]), W_, [t * 1.12 for t in tone])
        for z, th, pr in [(z1 - 1.3, 1.3, .55), (z1 - 1.9, .35, .30)] + [(zb + h * m_, .32, .22) for m_ in (range(4, nf, 6) if k != 1 else range(3, nf, 9))]:     # cornice and string courses
            A = np.array([-.2 if pr > .4 else 0.0]); B_ = np.array([L + (.2 if pr > .4 else 0.0)]); o = np.array([-pr]); zz, zt = np.array([z]), np.array([z + th]); s.add(np.concatenate([q4(A, B_, zz, zt, o), np.stack([P_(A, zt, o), P_(B_, zt, o), P_(B_, zt, o * 0), P_(A, zt, o * 0)], 1), np.stack([P_(A, zz, o), P_(B_, zz, o), P_(B_, zz, o * 0), P_(A, zz, o * 0)], 1)[:, ::-1]]), W_, tone)
        return True
    def make(s, name):
        o = np_mesh(name, np.array(s.V), np.array(s.F), None, 'city', np.array(s.U)); me = o.data; [me.materials.append(m) for m in FM + [RM]]; me.polygons.foreach_set('material_index', np.array(s.M, np.int32)); a = me.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.array(s.T, np.float32), np.ones((len(s.T), 1), np.float32)], 1).ravel())
        if s.XV: V = np.concatenate(s.XV); F_ = np.arange(len(V)).reshape(-1, 4); q = np_mesh(name + '_near', V, F_, None, 'city'); mq = q.data; [mq.materials.append(m) for m in FM + [RM] + WALL + [PANE, GONE, BLIND, FRAME]]; mq.polygons.foreach_set('material_index', np.concatenate(s.XM)); t = np.concatenate(s.XT); ca_ = mq.color_attributes.new('tone', 'FLOAT_COLOR', 'POINT'); ca_.data.foreach_set('color', np.concatenate([t, np.ones((len(t), 1), np.float32)], 1).ravel()); print('near faces', len(F_))
        return o
B = Block(); top = []; tanks = []; units = []
for o in (0, 5000, 10000):
    for q in json.load(open(f'{W}/site/nyc/b{o}.json')):
        hh = float(q.get('height_roof') or 0) * .3048; g = float(q.get('ground_elevation') or 30) * .3048
        if hh < SEA - g + 1: continue
        for poly in q['the_geom']['coordinates']:
            P = [loc(*c[:2]) for c in poly[0][:-1]]; cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)
            if (abs(cx) < 75 and abs(cy) < 45 and hh > 300) or (abs(cx - 583) < 48 and abs(cy - 727) < 48 and hh > 200) or (hh > 395 and 380 < cy < 760) or len(P) < 3: continue
            ar = sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P))) / 2
            if ar < 0: P = P[::-1]; ar = -ar
            if ar < 30: continue
            v = r.uniform(.62, 1.10); warm = r.uniform(-.06, .08); tone = (v * (1 + warm), v, v * (1 - warm)); k = 3 if hh > 120 and r.random() < .55 or hh > 230 else r.choice((0, 0, 1, 1, 2)); B.prism(P, g - 2, g + hh, k, tone); w_ = math.sqrt(ar)
            if ar > 150 and hh > 30:
                for _ in range(r.randrange(1, 4)): sx, sy, sz = r.uniform(.12, .32) * w_, r.uniform(.12, .32) * w_, r.uniform(3, 8); units.append(((cx + r.uniform(-.18, .18) * w_, cy + r.uniform(-.18, .18) * w_, g + hh + sz / 2), (sx, sy, sz), 0))
                if hh < 110 and r.random() < .55: tanks.append((cx + r.uniform(-.22, .22) * w_, cy + r.uniform(-.22, .22) * w_, g + hh))
def setbacks(cx, cy, tiers, k=2, tone=(1.05, 1.0, .92)):
    for (w_, d_), z0, z1 in tiers: B.prism([(cx - w_ / 2, cy - d_ / 2), (cx + w_ / 2, cy - d_ / 2), (cx + w_ / 2, cy + d_ / 2), (cx - w_ / 2, cy + d_ / 2)], z0, z1, k, tone)
ex, ey = loc(-73.98566, 40.74844)          # the Empire State Building, stepped as it is
setbacks(ex, ey, (((129, 57), 10, 36), ((104, 52), 36, 92), ((86, 48), 92, 118), ((74, 41), 118, 290), ((60, 41), 118, 312), ((46, 34), 312, 332), ((34, 26), 332, 344)))
st = pm('mast', (.40, .39, .37), .35, .7); lathe('mast', (ex, ey, 0), [(9, 344), (9, 352), (6.2, 354), (6.2, 384), (5.0, 388), (4.2, 394), (2.0, 397), (1.0, 399), (.8, 432), (.3, 446), (.02, 454)], st, 'city', 24); [obox('wing', (ex + math.cos(a) * 7.2, ey + math.sin(a) * 7.2, 366), (4.4, 1.4, 36), a, st, 'city') for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
hx, hy = loc(-73.97543, 40.75162)          # the Chrysler Building
setbacks(hx, hy, (((60, 60), 10, 70), ((44, 44), 70, 115), ((33, 27), 115, 238), ((27, 33), 115, 238), ((30, 30), 115, 244)), 0, (1.05, 1.02, .98)); cr = vary(pm('crown', (.60, .61, .62), .26, 1.0), (.46, .47, .48), (.70, .70, .70), .35, stretch=(1, 1, .2), detail=5); cg = pm('crownglass', (.012, .013, .016), .15)
cd_ = pm('crowndark', (.16, .16, .17), .34, 1.0); AH = (13.4, 11.9, 10.3, 8.6, 6.9, 5.1, 3.3); DP = (16.6, 14.9, 13.1, 11.2, 9.2, 7.0, 4.7); AZ = (257.5, 265.5, 272.5, 279, 285, 290.3, 294.6); ZB = 236.0          # seven steel arches on each face, every one set back from the last
for k in range(7):
    arc = [(AH[k] * math.cos(t), ZB + (AZ[k] - ZB) * max(0.0, math.sin(t)) ** .86) for t in np.linspace(0, math.pi, 41)]; inner = [(x * .90, ZB + (z - ZB) * .955) for x, z in arc]
    for ax in (0, 1):
        for nm, pr, d_ in (('arch', arc, DP[k]), ('rib', inner, DP[k] + .45)):
            if pr: o = profile_y(f'{nm}{k}{ax}', pr, -d_, d_, cr if nm == 'rib' else cd_, 'city'); o.location = (hx, hy, 0); o.rotation_euler = (0, 0, ax * math.pi / 2)
        V = []; F = []; m_ = (9, 9, 7, 7, 5, 5, 3)[k]
        for sd_ in (-1, 1):
            y = sd_ * (DP[k] + .52)
            for i in range(m_):                               # the triangular windows, fanned round the arch
                t = math.pi * (i + .5) / m_; c, s_ = math.cos(t), max(.02, math.sin(t)); px, pz = AH[k] * .66 * c, ZB + (AZ[k] - ZB) * .82 * s_ ** .86; ox, oz = Vector((c * .55, s_)).normalized(); w_ = 1.9 * AH[k] / 13.4 + .5; h_ = w_ * 1.7; q = len(V); V += [(px - oz * w_ * .55, y, pz + ox * w_ * .55), (px + oz * w_ * .55, y, pz - ox * w_ * .55), (px + ox * h_, y, pz + oz * h_)]; F.append((q, q + 1, q + 2))
        o = np_mesh(f'cw{k}{ax}', np.array(V), np.array(F), cg, 'city'); o.location = (hx, hy, 0); o.rotation_euler = (0, 0, ax * math.pi / 2)
lathe('spire', (hx, hy, 0), [(3.0, 288), (2.1, 294), (1.25, 300), (.75, 309), (.35, 320), (.08, 331)], cr, 'city', 12); B.make('midtown'); boxes('units', units, scan('unit', 'metal_plate_02', 3, .01, (.6, .58, .55), metal=.3, coord='World'), 'city')
wd = scan('tankw', 'weathered_planks', 3, .02, (.7, .6, .5), coord='World')
for x, y, z in tanks[:900]: lathe('tank', (x, y, z), [(1.9, 3), (1.95, 6.8), (2.1, 6.9), (.1, 8.4)], wd, 'city', 12)
box('sea', (-6000, -6000, SEA - 40), (6000, 6000, SEA), water('sea', (.012, .022, .022), ((.035, 1.1), (.22, .28), (1.3, .05)), .05), 'water')
S = Vector((-1, .004, .058)).normalized()          # the July evening when the sun sets straight down the cross streets
gradient_sky([(0, (1.0, .42, .14)), (.04, (1.0, .50, .24)), (.12, (.78, .47, .38)), (.30, (.36, .36, .47)), (.60, (.13, .20, .36)), (1, (.05, .09, .20))], .85, (S, (1, .50, .18), 5.0)); sunlamp(S, 9.0, (1, .55, .24), .8)
sd = emit('sd', (1, .66, .34), 260); sd.cycles.emission_sampling = 'NONE'; ball('sd', tuple(S * 9000 + Vector((0, 683.5, 0))), 9000 * math.tan(math.radians(.34)), sd, 'fx', 32)
fog((-3500, -2500, SEA), (2600, 2500, SEA + 420), .0024, (1, .97, .94), .72, fall=(SEA, 58))
bird = np_mesh('bird', np.array([(-.02, .16, 0), (.02, .16, 0), (0, -.2, 0), (-.55, .02, .12), (.55, .02, .12), (-.02, -.06, 0), (.02, -.06, 0)]), np.array([(0, 2, 1), (0, 3, 5), (1, 6, 4)]), pm('bk', (.02, .02, .022), .9), None); fl = [(r.gauss(800, 60), r.gauss(690, 13), SEA + r.gauss(64, 13)) for _ in range(140)]; scatter('flock', fl, [r.uniform(1.2, 1.9) for _ in fl], [r.uniform(1.4, 2.4) for _ in fl], bird, 'fx')
bpy.data.objects['flock'].location = (0, 0, 0); key(bpy.data.objects['flock'], 'location', [(-1, 0), (n, 70)], 0); lin(bpy.data.objects['flock'])
stage(.35, 72, .02, .35)
ST = 683.5                                  # Forty-second Street, open from river to river
fly(n, lambda t, f: dict(pos=(mix(1245, 1300, ease(t)), ST + mix(3, 6, t), SEA + mix(4.0, 196, soft(t * .97 + .03) ** 1.15)), to=(200, ST + mix(14, -205, soft(t)), SEA + mix(92, 118, soft(t))), roll=mix(-1.2, .3, ease(t))), lens=22)
roll_film('NY', n, args)
