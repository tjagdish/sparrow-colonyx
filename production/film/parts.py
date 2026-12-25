"""parts.py : grades and encodes the film in pieces, so finished shots are ready while others still render.
   parts.py make            encodes every shot whose frames are all there (skips pieces already made and newer than their frames)
   parts.py join out.mp4    joins the pieces and lays the sound under them; stops if one is missing
   parts.py show out.mp4    the same, with the last rough cut standing in for shots that are not finished"""
import sys, glob, time; cmd = sys.argv[1]; sys.argv = ['parts.py', 'final'] + sys.argv[2:]
from edit import *
D = f'{OUT}/parts'; os.makedirs(D, exist_ok=True)
PC = []; i = 0
while i < len(CUT):                                   # black runs with the piece before it
    j = i + 1
    while j < len(CUT) and CUT[j][0] == 'black': j += 1
    PC.append((CUT[i][0], CUT[i][1], CUT[i][2], START[i], START[j] if j < len(CUT) else TOTAL)); i = j
assert sum(b - a for *_, a, b in PC) == TOTAL
X = ['-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-video_track_timescale', '24000', '-an']
def there(s, a, n): s = os.environ.get('ALT_' + s, s); return all(os.path.exists(f'{OUT}/{s}/{f:04d}.png') and os.path.getsize(f'{OUT}/{s}/{f:04d}.png') > 1000 for f in range(a, a + n))
def make(p, pool):
    s, a, n, F0, F1 = p; o = f"{D}/{F0:04d}_{s}{'_alt' if 'ALT_' + s in os.environ else ''}.mp4"
    if os.environ.get('ONLY') and s not in os.environ['ONLY'].split(): return 'left'
    if not there(s, a, n): return False
    if os.path.exists(o) and os.path.getmtime(o) > max(os.path.getmtime(f"{OUT}/{os.environ.get('ALT_' + s, s)}/{f:04d}.png") for f in range(a, a + n)): return True
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', *X, o + '.tmp.mp4'], stdin=subprocess.PIPE)
    for d in pool.imap(frame, range(F0, F1), chunksize=2): ff.stdin.write(d)
    ff.stdin.close(); assert ff.wait() == 0; os.replace(o + '.tmp.mp4', o); return True
if __name__ == '__main__':
    t0 = time.time()
    if cmd == 'make':
        with Pool(int(os.environ.get('N', '6'))) as pool:
            for p in PC:
                if time.time() - t0 > float(os.environ.get('MAXS', '1e9')): print('time up'); break
                print(p[0], 'ready' if make(p, pool) else 'waiting', round(time.time() - t0), 's', flush=True)
    else:
        L = []
        for s, a, n, F0, F1 in PC:
            o = f'{D}/{F0:04d}_{s}.mp4'
            if not os.path.exists(o):
                if cmd == 'join': sys.exit(f'{s} is not finished')
                if os.path.exists(o[:-4] + '_alt.mp4'): L.append(f"file '{o[:-4]}_alt.mp4'"); print('earlier full-size picture for', s); continue
                o = f'{D}/rough_{F0:04d}_{s}.mp4'; print('rough picture for', s); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/rough2.mp4', '-vf', f'trim=start_frame={F0}:end_frame={F1},setpts=PTS-STARTPTS,hqdn3d=6:5:9:9,scale=1920:1080:flags=lanczos', *[x for k, x in enumerate(X) if x != '-vf' and X[k - 1] != '-vf'], o], check=True)
            L.append(f"file '{o}'")
        open(f'{D}/list.txt', 'w').write('\n'.join(L)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{D}/list.txt', '-i', f'{HERE}/audio/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-t', str(TOTAL / 24), '-movflags', '+faststart', sys.argv[2]], check=True); print('written', sys.argv[2])
