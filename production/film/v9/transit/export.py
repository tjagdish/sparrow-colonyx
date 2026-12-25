"""Export the v8 Eagle geometry and all moving rigid transforms. No images rendered."""
import ast
import os
from pathlib import Path
import sys
import warnings
warnings.simplefilter('ignore',DeprecationWarning)
root=Path(__file__).resolve().parents[3]
os.chdir(root)
sys.path[:0]=[str(root/'film'),str(root/'model')]
import bpy,numpy as np
src=Path('film/space.py').read_text()
sys.argv=['space','S19']
# Evaluate the existing mesh construction, spin and folding animation
# directly. Skip the sky and the preview and render drivers.
script=src.split('eagle(); sky()')[0]+'eagle()\nn=64\n'
for node in ast.parse(src).body:
    if isinstance(node,ast.If) and ast.unparse(node.test)=="shot == 'S19'":
        for item in node.body:
            if isinstance(item,ast.Expr) and isinstance(item.value,ast.Call) and ast.unparse(item.value.func) in ('spin','fins'):
                script+=ast.unparse(item)+'\n'
exec(compile(script,'S19-v8-geometry','exec'))
names=[None,'ringA.axis','ringB.axis']+[f'seg{i}{j}' for i in range(4) for j in range(5)]
scene=bpy.context.scene
pose=[]
for frame in range(64):
    scene.frame_set(frame)
    pose.append([np.array(bpy.data.objects[n].matrix_world) if n else np.eye(4) for n in names])
pose=np.array(pose)
assert abs(pose[24,1,2,1]-np.sin(np.deg2rad(9)))<1e-5
scene.frame_set(0)
dg=bpy.context.evaluated_depsgraph_get()
triangles=[[] for _ in names]
for inst in dg.object_instances:
    ob=inst.object
    if ob.hide_render or ob.type not in ('MESH','CURVE') or not inst.show_self:continue
    parent=ob.parent.name if ob.parent else None
    idx=names.index(parent)
    mesh=ob.data if ob.type=='MESH' else ob.to_mesh()
    mesh.calc_loop_triangles()
    n=len(mesh.vertices)
    m=len(mesh.loop_triangles)
    if not m:continue
    p=np.empty(3*n,np.float32)
    mesh.vertices.foreach_get('co',p)
    i=np.empty(3*m,np.int32)
    mesh.loop_triangles.foreach_get('vertices',i)
    matrix=np.linalg.inv(pose[0,idx])@np.array(inst.matrix_world)
    xyz=p.reshape(-1,3)@matrix[:3,:3].T+matrix[:3,3]
    triangles[idx].append(xyz[i].reshape(-1,3,3))
    if ob.type!='MESH':ob.to_mesh_clear()
assert all(triangles),list(map(len,triangles))
with (root/'out/v9/transit/eagle.bin').open('wb') as g:
    pose[:,:,:3,:].astype('float32').tofile(g)
    for name,group in zip(names,triangles):
        points=np.concatenate(group,0).astype('float32')
        np.int32([len(points)]).tofile(g)
        points.tofile(g)
        print(name,len(points))
