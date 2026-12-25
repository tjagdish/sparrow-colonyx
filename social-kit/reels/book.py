"""Sparrow hardback. Run with Python + bpy 5.3.1; no other dependencies.
python book.py [--out review/book] [--start 0] [--end 60] [--samples 8]
The end frame is exclusive. Film and cover remain untouched.
"""
from pathlib import Path
from math import radians, sin, cos
import argparse
import bpy
from mathutils import Vector

# Resolve from either review/book or social-kit/reels.
root = next((p for p in Path(__file__).resolve().parents if (p / 'site/press/Sparrow-Dan-English.png').is_file()))
args = argparse.ArgumentParser(description=__doc__)
args.add_argument('--out', type=Path, default=root / 'review/book')
args.add_argument('--start', type=int, default=0)
args.add_argument('--end', type=int, default=60)
args.add_argument('--samples', type=int, default=8)
args = args.parse_args()
args.out.mkdir(parents=True, exist_ok=True)

# Keep alpha straight in the PNGs for compositing. Four threads leave capacity for the film encode.
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = 'CYCLES'
s.render.threads_mode = 'FIXED'
s.render.threads = 4
s.render.resolution_x, s.render.resolution_y = (760, 1040)
s.render.resolution_percentage = 100
s.render.film_transparent = True
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_mode = 'RGBA'
s.render.image_settings.compression = 18
s.render.fps = 24
s.render.use_persistent_data = True
s.cycles.samples = args.samples
s.cycles.max_bounces = 1
s.cycles.use_denoising = True
s.cycles.use_adaptive_sampling = False
s.view_settings.view_transform = 'Standard'
s.world = bpy.data.worlds.new('Studio')
s.world.color = (0.28, 0.32, 0.4)


def material(name, color, rough=0.45, spec=0.23):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Specular IOR Level'].default_value = spec
    return (m, p, nt)

# A small amount of unlit print color keeps the shadows in the press artwork readable.
cloth, _, _ = material('Midnight cloth', (0.006, 0.015, 0.034), 0.42, 0.34)
lining, _, _ = material('Pastedown', (0.032, 0.047, 0.073))
cover, p, n = material('Printed case', (0, 0, 0), 0.42, 0.067)
im = n.nodes.new('ShaderNodeTexImage')
im.image = bpy.data.images.load(str(root / 'site/press/Sparrow-Dan-English.png'))
im.extension = 'EXTEND'
n.links.new(im.outputs[0], p.inputs['Base Color'])
n.links.new(im.outputs[0], p.inputs['Emission Color'])
p.inputs['Emission Strength'].default_value = 0.434

# Two line scales represent the folded sections and individual leaves at this viewing distance.
paper, _, n = material('Warm paper', (0.68, 0.595, 0.46), 0.84, 0.08)
pp = n.nodes.get('Principled BSDF')


def node(typ):
    return n.nodes.new('ShaderNode' + typ)

xyz = node('SeparateXYZ')
n.links.new(node('TexCoord').outputs['Generated'], xyz.inputs[0])


def lines(count):
    m = node('Math')
    m.operation = 'MULTIPLY'
    m.inputs[1].default_value = count
    n.links.new(xyz.outputs['Y'], m.inputs[0])
    v = node('Math')
    v.operation = 'FRACT'
    n.links.new(m.outputs[0], v.inputs[0])
    return v.outputs[0]


def scalar(op, a, b):
    m = node('Math')
    m.operation = op
    n.links.new(a, m.inputs[0])
    if isinstance(b, (int, float)):
        m.inputs[1].default_value = b
    else:
        n.links.new(b, m.inputs[1])
    return m.outputs[0]

t = scalar('ADD', scalar('MULTIPLY', lines(16), 0.46), scalar('MULTIPLY', lines(59), 0.24))
shade = node('MixRGB')
shade.inputs[1].default_value = (0.85, 0.787, 0.665, 1)
shade.inputs[2].default_value = (0.34, 0.23, 0.16, 1)
n.links.new(t, shade.inputs[0])
n.links.new(shade.outputs[0], pp.inputs['Base Color'])


def bevel(o, depth):
    b = o.modifiers.new('Rolled edge', 'BEVEL')
    b.width = depth
    b.segments = 4
    b.harden_normals = True
    o.modifiers.new('Face normals', 'WEIGHTED_NORMAL')


def block(name, pos, dims, mat, r):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    bevel(o, r)
    return o


def board(front=True):
    outer = -1.02 if front else 1.02
    # A shallow vertical groove sits between the hinge and the front board.
    cols = [(-3.0, 0.018), (-2.79, 0), (-2.73, 0.004), (-2.685, 0.025), (-2.65, 0.033), (-2.62, 0.025), (-2.565, 0.004), (-2.52, 0), (3.0, 0)]
    v = []
    faces = []
    for x, d in cols:
        for y, z in [(outer * (1 - d), -4.5), (outer * (1 - d), 4.5), (outer * 0.89, 4.5), (outer * 0.89, -4.5)]:
            v.append((x, y, z))
    for a in range(0, len(v) - 4, 4):
        for i in range(4):
            j = (i + 1) % 4
            faces.append((a + i, a + i + 4, a + j + 4, a + j))
    faces.extend([(0, 1, 2, 3), tuple(reversed(range(len(v) - 4, len(v))))])
    mesh = bpy.data.meshes.new('Case')
    mesh.from_pydata(v, [], faces if front else [f[::-1] for f in faces])
    obj = bpy.data.objects.new('Front' if front else 'Back', mesh)
    s.collection.objects.link(obj)
    mesh.materials.append(cloth)
    if front:
        mesh.materials.append(cover)
        uv = mesh.uv_layers.new()
        for f in mesh.polygons:
            if f.index % 4 == 0 and f.index < len(faces) - 2:
                f.material_index = 1
            for i in f.loop_indices:
                x, y, z = v[mesh.loops[i].vertex_index]
                uv.data[i].uv = ((x + 3) / 6, (z + 4.5) / 9)
    bevel(obj, 0.026)

# One unit represents one inch. The book is a 6 by 9 inch hardcover mockup.
board()
board(False)
block('Spine', (-2.865, 0, 0), (0.36, 1.94, 8.998), cloth, 0.115)
block('Text block', (-0.008, 0, 0), (5.81, 1.769, 8.795), paper, 0.032)
for i in (1, -1):
    block('Endpaper', (0, i * 0.896, 0), (5.835, 0.025, 8.82), lining, 0.008)


def orient(o, target=(0, 0, 0)):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()


def light(name, pos, size, power, col):
    data = bpy.data.lights.new(name, 'AREA')
    data.energy = power
    data.shape = 'DISK'
    data.size = size
    data.color = col
    o = bpy.data.objects.new(name, data)
    o.location = pos
    s.collection.objects.link(o)
    orient(o)
    return o

# A warm moving softbox lights the print. Cooler lights separate the binding and page edges.
key = light('Softbox', (-6, -9, 7), 9, 930, (1, 0.965, 0.925))
edge = light('Edge', (6, 5, 6), 7, 650, (0.8, 0.87, 1.0))
kicker = light('Strip', (-5, 0.8, 5), 4, 330, (0.7, 0.8, 1))
c = bpy.data.cameras.new('Portrait')
c.sensor_fit = 'VERTICAL'
c.sensor_height = 24
cam = bpy.data.objects.new('Camera', c)
s.collection.objects.link(cam)
s.camera = cam

# Evaluate absolute time so any subrange can be rendered independently.
for i in range(args.start, args.end):
    t = i / 59
    ease = 1 - (1 - t) ** 2.3
    angle = radians(24 - 16 * ease)
    height = radians(6.5 - 4.4 * ease)
    d = 47
    cam.location = (d * sin(angle) * cos(height), -d * cos(angle) * cos(height), d * sin(height))
    orient(cam, (0, 0, -0.16 + 0.09 * ease))
    c.lens = 103 + 4 * ease
    key.location = (-7 + 3 * t, -10, 6 - 2 * t)
    orient(key)
    s.render.filepath = str(args.out.resolve() / f'frame-{i:03}.png')
    bpy.ops.render.render(write_still=True)
