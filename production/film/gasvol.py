"""gasvol(): puts a simulated gas (gas.py) into a scene. Each frame's grid is laid out as a sheet of slices in one image, and the shader reads it back as a solid.
   Use NP=1 when rendering, so nothing is kept from one frame to the next."""
import bpy, numpy as np, json, os, math
from common import *
W_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def gasvol(name, sim, loc=(0, 0, 0), scale=1.0, turn=0.0, first=0, step=1.0, dens=.2, col=(.05, .045, .04), heat=1.0, cut=.20, ramp=None, power=1.6, coll='fx', aniso=.25, detail=0.0, dsc=1.2):
    D = f'{W_}/out/film/sim/{sim}'; G = json.load(open(f'{D}/grid.json')); nx, ny, nz = G['n']; lo, hi = np.array(G['lo']), np.array(G['hi']); c = int(math.ceil(math.sqrt(nz * ny / nx))); rws = -(-nz // c); img = bpy.data.images.new(f'{name}.sheet', nx * c, ny * rws, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'
    def load(sc, *_):
        f = min(max(int(round(first + sc.frame_current * step)), 0), G['frames'] - 1)
        if load.f == f: return
        load.f = f; a = np.load(f'{D}/{f:04d}.npy').astype(np.float32); s = np.zeros((ny * rws, nx * c, 4), np.float32); s[..., 3] = 1
        for k in range(nz): s[(k // c) * ny:(k // c + 1) * ny, (k % c) * nx:(k % c + 1) * nx, :2] = a[k]
        img.pixels.foreach_set(s.ravel()); img.update(); img.update_tag()
    load.f = None; bpy.app.handlers.frame_change_pre.append(load); load(bpy.context.scene)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; [nt.nodes.remove(q) for q in list(nt.nodes) if q.type != 'OUTPUT_MATERIAL']; out = nt.nodes[0]; M = lambda op, a, b=None: math_node(nt, op, a, b) if b is not None else math_node(nt, op, a)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sp.inputs[0]); L = hi - lo
    gx = M('MULTIPLY', M('DIVIDE', M('SUBTRACT', sp.outputs[0], float(lo[0])), float(L[0])), float(nx)); gy = M('MULTIPLY', M('DIVIDE', M('SUBTRACT', sp.outputs[1], float(lo[1])), float(L[1])), float(ny)); gz = M('SUBTRACT', M('MULTIPLY', M('DIVIDE', M('SUBTRACT', sp.outputs[2], float(lo[2])), float(L[2])), float(nz)), .5)
    gx = M('MINIMUM', M('MAXIMUM', gx, .5), nx - .5); gy = M('MINIMUM', M('MAXIMUM', gy, .5), ny - .5); gz = M('MINIMUM', M('MAXIMUM', gz, 0.0), nz - 1.001); k0 = M('FLOOR', gz); fr = M('SUBTRACT', gz, k0); cols = []
    for q in (0.0, 1.0):
        k = M('ADD', k0, q + .001); row = M('FLOOR', M('DIVIDE', k, float(c))); cl = M('FLOOR', M('SUBTRACT', k, M('MULTIPLY', row, float(c)))); cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(M('DIVIDE', M('ADD', M('MULTIPLY', cl, float(nx)), gx), float(nx * c)), cb.inputs[0]); nt.links.new(M('DIVIDE', M('ADD', M('MULTIPLY', row, float(ny)), gy), float(ny * rws)), cb.inputs[1])
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; t.interpolation = 'Linear'; t.extension = 'CLIP'; nt.links.new(cb.outputs[0], t.inputs[0]); cols.append(t.outputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(fr, mx.inputs[0]); nt.links.new(cols[0], mx.inputs[6]); nt.links.new(cols[1], mx.inputs[7]); se = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(mx.outputs[2], se.inputs[0]); rho, tmp = se.outputs[0], se.outputs[1]
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (*col, 1); v.inputs['Anisotropy'].default_value = aniso; nt.links.new(M('MULTIPLY', rho, dens), v.inputs['Density'])
    h = M('MAXIMUM', M('SUBTRACT', tmp, cut), 0.0); cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements; R_ = ramp or [(0, (.55, .035, .002)), (.22, (1, .16, .012)), (.5, (1, .38, .06)), (.8, (1, .62, .22)), (1, (1, .80, .46))]
    e[0].position, e[0].color = R_[0][0], (*R_[0][1], 1); e[1].position, e[1].color = R_[-1][0], (*R_[-1][1], 1)
    for p, q in R_[1:-1]: z = e.new(p); z.color = (*q, 1)
    nt.links.new(M('DIVIDE', h, 1.1), cr.inputs[0]); nt.links.new(cr.outputs[0], v.inputs['Emission Color']); nt.links.new(M('MULTIPLY', M('POWER', h, power), heat), v.inputs['Emission Strength']); nt.links.new(v.outputs[0], out.inputs['Volume']); m.cycles.emission_sampling = 'NONE'
    from lib import box
    o = box(name, tuple(lo + .01), tuple(hi - .01), m, coll); o.location = loc; o.rotation_euler = (0, 0, turn); o.scale = (scale,) * 3; return o
