"""Small modelling kit for the store: meshes from numbers, materials from nodes. Blender 5 as a Python module (bpy)."""
import math, random
import bpy
from mathutils import Vector

C = {}  # collections by name


def reset(names):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in names:
        c = bpy.data.collections.new(n); bpy.context.scene.collection.children.link(c); C[n] = c


def obj_from(name, verts, faces, m=None, coll='furn', smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    o = bpy.data.objects.new(name, me); C[coll].objects.link(o)
    if m: me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    return o


def bev(o, w, segs=2):
    for p in o.data.polygons: p.use_smooth = True
    b = o.modifiers.new('bevel', 'BEVEL'); b.width = w; b.segments = segs; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)
    o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    return o


def box(name, a, b, m, coll='furn', bevel=0):
    """An axis-aligned box from corner a to corner b."""
    c = [(a[i] + b[i]) / 2 for i in range(3)]; d = [abs(b[i] - a[i]) for i in range(3)]
    return obox(name, c, d, 0, m, coll, bevel)


def obox(name, c, d, rotz, m, coll='furn', bevel=0):
    """A box of size d centred at c, turned rotz radians about the vertical."""
    x, y, z = d[0] / 2, d[1] / 2, d[2] / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = obj_from(name, v, f, m, coll); o.location = c; o.rotation_euler = (0, 0, rotz)
    if bevel: bev(o, bevel)
    return o


def seg(name, p0, p1, z0, z1, t, m, coll='shell', bevel=0):
    """A wall piece from plan point p0 to p1, t thick, between heights z0 and z1."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy)
    return obox(name, ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (z0 + z1) / 2), (L, t, z1 - z0), math.atan2(dy, dx), m, coll, bevel)


def wall(name, p0, p1, h, t, m, openings=(), coll='shell', z0=0):
    """A wall from p0 to p1 with openings [(from, to, bottom, top)] measured along it."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    at = lambda s: (p0[0] + ux * s, p0[1] + uy * s)
    s = 0
    for a, b, zb, zt in sorted(openings):
        if a > s + 1e-4: seg(name, at(s), at(a), z0, h, t, m, coll)
        if zb > z0 + 1e-4: seg(name + '.sill', at(a), at(b), z0, zb, t, m, coll)
        if zt < h - 1e-4: seg(name + '.head', at(a), at(b), zt, h, t, m, coll)
        s = b
    if s < L - 1e-4: seg(name, at(s), at(L), z0, h, t, m, coll)


def cyl(name, c, r, z0, z1, m, coll='furn', n=48, bevel=0, r1=None):
    r1 = r if r1 is None else r1
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z0) for i in range(n)] + \
        [(r1 * math.cos(2 * math.pi * i / n), r1 * math.sin(2 * math.pi * i / n), z1) for i in range(n)]
    f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = obj_from(name, v, f, m, coll); o.location = (c[0], c[1], 0)
    for p in o.data.polygons[2:]: p.use_smooth = True
    if bevel: bev(o, bevel)
    return o


def lathe(name, c, profile, m, coll='furn', n=64):
    """A turned shape: profile is [(radius, height)] from bottom to top."""
    v, f = [], []
    for r, z in profile:
        v += [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n)]
    for k in range(len(profile) - 1):
        f += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    f.append(tuple(reversed(range(n)))); f.append(tuple(range((len(profile) - 1) * n, len(profile) * n)))
    o = obj_from(name, v, f, m, coll, smooth=True); o.location = (c[0], c[1], c[2] if len(c) > 2 else 0)
    o.data.polygons[-1].use_smooth = False; o.data.polygons[-2].use_smooth = False
    return o


def prism(name, poly, z0, z1, m, coll='shell', bevel=0):
    """A plan polygon (anticlockwise) raised from z0 to z1."""
    n = len(poly)
    v = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    f = [tuple(reversed(range(n))), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = obj_from(name, v, f, m, coll)
    if bevel: bev(o, bevel)
    return o


def profile_y(name, pts, y0, y1, m, coll='furn'):
    """A shape drawn in the x-z plane (anticlockwise seen from -y) and pushed from y0 to y1."""
    n = len(pts)
    v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return obj_from(name, v, f, m, coll)


def arch(w, h, n=24, x=0, z=0):
    """Outline of an arch-topped opening w wide and h tall, from the bottom left, anticlockwise seen from -y."""
    r = w / 2
    return [(x - r, z), (x + r, z)] + [(x + r * math.cos(math.pi * i / n), z + h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def cut(o, cutter):
    """Remove the cutter's volume from o."""
    md = o.modifiers.new('cut', 'BOOLEAN'); md.object = cutter; md.operation = 'DIFFERENCE'; md.solver = 'EXACT'
    bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier='cut')
    bpy.data.objects.remove(cutter, do_unlink=True)


def copy(o, name, loc, rotz=0, m=None, coll='furn', scale=1):
    d = bpy.data.objects.new(name, o.data); C[coll].objects.link(d); d.location = loc; d.rotation_euler = (o.rotation_euler[0], o.rotation_euler[1], rotz); d.scale = (scale,) * 3
    for md in o.modifiers:
        nm = d.modifiers.new(md.name, md.type)
        for p in ('width', 'segments', 'limit_method', 'angle_limit', 'levels', 'render_levels'):
            if hasattr(md, p): setattr(nm, p, getattr(md, p))
    return d


# ---------------- materials ----------------
def pm(name, col, rough=0.5, metal=0.0, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    return m


def _coords(m, scale=(1, 1, 1), rot=(0, 0, 0), uv=False):
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = scale; mp.inputs['Rotation'].default_value = rot
    nt.links.new(tc.outputs['UV' if uv else 'Object'], mp.inputs['Vector'])
    return mp.outputs['Vector']


def bump(m, scale, strength, detail=4.0, dist=0.003, stretch=(1, 1, 1), rough=0.55):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    nt.links.new(_coords(m, stretch), n.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
    nt.links.new(n.outputs[0], bp.inputs['Height'])
    prev = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    if prev: nt.links.new(prev, bp.inputs['Normal'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def vary(m, c1, c2, scale, stretch=(1, 1, 1), detail=3.0, lo=0.3, hi=0.7, to='Base Color', rot=(0, 0, 0)):
    """Blend two colours (or two numbers for a scalar input) across the surface with stretched noise."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    nt.links.new(_coords(m, stretch, rot), n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = lo; r.color_ramp.elements[1].position = hi
    g = lambda c: (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
    r.color_ramp.elements[0].color = g(c1); r.color_ramp.elements[1].color = g(c2)
    nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs[to])
    return m


def emit(name, col, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = strength
    return m


def glass(name, tint=(1, 1, 1), ior=1.45, rough=0.0):
    """Glass that lets light through to what is behind it (shadow and diffuse rays pass straight)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    g = nt.nodes.new('ShaderNodeBsdfGlass'); g.inputs['Color'].default_value = (*tint, 1); g.inputs['IOR'].default_value = ior; g.inputs['Roughness'].default_value = rough
    t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs['Color'].default_value = (*tint, 1)
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'
    nt.links.new(lp.outputs['Is Shadow Ray'], mx.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], mx.inputs[1])
    mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mx.outputs[0], mix.inputs[0]); nt.links.new(g.outputs[0], mix.inputs[1]); nt.links.new(t.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def image_mat(name, path, uv_scale=1.0, rough=0.5, bump_path=None, bump_strength=0.4):
    m = pm(name, (1, 1, 1), rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    vec = _coords(m, (uv_scale,) * 3, uv=True)
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); nt.links.new(vec, t.inputs['Vector']); nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    if bump_path:
        tb = nt.nodes.new('ShaderNodeTexImage'); tb.image = bpy.data.images.load(bump_path); tb.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(vec, tb.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump_strength; bp.inputs['Distance'].default_value = 0.002
        nt.links.new(tb.outputs['Color'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rough + 0.2; r.inputs['To Max'].default_value = rough - 0.08
        nt.links.new(tb.outputs['Color'], r.inputs['Value']); nt.links.new(r.outputs[0], b.inputs['Roughness'])
    return m


def area(name, loc, power, size=0.14, color=(1.0, 0.89, 0.78), spread=math.radians(120), coll='lights', rot=(0, 0, 0), shape='DISK', size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.shape = shape; l.size = size; l.color = color; l.spread = spread
    if size_y: l.size_y = size_y
    o = bpy.data.objects.new(name, l); C[coll].objects.link(o); o.location = loc; o.rotation_euler = rot
    return o


# ---------------- more kit: pictures on faces, many small things in one mesh, tubes, letters ----------------
def emit_image(name, path, strength=1.0):
    """A lit picture, for a screen: the picture is both what it shows and the light it gives."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.extension = 'EXTEND'
    b.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1); b.inputs['Roughness'].default_value = 0.25
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
    return m


def print_mat(name, path, rough=0.6):
    """A printed picture on paper or card, mapped by the face's own corners."""
    m = pm(name, (1, 1, 1), rough); nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    return m


def quads(name, items, m, coll='furn'):
    """Many flat four-cornered faces in one mesh. Each item is (corners, (u0, v0, u1, v1)): corners anticlockwise seen from
    the front, starting bottom left; the second part is the piece of the picture that face shows."""
    v, f = [], []
    for pts, _ in items:
        k = len(v); v += [tuple(p) for p in pts]; f.append((k, k + 1, k + 2, k + 3))
    o = obj_from(name, v, f, m, coll); uv = o.data.uv_layers.new(name='uv')
    for i, (_, (u0, v0, u1, v1)) in enumerate(items):
        for j, c in enumerate(((u0, v0), (u1, v0), (u1, v1), (u0, v1))): uv.data[i * 4 + j].uv = c
    return o


def face(c, w, h, rotz, tilt=90, up=0.0):
    """Corners of an upright rectangle w x h centred at c that faces (sin rotz, -cos rotz) in plan and leans back
    (90 - tilt) degrees; up lifts it along its own normal. For quads() and panel()."""
    t = math.radians(tilt); cz, sz = math.cos(rotz), math.sin(rotz)
    ax = Vector((cz, sz, 0)); n = Vector((sz * math.sin(t), -cz * math.sin(t), math.cos(t))); upv = n.cross(ax)
    c = Vector(c) + n * up
    return [c - ax * w / 2 - upv * h / 2, c + ax * w / 2 - upv * h / 2, c + ax * w / 2 + upv * h / 2, c - ax * w / 2 + upv * h / 2]


def panel(name, c, w, h, rotz, m, coll='furn', tilt=90, up=0.0, uv=(0, 0, 1, 1)):
    """One picture on a flat face (see face())."""
    return quads(name, [(face(c, w, h, rotz, tilt, up), uv)], m, coll)


def boxes(name, items, m, coll='furn', bevel=0):
    """Many boxes in one mesh. Each item is (centre, size, rotz)."""
    v, f = [], []
    for c, d, rz in items:
        k = len(v); x, y, z = d[0] / 2, d[1] / 2, d[2] / 2; cs, sn = math.cos(rz), math.sin(rz)
        for px, py, pz in ((-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)):
            v.append((c[0] + px * cs - py * sn, c[1] + px * sn + py * cs, c[2] + pz))
        f += [(k, k + 3, k + 2, k + 1), (k + 4, k + 5, k + 6, k + 7), (k, k + 1, k + 5, k + 4), (k + 1, k + 2, k + 6, k + 5), (k + 2, k + 3, k + 7, k + 6), (k + 3, k, k + 4, k + 7)]
    o = obj_from(name, v, f, m, coll)
    if bevel: bev(o, bevel)
    return o


def tube(name, pts, r, m, coll='furn', n=8, close=False):
    """A round rod or cord along a line of points in space."""
    v, f = [], []; P = [Vector(p) for p in pts]; L = len(P)
    for i, p in enumerate(P):
        a = P[i - 1] if (i > 0 or close) else p; b = P[(i + 1) % L] if (i < L - 1 or close) else p
        d = (b - a).normalized(); u = d.orthogonal().normalized()
        if i > 0:                                  # carry the last frame along, so the tube does not twist
            u = (prev - d * prev.dot(d)); u = u.normalized() if u.length > 1e-6 else d.orthogonal().normalized()
        prev = u; w = d.cross(u)
        v += [p + (u * math.cos(math.tau * j / n) + w * math.sin(math.tau * j / n)) * r for j in range(n)]
    for i in range(L - 1 + (1 if close else 0)):
        a, b = i * n, ((i + 1) % L) * n
        f += [(a + j, a + (j + 1) % n, b + (j + 1) % n, b + j) for j in range(n)]
    if not close: f += [tuple(reversed(range(n))), tuple(range((L - 1) * n, L * n))]
    return obj_from(name, v, f, m, coll, smooth=True)


def inset(poly, d):
    """A plan polygon (anticlockwise) moved inward by d on every side."""
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = Vector(poly[i - 1]), Vector(poly[i]), Vector(poly[(i + 1) % n])
        u, w = (b - a).normalized(), (c - b).normalized()
        n1, n2 = Vector((-u.y, u.x)), Vector((-w.y, w.x))
        k = n1 + n2; k = k / max(1e-6, k.dot(n1))      # the corner moves along the bisector
        out.append((b.x + k.x * d, b.y + k.y * d))
    return out


def band(name, outer, inner, z0, z1, m, coll='shell'):
    """The strip between two plan polygons with the same number of corners, from z0 to z1 (a frame, a cove, a border)."""
    n = len(outer); v = []
    for poly in (outer, inner):
        for z in (z0, z1): v += [(x, y, z) for x, y in poly]
    f = []
    for i in range(n):
        j = (i + 1) % n
        f += [(i, j, 2 * n + j, 2 * n + i)[::-1], (n + i, n + j, 3 * n + j, 3 * n + i), (i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i)[::-1]]
    return obj_from(name, v, f, m, coll)


def letters(name, body, size, loc, rotz, m, coll='furn', depth=0.004, upright=True, spacing=1.08):
    """Raised letters (Blender's own face). Upright ones face (sin rotz, -cos rotz); the rest lie flat."""
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = depth; cu.space_character = spacing; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); C[coll].objects.link(o); cu.materials.append(m)
    o.location = loc; o.rotation_euler = (math.pi / 2 if upright else 0, 0, rotz)
    return o


def soften(m, radius=0.004, samples=4):
    """Round every hard edge a little in the shading (a Bevel node), so edges catch the light. No geometry is added."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    bv = nt.nodes.new('ShaderNodeBevel'); bv.samples = samples; bv.inputs['Radius'].default_value = radius
    n = b
    while n.inputs['Normal'].links: n = n.inputs['Normal'].links[0].from_node   # the first node in the chain of bumps
    nt.links.new(bv.outputs['Normal'], n.inputs['Normal'])
    return m


def streaks(m, c1, c2, scale=3.0, stretch=(10, 10, 0.5), fine=60, bump_strength=0.25, rough=(0.35, 0.55)):
    """Wood: broad bands of tone and fine pores, both running along the grain (the axis with the smallest stretch)."""
    vary(m, c1, c2, scale, stretch=stretch, detail=6, lo=0.25, hi=0.75)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = fine; n.inputs['Detail'].default_value = 3.0
    nt.links.new(_coords(m, tuple(s * 1.6 for s in stretch)), n.inputs['Vector'])
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.34; r.color_ramp.elements[1].position = 0.62
    r.color_ramp.elements[0].color = (0.55, 0.5, 0.46, 1); r.color_ramp.elements[1].color = (1, 1, 1, 1)
    prev = b.inputs['Base Color'].links[0].from_socket
    nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(prev, mx.inputs[1]); nt.links.new(r.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = rough[1]; mr.inputs['To Max'].default_value = rough[0]
    nt.links.new(r.outputs[0], mr.inputs['Value']); nt.links.new(mr.outputs[0], b.inputs['Roughness'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump_strength; bp.inputs['Distance'].default_value = 0.0012
    nt.links.new(r.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def cells(m, scale, strength, dist=0.003, tone=0.0):
    """Woven or looped cloth: a bump of small round cells (and a little tone in them), which reads as fabric close up."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale
    nt.links.new(_coords(m), vo.inputs['Vector'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.invert = True; bp.inputs['Strength'].default_value = strength; bp.inputs['Distance'].default_value = dist
    nt.links.new(vo.outputs['Distance'], bp.inputs['Height'])
    prev = b.inputs['Normal'].links[0].from_socket if b.inputs['Normal'].links else None
    if prev: nt.links.new(prev, bp.inputs['Normal'])
    nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if tone:
        col = tuple(b.inputs['Base Color'].default_value)[:3]
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.0; r.color_ramp.elements[1].position = 0.7
        r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = (*[c * (1 - tone) for c in col], 1)
        nt.links.new(vo.outputs['Distance'], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    return m


def sheer(name, col=(0.93, 0.90, 0.84), see=0.45):
    """Thin curtain cloth: light comes through it and you half see through it."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
    d = nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs['Color'].default_value = (*col, 1)
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (*col, 1)
    tp = nt.nodes.new('ShaderNodeBsdfTransparent')
    a = nt.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value = 0.5
    nt.links.new(d.outputs[0], a.inputs[1]); nt.links.new(tl.outputs[0], a.inputs[2])
    mix = nt.nodes.new('ShaderNodeMixShader'); mix.inputs[0].default_value = see
    nt.links.new(a.outputs[0], mix.inputs[1]); nt.links.new(tp.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs['Surface'])
    return m


def strip(name, loc, power, size, size_y, along, toward, color=(1.0, 0.89, 0.78), spread=math.radians(170), coll='lights'):
    """A long strip of light that the camera does not see itself: 'along' is its long direction, 'toward' where it shines."""
    from mathutils import Matrix
    z = -Vector(toward).normalized(); x = Vector(along).normalized(); y = z.cross(x).normalized(); x = y.cross(z)
    o = area(name, loc, power, size, color, spread, coll, shape='RECTANGLE', size_y=size_y)
    o.rotation_euler = Matrix((x, y, z)).transposed().to_euler(); o.visible_camera = False
    return o


def point(name, loc, power, radius=0.05, color=(1.0, 0.86, 0.68), coll='lights'):
    """A small round lamp that shines every way (the bulb inside a shade or a globe)."""
    l = bpy.data.lights.new(name, 'POINT'); l.energy = power; l.shadow_soft_size = radius; l.color = color
    o = bpy.data.objects.new(name, l); C[coll].objects.link(o); o.location = loc; o.visible_camera = False; o.visible_transmission = False
    return o


def pores(m, scale=80, stretch=(1, 5, 12), lo=0.64, hi=0.68, dark=0.72):
    """Stone with small filled holes that run with the bed: darker, duller flecks."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 2.0
    nt.links.new(_coords(m, stretch), n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = lo; r.color_ramp.elements[1].position = hi
    r.color_ramp.elements[0].color = (1, 1, 1, 1); r.color_ramp.elements[1].color = (dark, dark * 0.95, dark * 0.88, 1)
    mx = nt.nodes.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    prev = b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
    if prev: nt.links.new(prev, mx.inputs[1])
    else: mx.inputs[1].default_value = b.inputs['Base Color'].default_value
    nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    return m


def ball(name, c, r, m, coll='furn', n=24, squash=1.0):
    """A sphere (or a flattened one) centred at c."""
    k = max(6, n // 2)
    return lathe(name, (c[0], c[1], c[2]), [(max(1e-4, r * math.sin(math.pi * i / k)), -r * squash * math.cos(math.pi * i / k)) for i in range(k + 1)], m, coll, n)
