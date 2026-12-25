"""VP: the viewport aboard the Eagle, chapter 168. Night over Earth, "city lights smeared by weather"; one boy's crutches rest against the bulkhead and the other
fogs a circle on the panel with his breath. Nobody is in the picture: the breath comes and goes on the glass."""
from scan import *
shot, args = sys.argv[1], sys.argv[2:]; r = random.Random(168); E = f'{W}/site/earth/'
def grab(name, *defs):
    import re; s = open(f'{W}/film/{name}').read(); g = globals()
    for d in defs: m = re.search(rf'^def {d}\(.*?(?=^\S)', s, re.S | re.M); exec(m.group(0), g)
grab('space.py', 'earth', 'sky')
reset(['site', 'land', 'fx', 'lights', 'hidden', 'furn', 'hero', 'earth']); C['hidden'].hide_render = True; n = 64; stage(.35, 160, .012); sky(.30)
# the Earth, turned so the Gulf coast and the Mississippi valley lie under the window; the sun is just behind its edge
CEN = Vector((700, 6150, -5480)); S = Vector((.50, .84, .20)).normalized(); LAT, LON = [math.radians(float(v)) for v in os.environ.get('LL', '35,-90').split(',')]
def turn(lat, lon, face):
    from mathutils import Matrix
    lon += math.radians(float(os.environ.get('LO', '0'))); p = Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))); nth = Vector((-math.sin(lat) * math.cos(lon), -math.sin(lat) * math.sin(lon), math.cos(lat))); face = Vector(face).normalized(); up_ = Vector((.35, .55, 1)); up_ = (up_ - face * up_.dot(face)).normalized()
    A = Matrix((p, nth, p.cross(nth))).transposed(); B = Matrix((face, up_, face.cross(up_))).transposed(); return (B @ A.inverted()).to_euler()
earth(CEN, S, turn(LAT, LON, (-.06, -.52, .85)))
for q in bpy.data.materials['earth'].node_tree.nodes:
    if q.type == 'MATH' and q.operation == 'MULTIPLY' and any(abs(i.default_value - 1.6) < 1e-4 for i in q.inputs if not i.is_linked): [setattr(i, 'default_value', float(os.environ.get('CITY', '24'))) for i in q.inputs if not i.is_linked]
es = sunlamp(S, 3.2, (1, .95, .88)); es.light_linking.receiver_collection = C['earth']; mo = sunlamp((-.35, -.55, .75), .055, (.55, .70, 1), 2); mo.light_linking.receiver_collection = C['earth']      # moonlight on the cloud tops
# the wall of the ship: worn painted plate, seams and screws, a deep frame with a rubber seal and two panes
wallm = soften(over(scan('wl', 'metal_plate_02', .75, .003, (.50, .52, .55), metal=.15, sat=.25), (.05, .05, .05), .50, .74, 3.4, .7), .003); trim = soften(over(scan('tr', 'blue_metal_plate', .9, .0012, (.34, .35, .37), metal=.35, sat=.12), (.05, .05, .05), .52, .78, 6, .6), .003); rub = pm('rub', (.014, .014, .016), .62); br = pm('brs', (.52, .52, .50), .28, .95); pad = soften(pm('pad', (.050, .054, .064), .82), .01)
def ring(name, prof, m, seg=160): o = uncap(lathe(name, (0, 0, 0), prof, m, 'site', seg)); o.rotation_euler = (math.radians(90), 0, 0); return o
ring('frame', [(.565, -.10), (.575, .035), (.60, .075), (.63, .088), (.76, .088), (.785, .075), (.795, .05), (.795, -.02)], trim); ring('lip', [(.53, -.06), (.535, -.02), (.55, .012), (.572, .022), (.59, .012)], rub); ring('ring2', [(.655, .087), (.660, .096), (.700, .096), (.705, .087)], br)
for k in range(24): a = math.tau * k / 24 + .07; o = cyl('bolt', (0, 0), .0125, 0, .011, br, 'site', 6, .0015); o.rotation_euler = (math.radians(90), r.random() * 6, 0); o.location = (math.cos(a) * .742, -.088, math.sin(a) * .742)
V, F, N = [], [], 128
for k in range(N): a = math.tau * k / N; c = max(abs(math.cos(a)) / 1.0, abs(math.sin(a)) / 1.0); V += [(math.cos(a) * .79, 0, math.sin(a) * .79), (math.cos(a) / c * 1.02, 0, math.sin(a) / c * 1.02)]
np_mesh('wall', np.array(V), np.array([(2 * k, 2 * k + 1, 2 * ((k + 1) % N) + 1, 2 * ((k + 1) % N)) for k in range(N)]), wallm, 'site')
box('back', (-4, .010, -3), (4, .06, -1.0), wallm, 'site'); box('back', (-4, .010, 1.0), (4, .06, 3), wallm, 'site')
for s in (-1, 1): box('side', (min(s * 1.0, s * 4), .010, -1.05), (max(s * 1.0, s * 4), .06, 1.05), wallm, 'site'); box('rib', (s * 1.10 - .045, -.075, -3), (s * 1.10 + .045, .02, 3), trim, 'site', .008); [box('padl', (min(s * 1.17, s * 1.95), -.055, z - .30), (max(s * 1.17, s * 1.95), .02, z + .30), pad, 'site', .035) for z in (-1.32, -.66, 0, .66, 1.32)]
boxes('scr', [((s * 1.10, -.077, z), (.016, .006, .016), 0) for s in (-1, 1) for z in np.arange(-1.5, 1.6, .22)], br, 'site', .002)
for z in (-.93, .93): box('shelf', (-1.055, -.05, z - .012), (1.055, .02, z + .012), trim, 'site', .004)
tube('hold', [(-.36, -.09, -.845), (-.36, -.165, -.835), (-.33, -.18, -.83), (.33, -.18, -.83), (.36, -.165, -.835), (.36, -.09, -.845)], .0145, pm('yel', (.62, .40, .05), .42), 'site', 18)
disc = lambda name, rad, y, m: np_mesh(name, np.array([(0, y, 0)] + [(math.cos(math.tau * k / 96) * rad, y, math.sin(math.tau * k / 96) * rad) for k in range(96)]), np.array([(0, k + 1, (k + 1) % 96 + 1) for k in range(96)]), m, 'site')
disc('pane1', .58, .060, thin_glass('p1', (.97, .985, 1), .5)); disc('pane2', .56, -.004, thin_glass('p2', (.985, .99, 1), .7))
# breath: a soft round bloom of tiny drops that blurs what is behind it, arrives, spreads and dries from the edge in
m = bpy.data.materials.new('breath'); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(q) for q in list(nt.nodes) if q.type != 'OUTPUT_MATERIAL']; out = nt.nodes[0]; g = nt.nodes.new('ShaderNodeNewGeometry'); BX, BZ = -.105, -.150
d_ = nt.nodes.new('ShaderNodeVectorMath'); d_.operation = 'DISTANCE'; nt.links.new(g.outputs['Position'], d_.inputs[0]); d_.inputs[1].default_value = (BX, -.0065, BZ); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 9; nz.inputs['Detail'].default_value = 7; nt.links.new(g.outputs['Position'], nz.inputs['Vector']); fine = nt.nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 900; fine.inputs['Detail'].default_value = 2; nt.links.new(g.outputs['Position'], fine.inputs['Vector'])
rad = nt.nodes.new('ShaderNodeValue'); amt = nt.nodes.new('ShaderNodeValue')
for f, a, b in ((-1, .04, 0), (9, .045, 0), (15, .105, .55), (24, .175, .92), (32, .185, .90), (46, .160, .62), (n, .115, .30)): rad.outputs[0].default_value = a; rad.outputs[0].keyframe_insert('default_value', frame=f); amt.outputs[0].default_value = b; amt.outputs[0].keyframe_insert('default_value', frame=f)
e = math_node(nt, 'SUBTRACT', math_node(nt, 'ADD', rad.outputs[0], math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', nz.outputs[0], .5), .13)), d_.outputs['Value']); ss = nt.nodes.new('ShaderNodeMapRange'); ss.interpolation_type = 'SMOOTHSTEP'; ss.inputs['From Min'].default_value = -.022; ss.inputs['From Max'].default_value = .125; nt.links.new(e, ss.inputs[0]); fac = math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', ss.outputs[0], amt.outputs[0]), math_node(nt, 'ADD', .55, math_node(nt, 'MULTIPLY', fine.outputs[0], .62)))
rf = nt.nodes.new('ShaderNodeBsdfRefraction'); rf.inputs['IOR'].default_value = 1.12; rf.inputs['Roughness'].default_value = .30; rf.inputs['Color'].default_value = (.96, .98, 1, 1); df = nt.nodes.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (.82, .88, .95, 1); tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (.82, .88, .95, 1); a1 = nt.nodes.new('ShaderNodeMixShader'); a1.inputs[0].default_value = .5; nt.links.new(df.outputs[0], a1.inputs[1]); a1.inputs[0].default_value = 0; a2 = nt.nodes.new('ShaderNodeMixShader'); a2.inputs[0].default_value = .11; nt.links.new(rf.outputs[0], a2.inputs[1]); nt.links.new(a1.outputs[0], a2.inputs[2]); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(fac, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(a2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
o = disc('breath', .5, -.0065, m); o.visible_shadow = False
# a pair of child's crutches against the bulkhead: aluminium uprights, foam pads, hand grips
alu = soften(pm('alu', (.80, .81, .82), .24, 1.0), .001); foam = pm('foam', (.030, .031, .034), .92); grip = pm('grip', (.045, .046, .05), .85)
def crutch(x, lean, y):
    L = []; top = Vector((x, y, .30)); dn = Vector((lean, -.20, -1)).normalized(); sd = Vector((1, 0, lean)).normalized()
    for s in (-1, 1): L.append(tube('cr', [tuple(top + sd * s * .085 - dn * .0), tuple(top + sd * s * .078 + dn * .42), tuple(top + sd * s * .052 + dn * .74), tuple(top + sd * s * .013 + dn * .98), tuple(top + sd * s * .012 + dn * 1.45)], .0105, alu, 'hero', 20))
    tube('crp', [tuple(top - sd * .105 - dn * .004), tuple(top - sd * .06 + dn * .012), tuple(top + dn * .018), tuple(top + sd * .06 + dn * .012), tuple(top + sd * .105 - dn * .004)], .024, foam, 'hero', 24); tube('crg', [tuple(top - sd * .074 + dn * .47), tuple(top + sd * .074 + dn * .47)], .0165, grip, 'hero', 20)
    for k in range(9): [ball('crh', tuple(top + sd * s * .077 + dn * (.52 + k * .026) + Vector((0, -.0095, 0))), .0032, rub, 'hero', 8) for s in (-1, 1)]
crutch(.905, .075, -.135); crutch(1.045, -.035, -.190)
# what a working wall carries: conduit in clips, a small lamp, a lettered plate
for i, x in enumerate((-1.245, -1.275, -1.302)): tube('cond', [(x, -.082, -1.6), (x, -.082, -.2), (x + .004, -.084, .1), (x, -.082, 1.6)], (.013, .010, .008)[i], (alu, rub, foam)[i], 'site', 16)
boxes('clip', [((-1.272, -.080, z), (.095, .022, .020), 0) for z in (-1.05, -.52, .02, .55, 1.08)], trim, 'site', .003); box('stat', (-.935, -.030, .800), (-.835, .012, .845), rub, 'site', .005); box('led', (-.850, -.034, .818), (-.842, -.028, .826), emit('led', (.20, 1, .45), 9), 'site')
# light: the lit edge of the Earth through the glass, a warm lamp low in the passage, a cool strip overhead
area('earthlight', (.05, .30, .02), 26, 1.0, (.42, .66, 1), rot=(math.radians(-90), 0, 0)); area('lamp', (2.1, -2.2, 1.7), 130, .5, (1, .66, .38), rot=(math.radians(58), 0, math.radians(43))); area('strip', (-1.6, -1.2, 1.9), 42, .7, (.62, .78, 1), rot=(math.radians(28), math.radians(-34), 0))
for q in C['lights'].objects:
    if q.data.type == 'AREA': q.visible_glossy = True; q.visible_camera = False; q.visible_transmission = False
fly(n, lambda t, f: dict(pos=mix((-.04, -1.62, -.10), (.20, -1.98, -.04), ease(t)), to=mix((-.04, 0, -.06), (.20, 0, -.02), ease(t)), focus=mix(1.62, 1.96, ease(t)), roll=mix(-1.5, .5, t)), lens=23, dof=4.0)
roll_film(shot, n, args)
