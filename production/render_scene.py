"""Render edited Blender geometry into the same plates the film compositors expect."""
from pathlib import Path
import argparse
import json
import math
import os
import warnings
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent
ORBIT = {'VP', 'S06', 'S19', 'S21'}
GAS = {'FI': ('depot', 'fireA.sheet', 0), 'S11': ('blast', 'blast.sheet', -10)}

def fill_smoke(shot, frame):
    # A saved .blend retains the shader, but Python's live volume callback
    # lasts only until the file is closed. Supply its animated slices again.
    sim, name, shift = GAS[shot]
    d = ROOT / 'out/film/sim' / sim
    spec = json.loads((d/'grid.json').read_text())
    index = min(max(frame+shift, 0), spec['frames']-1)
    buf = np.load(d/f'{index:04d}.npy', allow_pickle=False)
    nx, ny, nz = spec['n']
    count = math.ceil(math.sqrt(nz*ny/nx))
    image = bpy.data.images[name]
    w,h = image.size
    if (w,h) != (nx*count,ny*math.ceil(nz/count)):
        raise ValueError('Volume sheet dimensions changed. Check film/gasvol.py.')
    grid = np.zeros((h,w,4), np.float32)
    grid[:,:,3] = 1
    for k in range(nz):
        r,c = divmod(k,count)
        grid[r*ny:(r+1)*ny,c*nx:(c+1)*nx,:2] = buf[k]
    image.pixels.foreach_set(grid.ravel())
    image.update()
    image.update_tag()

def camera_data(shot, scene, directory):
    poses=[]
    for f in range(scene.frame_end+1):
        scene.frame_set(f)
        camera=scene.camera
        M=np.array(camera.matrix_world)
        p=M[:3,3].copy()
        if shot=='S21':
            p-=np.array(bpy.data.objects['ship.root'].location)
        poses.append([*p,*M[:3,0],*-M[:3,1],*-M[:3,2],camera.data.lens/36.0])
    np.savetxt(directory/'cam.txt',np.array(poses),fmt='%.10f')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('shot')
    p.add_argument('directory',type=Path)
    p.add_argument('start',type=int)
    p.add_argument('stop',type=int,help='Exclusive end')
    p.add_argument('--width',type=int,required=True,help='Active picture width')
    p.add_argument('--samples',type=int,help='Override Cycles samples for a quick test')
    a=p.parse_args()
    if not a.shot.isalnum() or a.start<0 or a.stop<=a.start or a.width<12:
        p.error('Check shot name, frame range and width')
    dest=a.directory.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    src=ROOT/'overrides'/(a.shot+'.blend')
    if not src.is_file():
        src=ROOT/'scenes'/src.name
    if not src.is_file():p.error(f'Missing scene {src.name}. Download the scenes pack first.')
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False)
    s=bpy.context.scene
    if a.stop>s.frame_end+1:p.error(f'Last available frame is {s.frame_end}')
    s.render.resolution_x=a.width
    s.render.resolution_y=round(a.width*5/12)
    s.render.resolution_percentage=100
    s.render.threads_mode='FIXED'
    s.render.threads=int(os.environ.get('TH',7))
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA' if a.shot in ORBIT else 'RGB'
    s.render.image_settings.color_depth='8'
    s.render.use_file_extension=True
    s.render.use_persistent_data=a.shot not in {*GAS,'RE'}
    if a.samples:
        s.cycles.samples=a.samples
        s.cycles.adaptive_min_samples=min(a.samples,4)
    if a.shot in ORBIT:camera_data(a.shot,s,dest)
    for frame in range(a.start,a.stop):
        final=dest/(f'{a.width}-{frame:02d}.png' if a.shot=='Rabbit' else f'{frame:04d}.png')
        if final.exists():continue
        s.frame_set(frame)
        if a.shot in GAS:fill_smoke(a.shot,frame)
        temp=final.with_suffix('.partial.png')
        s.render.filepath=str(temp)
        bpy.ops.render.render(write_still=True)
        temp.replace(final)
        print(f'{src.name} frame {frame} saved to {final}',flush=True)

if __name__=='__main__':
    main()
