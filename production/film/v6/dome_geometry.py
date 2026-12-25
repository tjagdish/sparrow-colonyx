"""Export the static environment and actual camera keys. No colour or animation is baked here."""
from pathlib import Path
import sys,os,runpy,warnings
warnings.simplefilter("ignore",DeprecationWarning)
root=Path(__file__).resolve().parents[2]
os.chdir(root)
sys.path[:0]=[str(root/'film'),str(root/'model')]
import bpy,kit,common,numpy as np
out=root/'out/v6'
def setup(*args):
    return bpy.context.scene
kit.setup=common.setup=setup
def roll(name,n,args):
    s=bpy.context.scene
    s.render.resolution_x=1920;s.render.resolution_y=800;s.render.resolution_percentage=100
    assert s.render.pixel_aspect_x==s.render.pixel_aspect_y and s.camera.data.shift_y==s.camera.data.shift_x==0
    poses=[]
    for f in range(n):
        s.frame_set(f)
        cam=s.camera
        mat=np.array(cam.matrix_world)
        poses.append([*mat[:3,3],*mat[:3,0],*-mat[:3,1],*-mat[:3,2],cam.data.lens*1920/36,cam.data.dof.focus_distance,cam.data.dof.aperture_fstop])
    np.savetxt(out/'poses.txt',np.float32(poses),fmt='%.10f')
    dg=bpy.context.evaluated_depsgraph_get()
    N=0;stats={};occ={}
    with (out/'dome.bin').open('wb') as g:
        for d in dg.object_instances:
            ob=d.object
            if ob.hide_render or ob.type not in ('MESH','CURVE') or not d.show_self:continue
            name=ob.name.split('.')[0]
            if name in ('clad','panel','sand','field','desert') or name.startswith('far'):continue
            if not d.is_instance and len(ob.users_collection) and ob.users_collection[0].hide_render:continue
            if not d.is_instance and len(ob.users_collection) and ob.users_collection[0].name=='out':continue
            M=np.array(d.matrix_world)
            if d.is_instance:
                x,y,z=M[:3,3]
                if abs(x)>7.5 or y>5:continue
            me=ob.data if ob.type=='MESH' else ob.to_mesh()
            me.calc_loop_triangles()
            n=len(me.vertices)
            nf=len(me.loop_triangles)
            if nf==0:continue
            mask=1 if name in ('clover','pot','saucer','potsoil','spray','nozzle','trig') else 2 if name in ('floor','joints','drain','dedge','dwell') else 3 if name in ('leds','hlamps','dled','arch') else 0
            xyz=np.empty(n*3,np.float32)
            me.vertices.foreach_get('co',xyz);xyz=xyz.reshape(n,3)
            idx=np.empty(nf*3,np.int32);me.loop_triangles.foreach_get('vertices',idx)
            # Instance proxy for crop leaves beyond near beds.
            if d.is_instance:
                k=8 if y< -7 and abs(x)<4.6 else 28
                idx=idx.reshape(-1,3)[::k].ravel();nf=idx.size//3
                keep,idx=np.unique(idx,return_inverse=True);xyz=xyz[keep];n=len(xyz)
            np.int32([n,nf,mask]).tofile(g)
            np.float32(xyz@M[:3,:3].T+M[:3,3]).tofile(g);np.int32(idx).tofile(g)
            stats[name]=stats.get(name,0)+nf;occ[name]=occ.get(name,0)+1
            N+=nf
            if ob.type=='CURVE':ob.to_mesh_clear()
    print(N, sorted(stats.items(),key=lambda a:-a[1])[:50],occ,flush=True)
kit.roll_film=roll
sys.argv=['rooms','A1','test']
runpy.run_path(str(root/'film/rooms.py'),run_name='__main__')
