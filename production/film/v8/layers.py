"""Transparent live geometry. Run with the project bpy interpreter. No old plates are overwritten."""
from pathlib import Path
import sys,os,math,time,warnings
warnings.simplefilter("ignore",DeprecationWarning)
root=Path(__file__).resolve().parents[2]
os.chdir(root)
sys.path[:0]=[str(root/'film'),str(root/'model')]
import bpy,kit,common,numpy as np
from kit import *
def setup(samples=48,thr=.03):
    s=bpy.context.scene; s.render.engine='CYCLES'; cy=s.cycles
    cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'
    cy.denoising_use_gpu=False; cy.samples=samples; cy.use_adaptive_sampling=True; cy.adaptive_threshold=thr
    cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=4; cy.transparent_max_bounces=12
    cy.sample_clamp_indirect=6; cy.caustics_reflective=False; cy.caustics_refractive=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='PNG'; return s
kit.setup=common.setup=setup

what=sys.argv[1]
width=int(sys.argv[2]); spp=int(sys.argv[3])
destination=Path('out/v8')/(what+str(width))
destination.mkdir(exist_ok=True)
indices=sys.argv[4]
def draw(name,n,args):
    s=bpy.context.scene
    s.render.resolution_x=width;s.render.resolution_y=round(width*5/12);s.render.resolution_percentage=100
    s.cycles.samples=spp;s.cycles.adaptive_threshold=.023
    s.cycles.max_bounces=3;s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=2
    s.cycles.use_animated_seed=False;s.cycles.seed=163
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG';s.render.image_settings.compression=8
    s.render.image_settings.color_mode='RGBA';s.render.dither_intensity=.0
    s.cycles.sample_clamp_indirect=1.8;s.cycles.blur_glossy=1.35
    s.render.use_persistent_data=True
    s.render.threads_mode='FIXED';s.render.threads=10
    if os.getenv('DEV')=='CPU':s.cycles.denoising_use_gpu=False
    s.world=bpy.data.worlds.new("orbital light");s.world.color=(.0008,.002,.004)
    if what=='VP':
        for o in C['lights'].objects:
            o.hide_render=True
        for k in ('pane1','pane2','breath'):
            bpy.data.objects[k].hide_render=True
        for ob in C['site'].objects:
            if ob.name.startswith('led'):ob.hide_render=True
        for ob in C['hero'].objects:
            if ob.name.startswith('cr'):ob.location.x-=.029
        def light(p,to,col,power,size,name):
            l=bpy.data.lights.new(name,'AREA');l.shape='DISK';l.size=size;l.energy=power;l.color=col
            o=bpy.data.objects.new(name,l);C['lights'].objects.link(o);o.location=p;o.rotation_euler=(Vector(to)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        light((.05,.52,.42),(.04,-.35,-.2),(.28,.56,1),10.5,1.2,'albedo')
        light((.55,-.19,1.02),(.89,-.125,-.4),(.45,.69,1),6,.37,'rim')
        light((1.65,-.94,.88),(.67,-.14,-.22),(1,.52,.22),3.7,.46,'cabin')
        light((-.83,-.46,.17),(-.21,.02,-.1),(.40,.61,1),1.13,.77,'bounce')
        light((-.12,-1.24,-.75),(.11,-.1,.52),(.39,.51,.62),.66,1,'floor')
        s.view_settings.exposure=-.48
        def track(t,f):
            u=.56*t+.44*ease(t)
            return dict(pos=mix((.255,-1.80,.077),(-.045,-.827,.008),u),to=mix((.144,0,-.01),(-.026,0,.006),u),roll=mix(-2.9,1.25,u),focus=mix(1.69,1.27,u))
        fly(n,track,lens=23,dof=6.3)
    else:
        for k in ('earth','fire','loop'):C[k].hide_render=True
        for o in C['lights'].objects:
            if o.name not in ('burn',):o.hide_render=True
        if what=='S19':
            # The forward hull clears the night side. Four folded radiators open in silhouette.
            sunlight((.50,.81,.32),5.9,(1,.705,.43),disc=False)
            fill((.018,-.39,-.87),.63,(.32,.58,1),22)
            fill((-.57,-.80,.61),.465,(.53,.67,.87),22)
            fill((-.54,.2,-.11),.9,(.35,.55,1),10)
            def track(t,f):
                u=t*.69+ease(t)*.31
                return dict(pos=mix((-462,-337,94),(-525,-450,174),u),to=mix((-107,1,9),(-48,12,0),u),roll=mix(-8,-2,u),lens=mix(25.5,25.3,u))
            fly(n,track,lens=27)
        else:
            sunlight((.97,.24,.28),4.1,(.72,.82,1),disc=False)
            fill((.08,-.56,-.8),.25,(.37,.56,1),30)
            fill((-.27,-.70,.26),.25,(.75,.75,1),16)
        burn=bpy.data.objects['burn']
        burn.data.animation_data_clear();burn.data.energy=0
        key(burn.data,'energy',[(-1,0),(35,0),(39,152000),(44,42000),(65,57000)] if what=='S19' else [(-1,53500),(128,73000)])
        for mat in ('win','blu','hot','red'):
            m=bpy.data.materials[mat];m.cycles.emission_sampling='NONE'
        if what=='S19':
            glow(hot,[(-1,0),(38,0),(55,.145),(n,.29)])
        else:glow(hot,[(-1,.29)])
        s.view_settings.exposure=-.1
    poses=[]
    for f in range(n):
        s.frame_set(f);cam=s.camera;M=np.array(cam.matrix_world)
        p=M[:3,3].copy()
        if what=='S21':p-=np.array(bpy.data.objects['ship.root'].location)
        poses.append([*p,*M[:3,0],*-M[:3,1],*-M[:3,2],cam.data.lens/36.0])
    if os.getenv('SPARROW_SCENE_ONLY'):return
    np.savetxt(destination/'cam.txt',np.asarray(poses),fmt='%.10f')
    for f in (range(n) if indices=='all' else [int(x) for x in indices.split(',')]):
        path=destination/f'{f:04}.png'
        if path.exists() and indices=='all':continue
        start=time.monotonic();s.frame_set(f);s.render.filepath=str(path.absolute())
        bpy.ops.render.render(write_still=True)
        print('Rendered',path,round(time.monotonic()-start,2),flush=True)
src=Path('film/'+('aboard.py' if what=='VP' else 'space.py')).read_text()
if what=='VP':
    src=src.replace('sky(.30)','None');src=src[:src.index('earth(CEN,')] + src[src.index('# the wall of the ship:'):]
else:
    src=src.replace('eagle(); sky()','eagle(); sky=lambda:None; earth=lambda *a:None; loop=lambda *a:None')
src=src.replace('roll_film(shot, n, args)','draw(shot,n,args)')
exec(compile(src,'orbital-set','exec'))
