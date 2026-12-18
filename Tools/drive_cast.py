"""Inventory connected members of the hand-fed press; the static body retains its original UVs."""
import bpy,bmesh,json,numpy as np,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
art=root/'SourceArt/Press'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(art/'Patina/SM_Cast01.fbx'),use_anim=False)
sc=bpy.context.scene;sc.view_layers[0].update()
info=[]
def islands(o):
    data=o.data
    graph=[set() for v in data.vertices]
    for e in data.edges:
        i,j=e.vertices;graph[i].add(j);graph[j].add(i)
    seen=set()
    for i in range(len(graph)):
        if i in seen:continue
        todo=[i];group=set()
        while todo:
            j=todo.pop()
            if j not in group:
                group.add(j);todo.extend(graph[j]-group)
        seen.update(group)
        yield group
for obj in [o for o in sc.objects if o.type=='MESH']:
    p=np.array([list(obj.matrix_world@v.co) for v in obj.data.vertices])*[100.,-100.,100.]
    m=[None]*len(p)
    for face in obj.data.polygons:
        for v in face.vertices:m[v]=obj.data.materials[face.material_index].name
    for j,ix in enumerate(islands(obj)):
        xx=p[list(ix)]
        info.append([obj.name,j,m[min(ix)],np.round(xx.min(0),3).tolist(),np.round(xx.max(0),3).tolist(),len(ix)])
(root/'Saved/drive-cast.json').write_text(json.dumps(info,ensure_ascii=False),'utf8')
print('Components',len(info))
if '--split' in sys.argv:
    # Remove the old stack, the red apron and bolts as complete connected pieces.
    # A stepped punch and guide assembly are carried by the three moving shoes.
    keep=[];removed=[]
    for obj in [o for o in sc.objects if o.type=='MESH']:
        if obj.name.startswith('slide__steel_dark'):
            removed.append((obj.name,0))
            continue
        if obj.name=='SM_Cast01':
            mapped={idx:(mat,lo,hi) for name,idx,mat,lo,hi,_ in info if name==obj.name}
            discard=set()
            for j,ix in enumerate(islands(obj)):
                mat,lo,hi=mapped[j]
                head=(lo[2]>=103.52 and hi[2]<=126.01 and lo[0]>=-23 and hi[0]<=23 and hi[1]>12)
                guide=(lo[2]==91. and hi[2]==110. and abs(lo[1]-15.3)<.1)
                if head or guide:
                    discard.update(ix)
                    removed.append((obj.name,j))
            bm=bmesh.new()
            bm.from_mesh(obj.data)
            bm.verts.ensure_lookup_table()
            bmesh.ops.delete(bm,geom=[bm.verts[i] for i in discard],context='VERTS')
            bm.to_mesh(obj.data);bm.free()
            obj.data.update()
            obj.name='SM_Cast01FrameD'
        keep.append(obj)
    assert len(removed)==24,removed
    slots=sorted({o.data.materials[poly.material_index].name for o in keep for poly in o.data.polygons})
    print('Fixed materials',slots)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in keep:obj.select_set(True)
    bpy.context.view_layer.objects.active=keep[0]
    dest=art/'Patina/SM_Cast01FrameD.fbx'
    bpy.ops.export_scene.fbx(filepath=str(dest),object_types={'MESH'},use_selection=True,
        axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,bake_anim=False,
        use_mesh_modifiers=True,mesh_smooth_type='FACE',path_mode='STRIP')
    (art/'Drive/casting.json').write_text(json.dumps(dict(mesh=dest.stem,source='SM_Cast01',fixed=slots,removed=removed),indent=1),'utf8')

