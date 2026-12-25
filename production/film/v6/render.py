"""Run an isolated copy of the film setup, without writing to the v4 tree."""
import os,sys,time,runpy,pathlib,warnings
from pathlib import Path
warnings.simplefilter("ignore",DeprecationWarning)
root=Path(__file__).resolve().parents[2]
film=root/'film'
sys.path[:0]=[str(film),str(root/'model')]
os.environ.setdefault('DEV','CPU')
os.environ['NP']='1' if sys.argv[1]=='S11' else ''
import bpy,kit,common
def setup(samples=48,thr=.03):
    s=bpy.context.scene; s.render.engine='CYCLES'; cy=s.cycles
    cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
    cy.denoising_use_gpu=False; cy.samples=samples; cy.use_adaptive_sampling=True; cy.adaptive_threshold=thr
    cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=4; cy.transparent_max_bounces=12
    cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='PNG'; return s
kit.setup=common.setup=setup
out=root/'out'/'v6'
def roll(name,n,args):
    s=bpy.context.scene
    w=int(os.getenv('WIDE','960'));assert w%12==0
    s.render.resolution_x=w;s.render.resolution_y=w*5//12;s.render.resolution_percentage=100
    s.render.image_settings.color_mode='RGB';s.render.image_settings.compression=7
    s.render.threads_mode='FIXED';s.render.threads=int(os.getenv('TH','12'))
    s.cycles.samples=int(os.getenv('SPP','8'));s.cycles.adaptive_threshold=float(os.getenv('ADAPT','.055'))
    s.cycles.adaptive_min_samples=min(s.cycles.samples,6)
    d=out/('qc' if args[0]=='test' else 'render')/name;d.mkdir(parents=True,exist_ok=True)
    frames=[int(x) for x in args[1].split(',')] if len(args)>1 and ':' not in args[1] else range(*map(int,args[1].split(':'))) if len(args)>1 else range(n)
    if os.getenv('SAVE'):bpy.ops.wm.save_as_mainfile(filepath=str(d/f'{name}.blend'),compress=True)
    for f in frames:
        p=d/f'{f:04d}.png'
        if args[0]!='test' and p.exists():continue
        start=time.time()
        s.frame_set(f); s.render.filepath=str(p.with_suffix('.tmp.png')); bpy.ops.render.render(write_still=True)
        Path(s.render.filepath).replace(p);print(name,w,f,round(time.time()-start,2),flush=True)
kit.roll_film=roll
source={'S12':'train','S11':'convoy','HB':'fresh','S03':'rooms','S14':'stone','S22':'last'}[sys.argv[1]]
sys.path.insert(0,str(film/'v5'))
p=film/'v6'/(source+'.py')
if not p.exists():p=film/(source+'.py')
runpy.run_path(str(p),run_name='__main__')
