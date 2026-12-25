#!/usr/bin/env python3
"""A1 temporal QC on ungraded display plates, before titles. Run with out/venv/bin/python."""
import os
for key in ('VECLIB_MAXIMUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
            'OMP_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, map_coordinates

ROOT = Path(__file__).resolve().parents[2] / 'out'
OUT = ROOT / 'v6' / 'qc'
LUMA = np.array([.2126, .7152, .0722], dtype=np.float32)

# Inclusive samples. Surveyed clear of drain, expansion joints, stems, posts and crate edges.
# At f34 a moving stem starts to cover the west patch. Do not count it as flicker.
# Position and horizontal/longitudinal half-extents in metres, LEDs on actual emitter planes.
PATCHES = [
    ('West aisle', 0, 33, (-3.40, -12.45, 0), .056, .105),
    ('Left LED', 0, 35, (-7.20, -12.02, 1.3835), .014, .053),
    ('Upper LED', 48, 93, (-4.50, -.525, 2.1035), .014, .25),
    ('Approach', 90, 134, (-.45, -10.80, 0), .057, .125),
    ('Aisle', 117, 144, (.45, -12.4, 0), .072, .14),
    ('Focus pull', 145, 182, (.45, -12.4, 0), .072, .14),
    ('High LED', 141, 175, (-1.62, 5.575, 2.8635), .009, .29),
]
# Clover mesh vertices. Use an identical window in each version to compare fine details.
LEAVES = [(-.07643996, -17.170319, 1.1983244), (-.16831759, -17.194185, 1.167759)]


def project(cam, world):
    v = (world - cam[:3]) @ cam[3:12].reshape(3, 3).T
    assert np.all(v[..., 2] > 0)
    return v[..., :2] * cam[12] / v[..., 2:] + (959.5, 399.5)


def luma(rgb):
    return np.einsum('...c,c->...', rgb, LUMA, dtype=np.float32, casting='unsafe')


def plates(i):
    with Image.open(ROOT / f'film/A1/{i:04}.png') as im:
        a = np.asarray(im.convert('RGB'))
    b = np.memmap(ROOT / f'v6/render/A1/{i:04}.hi', dtype='<u2', mode='r').reshape(800, 1920, 3)
    assert a.shape == b.shape
    return a, b


def stats(samples):
    # World points have no camera motion. The second difference rejects any linear
    # luminance ramp. Divide by sqrt(1²+2²+1²) for the white-noise equivalent.
    y = np.array(samples)
    residual = np.diff(y, n=2, axis=0) / np.sqrt(6)
    pix = np.sqrt((residual**2).mean(axis=(0, 2)))
    avg = np.sqrt((residual.mean(axis=2)**2).mean(axis=0))
    return dict(luma=y.mean(axis=(0, 2)), pixel_rms=pix, mean_rms=avg,
                lower_pct=100*(1-pix[1]/pix[0]), p95=np.percentile(abs(residual), 95, axis=(0, 2)))


def main():
    cams = np.loadtxt(ROOT / 'v6/poses.txt')
    assert cams.shape == (256, 15)
    OUT.mkdir(exist_ok=True)
    uv = np.mgrid[-1:1:19j, -1:1:23j].reshape(2, -1).T
    patches = {name: [] for name, *_ in PATCHES}
    grad, delta = [], []
    examples = {14: 'Left LED', 31: 'West aisle', 71: 'Upper LED', 102: 'Approach',
                129: 'Aisle', 160: 'Focus pull', 166: 'High LED', 56: 'Clover', 76: 'Clover'}
    proof = Image.new('RGB', (1080, 150*len(examples)))
    draw = ImageDraw.Draw(proof)
    for i, cam in enumerate(cams):
        a, b = plates(i)
        diff = luma(b[::8, ::8])/257 - luma(a[::8, ::8])
        delta.append(float(np.sqrt((diff**2).mean())))
        centres = {}
        for name, start, end, xyz, dx, dy in PATCHES:
            if start <= i <= end:
                xy = project(cam, xyz + np.column_stack((uv * (dx, dy), np.zeros(len(uv)))))
                assert (xy > 1).all() and (xy < [1918, 798]).all(), (name, i)
                centres[name] = xy[len(xy)//2]
                x, y = xy.min(axis=0).astype(int)
                r, s = xy.max(axis=0).astype(int) + 2
                coords = (xy - (x, y)).T[::-1]
                patches[name].append([map_coordinates(luma(arr[y:s, x:r])/scale, coords, order=1)
                                      for arr, scale in ((a, 1.), (b, 257.))])
        if 20 <= i <= 95:
            for x, y in project(cam, LEAVES).round().astype(int):
                centres['Clover'] = (x, y)
                leaves = [luma(arr[y-47:y+47, x-90:x+90])/scale for arr, scale in ((a, 1.), (b, 257.))]
                smooth = gaussian_filter(np.stack(leaves), (0, 1.15, 1.15))
                g = np.stack(np.gradient(smooth, axis=(1, 2)))
                grad.append(np.mean(g*g, axis=(0, 2, 3)))
        if i in examples:
            key = examples[i]
            x, y = np.clip(centres[key], [180, 64], [1740, 736]).astype(int)
            row = 150*list(examples).index(i)
            src = a[y-64:y+64, x-180:x+180]
            dst = b[y-64:y+64, x-180:x+180].astype(np.float32)/257
            for j, (label, img) in enumerate([('v5', src), ('v6', dst), ('Change x 8', 128+8*(dst-src))]):
                draw.text((j*360+4, row+2), f'{label}   {i:03d}   {key}', fill='white')
                proof.paste(Image.fromarray(np.clip(img.round(), 0, 255).astype('uint8')), (j*360, row+20))
    report = dict(frames=len(cams), units='display luma 0-255, pairs v5 v6', patches={})
    for name, first, last, *_ in PATCHES:
        d = stats(patches[name])
        report['patches'][name] = dict(frames=[first, last], **d)
        print(name, first, last, {k: np.round(np.asarray(v, dtype=float), 3).tolist() for k, v in d.items()})
    report['method'] = ('World-fixed 19 by 23 grid, bilinear Rec.709 display luma. '
                        'Temporal second difference / sqrt(6) rejects linear brightness trends. '
                        'RMS is across all points and centered frames in the indicated windows. '
                        'Thin LED grids can be oversampled. No statistical independence assumed. '
                        'Metrics describe the plates before grading, titles and encoding.')
    report['leaf_windows'] = dict(frames=[20, 95], vertices=LEAVES, pixels=[180, 94], sigma_px=1.15)
    strength = np.sqrt(np.mean(grad, axis=0))
    report['leaf_gradient_rms'] = strength
    report['leaf_gradient_retained_pct'] = 100*strength[1]/strength[0]
    report['sampled_change_rms_by_frame'] = delta
    print('Leaf gradient RMS', strength, 'retained %', report['leaf_gradient_retained_pct'])
    print('Peak frame RMS change', max(delta), np.argmax(delta), 'f167–174', np.round(delta[167:175], 3))
    (OUT / 'steadiness.json').write_text(json.dumps(report, default=lambda x: x.tolist(), indent=2)+'\n')
    proof.save(OUT / 'steadiness.png')


if __name__ == '__main__':
    main()
