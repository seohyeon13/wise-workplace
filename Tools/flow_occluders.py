"""Blender in factory-startup background. Recover real triangle geometry of legacy FBX models."""
from pathlib import Path
import bpy,numpy as np,sys
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from flow_layout import *
catalog=read(art/'Catalog/models.json')
def triangles(file):
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    # Use Blender's object transforms as stored, then convert its world metres to UE centimetres.
    bpy.ops.import_scene.fbx(filepath=str(file),use_image_search=False,ignore_leaf_bones=True)
    result=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        mesh=o.data;mesh.calc_loop_triangles()
        coords=np.empty(len(mesh.vertices)*3,'f')
        mesh.vertices.foreach_get('co',coords)
        q=np.empty(len(mesh.loop_triangles)*3,'i')
        mesh.loop_triangles.foreach_get('vertices',q)
        m=np.array(o.matrix_world)
        pos=coords.reshape(-1,3)@m[:3,:3].T+m[:3,3]
        result.append((pos*np.array([100,-100,100]))[q.reshape(-1,3)])
    return np.vstack(result).astype('f')
for key,r in list(catalog.items())+[('SM_ServiceFlow',{'name':'SM_ServiceFlow'})]:
    if key in ('SM_press_0','SM_press_14','SM_pallet_rack_30'):continue
    n=r['name']
    dest=cache/(n+'.npy')
    if dest.exists() and n!='SM_ServiceFlow':continue
    file=(out if n=='SM_ServiceFlow' else art/'Catalog')/(n+'.fbx')
    t=triangles(file)
    bb=np.stack([t.min((0,1)),t.max((0,1))])
    if 'bounds' in r:assert np.max(abs(bb-r['bounds']))<.1,(n,bb,r['bounds'])
    np.save(dest,t)
    print(n,len(t),'triangles')

