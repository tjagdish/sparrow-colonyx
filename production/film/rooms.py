"""Shots inside the two places already built: S01 S02 S23 in the dome, S03 S05 at the tower. rooms.py <shot> <draft|final|look f,f>"""
from kit import *
shot, args = sys.argv[1], sys.argv[2:]; TIP = Vector((-.093, -17.21, 1.275))
def mats(*n): return [bpy.data.materials[k] for k in n if k in bpy.data.materials]
if shot in ('S01', 'S02', 'S23', 'A1'):
    bpy.ops.wm.open_mainfile(filepath=f'{W}/out/dome.blend')
    if shot == 'S01':
        stage(1.0, 90); n = 128; glow(bpy.data.materials['deskled'], [(0, 46)]); glow(bpy.data.materials['arch'], [(0, 26)])
        fly(n, lambda t, f: dict(pos=mix((.235, -17.60, 1.215), (.02, -17.72, 1.185), ease(t)), to=mix((-.115, -17.16, 1.165), (-.165, -17.16, 1.150), ease(t)), focus=mix(.475, .505, ease(t))), lens=52, dof=3.6)
    if shot == 'A1':
        stage(1.0, 110, .015); n = 256
        for q in bpy.data.materials['screenm'].node_tree.nodes:
            for k_ in ('Strength', 'Emission Strength'):
                if k_ in q.inputs: q.inputs[k_].default_value *= .35                 # a lamp in the corner of the eye, not something to read
        for k_ in ('screen', 'sback', 'sfoot', 'sstem'): bpy.data.objects[k_].hide_render = True      # nothing to read beside the plant
        w_ = bpy.context.scene.world.node_tree; ev = w_.nodes['Environment Texture']; g_ = np.load(f'{W}/site/galaxy.npy').astype(np.float32)[::-1]; hh, wd = g_.shape[:2]; im = bpy.data.images.new('milky', wd, hh, float_buffer=True); px = np.ones((hh, wd, 4), np.float32); px[..., :3] = g_ * float(os.environ.get('GS', '.50')); im.pixels.foreach_set(px.ravel()); im.pack(); ev.image = im; ev.interpolation = 'Cubic'      # the real sky over the dome
        mp = w_.nodes.new('ShaderNodeMapping'); el_, az_, ti_ = [math.radians(float(v)) for v in os.environ.get('GR', '17,5,62').split(',')]; from mathutils import Matrix; d_ = Vector((math.sin(az_) * math.cos(el_), math.cos(az_) * math.cos(el_), math.sin(el_))); r_ = d_.cross(Vector((0, 0, 1))).normalized(); u_ = r_.cross(d_); b_ = r_ * math.cos(ti_) + u_ * math.sin(ti_); mp.inputs['Rotation'].default_value = Matrix((d_, b_, d_.cross(b_))).to_euler()      # its heart low behind the far door, the band rising between the arches; w_.links.new(w_.nodes['Texture Coordinate'].outputs['Generated'], mp.inputs[0]); w_.links.new(mp.outputs[0], ev.inputs[0])
        for q in w_.nodes['Color Ramp'].color_ramp.elements: q.color = (*[c * float(os.environ.get('RS', '.40')) for c in q.color[:3]], 1)
        ct = bpy.data.materials['clad'].node_tree; o_ = [q for q in ct.nodes if q.type == 'OUTPUT_MATERIAL'][0]; sf = o_.inputs['Surface'].links[0].from_socket; mx_ = ct.nodes.new('ShaderNodeMixShader'); mx_.inputs[0].default_value = float(os.environ.get('CL', '.80')); tr_ = ct.nodes.new('ShaderNodeBsdfTransparent'); ct.links.new(sf, mx_.inputs[1]); ct.links.new(tr_.outputs[0], mx_.inputs[2]); ct.links.new(mx_.outputs[0], o_.inputs['Surface'])      # a clean night: the panels nearly vanish
        for q in bpy.data.materials['sand'].node_tree.nodes:
            if q.type == 'VALTORGB':
                for e_ in q.color_ramp.elements: e_.color = (*[c * .30 for c in e_.color[:3]], 1)
        q_ = np.random.default_rng(9); xx_ = np.linspace(-6000, 6000, 1100)
        for d_, h_, cz in ((1500, 60, (.0040, .0055, .0095)), (2300, 130, (.0065, .0090, .0155)), (2950, 235, (.0100, .0138, .0235))):      # mesas on the night horizon, each a little paler
            y_ = np.zeros(1100); [y_.__iadd__(q_.normal(0, 1) / f ** 1.1 * np.sin(xx_ / 6000 * f * 3.1 + q_.uniform(0, 6.28))) for f in range(1, 70)]; y_ = np.clip((y_ - y_.mean()) / y_.std() * .6, -.5, .55) + .5; m_ = bpy.data.materials.new(f'far{d_}'); m_.use_nodes = True; t_ = m_.node_tree; [t_.nodes.remove(z) for z in list(t_.nodes) if z.type != 'OUTPUT_MATERIAL']; em = t_.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*cz, 1); t_.links.new(em.outputs[0], t_.nodes[0].inputs[0]); me = bpy.data.meshes.new(f'far{d_}'); V_ = [(float(x), d_, -10.0) for x in xx_] + [(float(x), d_, float(z * h_)) for x, z in zip(xx_, y_)]; me.from_pydata(V_, [], [(i, i + 1, 1101 + i, 1100 + i) for i in range(1099)]); me.materials.append(m_); o_ = bpy.data.objects.new(f'far{d_}', me); bpy.context.scene.collection.objects.link(o_)
        glow(bpy.data.materials['deskled'], [(-1, 46), (96, 46), (150, 120)]); glow(bpy.data.materials['arch'], [(-1, 22)])
        KEYS = ((0, (.235, -17.60, 1.215), (-.115, -17.16, 1.165), 52, .475), (92, (.06, -17.70, 1.19), (-.155, -17.16, 1.155), 50, .52), (128, (.00, -17.98, 1.27), (-.16, -17.12, 1.13), 40, .84), (166, (-.02, -18.62, 1.62), (-.10, -15.0, 1.35), 26, 2.2), (208, (0, -18.45, 3.6), (0, -6.0, 3.2), 21, 7.0), (n - 1, (0, -18.02, 5.7), (0, -2.0, 6.9), 19, 14.0))
        def along(f):                                             # a smooth line through the marks
            T_ = [k[0] for k in KEYS]; f = min(max(f, 0), n - 1); i = max(j for j in range(len(T_)) if T_[j] <= f); i = min(i, len(KEYS) - 2); u = (f - T_[i]) / (T_[i + 1] - T_[i]); h0, h1, m0, m1 = 2 * u ** 3 - 3 * u * u + 1, -2 * u ** 3 + 3 * u * u, u ** 3 - 2 * u * u + u, u ** 3 - u * u
            flat = [np.r_[k[1], k[2], k[3], math.log(k[4])] for k in KEYS]; sl = lambda j: np.zeros(8) if j in (0, len(KEYS) - 1) else (flat[j + 1] - flat[j - 1]) / (T_[j + 1] - T_[j - 1]); dt = T_[i + 1] - T_[i]; v = h0 * flat[i] + h1 * flat[i + 1] + dt * (m0 * sl(i) + m1 * sl(i + 1)); return v
        fly(n, lambda t, f: (lambda v: dict(pos=tuple(v[:3]), to=tuple(v[3:6]), lens=float(v[6]), focus=math.exp(v[7])))(along(f)), lens=50, dof=3.4)
    if shot == 'S02':
        stage(1.0, 64); n = 128
        fly(n, lambda t, f: dict(pos=mix((-.05, -18.55, 1.18), (0, -18.05, 5.6), soft(t * 1.02)), to=mix((-.15, -17.1, 1.10), (0, -2.0, 6.9), soft(t * 1.02)), lens=mix(30, 19, soft(t))), lens=24)
if shot in ('S03', 'S05'):
    bpy.ops.wm.open_mainfile(filepath=f'{W}/out/tower_film.blend')
    if shot == 'S03':
        rd = bpy.data.objects['road'].data; m_ = rd.materials[0]; ce = [q for q in m_.node_tree.nodes if q.type == 'VALTORGB'][0].color_ramp.elements; ce[0].color = (.215, .150, .095, 1); ce[1].color = (.345, .250, .165, 1)      # packed earth, not chalk
        for q in m_.node_tree.nodes:
            if q.type == 'BUMP': q.inputs['Strength'].default_value = .25
        k_ = len(rd.vertices) // 6; co = np.empty(len(rd.vertices) * 3, np.float32); rd.vertices.foreach_get('co', co); co = co.reshape(6, k_, 3); ker = np.hanning(33); ker /= ker.sum(); co[:, :, 2] = np.stack([np.convolve(np.pad(z, 16, 'edge'), ker, 'valid') for z in co[:, :, 2]]) + .10; rd.vertices.foreach_set('co', co.ravel()); rd.update()
        g_ = np.random.default_rng(77)
        for o in bpy.data.objects:                              # weather on the mesas: notched rims, fallen corners, gullies down the slopes
            if o.name.startswith('mesa') and o.type == 'MESH':
                me = o.data; nv = len(me.vertices); a_ = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', a_); nA = 420; a_ = a_.reshape(-1, nA, 3); th = np.linspace(0, 2 * np.pi, nA, endpoint=False); z0, H_ = a_[:, :, 2].min(), a_[:, :, 2].max() - a_[:, :, 2].min(); rim = sum(g_.normal(0, 1) / f ** .8 * np.cos(f * th + g_.uniform(0, 6.28)) for f in range(3, 70)); rim = (rim - rim.min()) / np.ptp(rim); step = np.where(rim > .72, 1, np.where(rim > .42, .5, 0)); step = np.convolve(np.r_[step[-3:], step, step[:3]], np.ones(7) / 7, 'valid'); gul = sum(g_.normal(0, 1) / (f / 20) ** .5 * np.cos(f * th + g_.uniform(0, 6.28)) for f in range(18, 90)); gul /= gul.std(); cen = a_[-1].mean(0)
                for i in range(len(a_)):
                    zz = (a_[i, :, 2].mean() - z0) / H_
                    if zz > .80 and i < len(a_) - 2: a_[i, :, 2] -= H_ * .17 * step * min(1, (zz - .78) * 6)
                    if .15 < zz < .97: a_[i, :, :2] = cen[:2] + (a_[i, :, :2] - cen[:2]) * (1 + (.030 if zz > .5 else .055) * gul)[:, None]
                me.vertices.foreach_set('co', a_.astype(np.float32).ravel()); me.update()
        stage(-.50, 64); n = 128
        fly(n, lambda t, f: dict(pos=mix((420, -262, 74), (92, -66, 21), ease(t * .92 + .04)), to=mix((-40, 0, 12), (-60, 18, 15), ease(t)), roll=mix(-3, 1.5, ease(t))), lens=32)
    if shot == 'S05':
        stage(-.45, 80); n = 48
        fly(n, lambda t, f: dict(pos=mix((-2.02, 1.40, 24.10), (-2.34, 1.53, 23.99), ease(t)), to=mix((-9, 4.75, 23.62), (-9, 4.72, 23.70), ease(t)), focus=mix(1.36, 1.03, ease(t))), lens=32, dof=4)
roll_film(shot, n, args)
