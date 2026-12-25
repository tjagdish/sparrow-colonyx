"""The helocraft: "twin rotors that lift, then tilt forward" (ch 19, 44). About 17 m long, built from smooth sections so light runs along it."""
from scan import *
from scipy.interpolate import PchipInterpolator as PI_
def loft(name, keys, m, coll, rings=70, n=56, glass=None, gm=None, frame=None):
    """keys: (x, half width, z low, z high, squareness). glass(x, th) picks the panes: they become their own dark sheet set a little proud, with the skin showing between."""
    K = np.array(sorted(keys)); xs = np.linspace(K[0, 0], K[-1, 0], rings); f = [PI_(K[:, 0], K[:, i])(xs) for i in range(1, 5)]; th = np.linspace(0, 2 * np.pi, n, endpoint=False); c, s = np.cos(th), np.sin(th); V = []
    for i, x in enumerate(xs): e = f[3][i]; V.append(np.stack([np.full(n, x), f[0][i] * np.sign(c) * np.abs(c) ** e, (f[1][i] + f[2][i]) / 2 + (f[2][i] - f[1][i]) / 2 * np.sign(s) * np.abs(s) ** e], 1))
    V = np.concatenate(V); Q = np.array([(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(rings - 1) for j in range(n)])[:, ::-1]; O = []
    if glass is not None:
        cx = V[Q].mean(1); t = np.degrees(np.array([th[(q[3] % n)] for q in Q]) + np.pi / n) % 360; pick = np.array([glass(x[0], a) for x, a in zip(cx, t)]); G = Q[pick]; cen = np.array([0, 0, 1.0]); d = V - np.stack([V[:, 0], 0 * V[:, 0], np.interp(V[:, 0], xs, (f[1] + f[2]) / 2)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-6; O.append(np_mesh(name + '.glass', V + d * .012, G, gm, coll, smooth=True))
    O.append(np_mesh(name, V, Q, m, coll, smooth=True)); return O
def helocraft(coll='craft', spin=1.35, n=48, tilt=0.0, nav=1.0):
    """returns (body, [nacelle, nacelle]); nose along +x, wheels at z = 0 when gear is down"""
    C.setdefault(coll, None) if False else None
    skin = soften(over(scan('hskin', 'blue_metal_plate', 1.7, .0035, (.30, .33, .33), metal=.30, sat=.25), (.045, .045, .045), .50, .74, 1.3, .55), .012); dark = pm('hdark', (.018, .019, .021), .42); glass = pm('hglass', (.006, .008, .010), .04); rubb = pm('hrub', (.02, .02, .02), .8); met = pm('hmet', (.42, .42, .43), .32, .95); hotm = emit('hexh', (1, .30, .06), 7)
    e = bpy.data.objects.new('heli', None); C[coll].objects.link(e); O = []; a = O.append
    def cock(x, t):
        if 6.05 < x < 7.55 and (18 < t < 62 or 66 < t < 87 or 93 < t < 114 or 118 < t < 162): return True            # windscreen and side panes, posts between
        if 4.95 < x < 5.90 and (14 < t < 48 or 132 < t < 166): return True
        if 7.75 < x < 8.45 and (-1 < t < 24 or 156 < t < 181 or 336 < t < 361): return True                       # chin windows
        return any(abs(x - w) < .19 and (12 < t < 33 or 147 < t < 168) for w in (3.3, 1.7, .1, -1.5))
    O += loft('fus', [(8.95, .06, 1.25, 1.40, .85), (8.75, .42, .92, 1.72, .85), (8.1, .82, .62, 2.10, .82), (7.2, 1.06, .46, 2.62, .78), (6.2, 1.20, .40, 3.02, .72), (5.0, 1.26, .38, 3.18, .66), (2.5, 1.28, .38, 3.22, .62), (-2.2, 1.28, .38, 3.22, .62), (-4.2, 1.20, .72, 3.18, .66), (-6.6, .82, 1.62, 3.02, .74), (-8.6, .40, 2.30, 2.86, .85), (-9.3, .10, 2.50, 2.76, .9)], skin, coll, 260, 220, glass=cock, gm=glass)
    for s in (-1, 1):
        for q in loft('spon', [(2.9, .02, .60, .70, .9), (2.3, .30, .34, 1.02, .8), (.8, .46, .22, 1.18, .75), (-2.2, .46, .22, 1.18, .75), (-3.6, .22, .42, 1.0, .85), (-4.2, .02, .70, .80, .9)], skin, coll, 26, 28): q.location = (0, s * 1.34, 0); a(q)
        a(box('nose', (4.2, s * .10 - .04, .02), (4.3, s * .10 + .04, .9), met, coll, .01)); a(cyl('wh', (0, 0), .30, -.11, .11, rubb, coll, 28, .04)); O[-1].rotation_euler = (math.radians(90), 0, 0); O[-1].location = (4.25, s * .24, .30); a(cyl('wh', (0, 0), .36, -.14, .14, rubb, coll, 28, .05)); O[-1].rotation_euler = (math.radians(90), 0, 0); O[-1].location = (-1.6, s * 1.62, .36); a(tube('leg', [(-1.6, s * 1.45, 1.0), (-1.6, s * 1.56, .40)], .06, met, coll, 12))
        fv = obj_from('fin', [(-9.5, s * 2.75 + q, z) if k == 0 else (-7.7 + (.35 if z > 3 else 0), s * 2.75 + q, z) for z in (1.9, 4.75) for k in (0, 1) for q in (-.07, .07)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 2, 6, 4), (1, 5, 7, 3), (0, 4, 5, 1), (2, 3, 7, 6)], skin, coll); a(fv)
    # wing, tailplane: thin sections with a rounded leading edge
    def foil(name, x0, chord, thick, y0, y1, z0, z1, m):
        t = np.linspace(0, 1, 22); yt = 5 * thick * (.2969 * np.sqrt(t) - .126 * t - .3516 * t ** 2 + .2843 * t ** 3 - .1036 * t ** 4); P_ = np.concatenate([np.stack([x0 - chord * t, yt * chord], 1), np.stack([x0 - chord * t, -yt * chord], 1)[::-1][1:-1]]); k = len(P_); V = np.array([(p[0], y, p[1] + z) for y, z in ((y0, z0), (y1, z1)) for p in P_]); F_ = np.array([(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)]); return np_mesh(name, V, F_, m, coll, smooth=True)
    a(foil('wing', 1.35, 2.6, .19, -6.7, 6.7, 3.22, 3.22, skin)); a(foil('tailp', -7.7, 1.75, .12, -2.8, 2.8, 2.72, 2.72, skin)); a(box('spine', (-2.6, -.62, 3.12), (2.0, .62, 3.50), skin, coll, .16)); a(tube('probe', [(7.4, .62, 1.7), (9.6, .72, 1.62), (10.6, .74, 1.60)], .045, met, coll, 14)); a(tube('ant', [(-3.4, 0, 3.2), (-3.7, 0, 3.75)], .02, dark, coll, 8)); a(box('turret', (7.0, -.2, .18), (7.5, .2, .5), dark, coll, .12)); a(box('door', (3.95, -1.315, .72), (4.75, -1.27, 2.45), dark, coll, .03))
    N_ = []
    for s in (-1, 1):
        na = bpy.data.objects.new('nac', None); C[coll].objects.link(na); na.parent = e; na.location = (0, s * 6.95, 3.22); na.rotation_euler = (0, math.radians(tilt), 0); N_.append(na)
        o = lathe('nc', (0, 0, 0), [(.02, -2.55), (.38, -2.50), (.52, -2.2), (.72, -1.2), (.80, -.1), (.76, .9), (.62, 1.7), (.46, 2.2), (.40, 2.35)], skin, coll, 40); o.parent = na; o.scale = (1.18, .92, 1); o = lathe('exh', (0, 0, 0), [(.40, -2.56), (.36, -2.3), (.02, -2.28)], hotm, coll, 28); o.parent = na; o = lathe('spin', (0, 0, 0), [(.42, 2.35), (.40, 2.62), (.28, 2.92), (.10, 3.12), (.01, 3.15)], dark, coll, 32); o.parent = na; o = box('intake', (.45, -.34, .55), (1.12, .34, 1.45), dark, coll, .12); o.parent = na
        ro = bpy.data.objects.new('rot', None); C[coll].objects.link(ro); ro.parent = na; ro.location = (0, 0, 2.66)
        for k in range(3):
            q = bpy.data.objects.new('bp', None); C[coll].objects.link(q); q.parent = ro; q.rotation_euler = (0, 0, math.tau * k / 3); R0, V, F_ = np.linspace(.35, 5.75, 16), [], []
            for i, x in enumerate(R0): u = (x - .35) / 5.4; ch = .30 + .34 * min(1, u * 5) - .22 * u; tw = math.radians(34 * (1 - u) ** 1.3 + 4); zc = .16 * u ** 2; V += [(x, cy * math.cos(tw) - cz * math.sin(tw), zc + cy * math.sin(tw) + cz * math.cos(tw)) for cy, cz in ((ch * .5, 0), (ch * .1, .035), (-ch * .5, 0), (ch * .1, -.03))]
            for i in range(15): F_ += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
            o = np_mesh('bl', np.array(V), np.array(F_), dark, coll, smooth=True); o.parent = q
        for f in (-1, n): ro.rotation_euler = (0, 0, s * f * spin); ro.keyframe_insert('rotation_euler', frame=f)
        lin(ro); nl = ball('nav', (0, 0, 0), .055, emit(f'nav{s}', (1, .03, .02) if s > 0 else (.05, 1, .30), 260 * nav), coll, 12); nl.parent = na; nl.location = (.2, s * .84, 0)
    st = ball('strobe', (-9.35, 0, 2.95), .05, emit('strobe', (1, 1, 1), 300 * nav), coll, 12); a(st); a(ball('belly', (.5, 0, .30), .05, emit('belly', (1, .05, .03), 200 * nav), coll, 12)); cab = emit('cab', (1, .52, .22), .55)
    for o in O:
        if o.parent is None: o.parent = e
    return e, N_
