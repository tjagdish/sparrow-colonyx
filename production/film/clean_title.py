"""Dan's lettering redrawn exactly: straight lines and even round corners, laid over the tracing of his own logo. site/title.json -> site/title_clean.json (and out/film/title_lines.png to compare)."""
import json, math, numpy as np; from PIL import Image, ImageDraw
D = json.load(open('site/title.json')); T = D['title']; k = 1700 / T['w']; Y0 = 40 + T['h'] * k + 50
def R(P):
    """polygon with a radius at each corner"""
    o = []; n = len(P)
    for i in range(n):
        p, a, b = [np.array(P[j][:2], float) for j in (i, i - 1, (i + 1) % n)]; r = P[i][2] if len(P[i]) > 2 else 0
        if not r: o.append(p); continue
        u, v = (a - p) / np.hypot(*(a - p)), (b - p) / np.hypot(*(b - p)); h = math.acos(np.clip(u @ v, -1, 1)) / 2; t = min(r / math.tan(h), .499 * min(np.hypot(*(a - p)), np.hypot(*(b - p)))); s, e = p + u * t, p + v * t
        for q in np.linspace(0, 1, 28): w = q; c = 1 / math.sin(h) - 1; m = 2 * math.sin(h) ; B = (1 - w) ** 2 * s + 2 * w * (1 - w) * math.sin(h) * p + w * w * e; o.append(B / ((1 - w) ** 2 + 2 * w * (1 - w) * math.sin(h) + w * w))
    return o
S = [(238, 376), (60, 376, 47), (60, 477.5, 38), (200, 489.5, 13), (200, 526.5, 14), (68, 526.5), (54.5, 560), (242, 560, 47), (242, 458.5, 38), (102, 446.5, 13), (102, 409.5, 13), (227.5, 409.5)]
P_ = [(282, 376), (473, 376, 46), (473, 497, 46), (324, 497), (324, 560), (282, 560)]; Pi = [(324, 409.5), (432, 409.5, 18), (432, 463.5, 18), (324, 463.5)]
A = [(561.5, 376), (611, 376), (700, 560), (654, 560), (637, 523), (530.5, 523), (513, 560), (469, 560)]; Ai = [(585.5, 411.5), (622.5, 491.5), (547.5, 491.5)]
Rr = lambda dx: [(731 + dx, 376), (920 + dx, 376, 46), (920 + dx, 488, 40), (866 + dx, 493), (927 + dx, 560), (875.5 + dx, 560), (793.5 + dx, 463.5), (881 + dx, 463.5, 18), (881 + dx, 409.5, 18), (772 + dx, 409.5), (772 + dx, 560), (731 + dx, 560)]
O = [(1186, 376, 47), (1384, 376, 47), (1384, 560, 47), (1186, 560, 47)]; Oi = [(1226, 409.5, 20), (1345, 409.5, 20), (1345, 526.5, 20), (1226, 526.5, 20)]
W = [(1404, 376), (1447, 376), (1490.5, 505), (1535, 376), (1571, 376), (1614.5, 505), (1658.5, 376), (1700, 376), (1634.5, 560), (1595.5, 560), (1552.5, 432), (1508.5, 560), (1469.5, 560)]
L = [R(q) for q in (S, P_, Pi, A, Ai, Rr(0), Rr(230.5), O, Oi, W)]; out = [[((x - 30) / k, (Y0 - y) / k) for x, y in l] for l in L]
json.dump(dict(D, title=dict(T, loops=out)), open('site/title_clean.json', 'w')); im = Image.new('RGB', (1760, 270)); dr = ImageDraw.Draw(im); f = lambda l: [(30 + x * k, 40 - y * k - 25) for x, y in l]
for l in T['loops']: dr.line(f(l) + f(l)[:1], fill=(255, 70, 60), width=3)
for l in out: dr.line(f(l) + f(l)[:1], fill=(120, 255, 255), width=1)
im.save('out/film/title_lines.png')
