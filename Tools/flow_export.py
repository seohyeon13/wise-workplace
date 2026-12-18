"""Blender batch export. Input vertices are already shaded in the assembled shop frame."""
from pathlib import Path
import bpy,json,numpy as np,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
from flow_layout import *
def export(name,slots,data,charts=None):
    obj=bpy.data.meshes.new(name)
    p=data['p']*np.array([.01,-.01,.01])
    q=data['q']
    # Some bevel corners are triangles with a collinear fourth vertex. Avoid zero-area triangles.
    if q.shape[1]==4:
        ps=p[q]
        n=np.cross(ps[:,1]-ps[:,0],ps[:,3]-ps[:,0])
        flat=np.linalg.norm(n,axis=1)<1e-10
        faces=[row[1:] if flag else row for row,flag in zip(q.tolist(),flat)]
    else:faces=q.tolist()
    obj.from_pydata(p.tolist(),[],faces)
    for slot in slots:
        m=bpy.data.materials.get(slot) or bpy.data.materials.new(slot)
        obj.materials.append(m)
    obj.polygons.foreach_set('material_index',data['ids'])
    if 'sm' in data:obj.polygons.foreach_set('use_smooth',data['sm'])
    idx=np.empty(len(obj.loops),'i')
    obj.loops.foreach_get('vertex_index',idx)
    if 'uv0' in data:
        uv0=data['uv0']
        # UE reads FBX V from the top. The print subset is already in Blender coordinates.
        ids=np.unique(q[data['ids']==0])
        uv0[ids,1]=1.-uv0[ids,1]
        # Supply a valid tangent basis on each solid face. Constant paint attributes belong
        # on higher channels. The imprint section keeps its charted atlas coordinates.
        obj.update()
        ns=np.empty(len(obj.polygons)*3,'f')
        obj.polygons.foreach_get('normal',ns)
        axes=np.repeat(np.argmax(np.abs(ns.reshape(-1,3)),1),[len(q) for q in faces])
        mid=p[idx].astype('f')
        ids=np.arange(len(mid))
        tx=np.stack((mid[ids,(axes+1)%3],mid[ids,(axes+2)%3]),axis=1)
        mask=np.repeat(data['ids']==1,[len(q) for q in faces])
        if 'PanelGlow' not in slots:
            tx[mask]=uv0[idx[mask]]
        layer=obj.uv_layers.new(name='Surface')
        layer.data.foreach_set('uv',tx.astype('f').ravel())
        attrs=[uv0,data['uv1'],data['uv2']]
    else:attrs=[(p[:,:2]*.25).astype('f')]
    for i,values in enumerate(attrs):
        layer=obj.uv_layers.new(name='uv'+str(i))
        layer.data.foreach_set('uv',values[idx].astype('f').ravel())
    if charts is not None:
        assert charts.shape==(len(q),4,2)
        # Blender drops the first corner of our bevel triangles. Preserve UV seams
        # by keeping only those corners which made it into the polygon loop.
        mask=np.ones(charts.shape[:2],bool)
        mask[flat,0]=False
        values=charts[mask]
        assert len(values)==len(obj.loops) and np.isfinite(values).all()
        layer=obj.uv_layers.new(name='ServiceWear')
        layer.data.foreach_set('uv',values.astype('f').ravel())
    obj.update()
    o=bpy.data.objects.new(name,obj)
    bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),object_types={'MESH'},use_selection=True,
                   axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,
                   bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP')
    bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.meshes.remove(obj)
if '--workcells' in sys.argv:
    for key,spec in read(art/'Crew/workcells.json')['meshes'].items():
        if '--only' in sys.argv and key not in sys.argv:continue
        name=spec['mesh']
        export(name,spec['slots'],dict(np.load(cache/(name+'_ue.npz'))),np.load(cache/(name+'_charts.npy')))
    print('Cell frames exported')
elif '--drive' in sys.argv:
    for item in read(art/'Drive/units.json')['units'].values():
        name=item['mesh']
        charts=np.load(cache/(name+'_charts.npy')) if 'FlowIron' in item['slots'] else None
        export(name,item['slots'],np.load(cache/(name+'_ue.npz')),charts)
    print('Static frames exported')
elif '--stock' in sys.argv:
    out=art/'Stock'
    shift=read(out/'sets.json').get('aisle')
    if shift:
        name=shift['mats']
        out=art/'Flow'
        export(name,('FlowCoat',),np.load(cache/(name+'_ue.npz')))
        out=art/'Stock'
    for item in read(out/'sets.json')['sets'].values():
        name=item['name']
        data=dict(np.load(cache/(name+'_ue.npz')))
        export(name,item['new_slots'],data)
    print('Stock stations ready')
elif '--panel' in sys.argv:
    out=art/'Lesson'
    for item in read(out/'panel.json')['meshes'].values():
        name=item['mesh']
        data=dict(np.load(cache/(name+'_ue.npz')))
        if item['slots']==['PanelCoat','PanelGlow']:
            data['ids'][data['ids']==2]=1
        assert len(item['slots'])==data['ids'].max()+1
        export(name,item['slots'],data)
    print('Cabinet exports complete')
else:
    versions=read(out/'revisions.json') if (out/'revisions.json').exists() else {}
    use=read(out/'atlas.json')['machines'] if (out/'atlas.json').exists() else []
    for k,row in read(out/'models.json').items():
        name=row['mesh']
        if '--only' in sys.argv and k not in sys.argv:continue
        if '--revised' in sys.argv and name not in versions:continue
        revised=versions.get(name,name)
        baked=revised if revised.startswith(name+'U') and (cache/(revised+'_ue.npz')).is_file() else name
        charts=np.load(cache/(baked+'_charts.npy')) if k in use else None
        slots=('FlowIron' if charts is not None else 'FlowCoat','FlowInk')
        export(revised,slots[:row['sections']],np.load(cache/(baked+'_ue.npz')),charts)
    if '--revised' not in sys.argv and '--only' not in sys.argv:
        export('SM_FlowMark',('Line_Amber','Line_White'),np.load(cache/'SM_FlowMark.npz'))
    print('Complete')
    
