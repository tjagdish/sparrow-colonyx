"""big.py <draft|final> out.jpg f f ... : finished film frames at full size, stacked"""
import sys
from edit import *
if __name__ == '__main__':
    with Pool(4) as p: D = p.map(frame, [int(v) for v in sys.argv[3:]])
    I = [Image.frombytes('RGB', (W, int(1080 * K)), d).crop((0, int(140 * K), W, int(940 * K))) for d in D]; S = Image.new('RGB', (W, H * len(I)))
    for k, i in enumerate(I): S.paste(i, (0, k * H))
    S.save(sys.argv[2], quality=90)
