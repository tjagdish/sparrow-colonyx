"""Final pictures: six square faces a station, cut from slightly wider ones so edges meet. shoot.py <scene> [size] [samples]"""
import sys; sys.path.insert(0, 'model'); from common import *
import time
name = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 2560; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 220
ST = dict(tower=(STATION_TOWER, -0.35), dome=(STATION_DOME, 0.95))[name]; st, ev = ST; PAD = N // 64
bpy.ops.wm.open_mainfile(filepath=f'{ROOT}/out/{name}.blend'); s = setup(spp, .012)
f = Vector((*az(st['az']), 0)); r = Vector((f.y, -f.x, 0)); u = Vector((0, 0, 1))          # cube axes: x right, y up, z forward
FACES = dict(pz=(f, u), px=(r, u), nx=(-r, u), ny=(-u, f), py=(u, -f), nz=(-f, u)); only = sys.argv[4].split(',') if len(sys.argv) > 4 else list(FACES)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); s.collection.objects.link(cam); s.camera = cam; cam.location = st['pos']; cd.clip_end = 2e5; cd.clip_start = .02; cd.angle = 2 * math.atan((N + 2 * PAD) / N); s.view_settings.exposure = ev; s.render.resolution_x = s.render.resolution_y = N + 2 * PAD; s.render.use_persistent_data = True
for k in only:
    t = time.time(); d, up = FACES[k]; x = d.cross(up); cam.rotation_euler = Matrix((x, up, -d)).transposed().to_euler(); s.render.filepath = f'{ROOT}/out/faces/{name}_{k}.png'; bpy.ops.render.render(write_still=True); print(name, k, round(time.time() - t), 's', flush=True)
