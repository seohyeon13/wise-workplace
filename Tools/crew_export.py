"""One root with precomputed segment frames. Geometry, rest joints and poses are in game cm."""
from pathlib import Path
import bpy,sys,math,json
import numpy as np
from mathutils import Matrix
root=Path(__file__).resolve().parents[1]
cache=root/'Saved/FlowData'
out=root/'SourceArt/Press/Crew'
out.mkdir(parents=True,exist_ok=True)
def put(rig,bone,channel,values,bag):
    for ax,ns in enumerate(values.T):
        c=bag.fcurves.new(bone.path_from_id(channel),index=ax,group_name=bone.name)
        c.keyframe_points.add(len(ns))
        coords=np.array([np.arange(len(ns))+1,ns],'f').T.copy()
        c.keyframe_points.foreach_set("co", coords.ravel())
        c.update()
def build(name,data):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=.01
    sc.render.fps=int(data.get('fps',24))
    sc.frame_start=1
    sc.frame_end=len(data.get('xyz',[0]))
    mirror=np.array([1.,-1.,1.])
    p=data['p']*mirror
    q=data['q'][:,::-1]
    ps=p[q]
    n=np.cross(ps[:,1]-ps[:,0],ps[:,3]-ps[:,0])
    flat=np.linalg.norm(n,axis=1)<1e-7
    faces=[row[1:] if flag else row for row,flag in zip(q.tolist(),flat)]
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(p.tolist(),[],faces)
    for label in data['slots'].tolist():
        mesh.materials.append(bpy.data.materials.new(label))
    mesh.polygons.foreach_set('material_index',data['ids'].astype('i'))
    mesh.polygons.foreach_set('use_smooth',data['sm'].astype(bool))
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    sc.collection.objects.link(obj)
    idx=np.empty(len(mesh.loops),'i')
    mesh.loops.foreach_get('vertex_index',idx)
    # Keep even very small faces nondegenerate in UV0.
    ns=np.empty(len(mesh.polygons)*3,'f')
    mesh.polygons.foreach_get('normal',ns)
    axes=np.repeat(np.argmax(np.abs(ns.reshape(-1,3)),1),[len(q) for q in faces])
    mid=(p[idx]*.01).astype('f')
    rows=np.arange(len(mid))
    tx=np.stack((mid[rows,(axes+1)%3],mid[rows,(axes+2)%3]),axis=1)
    if 'keys' in data and 'uv' in data:
        # Shared top-left texture coordinates for signs, glass and masked foliage.
        use=np.repeat(np.isin(data['keys'],[4,6,8,9]),[len(q) for q in faces])
        tx[use]=data['uv'][idx[use]]*[1.,-1.]+[0.,1.]
    elif 'source_uv' in data:
        # glTF uses an upper-left texture origin, Blender a lower-left one.
        tx=data['source_uv'][idx]*[1.,-1.]+[0.,1.]
    elif 'uv' in data:
        use=np.repeat(data['ids']!=0,[len(q) for q in faces])
        tx[use]=data['uv'][idx[use]]
        tags=np.repeat(data['ids']==1,[len(q) for q in faces])
        # The first edition used eight rows. Successive editions include the
        # second work order and bulk shipping cards in rows nine and ten.
        ratio=.5 if name.endswith(('A','A2')) else .4
        tx[tags,1]=1.-(1.-tx[tags,1])*ratio
    values=data['a']
    attrs=[tx,values[idx,0:2]*[1,-1]+[0,1],values[idx,2:4]*[1,-1]+[0,1],values[idx,4:6]*[1,-1]+[0,1]]
    for j,v in enumerate(attrs):
        mesh.uv_layers.new(name='skin%d'%j).data.foreach_set('uv',v.astype('f').ravel())
    mesh.update()
    if 'source_normals' in data:
        mesh.normals_split_custom_set_from_vertices((data['source_normals']*mirror).tolist())
    if name.startswith(('SM_Station','SM_Park_')):
        bpy.context.view_layer.objects.active=obj
        obj.select_set(True)
        bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),object_types={'MESH'},use_selection=True,
               axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,
               bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP')
        return
    names=data['bones'].tolist()
    # The operator uses linked limbs. The shift caches predate the hierarchy
    # and retain their independent tracks under the root.
    parents=data.get('parents',np.zeros(len(names),dtype=int))
    rest=data['rest']*mirror
    assert names[0]=='root' and not np.any(rest[0])
    arm=bpy.data.armatures.new('CrewRig')
    rig=bpy.data.objects.new('Armature',arm)
    sc.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for i,s in enumerate(names):
        b=arm.edit_bones.new(s);b.head=rest[i];b.tail=rest[i]+[0.,6.,0.]
        if i:
            assert 0<=parents[i]<i
            b.parent=arm.edit_bones[names[parents[i]]]
    bpy.ops.object.mode_set(mode='OBJECT')
    obj.parent=rig
    mod=obj.modifiers.new(name='Skinned',type='ARMATURE');mod.object=rig
    w=data['weights']
    assert np.allclose(w.sum(1),1.,atol=1e-4)
    for i,s in enumerate(names):
        group=obj.vertex_groups.new(name=s)
        weights=np.round(w[:,i],3)
        for wt in np.unique(weights):
            if wt>0:group.add(np.flatnonzero(weights==wt).tolist(),float(wt),'REPLACE')
    act=bpy.data.actions.new(name=name+'_Shift')
    slot=act.slots.new('OBJECT',rig.name)
    bag=act.layers.new('Take').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
    rig.animation_data_create()
    rig.animation_data.action=act
    rig.animation_data.action_slot=slot
    for i,s in enumerate(names):
        bone=rig.pose.bones[s];bone.rotation_mode='QUATERNION'
        if not i:continue
        parent=parents[i]
        loc,orient=data['xyz'][:,i],data['mat'][:,i]
        if parent:
            inv=data['mat'][:,parent].transpose(0,2,1)
            loc=np.einsum('tij,tj->ti',inv,loc-data['xyz'][:,parent])
            orient=inv@orient
        trans=loc*mirror-(rest[i]-rest[parent])
        rots=orient*mirror[None,None,:]*mirror[None,:,None]
        qt=np.array([Matrix(r).to_quaternion()[:] for r in rots])
        flips=(np.sum(qt[1:]*qt[:-1],1)<0)
        qt[1:]*=np.where(np.cumsum(flips)%2,-1,1)[:,None]
        put(rig,bone,'location',trans,bag)
        put(rig,bone,'rotation_quaternion',qt,bag)
        if 'scale' in data and np.max(abs(data['scale'][:,i]-1))>.00001:
            put(rig,bone,'scale',data['scale'][:,i],bag)
    sc.frame_set(1)
    bpy.ops.object.select_all(action='SELECT')
    print(name,len(p),'v',len(mesh.polygons),'faces',len(names),'bones',sc.frame_end,'frames',flush=True)
    bpy.ops.export_scene.fbx(filepath=str(out/(name+'.fbx')),object_types={'MESH','ARMATURE'},use_selection=True,
        axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,use_mesh_modifiers=False,
        bake_anim=True,bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=0.,
        bake_anim_force_startend_keying=True,bake_anim_use_all_bones=True,mesh_smooth_type='FACE',path_mode='STRIP')
def test():
    sys.path.insert(0,str(root/'Tools'))
    import flow_geo as g
    g.B('blue',0,0,50,28,8,100)
    g.B('amber',6,26,100,12,48,10)
    p,q,a,_,_=zip(*g.parts)
    p=np.vstack(p)
    q=np.vstack([q[0],q[1]+24])
    a=np.vstack(a)
    a=np.column_stack((a[:,:3],np.ones(len(p)),a[:,3:]))
    f=24
    xyz=np.zeros((f*4+1,3,3));rest=np.array([[0,0,0],[0,0,50],[0,2,100]])
    xyz[:]=rest
    mat=np.tile(np.eye(3),(len(xyz),3,1,1))
    for j,t in enumerate(np.linspace(0.,2*math.pi,len(xyz))):
        xyz[j,1:,0]=10.-10.*math.cos(t)
        mat[j,2]=g.rot(30*math.sin(t),0)
    weights=np.zeros((len(p),3))
    weights[:24,1]=1.;weights[24:,2]=1.
    return dict(p=p,q=q,a=a,ids=np.zeros(len(q),'i'),sm=np.zeros(len(q),bool),slots=np.array(['SFCloth']),
        bones=np.array(['root','spine','hand']),weights=weights,rest=rest,fps=f,xyz=xyz,mat=mat)
for name in (sys.argv[sys.argv.index('--')+1:] if __name__=='__main__' else []):
    if name=='stations':
        stationary=json.loads((out/'shift.json').read_text('utf8'))['fixtures']
        for mesh in dict.fromkeys(item['mesh'] for item in stationary.values()):
            build(mesh,dict(np.load(cache/(mesh+'_ue.npz'))))
    elif name.startswith('SM_Station'):
        build(name,dict(np.load(cache/(name+'_ue.npz'))))
    else:build(name,test() if name=='SK_ReachA' else dict(np.load(cache/(name+'.npz'))))

