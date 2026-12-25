"""Build an editable, native Blender shot with the production cameras and materials."""
import argparse, os, sys, runpy, warnings
from pathlib import Path
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
warnings.filterwarnings('ignore',category=DeprecationWarning)
old={'A1':'rooms','S03':'rooms','SH':'fresh','S07':'under','RE':'fresh','FI':'depot',
     'WH':'earthly','MW':'earthly','SP':'flock','S13':'pad','S15':'pad','S16':'pad',
     'S17':'pad','S14':'last','S22':'last','LP':'earthly','NY':'city'}
rides={'S06':('v10/eagle',2304,18),'VP':('v8/layers',2208,20),
       'S19':('v8/layers',2400,16),'S21':('reprise/away',1728,10)}
choices=list(old)+list(rides)+['HB','S11','S12','Rabbit']
def build(shot):
    os.environ.update(DEV='CPU',NP='1',SPARROW_SCENE_ONLY='1')
    for folder in ['out/reprise','out/v5','out/v6','out/v8','out/v10','scenes']:
        Path(folder).mkdir(parents=True,exist_ok=True)
    if shot in old:
        name=old[shot]
        args=[shot,'final','0:0']
    elif shot in rides:
        name,w,q=rides[shot]
        args=[shot,str(w),str(q),'all']
    elif shot=='Rabbit':
        name='reprise/berth'
        os.environ.update(WIDE='1440',SPP='10')
        args=[]
    else:
        convoy=shot=='S11'
        name='v6/render' if convoy else 'v5/render'
        os.environ.update(WIDE='2304' if convoy else '3840',SPP='14' if convoy else '8',ADAPT='.03' if convoy else '.038')
        args=[shot,'final','0:0']
    src=Path('film')/(name+'.py')
    sys.path[:0]=[str(src.resolve().parent),str(ROOT/'film'),str(ROOT/'model')]
    sys.argv=[str(src)]+args
    runpy.run_path(str(src),run_name='__main__')
    return src
def save(name,dest):
    import bpy
    dest=dest.resolve()
    dest.parent.mkdir(parents=True,exist_ok=True)
    s=bpy.context.scene
    assert s.camera is not None,name
    s.render.fps=24
    s.render.fps_base=1
    s.frame_set(min(s.frame_end,{'S11':15,'FI':19,'Rabbit':14}.get(name,(s.frame_start+s.frame_end)//2)))
    s.render.filepath='//../renders/'+name+'/'
    s.render.use_persistent_data=False
    s.cycles.device='CPU'
    s.cycles.denoising_use_gpu=False
    for im in bpy.data.images:
        if im.source=='GENERATED' and im.has_data and not im.packed_file:
            im.pack()
        if im.source in ('SEQUENCE','FILE') and im.filepath and not im.packed_file:
            source=Path(bpy.path.abspath(im.filepath)).resolve()
            if not source.is_file():raise FileNotFoundError(source)
            source.relative_to(ROOT)
            im.filepath='//'+os.path.relpath(source,dest.parent)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                area.spaces.active.region_3d.view_perspective='CAMERA'
                area.spaces.active.overlay.show_overlays=False
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=not bool(os.getenv('UNCOMPRESSED')),relative_remap=False)
    print('Saved',name,len(s.objects),'objects',s.frame_start,s.frame_end,'frames',dest.stat().st_size,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('shot',choices=choices)
    p.add_argument('--destination',type=Path,help='Write the new scene to this alternative .blend file')
    a=p.parse_args()
    dst=a.destination or Path('scenes')/(a.shot+'.blend')
    if dst.exists():p.error('Choose a new --destination to preserve existing edits.')
    build(a.shot)
    save(a.shot,dst)
