"""Bake the hardcover camera and softbox motion into a self-contained Blender scene.

Use the same Python environment as book.py. The blend has no scripts and
does not depend on this file or on the press directory once written.
"""
import os
import runpy
import sys
from math import cos, radians, sin
from pathlib import Path

import bpy

base = Path(__file__).resolve().parent
sys.argv = ["book.py", "--out", str(base), "--end", "0"]
model = runpy.run_path(str(base / "book.py"))
scene, camera, light, orient = (model[k] for k in ("s", "cam", "key", "orient"))
scene.name = "Sparrow hardcover"
scene.frame_start, scene.frame_end = 0, 59
scene.render.fps = 24
scene.render.fps_base = 1
scene.render.filepath = "//renders/frame-###"
scene.render.use_file_extension = True
scene.render.use_stamp = False

# Save the existing PNG byte for byte, under a simple relative unpack path.
cover = model["im"].image
source = Path(cover.filepath)
assert source.is_file()
encoded = source.read_bytes()
# Load a fresh relative image to avoid retaining the old absolute path in
# unused bytes of Blender's fixed-length image filepath field.
bpy.data.images.remove(cover)
wd = Path.cwd()
os.chdir(source.parent)
try:
    cover = bpy.data.images.load(source.name, check_existing=False)
    model["im"].image = cover
finally:
    os.chdir(wd)
cover.filepath_raw = "//" + source.name
cover.pack(data=encoded, data_len=len(encoded))
assert bytes(cover.packed_file.data) == encoded
for packed in cover.packed_files:
    packed.filepath = cover.filepath_raw

for i in range(60):
    t = i / 59
    ease = 1 - (1 - t)**2.3
    angle, height = radians(24 - 16 * ease), radians(6.5 - 4.4 * ease)
    camera.location = (47 * sin(angle) * cos(height), -47 * cos(angle) * cos(height), 47 * sin(height))
    orient(camera, (0, 0, -0.16 + 0.09 * ease))
    camera.data.lens = 103 + 4 * ease
    light.location = (-7 + 3 * t, -10, 6 - 2 * t)
    orient(light)
    for obj in (camera, light):
        for prop in ("location", "rotation_euler"):
            obj.keyframe_insert(data_path=prop, frame=i)
    camera.data.keyframe_insert(data_path="lens", frame=i)

scene.frame_set(0)
bpy.ops.object.select_all(action='DESELECT')
camera.select_set(True)
bpy.context.view_layer.objects.active = camera
for screen in bpy.data.screens:
    for area in screen.areas:
        for editor in area.spaces:
            if editor.type == 'FILE_BROWSER' and editor.params:
                # Clear the unused bytes where Blender stores its startup folder.
                editor.params.directory = b' ' * 252
                editor.params.directory = b'//'
        if area.type == 'VIEW_3D':
            space = area.spaces.active
            space.region_3d.view_perspective = 'CAMERA'
            space.region_3d.view_camera_zoom = 0
            space.overlay.show_overlays = False
            space.shading.type = 'SOLID'
            space.shading.color_type = 'TEXTURE'
            space.shading.light = 'FLAT'
            space.shading.show_object_outline = False
bpy.context.preferences.filepaths.save_version = 0
assert len(bpy.data.texts) == 0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'hardback.blend'), relative_remap=False, compress=False)
