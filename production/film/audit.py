"""audit.py f f ... : finished film frames at full size, two to a picture, into out/film/audit"""
import sys
from edit import *
if __name__ == '__main__':
    F = [int(v) for v in sys.argv[2:]]
    with Pool(8) as p: D = p.map(frame, F)
    I = [Image.frombytes('RGB', (W, int(1080 * K)), d).crop((0, int(140 * K), W, int(940 * K))) for d in D]
    for k in range(0, len(I), 2):
        S = Image.new('RGB', (W, H * len(I[k:k + 2]))); [S.paste(i, (0, j * H)) for j, i in enumerate(I[k:k + 2])]; S.save(f'{OUT}/audit/a{F[k]:04d}.jpg', quality=93)
