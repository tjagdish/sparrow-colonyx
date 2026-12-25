"""gas.py <name> [scale] [--keep] : burning gas, simulated. Hot gas rises, burns, swirls, cools into smoke.
   Collocated grid, MacCormack advection (numba), exact pressure solve by FFT (ground and lid are mirrors, the sides wrap round), vorticity confinement.
   Writes out/film/sim/<name>/<frame>.npy, half floats (nz, ny, nx, 2): smoke density, flame heat; and sheet.jpg to look at.   Shots load it with gasvol() in gasvol.py."""
import numpy as np, numba as nb, scipy.fft as F, sys, os, time, json, math; from PIL import Image
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); name = sys.argv[1]; SC = float(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2][0] != '-' else 1.0; D = f'{W}/out/film/sim/{name}'; os.makedirs(D, exist_ok=True); f4 = np.float32
P = json.load(open(f'{W}/film/gas.json'))[name]; dx = P['dx'] / SC; lo, hi = np.array(P['lo'], float), np.array(P['hi'], float); N = [F.next_fast_len(int(round((b - a) / dx)), real=True) for a, b in zip(lo, hi)]; nx, ny, nz = N; print('grid', nx, ny, nz, round(nx * ny * nz / 1e6, 1), 'M cells')
rng = np.random.default_rng(P.get('seed', 1)); X = (lo[0] + (np.arange(nx) + .5) * dx).astype(f4); Y = (lo[1] + (np.arange(ny) + .5) * dx).astype(f4); Z = (lo[2] + (np.arange(nz) + .5) * dx).astype(f4)
@nb.njit(parallel=True, fastmath=True)
def samp(q, u, v, w, s, out, mn, mx):
    """q pulled back along the flow by s; also the smallest and largest corner seen, to keep the correction honest"""
    nz, ny, nx = q.shape
    for k in nb.prange(nz):
        for j in range(ny):
            for i in range(nx):
                x = i - s * u[k, j, i]; y = j - s * v[k, j, i]; z = k - s * w[k, j, i]; z = min(max(z, 0.), nz - 1.001); fx = math.floor(x); fy = math.floor(y); k0 = int(z); tx = x - fx; ty = y - fy; tz = z - k0; i0 = int(fx) % nx; j0 = int(fy) % ny; i1 = i0 + 1 if i0 + 1 < nx else 0; j1 = j0 + 1 if j0 + 1 < ny else 0; k1 = k0 + 1
                a, b, c, d, e, f, g, h = q[k0, j0, i0], q[k0, j0, i1], q[k0, j1, i0], q[k0, j1, i1], q[k1, j0, i0], q[k1, j0, i1], q[k1, j1, i0], q[k1, j1, i1]
                out[k, j, i] = ((a * (1 - tx) + b * tx) * (1 - ty) + (c * (1 - tx) + d * tx) * ty) * (1 - tz) + ((e * (1 - tx) + f * tx) * (1 - ty) + (g * (1 - tx) + h * tx) * ty) * tz; mn[k, j, i] = min(a, b, c, d, e, f, g, h); mx[k, j, i] = max(a, b, c, d, e, f, g, h)
@nb.njit(parallel=True, fastmath=True)
def fix(q, a, b, mn, mx, out):
    for k in nb.prange(q.shape[0]):
        for j in range(q.shape[1]):
            for i in range(q.shape[2]): out[k, j, i] = min(max(a[k, j, i] + .5 * (q[k, j, i] - b[k, j, i]), mn[k, j, i]), mx[k, j, i])
T1, T2, T3, T4, T5, T6 = [np.zeros((nz, ny, nx), f4) for _ in range(6)]
def advect(q, u, v, w, s):
    samp(q, u, v, w, s, T1, T3, T4); samp(T1, u, v, w, -s, T2, T5, T6); out = np.empty_like(q); fix(q, T1, T2, T3, T4, out); return out
kx = F.fftfreq(nx, 1 / nx).astype(f4) * 2 * np.pi / nx; ky = F.fftfreq(ny, 1 / ny).astype(f4) * 2 * np.pi / ny; kz = F.rfftfreq(2 * nz, 1 / (2 * nz)).astype(f4) * np.pi / nz; KZ, KY, KX = np.meshgrid(kz, ky, kx, indexing='ij', sparse=True); K2 = KX ** 2 + KY ** 2 + KZ ** 2; SMO = np.exp(-(K2 / (np.pi * .72) ** 2) ** 3).astype(f4); K2[0, 0, 0] = 1        # the finest ripples of the flow are grid noise, not gas
ft = lambda a: F.fftn(F.rfft(a, axis=0, workers=10), axes=(1, 2), workers=10); it = lambda a: F.irfft(F.ifftn(a, axes=(1, 2), workers=10), n=2 * nz, axis=0, workers=10)[:nz].astype(f4)
def project(u, v, w, div=None):
    """the part of the flow that neither piles up nor thins out; div asks for expansion where gas is burning"""
    U, V, Q = ft(np.concatenate([u, u[::-1]])), ft(np.concatenate([v, v[::-1]])), ft(np.concatenate([w, -w[::-1]])); ph = (KX * U + KY * V + KZ * Q)
    if div is not None: ph = ph + 1j * ft(np.concatenate([div, div[::-1]]))
    ph = ph / K2; return it((U - KX * ph) * SMO), it((V - KY * ph) * SMO), it((Q - KZ * ph) * SMO)
def grad(a): return np.gradient(a)
def confine(u, v, w, eps, dt):
    uz, uy, _ = np.gradient(u); vz, _, vx = np.gradient(v); _, wy, wx = np.gradient(w); a, b, c = wy - vz, uz - wx, vx - uy; m = np.sqrt(a * a + b * b + c * c); gz, gy, gx = np.gradient(m); l = np.sqrt(gx * gx + gy * gy + gz * gz) + 1e-4; gx /= l; gy /= l; gz /= l
    u += dt * eps * (gy * c - gz * b); v += dt * eps * (gz * a - gx * c); w += dt * eps * (gx * b - gy * a)
def noise(t, scale, seed, oct_=3):
    """smooth 3D noise drifting upward, for ragged fuel"""
    o = np.zeros((nz, ny, nx), f4); g = np.random.default_rng(seed)
    for _ in range(18):
        k = g.normal(size=3) / scale; o += np.cos(k[0] * X[None, None] + k[1] * Y[None, :, None] + k[2] * (Z[:, None, None] - t * P.get('lift', 5)) + g.uniform(0, 6.28) + t * g.normal() * 2.2).astype(f4)
    return o / 3.0
S0 = (nz, ny, nx); u, v, w = [np.zeros(S0, f4) for _ in range(3)]; u += P['wind'][0]; v += P['wind'][1]; rho, tmp, fuel = [np.zeros(S0, f4) for _ in range(3)]; sponge = np.clip((np.arange(nz) / nz - .86) / .14, 0, 1).astype(f4)[:, None, None]
sub = P.get('sub', 2); dt = 1 / 24 / sub; sheet = []; t0 = time.time(); warm = P['warm']; tot = warm + P['frames']
for fr in range(tot):
    t = fr / 24
    for _ in range(sub):
        t += dt
        if P['kind'] == 'burn':
            for i, (x, y, r, z0, z1, a) in enumerate(P['src']):
                if i == 0: nn = noise(t, P['rag'], 7)
                m = np.exp(-(((X[None, None] - x) / r) ** 2 + ((Y[None, :, None] - y) / (r * .72)) ** 2) ** 2) * ((Z > z0) & (Z < z1))[:, None, None]; m = m * np.clip(.35 + nn, 0, 1.4) * a * min(1, fr / 10); fuel += (m * dt * P['feed']).astype(f4); tmp = np.maximum(tmp, (m * .85).astype(f4)); w += (m * dt * P['jet']).astype(f4)
        elif P['kind'] == 'blast' and fr < P['on']:
            nn = noise(t, P['rag'], 7)
            for (x, y, z, r, a) in P['src']: m = np.exp(-((((X[None, None] - x)) ** 2 + ((Y[None, :, None] - y)) ** 2 + ((Z[:, None, None] - z)) ** 2) / r ** 2) ** 2) * np.clip(.7 + nn * .8, 0, 1.8) * a; fuel = np.maximum(fuel, (m * 1.4).astype(f4)); tmp = np.maximum(tmp, m.astype(f4))
            if fr == 0 and _ == 0:                       # the first shove outward, ragged
                for q, kk in ((u, 21), (v, 22), (w, 23)): q += (noise(0, 2.6, kk) * 9 * np.minimum(fuel, 1)).astype(f4)
                rr = np.sqrt(X[None, None] ** 2 + Y[None, :, None] ** 2 + (Z[:, None, None] - 1) ** 2) + 1; g0 = 26 * np.minimum(fuel, 1); u += (g0 * X[None, None] / rr).astype(f4); v += (g0 * Y[None, :, None] / rr).astype(f4); w += (g0 * (Z[:, None, None] + 2) / rr).astype(f4)
        burn = np.minimum(fuel, dt * P['rate'] * np.minimum(tmp * 1.6, 1.0)) * (tmp > .10); fuel -= burn; tmp += burn * P['heat']; rho += burn * P['soot']; cool = np.exp(-dt * (P['cool'] + P['cool4'] * tmp ** 3)); tmp *= cool; rho *= math.exp(-dt * P.get('fade', .05)); fuel *= math.exp(-dt * .3)
        w += dt * (P['buoy'] * tmp - P['weigh'] * rho); s = dt / dx
        for q, c in ((u, P['wind'][0]), (v, P['wind'][1]), (w, 0.0)): q -= sponge * (q - c) * .2
        confine(u, v, w, P['curl'], dt); u, v, w = project(u, v, w, burn * (P['puff'] / dt * dx) if P['puff'] else None)
        nu, nv, nw = advect(u, u, v, w, s), advect(v, u, v, w, s), advect(w, u, v, w, s); rho, tmp, fuel = advect(rho, u, v, w, s), advect(tmp, u, v, w, s), advect(fuel, u, v, w, s); u, v, w = nu, nv, nw
        rho *= 1 - sponge * .25; np.clip(tmp, 0, 3, out=tmp); np.clip(rho, 0, None, out=rho); np.clip(fuel, 0, None, out=fuel)
    if fr >= warm: np.save(f'{D}/{fr - warm:04d}.npy', np.stack([rho, tmp], -1).astype(np.float16))
    if fr % 12 == 11 or fr == tot - 1:
        a = np.exp(-np.cumsum(rho, 1) * dx * P['thick']); L = lambda c: (a * np.clip(tmp - .22, 0, None)[...] ** c).sum(1) * dx; e = np.stack([L(1.0) * .30, L(1.7) * .22, L(3.0) * .15], -1); lit = ((1 - a[:, -1]) * .16)[..., None] * np.array([1, .8, .68]); im = 1 - np.exp(-(e * P.get('show', 1) + lit)); sheet.append(Image.fromarray((np.clip(im[::-1], 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)).resize((int(300 * nx / nz), 300))); print(fr, 'frames', round(time.time() - t0), 's  speed', round(float(np.abs(w).max()), 1), 'm/s', flush=True)
json.dump(dict(lo=[float(x) for x in lo], hi=[float(a + n * dx) for a, n in zip(lo, N)], n=N, frames=P['frames']), open(f'{D}/grid.json', 'w'))
c = 4; w_, h_ = sheet[0].size; S = Image.new('RGB', (w_ * c, h_ * -(-len(sheet) // c))); [S.paste(i, ((k % c) * w_, (k // c) * h_)) for k, i in enumerate(sheet)]; S.save(f'{D}/sheet.jpg', quality=90); print('done', round(time.time() - t0), 's')
