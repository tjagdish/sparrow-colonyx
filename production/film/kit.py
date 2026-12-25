"""Film kit: a camera that moves by a function of time, settings for drafts and finals, frames that resume where they stopped."""
import sys, os, time, math
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE); sys.path[:0] = [HERE, os.path.join(W, 'model')]
from common import *
OUT = f'{W}/out/film'
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def soft(t): t = min(1, max(0, t)); return t * t * t * (t * (6 * t - 15) + 10)
def mix(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * t
def shake(f, amt, seed=0):
    """Hand or engine shake: a few sines, smooth from frame to frame."""
    return tuple(amt * sum(math.sin(f * w * (1 + .13 * k) + p + seed * 1.7 + k * 2.1) / (i + 1) for i, (w, p) in enumerate(((.37, .3), (.83, 1.9), (1.61, 4.1), (2.7, .7)))) / 2 for k in range(3))
def stage(ev=0.0, samples=64, thr=.02, blur=.5):
    s = setup(samples, thr); s.render.fps = 24; s.view_settings.exposure = ev; s.render.use_motion_blur = blur > 0; s.render.motion_blur_shutter = blur; s.render.use_persistent_data = not os.environ.get('NP'); return s
def lin(o):
    """Every key on this thing runs straight to the next."""
    ad = o.animation_data
    if not ad or not ad.action: return
    for lay in ad.action.layers:
        for st in lay.strips:
            for bag in st.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
def fly(n, fn, lens=35, dof=None, clip=(.02, 2e5)):
    """fn(t, f) gives dict(pos, to, roll, lens, focus) at t in 0..1; keys on every frame, and one either side for blur."""
    s = bpy.context.scene; cd = bpy.data.cameras.new('film'); cam = bpy.data.objects.new('film', cd); s.collection.objects.link(cam); s.camera = cam; cd.clip_start, cd.clip_end = clip; cd.sensor_width = 36; cam.rotation_mode = 'QUATERNION'; last = None
    if dof: cd.dof.use_dof = True; cd.dof.aperture_fstop = dof; cd.dof.aperture_blades = 9
    for f in range(-1, n + 1):
        k = fn(f / max(1, n - 1), f); p = Vector(k['pos']); d = Vector(k['to']) - p; q = d.to_track_quat('-Z', 'Y'); r = k.get('roll', 0)
        if r: q = q @ Matrix.Rotation(math.radians(r), 3, 'Z').to_quaternion()
        if last and last.dot(q) < 0: q = -q
        last = q.copy(); cam.location = p; cam.rotation_quaternion = q; cd.lens = k.get('lens', lens); cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
        if dof: cd.dof.focus_distance = k.get('focus', d.length); cd.dof.keyframe_insert('focus_distance', frame=f)
    lin(cam); lin(cd); s.frame_start, s.frame_end = 0, n - 1; return cam
def key(owner, path, pairs, idx=-1):
    """Keys on any property: [(frame, value), ...], straight between."""
    for f, v in pairs:
        parts = path.split('.'); o = owner
        for p in parts[:-1]: o = getattr(o, p)
        if idx >= 0: getattr(o, parts[-1])[idx] = v
        else: setattr(o, parts[-1], v)
        o.keyframe_insert(parts[-1], frame=f, **({'index': idx} if idx >= 0 else {}))
def glow(m, pairs):
    """Keys on the strength of an emitting material."""
    nt = m.node_tree; e = [n for n in nt.nodes if n.type in ('EMISSION', 'BSDF_PRINCIPLED')][0]; s = e.inputs['Strength'] if e.type == 'EMISSION' else e.inputs['Emission Strength']
    for f, v in pairs: s.default_value = v; s.keyframe_insert('default_value', frame=f)
    lin(nt)
# soft, dusty or quick shots are drawn at four fifths and enlarged; the eye cannot tell under blur, dust and grain
FAST = ()          # everything is drawn at full size since 22 Dec (his note: highest quality)
def roll_film(name, n, args):
    """args: draft | final | look f,f,f"""
    s = bpy.context.scene; mode = args[0] if args else 'draft'; frames = range(n); d = f'{OUT}/{name}'
    if mode == 'final':
        w, h, spp = (1536, 640) if name in FAST and not os.environ.get('FULL') else (1920, 800), 0, s.cycles.samples; w, h = w; spp = max(24, int(spp * float(os.environ.get('Q', '.6')))); s.cycles.adaptive_threshold = .035
        if os.environ.get('FULL'): d += '_full'                       # every shot at full size, kept apart from the finished film
        if os.environ.get('TEST'): d += '_test'
    elif mode == 'draft': w, h, spp = 640, 268, 14; frames = range(0, n, 2); d += '_draft'; s.cycles.adaptive_threshold = .08
    elif mode == 'peek': w, h, spp = 768, 320, 20; frames = [int(v) for v in args[1].split(',')]; d += '_look'; s.cycles.adaptive_threshold = .07
    else: w, h, spp = 1200, 500, 40; frames = [int(v) for v in args[1].split(',')]; d += '_look'; s.cycles.adaptive_threshold = .04
    if mode == 'final' and len(args) > 1: a, b = args[1].split(':'); frames = range(int(a), int(b))
    os.makedirs(d, exist_ok=True); s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage, s.cycles.samples = w, h, 100, spp; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.compression = 25; t0 = time.time(); done = 0
    if os.environ.get('DEV') == 'CPU': s.render.threads_mode = 'FIXED'; s.render.threads = int(os.environ.get('TH', '11')); s.cycles.denoising_use_gpu = False
    if os.environ.get('REV'): frames = list(frames)[::-1]            # a second worker comes from the far end
    for f in frames:
        p = f'{d}/{f:04d}.png'
        if mode not in ('look', 'peek') and os.path.exists(p) and os.path.getsize(p) > 1000: continue
        s.frame_set(f); s.render.filepath = p; bpy.ops.render.render(write_still=True); done += 1
        if done in (1, 3) or done % 32 == 0: print(name, f'frame {f}', round((time.time() - t0) / done, 2), 's each', flush=True)
    print(name, mode, done, 'frames', round(time.time() - t0), 's', flush=True)
