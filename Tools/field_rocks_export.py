"""Preserve scanned coastal profiles and UV islands at harbour viewing distances.
Run in Blender headless after downloading the three Poly Haven glTF 2k packages
listed in Review/Field-References.md. Dimensions are converted to centimetres.
"""
import bpy, sys, math
from pathlib import Path
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'SourceArt/Field/Terrain/Headlands'
OUT=BASE/'Low'
OUT.mkdir(parents=True,exist_ok=True)
def collect(name,budget):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(BASE/(name+'.gltf')),merge_vertices=True,import_shading='NORMALS')
    parts=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert len(parts)==1
    ob=parts[0]
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    source=len(ob.data.polygons)
    if source>budget:
        dec=ob.modifiers.new('Coastal profile','DECIMATE')
        dec.decimate_type='COLLAPSE'
        dec.ratio=budget/source
        dec.use_collapse_triangulate=True
        bpy.ops.object.modifier_apply(modifier=dec.name)
    mesh=ob.data
    mesh.calc_loop_triangles()
    v=np.zeros(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('co',v)
    v=v.reshape(-1,3)*100.
    nv=np.zeros(len(mesh.vertices)*3,np.float32)
    mesh.vertices.foreach_get('normal',nv)
    nv=nv.reshape(-1,3)
    n=len(mesh.loop_triangles)
    idx=np.zeros(n*3,np.int32)
    mesh.loop_triangles.foreach_get('vertices',idx)
    idx=idx.reshape(-1,3)
    li=np.zeros(n*3,np.int32)
    mesh.loop_triangles.foreach_get('loops',li)
    uv=np.zeros(len(mesh.loops)*2,np.float32)
    mesh.uv_layers.active.data.foreach_get('uv',uv)
    uv=uv.reshape(-1,2)[li].reshape(-1,3,2)
    uv[:,:,1]=1.-uv[:,:,1]
    assert np.isfinite(uv).all() and len(mesh.uv_layers)>=1
    # Clockwise screen space is handled by the site writer. Preserve the
    # original right handed order for normals during the daylight bake.
    pts=v[idx]
    normal=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    area=np.linalg.norm(normal,axis=1)
    ok=area>1.e-3
    assert ok.sum()>640 and ok.sum()<=budget*1.35,(name,len(idx),ok.sum())
    np.savez_compressed(OUT/(name+'.npz'),pos=v,norm=nv,uv=uv[ok],tri=idx[ok])
    print(name,source,'->',int(ok.sum()),'dimensions',v.min(0).round(1),v.max(0).round(1),
          'mean normal',np.sum(normal,axis=0)/area.sum(),'range',np.min(uv),np.max(uv),flush=True)
if __name__=='__main__':
    for name,budget in [('rock_face_01',2767),('coastal_cliff_01',13217),('coast_rocks_02',16517)]:
        collect(name,budget)
