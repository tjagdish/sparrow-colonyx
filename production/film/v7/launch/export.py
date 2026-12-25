"""Only evaluate the actual Blender launch geometry. All edits are made on temporary meshes."""
from pathlib import Path
import sys,os,runpy,warnings
warnings.simplefilter("ignore",DeprecationWarning)
root=Path(__file__).resolve().parents[3]
os.chdir(root)
sys.path[:0]=[str(root/'film'),str(root/'model')]
import bpy,kit,common,numpy as np
out=root/'out/v7/launch'
kit.setup=common.setup=lambda *args: bpy.context.scene
def export(*args):
    scene=bpy.context.scene
    scene.frame_set(0)
    dg=bpy.context.evaluated_depsgraph_get()
    names='body skirt band fin bell race clip rcs jet door step tag port gant dia gl top mast arm mount'.split()
    stats={}
    with (out/'mesh.bin').open('wb') as g:
        for d in dg.object_instances:
            ob=d.object
            if ob.hide_render or ob.type not in ('MESH','CURVE','FONT') or not d.show_self:continue
            name=ob.name.split('.')[0]
            if name not in names:continue
            M=np.array(d.matrix_world)
            me=ob.data if ob.type=='MESH' else ob.to_mesh()
            me.calc_loop_triangles()
            n=len(me.vertices); nf=len(me.loop_triangles)
            if nf==0:continue
            xyz=np.empty(n*3,np.float32)
            me.vertices.foreach_get('co',xyz);xyz=xyz.reshape(n,3)
            idx=np.empty(nf*3,np.int32);me.loop_triangles.foreach_get('vertices',idx)
            pos=xyz@M[:3,:3].T+M[:3,3]
            ship=names.index(name)<13
            id=int(np.round((np.mean(pos[:,0])-(0 if ship or name=='mount' else 12.5))/46))
            assert abs(id)<2
            if ship:
                center=np.array([id*46,30*abs(id),2.4])
                local=pos-center
                if name=='fin': local[:,:2]*=(1-.20*np.clip((np.linalg.norm(local[:,:2],axis=1)-5.4)/3.2,0,1))[:,None]
                if name=='port':
                    # Sink the window housings flush into the sloping cylinder.
                    local[:,:2]*=.941
                    local[:,2]=(local[:,2]-36.8)*.54+36.8
                pos=local
            else:
                pos-=np.array([id*46,30*abs(id),0])
            np.int32([n,nf,names.index(name),id]).tofile(g)
            np.float32(pos).tofile(g);np.int32(idx).tofile(g)
            stats[name]=stats.get(name,0)+nf
            if ob.type!='MESH':ob.to_mesh_clear()
    print(stats,flush=True)
kit.roll_film=export
sys.argv=['pad','S13','test']
runpy.run_path(str(root/'film/pad.py'),run_name='__main__')
