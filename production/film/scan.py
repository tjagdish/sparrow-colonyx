"""Scanned surfaces (Poly Haven, CC0) laid on anything without unwrapping: projected from the sides, in metres, with a second scale to hide the repeat."""
from kit import *
SC = f'{W}/site/scan/'
def img(nt, f, cs='sRGB', box_=.35):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f, check_existing=True); n.image.colorspace_settings.name = cs
    if box_ is not None: n.projection = 'BOX'; n.projection_blend = box_
    return n
def scan(name, tex, size=2.0, bump_=.02, tint=(1, 1, 1), rough=1.0, metal=0.0, coord='Object', far=0.0, sat=1.0, gain=1.0, rmin=None):
    """size: metres to one repeat. far: how much of a five times larger copy is mixed in."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal
    if coord == 'World': g = nt.nodes.new('ShaderNodeNewGeometry'); src = g.outputs['Position']
    else: tc = nt.nodes.new('ShaderNodeTexCoord'); src = tc.outputs[coord]
    def co(k, off=0.0): mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / (size * k),) * 3; mp.inputs['Location'].default_value = (off, off * .7, off * .3); nt.links.new(src, mp.inputs[0]); return mp.outputs[0]
    bx = None if coord == 'UV' else .35; a = co(1); c = img(nt, f'{SC}{tex}_col.jpg', box_=bx); nt.links.new(a, c.inputs[0]); col = c.outputs[0]; r = img(nt, f'{SC}{tex}_rgh.jpg', 'Non-Color', bx); nt.links.new(a, r.inputs[0]); h = img(nt, f'{SC}{tex}_hgt.jpg', 'Non-Color', bx); nt.links.new(a, h.inputs[0])
    if far: c2 = img(nt, f'{SC}{tex}_col.jpg', box_=bx); nt.links.new(co(5.3, .37), c2.inputs[0]); mx = nt.nodes.new('ShaderNodeMixRGB'); mx.inputs[0].default_value = far; nt.links.new(col, mx.inputs[1]); nt.links.new(c2.outputs[0], mx.inputs[2]); col = mx.outputs[0]
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = gain; nt.links.new(col, hs.inputs['Color']); tn = nt.nodes.new('ShaderNodeMixRGB'); tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1; tn.inputs[2].default_value = (*tint, 1); nt.links.new(hs.outputs[0], tn.inputs[1]); nt.links.new(tn.outputs[0], b.inputs['Base Color']); rr = math_node(nt, 'MULTIPLY', r.outputs[0], rough); nt.links.new(math_node(nt, 'MAXIMUM', rr, rmin) if rmin else rr, b.inputs['Roughness'])
    if bump_: bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1.0; bp.inputs['Distance'].default_value = bump_; nt.links.new(h.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def plates(name, art, su=1.0, sv=1.0, metal=.15, bump_=.12, tint=(1, 1, 1), rough=1.0):
    """Plating by the surface's own unwrapping."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (su, sv, 1); nt.links.new(tc.outputs['UV'], mp.inputs[0]); c, r, h = (img(nt, f'{W}/site/{art}_{k}.png', 'sRGB' if k == 'col' else 'Non-Color', None) for k in ('col', 'rgh', 'hgt')); [nt.links.new(mp.outputs[0], q.inputs[0]) for q in (c, r, h)]; tn = nt.nodes.new('ShaderNodeMixRGB'); tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1; tn.inputs[2].default_value = (*tint, 1); nt.links.new(c.outputs[0], tn.inputs[1]); nt.links.new(tn.outputs[0], b.inputs['Base Color']); nt.links.new(math_node(nt, 'MULTIPLY', r.outputs[0], rough), b.inputs['Roughness']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = bump_; nt.links.new(h.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
def uncap(o):
    """Opens a turned ring: drops the flat lids at its ends."""
    import bmesh; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES_ONLY'); bm.to_mesh(o.data); bm.free(); return o
def round_uv(o, high=34.0, turns=1):
    """Wraps a turned shape for plating: once round, and `high` metres to one repeat upward."""
    me = o.data; co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); st = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_start', st); tt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', tt); a = (np.arctan2(co[:, 1], co[:, 0]) / math.tau) % 1.0; u = a[vi]
    for s, t in zip(st, tt):
        q = u[s:s + t]
        if q.max() - q.min() > .5: q[q < .5] += 1.0
    uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', np.stack([u * turns, co[vi, 2] / high], 1).astype(np.float32).ravel()); return o
def over(m, col, lo, hi, scale=.4, amount=1.0, rough=None, stretch=(1, 1, 1), detail=9):
    """Dirt, stain or dust laid over a surface in patches."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; nt.links.new(tc.outputs['Position'], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .62; nt.links.new(mp.outputs[0], n.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi; mr.inputs['To Max'].default_value = amount; nt.links.new(n.outputs[0], mr.inputs[0]); old = b.inputs['Base Color'].links[0].from_socket; mx = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(old, mx.inputs[1]); mx.inputs[2].default_value = (*col, 1); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    if rough is not None: ro = b.inputs['Roughness'].links[0].from_socket if b.inputs['Roughness'].links else None; mm = nt.nodes.new('ShaderNodeMix'); nt.links.new(mr.outputs[0], mm.inputs[0]); (nt.links.new(ro, mm.inputs[2]) if ro else setattr(mm.inputs[2], 'default_value', b.inputs['Roughness'].default_value)); mm.inputs[3].default_value = rough; nt.links.new(mm.outputs[0], b.inputs['Roughness'])
    return m
def gradient_sky(stops, power=1.0, sun=None):
    """stops: [(height 0..1, colour)]; a soft glow round the sun if given (direction, colour, strength)."""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); c = nt.nodes.new('ShaderNodeValToRGB'); e = c.color_ramp.elements; e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1); e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, q in stops[1:-1]: z = e.new(p); z.color = (*q, 1)
    nt.links.new(sp.outputs[2], c.inputs[0]); out = c.outputs[0]
    if sun: d, sc, st = sun; dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; dp.inputs[1].default_value = Vector(d).normalized(); nt.links.new(tc.outputs['Generated'], dp.inputs[0]); g = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', math_node(nt, 'POWER', math_node(nt, 'MAXIMUM', dp.outputs['Value'], 0.0), 14.0), .35), math_node(nt, 'POWER', math_node(nt, 'MAXIMUM', dp.outputs['Value'], 0.0), 180.0)); sm = nt.nodes.new('ShaderNodeMixRGB'); sm.blend_type = 'ADD'; sm.inputs[2].default_value = (*[q * st for q in sc], 1); nt.links.new(g, sm.inputs[0]); nt.links.new(out, sm.inputs[1]); out = sm.outputs[0]
    nt.links.new(out, nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = power; return w
def sunlamp(d, energy, col, deg=.55):
    d = Vector(d).normalized(); l = bpy.data.lights.new('sun', 'SUN'); l.energy = energy; l.color = col; l.angle = math.radians(deg); o = bpy.data.objects.new('sun', l); C['lights'].objects.link(o); o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); return o
def fog(lo, hi, density, col=(1, 1, 1), aniso=.5, coll='fx', fall=None):
    """Haze in a box; fall=(z0, h) thins it upward from z0."""
    m = bpy.data.materials.new('fog'); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(q) for q in list(nt.nodes) if q.type != 'OUTPUT_MATERIAL']; v = nt.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value = (*col, 1); v.inputs['Density'].default_value = density; v.inputs['Anisotropy'].default_value = aniso; nt.links.new(v.outputs[0], nt.nodes[0].inputs['Volume'])
    if fall: g = nt.nodes.new('ShaderNodeNewGeometry'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'], s.inputs[0]); nt.links.new(math_node(nt, 'MULTIPLY', math_node(nt, 'EXPONENT', math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', s.outputs[2], fall[0]), -1 / fall[1])), density), v.inputs['Density'])
    return box('fog', lo, hi, m, coll)
def water(name, col, waves=((.05, .5), (.6, .12), (3.0, .02)), rough=.03):
    m = pm(name, col, rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['IOR'].default_value = 1.33; b.inputs['Specular IOR Level'].default_value = .5; tc = nt.nodes.new('ShaderNodeNewGeometry'); nr = None
    for i, (sc, dist) in enumerate(waves):
        n = nt.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 4; key(n.inputs['W'], 'default_value', [(-1, 0), (200, 200 / 24 * .35 * (1 + i * .5))]); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, .5 + i); mp.inputs['Scale'].default_value = (1, .55, 1); nt.links.new(tc.outputs['Position'], mp.inputs[0]); nt.links.new(mp.outputs[0], n.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = dist; nt.links.new(n.outputs[0], bp.inputs['Height']); (nt.links.new(nr, bp.inputs['Normal']) if nr else None); nr = bp.outputs[0]
    lin(nt); nt.links.new(nr, b.inputs['Normal']); return m
