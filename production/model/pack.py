"""Turns the finished faces into web pictures at three sizes, and works out where each marked thing is seen. python3 model/pack.py"""
import sys, os, json, math; sys.path.insert(0, 'model'); from plan import *
try: from PIL import Image
except ImportError: Image = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FROM = os.environ.get('FROM', 'faces')
FACES = ('px', 'nx', 'py', 'ny', 'pz', 'nz')
TIERS = dict(hi=(2560, 95), half=(1280, 92), lo=(320, 70))
# the twelve joins: face and side, its neighbour and side, and whether the neighbour's edge runs the other way
JOINS = [('pz', 'R', 'px', 'L', 0), ('px', 'R', 'nz', 'L', 0), ('nz', 'R', 'nx', 'L', 0), ('nx', 'R', 'pz', 'L', 0), ('pz', 'B', 'ny', 'T', 0), ('ny', 'R', 'px', 'B', 0), ('ny', 'L', 'nx', 'B', 1), ('ny', 'B', 'nz', 'B', 1), ('pz', 'T', 'py', 'B', 0), ('py', 'R', 'px', 'T', 1), ('py', 'L', 'nx', 'T', 0), ('py', 'T', 'nz', 'T', 1)]
def even(F, reach=110, soft=61):
    """Each face is denoised by itself, so tone can step at a join. Half the step goes to each side and fades out."""
    import numpy as np
    def strip(a, s): return dict(L=a, R=a[:, ::-1], T=a.transpose(1, 0, 2), B=a[::-1].transpose(1, 0, 2))[s]        # along the edge, then inward (a view)
    k = np.ones(soft) / soft; fade = (.5 + .5 * np.cos(np.linspace(0, math.pi, reach)))[None, :, None]; out = []
    for a, sa, b, sb, flip in JOINS:
        A, B = strip(F[a], sa), strip(F[b], sb); x, y = A[:, 0].copy(), B[:, 0].copy(); y = y[::-1] if flip else y; d = y - x; d = np.stack([np.convolve(np.pad(np.clip(d[:, i], -9, 9), soft // 2, 'edge'), k, 'valid') for i in range(3)], 1)[:, None]
        A[:, :reach] += d / 2 * fade; B[:, :reach] -= (d[::-1] if flip else d) / 2 * fade; out.append((a + sa, b + sb, float(np.abs(x - y).mean())))
    return out
def scene(sc):
    import numpy as np
    F = {}
    for k in FACES:
        im = np.asarray(Image.open(f'{ROOT}/out/{FROM}/{sc}_{k}.png').convert('RGB')).astype(np.float32); w = im.shape[0]; n = round(w * 32 / 33); p = (w - n) // 2; F[k] = im[p:p + n, p:p + n].copy()
    before = even(F); rng = np.random.default_rng(1)
    for k in FACES:
        im = Image.fromarray(np.clip(F[k] + rng.random(F[k].shape, np.float32), 0, 255).astype(np.uint8))
        for t, (sz, q) in TIERS.items():
            d = f'{ROOT}/page/faces/{sc}/{t}'; os.makedirs(d, exist_ok=True); (im if im.size[0] == sz else im.resize((sz, sz), Image.LANCZOS)).save(f'{d}/{k}.webp', quality=q, method=5)
    return sc, before
def look(st, p):
    f = az(st['az']); d = [p[i] - st['pos'][i] for i in range(3)]; v = (d[0] * f[1] - d[1] * f[0], d[2], d[0] * f[0] + d[1] * f[1]); n = math.sqrt(sum(c * c for c in v)); return [round(c / n, 4) for c in v]
def far(st, a, el): d = az(a); return look(st, [st['pos'][i] + (d[0] * math.cos(math.radians(el)), d[1] * math.cos(math.radians(el)), math.sin(math.radians(el)))[i] * 1e5 for i in range(3)])
a0 = 294.0; rr = R_DECK * math.cos(math.radians(22.5)) - .20; cup = [az(a0)[i] * rr + az(a0 + 90)[i] * .52 for i in (0, 1)] + [DECK + .905 + .10]
P = dict(tower=dict(road=look(STATION_TOWER, (-400, 104, 1.2)), mesas=far(STATION_TOWER, 283.5, 1.55), cup=look(STATION_TOWER, cup)), dome=dict(clover=look(STATION_DOME, (DESK[0] - .225, DESK[1] + .0, 1.085)), tomato=look(STATION_DOME, (-1.17, -13.6, 1.35)), screen=look(STATION_DOME, (.42, -17.05, 1.14)), notebook=look(STATION_DOME, (-.50, -17.18, .785))))
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as ex:
        for sc, js in ex.map(scene, sys.argv[1:] or ('tower', 'dome')): print(sc, 'joins, pixel difference before evening:', ' '.join(f'{a}-{b} {d:.1f}' for a, b, d in js))
    open(f'{ROOT}/page/places.json', 'w').write(json.dumps(P, indent=1)); print('pictures', sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(f'{ROOT}/page/faces') for f in fs) // 1024, 'KB')
