"""peek.py <draft|final> out.png f f f ... : finished film frames on a sheet"""
import sys
from edit import *
if __name__ == '__main__':
    o, fs = sys.argv[2], [int(v) for v in sys.argv[3:]]
    with Pool(6) as p: D = p.map(frame, fs)
    I = [Image.frombytes('RGB', (W, int(1080 * K)), d).crop((0, int(140 * K), W, int(940 * K))).resize((900, 375), Image.LANCZOS) for d in D]; S = Image.new('RGB', (1800, 375 * -(-len(I) // 2)))
    for k, i in enumerate(I): S.paste(i, ((k % 2) * 900, (k // 2) * 375))
    S.save(o)
