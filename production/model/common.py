"""Shared pieces: render settings, sky, haze, scattering, geodesic domes, struts."""
import math, random, os, sys
import bpy, numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(__file__))
from lib import *
from plan import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def setup(samples=48, thr=0.03):
    s = bpy.context.scene; s.render.engine = 'CYCLES'
    if os.getenv('DEV','CPU') == 'GPU' and sys.platform=='darwin':
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
        for d in p.devices: d.use = d.type != 'CPU'
        p.kernel_optimization_level = os.environ.get('KO', 'OFF')
    s.cycles.device = os.getenv('DEV', 'CPU'); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = thr
    s.cycles.max_bounces = 10; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 4; s.cycles.transmission_bounces = 10; s.cycles.transparent_max_bounces = 24
    s.cycles.sample_clamp_indirect = 8.0; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False; s.cycles.blur_glossy = 1.0
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.image_settings.file_format = 'PNG'; return s

SKY = dict(alt=1000, air=1.0, dust=1.35, ozone=2.4, strength=0.42)
def sky_node(nt, disc):
    n = nt.nodes.new('ShaderNodeTexSky'); n.sky_type = 'MULTIPLE_SCATTERING'; n.sun_disc = disc
    n.sun_elevation = math.radians(SUN_EL); n.sun_rotation = math.radians(SUN_AZ); n.altitude = SKY['alt']; n.air_density = SKY['air']; n.aerosol_density = SKY['dust']; n.ozone_density = SKY['ozone']
    n.sun_size = math.radians(0.545); n.sun_intensity = 0.55; return n
def horizon_tint(nt, col, z):
    """The haze low in the sky leans pink (ch 13); higher up the blue is left alone."""
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (1.22, .86, .80, 1); e[1].position = .42; e[1].color = (.94, .97, 1.05, 1); q = e.new(.10); q.color = (1.16, .89, .93, 1); nt.links.new(z, r.inputs[0])
    m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY'; nt.links.new(col, m.inputs[0]); nt.links.new(r.outputs[0], m.inputs[1]); return m.outputs[0]
def math_node(nt, op, a, b=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: nt.links.new(v, n.inputs[i])
    return n.outputs[0]
def world_sky():
    w = bpy.data.worlds.new('sky'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    s = sky_node(nt, True); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(horizon_tint(nt, s.outputs[0], sp.outputs[2]), bg.inputs[0]); bg.inputs[1].default_value = SKY['strength']; return w

HAZE = 21000.0
def haze(m, L=None):
    """Distance dims a surface toward the sky's own colour low in that direction: the air between, without a volume."""
    nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; src = out.inputs['Surface'].links[0].from_socket
    g = nt.nodes.new('ShaderNodeNewGeometry'); sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = -1.0; nt.links.new(g.outputs['Incoming'], sc.inputs[0])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(sc.outputs[0], sp.inputs[0]); cb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(sp.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[1], cb.inputs[1]); nt.links.new(math_node(nt, 'MAXIMUM', sp.outputs[2], 0.035), cb.inputs[2])
    s = sky_node(nt, False); nt.links.new(cb.outputs[0], s.inputs[0])
    e = nt.nodes.new('ShaderNodeEmission'); nt.links.new(horizon_tint(nt, s.outputs[0], math_node(nt, 'MAXIMUM', sp.outputs[2], .035)), e.inputs[0]); e.inputs[1].default_value = SKY['strength'] * 0.92
    cd = nt.nodes.new('ShaderNodeCameraData'); f = math_node(nt, 'SUBTRACT', 1.0, math_node(nt, 'EXPONENT', math_node(nt, 'MULTIPLY', cd.outputs['View Distance'], -1.0 / (L or HAZE))))
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    m.cycles.emission_sampling = 'NONE'; return m

def np_mesh(name, V, F, m, coll, uv=None, smooth=False):
    """A mesh from arrays: V (n,3), F (k, 3 or 4)."""
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), k, np.int32))
    if smooth: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    me.update(calc_edges=True)
    if uv is not None: u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.asarray(uv, np.float32)[F.ravel()].ravel())
    if m: me.materials.append(m)
    if coll is None: return me
    o = bpy.data.objects.new(name, me); C[coll].objects.link(o); return o

def scatter(name, pts, rot, scale, me, coll):
    """Many copies of one mesh, instanced (memory for one)."""
    if not len(pts): return
    src = bpy.data.objects.new(name + '.src', me); C['hidden'].objects.link(src)
    pm_ = bpy.data.meshes.new(name + '.pts'); pts = np.asarray(pts, np.float32); pm_.vertices.add(len(pts)); pm_.vertices.foreach_set('co', pts.ravel())
    a = pm_.attributes.new('r', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(rot, np.float32)); a = pm_.attributes.new('s', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(scale, np.float32))
    o = bpy.data.objects.new(name, pm_); C[coll].objects.link(o)
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput'); ip = N.new('GeometryNodeInstanceOnPoints'); oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = src
    def at(n): x = N.new('GeometryNodeInputNamedAttribute'); x.data_type = 'FLOAT'; x.inputs['Name'].default_value = n; return x.outputs['Attribute']
    cx = N.new('ShaderNodeCombineXYZ'); L = ng.links; L.new(at('r'), cx.inputs[2]); L.new(cx.outputs[0], ip.inputs['Rotation']); L.new(at('s'), ip.inputs['Scale'])
    L.new(gi.outputs[0], ip.inputs['Points']); L.new(oi.outputs['Geometry'], ip.inputs['Instance']); L.new(ip.outputs[0], go.inputs[0])
    md = o.modifiers.new('scatter', 'NODES'); md.node_group = ng; return o

def geodesic(R, v=5, cut=0.0):
    """A class I geodesic dome: (points, triangles, edges), standing on z = 0."""
    p = (1 + 5 ** .5) / 2; I = [Vector(q).normalized() for q in [(-1, p, 0), (1, p, 0), (-1, -p, 0), (1, -p, 0), (0, -1, p), (0, 1, p), (0, -1, -p), (0, 1, -p), (p, 0, -1), (p, 0, 1), (-p, 0, -1), (-p, 0, 1)]]
    T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    q = I[0].rotation_difference(Vector((0, 0, 1))); I = [q @ x for x in I]; key = {}; V = []; F = []
    def pt(w): k = tuple(round(c, 5) for c in w); (key.__setitem__(k, len(V)), V.append(w)) if k not in key else None; return key[k]
    for a, b, c in T:
        g = {}
        for i in range(v + 1):
            for j in range(v + 1 - i): g[i, j] = pt((I[a] * (v - i - j) + I[b] * i + I[c] * j).normalized())
        for i in range(v):
            for j in range(v - i):
                F.append((g[i, j], g[i + 1, j], g[i, j + 1]))
                if i + j < v - 1: F.append((g[i + 1, j], g[i + 1, j + 1], g[i, j + 1]))
    F = [f for f in F if sum(V[i].z for i in f) / 3 > cut]; used = sorted({i for f in F for i in f}); ix = {u: k for k, u in enumerate(used)}
    P = [V[u] * R for u in used]; F = [tuple(ix[i] for i in f) for f in F]; cnt = {}
    for f in F:
        for a, b in ((0, 1), (1, 2), (2, 0)): e = tuple(sorted((f[a], f[b]))); cnt[e] = cnt.get(e, 0) + 1
    rim = {i for e, n in cnt.items() if n == 1 for i in e}
    for i in rim: d = Vector((P[i].x, P[i].y, 0)).normalized(); P[i] = Vector((d.x * R * .995, d.y * R * .995, 0.0))
    return P, F, list(cnt), rim

def struts(name, P, E, r, m, coll, n=6):
    V = []; F = []
    for a, b in E:
        a, b = Vector(P[a]), Vector(P[b]); d = (b - a).normalized(); u = d.orthogonal().normalized(); w = d.cross(u); k = len(V)
        for q in (a, b): V += [q + (u * math.cos(math.tau * j / n) + w * math.sin(math.tau * j / n)) * r for j in range(n)]
        F += [(k + j, k + (j + 1) % n, k + n + (j + 1) % n, k + n + j) for j in range(n)]
    return np_mesh(name, np.array(V), np.array(F), m, coll, smooth=True)

def two_sided(nt, f, ior):
    """A thin sheet reflects alike from both faces; without this the inside turns to a mirror past the critical angle."""
    g = nt.nodes.new('ShaderNodeNewGeometry'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = ior; mr.inputs['To Max'].default_value = 1 / ior; nt.links.new(g.outputs['Backfacing'], mr.inputs[0]); nt.links.new(mr.outputs[0], f.inputs['IOR'])

def film(name, col=(.90, .93, .92), see=.34, milky=.42, rough=.18):
    """Dome cladding: part clear, part milky, a little shine. Light goes through it both ways."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    for n in list(nt.nodes):
        if n != out: nt.nodes.remove(n)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*col, 1); tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (*col, 1); df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value = (*[c * .8 for c in col], 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = rough
    a = nt.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value = .35; nt.links.new(tl.outputs[0], a.inputs[1]); nt.links.new(df.outputs[0], a.inputs[2])
    b = nt.nodes.new('ShaderNodeMixShader'); b.inputs[0].default_value = milky; nt.links.new(tr.outputs[0], b.inputs[1]); nt.links.new(a.outputs[0], b.inputs[2])
    fr = nt.nodes.new('ShaderNodeFresnel'); two_sided(nt, fr, 1.35); c = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(fr.outputs[0], c.inputs[0]); nt.links.new(b.outputs[0], c.inputs[1]); nt.links.new(gl.outputs[0], c.inputs[2]); nt.links.new(c.outputs[0], out.inputs['Surface'])
    return m

def camera(pos, to=None, lens=22, az=None, el=0.0):
    s = bpy.context.scene; cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); s.collection.objects.link(cam); s.camera = cam; cam.location = pos; cd.lens = lens; cd.clip_end = 2e5; cd.clip_start = .02
    if to is None: a, e = math.radians(az), math.radians(el); d = Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))
    else: d = Vector(to) - Vector(pos)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); return cam
def shot(path, w=960, h=540, ev=0.0):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; s.view_settings.exposure = ev; s.render.filepath = path; bpy.ops.render.render(write_still=True)

def thin_glass(name, tint=(.95, .98, .97), sheen=1.0):
    """A flat pane: straight through, with a Fresnel sheen. No bending, since both faces are parallel."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    for n in list(nt.nodes):
        if n != out: nt.nodes.remove(n)
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = nt.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = 0.0; f = nt.nodes.new('ShaderNodeFresnel'); two_sided(nt, f, 1.5)
    x = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(math_node(nt, 'MULTIPLY', f.outputs[0], sheen), x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(g.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], out.inputs['Surface']); return m
