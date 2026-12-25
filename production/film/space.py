"""The Eagle over Earth, and the string loop. S06 S18 S19 S20 S21. The ship lies along x, nose at +x; one unit is a metre, Earth is a thousandth of its size."""
from scan import *
shot, args = sys.argv[1], sys.argv[2:]; R_ = random.Random(5); E = f'{W}/site/earth/'
reset(['ship', 'ringA', 'ringB', 'fins', 'fire', 'earth', 'loop', 'hidden', 'lights', 'furn']); C['hidden'].hide_render = True

def cubes(name, items, m, coll):
    """Many boxes at once: (centre, x axis, z axis, size)."""
    B = np.array([(sx, sy, sz) for sz in (-.5, .5) for sx, sy in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], np.float32); V = []; F = []
    for k, (c, x, z, s) in enumerate(items):
        x = Vector(x).normalized(); z = Vector(z).normalized(); y = z.cross(x); M_ = np.array([x, y, z], np.float32); V.append((B * np.array(s, np.float32)) @ M_ + np.array(c, np.float32)); F += [(a + 8 * k, b + 8 * k, c_ + 8 * k, d + 8 * k) for a, b, c_, d in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    o = np_mesh(name, np.concatenate(V), np.array(F), m, coll, None); u = o.data.uv_layers.new(name='uv'); q = np.random.default_rng(len(items)); n6 = len(items) * 6; o_ = q.random((n6, 2)).astype(np.float32); sz = np.array([max(i[3]) for i in items], np.float32).repeat(6) / 62; base = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], np.float32); u.data.foreach_set('uv', (o_[:, None] + base[None] * sz[:, None, None]).ravel()); return o
def turned(name, prof, m, coll, n=72, smooth=True):
    """A body of revolution about x from (x, r) pairs."""
    P = np.array(prof, np.float32); n += 1; a = np.linspace(0, math.tau, n); V = np.concatenate([np.stack([np.full(n, x), np.cos(a) * r, np.sin(a) * r], 1) for x, r in P]); F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(P) - 1) for j in range(n - 1)]
    uv = np.concatenate([np.stack([a / math.tau * max(1, round(P[:, 1].max() / 12)), np.full(n, x / 100)], 1) for x, r in P]); o = np_mesh(name, V, np.array(F), m, coll, uv, smooth=smooth); md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = math.radians(32); return o
def plated(name, c1, c2, metal, rough, sx=22, sy=9, bump_=.35):
    """Hull plates: each a slightly different shade, with a seam between."""
    m = pm(name, c1, rough, metal); nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sy, 1); nt.links.new(tc.outputs['UV'], mp.inputs[0]); nt.links.new(mp.outputs[0], br.inputs[0]); br.inputs['Color1'].default_value = (*c1, 1); br.inputs['Color2'].default_value = (*c2, 1); br.inputs['Mortar'].default_value = (.16, .165, .17, 1); br.inputs['Mortar Size'].default_value = .012; br.inputs['Scale'].default_value = 1; br.inputs['Bias'].default_value = -.2; nt.links.new(br.outputs[0], b.inputs['Base Color']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump_; bp.inputs['Distance'].default_value = .25; bp.invert = True; nt.links.new(br.outputs[1], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m

hull = plates('hull', 'hull', 1.0, .55, .20, .55, (1.02, 1.02, 1.02)); hull2 = plates('hull2', 'hull', 1.0, .8, .30, .55, (.66, .67, .69)); dark = pm('dark', (.115, .118, .125), .5, .3); gold = pm('foil', (.72, .47, .17), .28, .95); white = pm('white', (.70, .70, .69), .45); win = emit('win', (1.0, .80, .52), 7); blue = emit('blu', (.45, .75, 1.0), 9); red = emit('red', (1, .08, .04), 25); rad = vary(pm('rad', (.045, .043, .045), .35, .4), (.03, .03, .033), (.075, .07, .068), .06, stretch=(1, .05, 1)); hot = emit('hot', (1.0, .22, .05), 0.0); hot.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.10, .095, .09, 1)

def greeble(x0, x1, r, n, m, coll, s=(1.5, 5), h=(.4, 2.2), seed=1):
    q = random.Random(seed); it = []
    for _ in range(n): a = q.uniform(0, math.tau); up = (0, math.cos(a), math.sin(a)); hh = q.uniform(*h); x = q.uniform(x0, x1); it.append(((x, up[1] * (r + hh / 2 - .15), up[2] * (r + hh / 2 - .15)), (1, 0, 0), up, (q.uniform(*s), q.uniform(s[0], s[1] * .7), hh)))
    return cubes('greeble', it, m, coll)
def ring(coll, x0, rad_, seed):
    """Hundreds of pods, each launched on its own and joined in space."""
    q = random.Random(seed); n = 72; pods = [[], [], []]; wins = []; frames = []; pipes = []
    for i in range(n):
        a = math.tau * i / n; up = Vector((0, math.cos(a), math.sin(a))); tan = Vector((0, -math.sin(a), math.cos(a))); w = math.tau * rad_ / n
        for lane in (-1, 0, 1):
            if q.random() < .05: continue
            hh = q.uniform(7.5, 10.5); xx = x0 + lane * 9.6; c = up * (rad_ + (hh - 9) / 2) + Vector((xx, 0, 0)); pods[q.choices((0, 1, 2), (6, 3, 1))[0]].append((c, (1, 0, 0), up, (8.9, w * .93, hh)))
            for s in (-1, 1):
                if lane == s or lane == 0 and q.random() < .3:
                    for k in range(3):
                        if q.random() < .62: wins.append((c + Vector((s * 4.47, 0, 0)) + up * (k * 2.1 - 2.1) + tan * q.uniform(-1.8, 1.8), (1, 0, 0), up, (.12, q.uniform(1.0, 2.6), .7)))
            if q.random() < .55: wins.append((c - up * (hh / 2 + .03) + Vector((q.uniform(-2, 2), 0, 0)), (1, 0, 0), up, (q.uniform(1.5, 4), 1.1, .12)))
            if q.random() < .5: frames.append((c + up * (hh / 2 + .5), (1, 0, 0), up, (q.uniform(2, 6), q.uniform(1.5, 5), 1.0)))
        for s in (-1, 1): frames.append((up * (rad_ - 5.4) + Vector((x0 + s * 11, 0, 0)), (1, 0, 0), up, (1.6, w * 1.02, 1.6)))
    for k, m in enumerate((hull, hull2, white)): cubes('pods', pods[k], m, coll)
    cubes('podwin', wins, win, coll); cubes('podframe', frames, dark, coll)
    for i in range(8):
        a = math.tau * i / 8; up = Vector((0, math.cos(a), math.sin(a))); tan = Vector((0, -math.sin(a), math.cos(a))); X = Vector((x0, 0, 0)); tube('spoke', [X + up * 14, X + up * (rad_ - 4)], 2.3, hull2, coll, 16)
        for s in (-1, 1): tube('stay', [X + up * 15 + Vector((s * 5, 0, 0)), X + up * (rad_ - 5) + Vector((s * 9, 0, 0))], .35, dark, coll, 6)
        cubes('hoops', [(X + up * r, (1, 0, 0), up, (6.2, 6.2, .8)) for r in np.arange(24, rad_ - 8, 9.5)], hull, coll); cubes('swin', [(X + up * r + Vector((2.32, 0, 0)), (1, 0, 0), up, (.1, .7, 2.2)) for r in np.arange(29, rad_ - 8, 9.5)], win, coll)
    turned('hub', [(x0 - 13, 13), (x0 - 12, 18), (x0 - 4, 21), (x0 + 4, 21), (x0 + 12, 18), (x0 + 13, 13)], hull2, coll); greeble(x0 - 9, x0 + 9, 20, 40, hull, coll, (1.5, 4), (.5, 2), seed)
def eagle():
    turned('nose', [(300, .01), (299, 4), (295, 8), (287, 11.6), (276, 14), (262, 15.2), (240, 16), (222, 16)], hull, 'ship'); turned('band', [(283.5, 12.55), (283, 13.1), (279.5, 13.9), (279, 13.4)], dark, 'ship')
    cubes('bridge', [((281.2, math.cos(a) * 13.55, math.sin(a) * 13.55), (1, -.23 * math.cos(a), -.23 * math.sin(a)), (0, math.cos(a), math.sin(a)), (2.0, 1.9, .5)) for a in np.linspace(0, math.tau, 30, endpoint=False)], win, 'ship')
    turned('fore', [(222, 13), (221, 16.4), (180, 16.4), (179, 12.5), (140, 12.5), (139, 14.5), (118, 14.5), (117, 12), (62, 12), (61, 15.5), (22, 15.5), (21, 9), (-60, 9)], hull, 'ship'); greeble(182, 262, 15.6, 200, hull, 'ship', (1.5, 7), (.4, 1.8), 2); greeble(120, 138, 14, 70, hull, 'ship', (1.5, 5), (.4, 2), 3); greeble(24, 60, 15, 120, hull, 'ship', (1.5, 6), (.4, 2.6), 4)
    q = random.Random(9); cubes('fwin', [((q.uniform(185, 274), math.cos(a) * 16.2, math.sin(a) * 16.2), (1, 0, 0), (0, math.cos(a), math.sin(a)), (q.uniform(.8, 2.4), .7, .5)) for a in [q.uniform(0, 6.28) for _ in range(150)]], win, 'ship')
    for k, x in enumerate(np.arange(-55, 20, 15.0)):      # reaction-mass tanks round the spine
        for i in range(6): a = math.tau * (i + .5 * (k % 2)) / 6; c = Vector((x, math.cos(a) * 17, math.sin(a) * 17)); b = ball('tank', tuple(c), 7.0, white if (i + k) % 4 else gold, 'ship', 28); tube('tstrut', [(x, math.cos(a) * 8, math.sin(a) * 8), tuple(c)], .7, dark, 'ship', 8)
    for i in range(6): a = math.tau * i / 6; tube('longeron', [(22, math.cos(a) * 10.5, math.sin(a) * 10.5), (-190, math.cos(a) * 10.5, math.sin(a) * 10.5)], .8, dark, 'ship', 8)
    tr = []
    for x in np.arange(-186, -60, 11.0):
        for i in range(6): a, b = math.tau * i / 6, math.tau * (i + 1) / 6; tube('truss', [(x, math.cos(a) * 10.5, math.sin(a) * 10.5), (x + 11, math.cos(b) * 10.5, math.sin(b) * 10.5)], .32, hull2, 'ship', 5)
        turned('rib', [(x - .6, 9.6), (x - .6, 11.6), (x + .6, 11.6), (x + .6, 9.6)], hull, 'ship', 36)
    turned('core', [(-60, 6), (-190, 6)], hull2, 'ship'); greeble(-185, -62, 6, 150, gold, 'ship', (2, 9), (.5, 2.4), 6)
    turned('reactor', [(-188, 9), (-190, 19), (-196, 22), (-232, 22), (-240, 18), (-246, 20), (-262, 20), (-266, 14)], hull, 'ship'); greeble(-231, -196, 21.6, 110, hull, 'ship', (2, 7), (.6, 3), 7); greeble(-261, -247, 19.6, 80, dark, 'ship', (2, 5), (.6, 2.4), 8)
    for i in range(7):
        a = math.tau * i / 6; y, z = (0, 0) if i == 6 else (math.cos(a) * 12.5, math.sin(a) * 12.5); o = turned('nozzle', [(-262, 2.2), (-268, 2.4), (-274, 3.4), (-282, 4.9), (-292, 5.9), (-292.2, 5.6), (-282, 4.5), (-272, 2.6)], dark, 'ship', 40); o.location = (0, y, z)
        for k in range(4): h_ = turned('coil', [(-270 - k * 5.4, 4.0 + k * .75), (-270 - k * 5.4, 4.9 + k * .75), (-271.4 - k * 5.4, 4.9 + k * .75), (-271.4 - k * 5.4, 4.0 + k * .75)], gold, 'ship', 32); h_.location = (0, y, z)
    for x, a in ((262, .5), (225, 2.6), (140, 4.2), (24, 1.2), (-196, .4), (-196, 3.5)): ball('nav', (x, math.cos(a) * 17.6, math.sin(a) * 17.6), .7, red, 'ship', 12)
    for i, a in enumerate((.9, 2.99, 5.08)):                # transporters already docked
        up = Vector((0, math.cos(a), math.sin(a))); o = turned('trans', [(206, .01), (204, 4), (196, 6), (170, 6.2), (168, 5), (166, 5.6), (163, 5.8)], white, 'ship', 40); o.location = up * 25; tube('arm', [(186, *(up * 15)[1:]), (186, *(up * 20)[1:])], 1.6, dark, 'ship', 10)
    ring('ringA', 160, 96, 11); ring('ringB', 92, 96, 12)
    for i in range(4):                                       # radiators, folded along the spine until they open like fins
        a = math.pi / 4 + i * math.pi / 2; piv = bpy.data.objects.new(f'fin{i}', None); C['fins'].objects.link(piv); piv.location = (-66, math.cos(a) * 12, math.sin(a) * 12); piv.rotation_mode = 'XYZ'; piv.rotation_euler = (a - math.pi / 2, 0, 0)
        for k in range(5):
            seg = bpy.data.objects.new(f'seg{i}{k}', None); C['fins'].objects.link(seg); seg.parent = piv if k == 0 else bpy.data.objects[f'seg{i}{k - 1}']; seg.location = (0, 0, 0) if k == 0 else (0, 0, 27)
            o = cubes('panel', [((-56, 0, 13.4), (1, 0, 0), (0, 0, 1), (112, .5, 26))], rad, 'fins'); o.parent = seg; o2 = cubes('pipes', [((-56, s * .35, z), (1, 0, 0), (0, 0, 1), (111, .16, .22)) for z in np.arange(1.5, 26, 2.45) for s in (-1, 1)], hot, 'fins'); o2.parent = seg; o3 = cubes('edge', [((x, 0, 13.4), (1, 0, 0), (0, 0, 1), (.9, 1.1, 26.6)) for x in (-.4, -28, -56, -84, -111.6)], hull, 'fins'); o3.parent = seg
def fins(pairs):
    """0 folded, 1 open."""
    for i in range(4):
        for k in range(5):
            s = bpy.data.objects[f'seg{i}{k}']
            for f, v in pairs: s.rotation_euler = ((1 - v) * (math.radians(-86) if k == 0 else math.radians(172 if k % 2 else -172)), 0, 0); s.keyframe_insert('rotation_euler', frame=f)
            lin(s)
def spin(n, deg):
    for c, s in (('ringA', 1), ('ringB', -1)):
        e = bpy.data.objects.new(c + '.axis', None); C['ship'].objects.link(e)
        for o in list(C[c].objects):
            if o.parent is None: o.parent = e
        for f in (-1, n): e.rotation_euler = (math.radians(s * deg * f / 24), 0, 0); e.keyframe_insert('rotation_euler', frame=f)
        lin(e)
def plume(pairs, L=230):
    """Plasma from the seven engines: a hot core and a long blue veil."""
    for nm, r0, r1, l, col, st in (('core', 2.2, .4, L * .42, (.85, .93, 1), 1.0), ('veil', 5.2, 9.5, L, (.22, .48, 1.0), .10)):
        m = bpy.data.materials.new('pl.' + nm); m.use_nodes = True; nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*col, 1); t = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(t.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs['Surface'])
        tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -286 - l; mr.inputs['From Max'].default_value = -286; nt.links.new(sp.outputs[0], mr.inputs[0]); pw = math_node(nt, 'POWER', mr.outputs[0], 2.2); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; fc = math_node(nt, 'SUBTRACT', 1.0, lw.outputs['Facing']); fc = math_node(nt, 'POWER', fc, 2.0); v = nt.nodes.new('ShaderNodeValue'); nt.links.new(math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', pw, fc), v.outputs[0]), e.inputs[1])
        for f, q in pairs: v.outputs[0].default_value = q * st * 60; v.outputs[0].keyframe_insert('default_value', frame=f)
        lin(nt); m.cycles.emission_sampling = 'NONE'
        for i in range(7): a = math.tau * i / 6; o = turned('plume', [(-286 - l * u, r0 + (r1 - r0) * u ** .7) for u in np.linspace(0, 1, 14)], m, 'fire', 24); o.location = (0, 0, 0) if i == 6 else (0, math.cos(a) * 12.5, math.sin(a) * 12.5)
    l_ = bpy.data.lights.new('burn', 'POINT'); l_.color = (.4, .65, 1); l_.shadow_soft_size = 12; o = bpy.data.objects.new('burn', l_); C['lights'].objects.link(o); o.location = (-310, 0, 0); key(l_, 'energy', [(f, q * 4e6) for f, q in pairs]); lin(l_)

def earth(centre, sun, spin_=(0, 0, 0)):
    R = 6371.0; bpy.ops.mesh.primitive_uv_sphere_add(segments=512, ring_count=256, radius=R, location=centre, rotation=spin_); o = bpy.context.object; [c.objects.unlink(o) for c in o.users_collection]; C['earth'].objects.link(o); bpy.ops.object.shade_smooth() if False else [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    m = pm('earth', (0, 0, 0), .6); o.data.materials.append(m); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    def tex(f, cs='sRGB'): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(E + f); t.image.colorspace_settings.name = cs; t.interpolation = 'Cubic'; tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['UV'], t.inputs[0]); return t.outputs[0]
    day, ngt, cl = tex('day.jpg'), tex('night.jpg'), tex('clouds.png', 'Non-Color'); g = nt.nodes.new('ShaderNodeNewGeometry'); dp = nt.nodes.new('ShaderNodeVectorMath'); dp.operation = 'DOT_PRODUCT'; dp.inputs[1].default_value = sun; nt.links.new(g.outputs['Normal'], dp.inputs[0]); lit = nt.nodes.new('ShaderNodeMapRange'); lit.inputs['From Min'].default_value = -.10; lit.inputs['From Max'].default_value = .06; lit.inputs['To Min'].default_value = 1; lit.inputs['To Max'].default_value = 0; nt.links.new(dp.outputs['Value'], lit.inputs[0])
    sea = nt.nodes.new('ShaderNodeMixRGB'); sea.blend_type = 'ADD'; sea.inputs[0].default_value = 1; sea.inputs[2].default_value = (.006, .016, .038, 1); nt.links.new(day, sea.inputs[1]); mx = nt.nodes.new('ShaderNodeMixRGB'); nt.links.new(cl, mx.inputs[0]); nt.links.new(sea.outputs[0], mx.inputs[1]); mx.inputs[2].default_value = (.86, .88, .90, 1); nt.links.new(mx.outputs[0], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = 9; nt.links.new(cl, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(day, sp.inputs[0]); wt = nt.nodes.new('ShaderNodeMapRange'); wt.inputs['From Min'].default_value = .02; wt.inputs['From Max'].default_value = .06; wt.inputs['To Min'].default_value = .30; wt.inputs['To Max'].default_value = .85; nt.links.new(sp.outputs[0], wt.inputs[0]); nt.links.new(math_node(nt, 'MAXIMUM', wt.outputs[0], cl), b.inputs['Roughness'])
    pwn = nt.nodes.new('ShaderNodeGamma'); pwn.inputs[1].default_value = 2.4; nt.links.new(ngt, pwn.inputs[0]); nm = nt.nodes.new('ShaderNodeMixRGB'); nm.blend_type = 'MULTIPLY'; nm.inputs[0].default_value = 1; nt.links.new(pwn.outputs[0], nm.inputs[1]); nm.inputs[2].default_value = (1, .72, .42, 1); nt.links.new(nm.outputs[0], b.inputs['Emission Color']); nt.links.new(math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', lit.outputs[0], math_node(nt, 'SUBTRACT', 1.0, cl)), 1.6), b.inputs['Emission Strength']); m.cycles.emission_sampling = 'NONE'
    # air: a thin lit shell, deepest where the eye runs along it
    k = 1.022; bpy.ops.mesh.primitive_uv_sphere_add(segments=512, ring_count=256, radius=R * k, location=centre); a = bpy.context.object; [c.objects.unlink(a) for c in a.users_collection]; C['earth'].objects.link(a); [setattr(p, 'use_smooth', True) for p in a.data.polygons]; a.visible_shadow = False; a.visible_diffuse = False; a.visible_glossy = False
    m = bpy.data.materials.new('air'); m.use_nodes = True; a.data.materials.append(m); nt = m.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; g = nt.nodes.new('ShaderNodeNewGeometry'); dv = nt.nodes.new('ShaderNodeVectorMath'); dv.operation = 'DOT_PRODUCT'; nt.links.new(g.outputs['Normal'], dv.inputs[0]); nt.links.new(g.outputs['Incoming'], dv.inputs[1]); f = math_node(nt, 'ABSOLUTE', dv.outputs['Value']); im = math_node(nt, 'MULTIPLY', math_node(nt, 'SQRT', math_node(nt, 'SUBTRACT', 1.0, math_node(nt, 'MULTIPLY', f, f))), k)     # nearest approach to the centre, in Earth radii
    above = math_node(nt, 'EXPONENT', math_node(nt, 'MULTIPLY', math_node(nt, 'MAXIMUM', math_node(nt, 'SUBTRACT', im, 1.0), 0.0), -300.0)); below = math_node(nt, 'ADD', .035, math_node(nt, 'POWER', math_node(nt, 'MINIMUM', im, 1.0), 26.0)); dens = math_node(nt, 'MULTIPLY', above, below)
    ds = nt.nodes.new('ShaderNodeVectorMath'); ds.operation = 'DOT_PRODUCT'; ds.inputs[1].default_value = sun; nt.links.new(g.outputs['Normal'], ds.inputs[0]); r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .40; e[0].color = (0, 0, 0, 1); e[1].position = .80; e[1].color = (.20, .46, 1.0, 1)
    for p, c in ((.46, (.10, .035, .02, 1)), (.51, (.55, .25, .12, 1)), (.58, (.24, .42, .80, 1))): q = e.new(p); q.color = c
    nt.links.new(math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', ds.outputs['Value'], .5), .5), r.inputs[0]); em = nt.nodes.new('ShaderNodeEmission'); up_ = nt.nodes.new('ShaderNodeMapRange'); up_.inputs['From Min'].default_value = 1.0005; up_.inputs['From Max'].default_value = 1.0065; nt.links.new(im, up_.inputs[0]); hi = nt.nodes.new('ShaderNodeMixRGB'); lum = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(r.outputs[0], lum.inputs[0]); bl = nt.nodes.new('ShaderNodeMixRGB'); bl.blend_type = 'MULTIPLY'; bl.inputs[0].default_value = 1; bl.inputs[1].default_value = (.22, .62, 1.9, 1); nt.links.new(lum.outputs[0], bl.inputs[2]); nt.links.new(up_.outputs[0], hi.inputs[0]); nt.links.new(r.outputs[0], hi.inputs[1]); nt.links.new(bl.outputs[0], hi.inputs[2])
    nt.links.new(hi.outputs[0], em.inputs[0]); nt.links.new(math_node(nt, 'MULTIPLY', dens, 5.5), em.inputs[1]); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1]); fr = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(g.outputs['Backfacing'], fr.inputs[0]); nt.links.new(ad.outputs[0], fr.inputs[1]); nt.links.new(tr.outputs[0], fr.inputs[2]); nt.links.new(fr.outputs[0], out.inputs['Surface']); m.cycles.emission_sampling = 'NONE'
def sky(strength=.62):
    w = bpy.data.worlds.new('space'); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; a = np.load(f'{W}/site/galaxy.npy').astype(np.float32)[::-1]; h, wd = a.shape[:2]; im = bpy.data.images.new('stars', wd, h, float_buffer=True); px = np.ones((h, wd, 4), np.float32); px[..., :3] = a; im.pixels.foreach_set(px.ravel()); im.pack(); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = im; e.interpolation = 'Cubic'; nt.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = strength
def fill(d, power, col, soft_=40):
    d = Vector(d).normalized(); l = bpy.data.lights.new('fill', 'SUN'); l.energy = power; l.color = col; l.angle = math.radians(soft_); o = bpy.data.objects.new('fill', l); C['lights'].objects.link(o); o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    if 'lit' not in bpy.data.collections:
        L_ = bpy.data.collections.new('lit'); [L_.children.link(C[k]) for k in ('ship', 'ringA', 'ringB', 'fins')]
    o.light_linking.receiver_collection = bpy.data.collections['lit']
def sunlight(d, power=4.2, col=(1, .94, .86), disc=True):
    d = Vector(d).normalized(); l = bpy.data.lights.new('sun', 'SUN'); l.energy = power; l.color = col; l.angle = math.radians(.5); o = bpy.data.objects.new('sun', l); C['lights'].objects.link(o); o.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    if disc: m = emit('sundisc', (1, .93, .82), 900); m.cycles.emission_sampling = 'NONE'; b = ball('sundisc', tuple(d * 90000), 90000 * math.tan(math.radians(.42)), m, 'lights', 32); b.visible_diffuse = b.visible_glossy = False; return o, b
    return o, None
def loop(x, r, pairs, open_):
    """A cosmic string loop: a thread of light that closes into a ring, with another sky inside."""
    m = emit('string', (1.0, .86, .62), 160); m.cycles.emission_sampling = 'NONE'; m2 = emit('string2', (.55, .72, 1.0), 45); m2.cycles.emission_sampling = 'NONE'
    for k, (mm, rr, am) in enumerate(((m, 2.6, 1.5), (m2, 1.0, 7), (m2, .7, 12), (m, .6, 18))):
        c = bpy.data.curves.new(f'str{k}', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = rr; c.bevel_resolution = 2; s = c.splines.new('POLY'); N = 520; s.points.add(N)
        for i in range(N + 1): t = math.tau * i / N; w_ = r + am * (math.sin(5 * t + k) + .6 * math.sin(11 * t + 2 * k) + .35 * math.sin(23 * t + k * 3)) * .55; s.points[i].co = (x + am * math.sin(7 * t + k * 2), math.cos(t + 1.9 + k * .7) * w_, math.sin(t + 1.9 + k * .7) * w_, 1)
        o = bpy.data.objects.new(f'str{k}', c); C['loop'].objects.link(o); c.materials.append(mm)
        for f, v in pairs: c.bevel_factor_end = min(1, max(0.0, v)); c.keyframe_insert('bevel_factor_end', frame=f)
        lin(c)
    d = bpy.data.materials.new('through'); d.use_nodes = True; nt = d.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; tc = nt.nodes.new('ShaderNodeTexCoord'); sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = 1 / r; nt.links.new(tc.outputs['Object'], sc.inputs[0]); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(sc.outputs[0], ln.inputs[0]); rad_ = ln.outputs['Value']
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(sc.outputs[0], sp.inputs[0]); nrm = nt.nodes.new('ShaderNodeVectorMath'); nrm.operation = 'NORMALIZE'; nt.links.new(sc.outputs[0], nrm.inputs[0]); depth = math_node(nt, 'MULTIPLY', math_node(nt, 'LOGARITHM', math_node(nt, 'MAXIMUM', rad_, .004), 2.718), -.85); tm = nt.nodes.new('ShaderNodeValue'); [(setattr(tm.outputs[0], 'default_value', f * .030), tm.outputs[0].keyframe_insert('default_value', frame=f)) for f in (-1, 400)]
    ax = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(math_node(nt, 'SUBTRACT', depth, tm.outputs[0]), ax.inputs[0]); sn = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(nrm.outputs[0], sn.inputs[0]); sw = lambda q: math_node(nt, 'MULTIPLY', q, 1.55); nt.links.new(sw(sn.outputs[1]), ax.inputs[1]); nt.links.new(sw(sn.outputs[2]), ax.inputs[2])
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.25; n1.inputs['Detail'].default_value = 8; n1.inputs['Roughness'].default_value = .60; n1.inputs['Distortion'].default_value = .5; nt.links.new(ax.outputs[0], n1.inputs[0]); cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .40; e[0].color = (.002, .004, .016, 1); e[1].position = .80; e[1].color = (1.0, .74, .42, 1)
    for p, c in ((.50, (.010, .030, .13, 1)), (.60, (.05, .10, .42, 1)), (.69, (.42, .22, .52, 1))): q = e.new(p); q.color = c
    nt.links.new(n1.outputs[0], cr.inputs[0]); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 15; nt.links.new(ax.outputs[0], vo.inputs['Vector']); st = nt.nodes.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = .0; st.inputs['From Max'].default_value = .085; st.inputs['To Min'].default_value = 5; st.inputs['To Max'].default_value = 0; nt.links.new(vo.outputs['Distance'], st.inputs[0]); ad = nt.nodes.new('ShaderNodeMixRGB'); ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; nt.links.new(cr.outputs[0], ad.inputs[1]); nt.links.new(st.outputs[0], ad.inputs[2])
    rim = math_node(nt, 'ADD', math_node(nt, 'POWER', rad_, 9.0), math_node(nt, 'MULTIPLY', math_node(nt, 'POWER', math_node(nt, 'SUBTRACT', 1.0, math_node(nt, 'MINIMUM', rad_, 1.0)), 9.0), 2.2)); em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(ad.outputs[0], em.inputs[0]); v = nt.nodes.new('ShaderNodeValue'); nt.links.new(math_node(nt, 'MULTIPLY', math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', rim, 3.2), .9), v.outputs[0]), em.inputs[1]); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); fv = nt.nodes.new('ShaderNodeValue'); nt.links.new(fv.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface']); d.cycles.emission_sampling = 'NONE'
    for f, q in open_: v.outputs[0].default_value = q; v.outputs[0].keyframe_insert('default_value', frame=f); fv.outputs[0].default_value = min(1, q * 1.6); fv.outputs[0].keyframe_insert('default_value', frame=f)
    lin(nt); o = turned('disc', [(0, .5), (0, r * .5), (0, r * .985)], d, 'loop', 96); o.location = (x, 0, 0)
    h_ = bpy.data.materials.new('halo'); h_.use_nodes = True; nt = h_.node_tree; out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]; tc = nt.nodes.new('ShaderNodeTexCoord'); ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(tc.outputs['Object'], ln.inputs[0]); q = nt.nodes.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = r; q.inputs['From Max'].default_value = r * 1.5; q.inputs['To Min'].default_value = 1; q.inputs['To Max'].default_value = 0; nt.links.new(ln.outputs['Value'], q.inputs[0]); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (.60, .66, 1.0, 1); v = nt.nodes.new('ShaderNodeValue'); nt.links.new(math_node(nt, 'MULTIPLY', math_node(nt, 'POWER', q.outputs[0], 5.0), v.outputs[0]), em.inputs[1]); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader'); nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], out.inputs['Surface']); h_.cycles.emission_sampling = 'NONE'
    for f, u in open_: v.outputs[0].default_value = u * .9; v.outputs[0].keyframe_insert('default_value', frame=f)
    lin(nt); o = turned('haloring', [(0, r * 1.0), (0, r * 1.25), (0, r * 1.5)], h_, 'loop', 96); o.location = (x, 0, 0)
    l = bpy.data.lights.new('ringlight', 'AREA'); l.shape = 'DISK'; l.size = r * 1.6; l.color = (1, .82, .62); q = bpy.data.objects.new('ringlight', l); C['lights'].objects.link(q); q.location = (x - 6, 0, 0); q.rotation_euler = (0, math.radians(90), 0); q.visible_camera = False; key(l, 'energy', [(f, u * 3.2e7) for f, u in open_]); lin(l)

eagle(); sky()
if shot == 'S06':
    n = 128; stage(.35, 96, .015); S = Vector((.70, .70, -.118)).normalized(); earth((3300, 1500, -7150), S, (.35, .2, 3.6)); sunlight(S, 9.0); fill((.93, -.34, .02), 2.6, (1.0, .74, .50), 3); fill((-.2, -.75, .62), .22, (.55, .70, 1.0)); fill((.3, -.35, -.85), .30, (.45, .65, 1.0)); spin(n, 9); fins([(-1, 0)])
    fly(n, lambda t, f: dict(pos=mix((-250, -520, 42), (-40, -455, 86), soft(t)), to=mix((235, 0, -24), (150, 10, -6), soft(t)), roll=mix(-8, -1, soft(t))), lens=28)
if shot == 'S18':
    n = 64; stage(.1, 72); S = Vector((.62, -.42, .66)).normalized(); earth((900, 4700, -5600), S, (.3, .1, 1.2)); sunlight(S, 4.6, disc=False); fill((0, .5, -.8), .5, (.5, .7, 1)); fins([(-1, 1)])
    fly(n, lambda t, f: dict(pos=mix((268, -74, 62), (150, -52, 38), ease(t)), to=mix((60, 26, -20), (-70, 30, -30), ease(t)), roll=mix(10, 24, ease(t))), lens=18); spin(n, 10)
if shot == 'S19':
    n = 64; stage(.05, 72); S = Vector((.10, -.62, .78)).normalized(); earth((3900, 3300, -5900), S, (.5, .4, 2.6)); sunlight(S, 4.6, disc=False); fins([(-1, 0), (3, .0), (12, .20), (22, .62), (30, .95), (35, 1.0), (n, 1.0)]); P = [(-1, 0), (36, 0), (38, 1.5), (41, .8), (46, 1.05), (n, 1.15)]; plume(P); glow(hot, [(-1, 0), (38, 0), (54, 1.6), (n, 2.2)]); spin(n, 9)
    fly(n, lambda t, f: dict(pos=tuple(a + b for a, b in zip(mix((-560, -330, 150), (-505, -262, 96), ease(t)), shake(f, 1.3 if f > 37 else 0))), to=mix((-60, 10, 0), (-90, 0, 6), ease(t)), roll=mix(-5, -9, t)), lens=26)
if shot == 'S20':
    n = 64; stage(.1, 72); S = Vector((-.55, -.6, .58)).normalized(); earth((-4200, 6200, -4200), S); sunlight(S, 4.2, disc=False); fins([(-1, 1)]); glow(hot, [(-1, 1.8)]); plume([(-1, .9), (n, .9)]); spin(n, 9); loop(3400, 640, [(-1, 0), (4, .02), (14, .22), (26, .60), (36, .92), (40, 1), (n, 1)], [(-1, 0), (38, 0), (42, 1.6), (48, .7), (n, .95)])
    fly(n, lambda t, f: dict(pos=tuple(a + b for a, b in zip(mix((-150, -150, 88), (-70, -118, 66), ease(t)), shake(f, .8 if f > 38 else .1))), to=(3400, 60, -20), roll=mix(4, -2, t)), lens=24)
if shot == 'S21':
    n = 128; stage(.05, 72); S = Vector((-.55, -.6, .58)).normalized(); earth((-6200, 8200, -5200), S); sunlight(S, 4.0, disc=False); fins([(-1, 1)]); glow(hot, [(-1, 2.2)]); plume([(-1, 1.1), (n, 1.7)], 300); spin(n, 9)
    trav = lambda t: 3300 * (max(0.0, t) ** 2.6); r_ = 640; loop(3400, r_, [(-1, 1)], [(-1, .9), (90, 1.3), (118, 4), (n, 16)])
    root = bpy.data.objects.new('ship.root', None); C['ship'].objects.link(root)
    for c in ('ship', 'fins', 'fire', 'ringA', 'ringB'):
        for o in C[c].objects:
            if o.parent is None and o is not root: o.parent = root
    bpy.data.objects['burn'].parent = root
    for f in range(-1, n + 1): root.location = (trav(max(0, f) / (n - 1)), 0, 0); root.keyframe_insert('location', frame=f)
    lin(root)
    fly(n, lambda t, f: dict(pos=tuple(a + b for a, b in zip((trav(t) + mix(-640, -470, ease(t)), mix(-215, -58, ease(t)), mix(120, 64, ease(t))), shake(f, mix(.3, 3.0, t ** 2)))), to=(trav(t) + mix(420, 1500, ease(t)), 0, 0), roll=mix(-4, 20, t ** 2), lens=mix(30, 19, ease(t))), lens=26)
roll_film(shot, n, args)
