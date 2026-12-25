"""Cuts, grades and titles the film. edit.py <draft|final> [out.mp4] [first:last]   Reads out/film/<shot>, film/audio/mix.wav"""
import numpy as np, sys, os, subprocess, math; from multiprocessing import Pool; from PIL import Image, ImageDraw, ImageFont, ImageFilter; from scipy.ndimage import gaussian_filter, gaussian_filter1d, label, find_objects
HERE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.dirname(HERE); sys.path.insert(0, HERE); from cut import *
MODE = sys.argv[1]; W, H = (1920, 800) if MODE == 'final' else (960, 400); OUT = f'{WK}/out/film'; K = W / 1920
#        gain r g b        contrast sat bloom streak vignette
G = dict(S01=((1.30, 1.33, 1.30), 1.14, 1.10, .35, 0, .5), S02=((1.0, .99, 1.0), 1.12, 1.08, .5, .15, .35), S03=((1.0, .97, .97), 1.12, 1.12, .13, .10, .3), S04=((1.0, 1.0, 1.02), 1.14, 1.0, .5, .1, .4), S05=((1.0, .97, .96), 1.12, 1.10, .14, .10, .35), S06=((1.06, 1.03, 1.05), 1.08, 1.08, .9, .6, .3), S07=((.98, 1.0, 1.05), 1.16, 1.05, .6, .25, .45), S08=((1.05, .96, .94), 1.1, 1.15, .8, .35, .5),
         S09=((1.30, 1.03, .84), 1.10, 1.10, .7, .4, .35), S10=((1.28, 1.02, .84), 1.14, 1.12, .7, .6, .4), S11=((1.03, .98, .90), 1.12, 1.0, .35, .25, .35), S12=((1.02, 1.04, 1.14), 1.08, .95, .5, .3, .35), S13=((.97, 1.0, 1.10), 1.16, 1.06, .9, .7, .4), S14=((1.03, .99, .96), 1.12, 1.05, .3, 0, .45), S15=((1.03, .97, .92), 1.10, 1.12, .22, .25, .35), S16=((1.03, .98, .98), 1.12, 1.12, .8, .8, .35), S17=((1.02, .98, .98), 1.12, 1.14, .45, .6, .3),
         S18=((1.0, 1.0, 1.04), 1.10, 1.05, .6, .3, .35), S19=((1.0, 1.0, 1.02), 1.08, 1.10, .7, .7, .3), S20=((1.0, 1.0, 1.05), 1.08, 1.10, .9, .8, .3), S21=((1.0, 1.0, 1.05), 1.06, 1.12, .9, .9, .25), S22=((1.0, 1.0, 1.03), 1.08, 1.0, .7, .9, .3), S23=((1.06, 1.05, 1.08), 1.10, 1.12, .4, .1, .45), A1=((1.10, 1.17, 1.24), 1.17, 1.24, .55, .15, .40), NY=((.98, .92, .88), 1.20, 1.14, .16, .10, .28), SH=((1.08, 1.05, 1.02), 1.16, 1.06, .5, .2, .42), RE=((.96, 1.02, 1.08), 1.12, 1.10, .7, .3, .40), FI=((1.01, 1.0, .98), 1.05, 1.08, .40, .28, .32), HB=((1.10, .97, .84), 1.18, 1.14, .3, .2, .32), PB=((1.03, 1.0, .98), 1.12, 1.10, .4, .15, .30), VP=((1.02, 1.0, .99), 1.10, 1.10, .45, .10, .30), LP=((1.0, 1.0, 1.05), 1.10, 1.10, .9, .8, .28), WH=((.92, 1.02, 1.06), 1.16, 1.12, .5, .1, .38), WI=((1.04, .98, 1.02), 1.12, 1.12, .4, .2, .30), MW=((1.02, 1.0, 1.05), 1.14, 1.12, .5, .1, .32), SP=((1.10, .97, .84), 1.14, 1.16, .35, .25, .30))
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); VIG = np.clip(((xx / W - .5) * 1.15) ** 2 + ((yy / H - .5) * .95) ** 2, 0, 1)[..., None] * 1.9
def src(shot, f):
    if MODE == 'final': p = f"{OUT}/{os.environ.get('ALT_' + shot, shot)}/{f:04d}.png"
    else: p = f'{OUT}/{shot}_draft/{f // 2 * 2:04d}.png'
    if not os.path.exists(p): return np.zeros((H, W, 3), np.float32) + np.array([.10, .02, .10], np.float32)
    im = Image.open(p).convert('RGB'); im = im if im.size == (W, H) else im.resize((W, H), Image.BICUBIC); return np.asarray(im).astype(np.float32) / 255
GAM = dict(A1=.80, S12=.90, S09=.80, S13=.88, S07=.92)
GRAIN = .0013      # no film grain (his note, 22 Dec): only a third of one step of brightness, so dark skies do not show bands
FLARE = dict(S06=(1.0, (1.0, .80, .58)), S17=(.75, (1.0, .74, .48)), S12=(.42, (1.0, .90, .74)))
def flare(a, shot):
    """The sun as a lens sees it: found in the picture, so it dims as something passes in front."""
    k, col = FLARE[shot]; s = a[::4, ::4].min(2); lab, n = label(s > (.93 if shot != 'S12' else .97))
    if not n: return a
    ar = np.bincount(lab.ravel())[1:].astype(float); ob = find_objects(lab)
    for j, (u, v) in enumerate(ob): p_, q_ = u.stop - u.start, v.stop - v.start; ar[j] *= (max(p_, q_) <= 2.2 * min(p_, q_) and ar[j] > .5 * p_ * q_ and ar[j] < 260 * K * K)       # round things only
    i = int(np.argmax(ar))
    if ar[i] < 5 * K * K * 4 / 4: return a
    yy4, xx4 = np.nonzero(lab == i + 1); cy, cx = yy4.mean() * 4 + 2, xx4.mean() * 4 + 2; amt = k * min(1, ar[i] / (24 * K * K * 4)) ** .6; dx, dy = (xx - cx) / K, (yy - cy) / K; r = np.sqrt(dx * dx + dy * dy); th = np.arctan2(dy, dx)
    g = .95 * np.exp(-r / 15) + .42 * np.exp(-r / 60) + .17 * np.exp(-r / 210) + .5 * np.exp(-r / 120) * np.abs(np.cos(th * 3 + .4)) ** 60; st = np.exp(-np.abs(dy) / 2.6) * np.exp(-np.abs(dx) / 520) * .62 + np.exp(-np.abs(dy) / 9) * np.exp(-np.abs(dx) / 260) * .20; gx, gy = W - cx, H - cy; gh = sum(q * np.exp(-(((xx - (cx + (gx - cx) * u)) / K) ** 2 + ((yy - (cy + (gy - cy) * u)) / K) ** 2) / (2 * z * z)) for u, z, q in ((.35, 16, .05), (.62, 34, .035), (1.15, 60, .03)))
    return a + amt * (g[..., None] * np.array(col, np.float32) + st[..., None] * np.array([.52, .74, 1.2], np.float32) + gh[..., None] * np.array([.5, .8, 1.0], np.float32)) * (1 - .55 * np.clip(a, 0, 1))
SUN3 = ([-8.807766e-10, 2.7610529e-07, -5.2215201e-05, 0.006406948, 0.0083180988, 810.9354], [-2.1328973e-08, 5.455665e-06, -0.00044443855, 0.021590947, -0.17947333, 134.37645])       # where the sun stands in S03, frame by frame
import json as _j
SUNS = {q: _j.load(open(f'{HERE}/sun_{q}.json')) for q in ('SP',) if os.path.exists(f'{HERE}/sun_{q}.json')}
def lowsun(a, f, shot='S03'):
    """A low sun is the brightest thing in the sky: warm glare round it, so it does not read as a pale moon."""
    sx, sy = SUNS[shot][min(f, len(SUNS[shot]) - 1)] if shot in SUNS else (np.polyval(SUN3[0], f), np.polyval(SUN3[1], f))
    r = np.hypot(xx / K - sx, yy / K - sy); g = .80 * np.exp(-r / 16) + .34 * np.exp(-r / 60) + .15 * np.exp(-r / 230); st = np.exp(-np.abs(yy / K - sy) / 2.4) * np.exp(-np.abs(xx / K - sx) / 300) * .16
    a = a * (1 - .13 * np.exp(-((r - 130) / 120) ** 2))[..., None]        # the sky round it steps back a little so it can shine
    return a + g[..., None] * np.array([1.0, .74, .42], np.float32) * (1 - .35 * np.clip(a, 0, 1)) + st[..., None] * np.array([1, .80, .62], np.float32)
def fringe(a, k=.0011):
    """A lens bends red a little less than blue: nothing at the centre, a hair at the edges."""
    out = a.copy()
    for c, z in ((0, 2 * k), (1, k)):
        im = Image.fromarray(a[..., c], 'F'); dx, dy = W * z / 2, H * z / 2; out[..., c] = np.asarray(im.transform((W, H), Image.EXTENT, (dx, dy, W - dx, H - dy), Image.BICUBIC))
    return out
def finish(a, shot, f=0):
    a = fringe(a)
    if shot in FLARE: a = flare(a, shot)
    if shot == 'S03' or shot in SUNS: a = lowsun(a, f, shot)
    g, con, sat, blo, stk, vig = G[shot]; a = np.clip(a, 0, None) ** GAM.get(shot, 1.0) * np.array(g, np.float32); s = a[::4, ::4]; l = s.max(2, keepdims=True); hot = s * np.clip((l - .80) / .20, 0, 1)
    if blo: b = sum(w * np.stack([gaussian_filter(hot[..., c], q * K) for c in range(3)], 2) for w, q in ((.45, 4), (.45, 13), (.55, 40))); a = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(up(b) * blo * .62, 0, 1))
    if blo: rh = gaussian_filter(np.clip((l[..., 0] - .86) / .14, 0, 1), 7 * K)[..., None]; a = a + up(np.repeat(rh, 3, 2)) * np.array([.075, .018, .004], np.float32) * (1 - np.clip(a, 0, 1))      # film's red halation
    if stk: h2 = s * np.clip((l - .955) / .045, 0, 1); z = np.stack([gaussian_filter(gaussian_filter1d(h2[..., c], 95 * K, axis=1), (.9 * K, 0)) for c in range(3)], 2).mean(2, keepdims=True) * np.array([.55, .78, 1.25], np.float32); a = a + up(z) * stk * .75
    a = np.clip(a, 0, 1); m = a.mean(2, keepdims=True); a = m + (a - m) * sat; a = np.clip(a, 0, 1); c = a * a * (3 - 2 * a); a = a + (c - a) * (con - 1) * 3.2; lum = a.mean(2, keepdims=True); a = a + (1 - lum) ** 3 * np.array([-.004, .001, .010], np.float32) + lum ** 2 * np.array([.010, .002, -.012], np.float32); return np.clip(a * (1 - VIG * vig), 0, 1)
def up(b): return np.asarray(np.stack([np.asarray(Image.fromarray(b[..., c].astype(np.float32), 'F').resize((W, H), Image.BICUBIC)) for c in range(3)], 2))
AV = '/System/Library/Fonts/Avenir Next.ttc'; FN = {}
def font(px, i):
    if (px, i) not in FN: FN[px, i] = ImageFont.truetype(AV, px, index=i)
    return FN[px, i]
SS = 2
def words(text, px, idx, track, y, soft=0.0):
    """White letters on nothing, spaced by hand; returns an alpha picture."""
    f = font(int(px * K * SS), idx); w = [f.getlength(c) for c in text]; t = track * px * K * SS; tot = sum(w) + t * (len(text) - 1); im = Image.new('L', (W * SS, H * SS), 0); d = ImageDraw.Draw(im); x = (W * SS - tot) / 2
    for c, q in zip(text, w): d.text((x, y * H * SS), c, font=f, fill=255, anchor='ls'); x += q + t
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
def style(kind): return dict(say=(46, 5, .022, .845), low=(34, 2, .36, .860), card=(66, 2, .235, .535), sub1=(27, 2, .46, .680), sub2=(40, 2, .34, .775))[kind]
def ramp(f, a, b, i=9, o=9): return float(np.clip((f - a + 1) / i, 0, 1) * np.clip((b - f) / o, 0, 1))
EM = Image.open(f'{WK}/site/emblem.png').crop((120, 90, 1134, 960)) if os.path.exists(f'{WK}/site/emblem.png') else None
def frame(F):
    i = max(j for j in range(len(CUT)) if START[j] <= F); shot, a, n = CUT[i]; f = F - START[i] + a
    im = np.zeros((H, W, 3), np.float32) if shot == 'black' else finish(src(shot, f), shot, f)
    if F < 40: im = im * (F / 40) ** 1.4
    if 248 <= F < 256: im = im * (1 - (F - 247) / 8)
    if 632 <= F < 640: im = im * (1 - (F - 631) / 8)
    if shot == 'NY' and f < 14: im = im * (f / 14) ** .8
    if shot == 'VP' and f < 5: im = im + (1 - im) * (1 - f / 5) ** 2 * .8            # out of the glare of the clouds, into quiet
    if shot == 'SH' and f > 58: im = im * (1 - (f - 58) / 9)
    if shot == 'S11' and 10 <= f <= 14: im = np.clip(im + (.75, .55, .32, .16, .06)[f - 10] * np.array([1, .86, .66], np.float32), 0, 1)
    if shot == 'S15' and f in (10, 15, 21): im = np.clip(im * 1.35, 0, 1)
    if shot == 'LP' and 40 <= f <= 46: im = np.clip(im + .5 * (1 - (f - 40) / 7) ** 2, 0, 1)
    if shot == 'S21' and f >= 100: u = ((f - 100) / 27) ** 2.2; im = np.clip(im * (1 + 1.3 * u) + 1.35 * max(0, u - .30) ** 1.3 * np.array([.96, .99, 1.06], np.float32), 0, 1); im = im + (1 - im) * min(1, max(0, (f - 119) / 8)) ** 1.5
    if shot == 'S22' and f < 22: u = (1 - f / 22) ** 3.2; im = np.clip(im * (1 + 2.5 * u) + u * np.array([.86, .94, 1.12], np.float32), 0, 1)
    if shot == 'S22' and EM is not None and f > 34:
        al = ramp(f, 36, 186, 34, 22); h = int(206 * K); e = np.asarray(EM.resize((int(h * EM.size[0] / EM.size[1]), h), Image.LANCZOS)).astype(np.float32) / 255; y0, x0 = int(46 * K), (W - e.shape[1]) // 2; q = e[..., 3:] * al; im[y0:y0 + h, x0:x0 + e.shape[1]] = im[y0:y0 + h, x0:x0 + e.shape[1]] * (1 - q) + e[..., :3] * 1.08 * q
    if shot == 'S22' and f > 170: im = im * (1 - (f - 170) / 22)
    if shot == 'S23' and f < 10: im = im * (f / 10)
    if shot == 'S23' and f > 168: im = im * max(0, 1 - (f - 168) / 22)
    for a_, b_, t, k, *yo in WORDS:
        if a_ <= F < b_:
            px, ix, tr, y = style(k); y = yo[0] if yo else y; u = (F - a_) / (b_ - a_); quick = k == 'card'; al = ramp(F, a_, b_, 2 if quick else 12, 3 if quick else 12); m = words(t, px, ix, tr * (1 + .10 * u), y)[..., None] * al; sh = gaussian_filter(m[..., 0], 7 * K)[..., None] if k in ('say', 'low') else 0
            if k in ('say', 'low'): im = im * (1 - np.clip(sh * 1.9, 0, .62))
            if quick: g = gaussian_filter(m[..., 0], 15 * K)[..., None]; im = im + g * np.array([.26, .36, .60], np.float32) * .8; col = np.clip(.72 + .42 * (1 - np.abs((yy / H - .505) / .045)), .55, 1)[..., None] * np.array([.96, .98, 1.0], np.float32)
            else: col = np.array([.97, .965, .95], np.float32)
            im = im * (1 - m) + col * m
    r = np.random.default_rng(F); g = r.standard_normal((H, W)).astype(np.float32); im = im + (g * GRAIN)[..., None]; im = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8); o = np.zeros((int(1080 * K), W, 3), np.uint8); p = (o.shape[0] - H) // 2; o[p:p + H] = im; return o.tobytes()
if __name__ == '__main__':
    out = sys.argv[2] if len(sys.argv) > 2 else f'{OUT}/rough.mp4'; a, b = [int(v) for v in sys.argv[3].split(':')] if len(sys.argv) > 3 else (0, TOTAL); q = ['-crf', '15', '-preset', 'slow'] if MODE == 'final' else ['-crf', '21', '-preset', 'fast']
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{int(1080 * K)}', '-r', '24', '-i', '-', '-ss', str(a / 24), '-t', str((b - a) / 24), '-i', f'{HERE}/audio/mix.wav', '-c:v', 'libx264', *q, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', '-shortest', out], stdin=subprocess.PIPE)
    with Pool(8) as p:
        for k, d in enumerate(p.imap(frame, range(a, b), chunksize=4)): ff.stdin.write(d)
    ff.stdin.close(); print('written', out, ff.wait())
