"""Make actual openings in the two existing buildings. Keep the hall's UVs and all collision outside the new passages."""
from pathlib import Path
import bpy,bmesh,sys
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
press=root/'SourceArt/Press'
dst=press/'Campus'
dst.mkdir(exist_ok=True)
rev=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'Y01'

def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.unit_settings.system='METRIC'
    sc.unit_settings.scale_length=.01
    bpy.ops.import_scene.fbx(filepath=str(press/'Crew'/(name+'.fbx')))
    bpy.context.view_layer.update()
    return [ob for ob in bpy.data.objects if ob.type=='MESH']
def save(name):
    bpy.ops.object.select_all(action='SELECT')
    f=dst/('SM_Park_'+name+'_'+rev+'.fbx')
    bpy.ops.export_scene.fbx(filepath=str(f),object_types={'MESH'},use_selection=True,
      axis_forward='-Y',axis_up='Z',apply_unit_scale=True,add_leaf_bones=False,
      bake_anim=False,mesh_smooth_type='FACE',path_mode='STRIP')
    print('Portal export',f.name,f.stat().st_size)

def tunnel(obj,limits,right,both):
    me=obj.data
    bm=bmesh.new()
    bm.from_mesh(me)
    mat=obj.matrix_world.copy()
    bm.transform(mat)
    bm.normal_update()
    x,y,z=zip(*(v.co for v in bm.verts))
    x0,x1=min(x),max(x)
    low,high,top=limits
    print(obj.name,'original limits',x0,x1,min(y),max(y),min(z),max(z),len(bm.faces),flush=True)
    assert abs(x1-(1200 if both else 1269))<.01 and abs(x0+x1)<.01
    def relevant(face):
        if both:
            return all(abs(v.co.x)>right-.01 for v in face.verts) and abs(face.calc_center_median().x)>right-.01
        return max(v.co.x for v in face.verts)>=right-.01
    def point_inside(f):
        v=f.calc_center_median()
        return (abs(v.x) if both else v.x)>right-.01 and low+.001<-v.y<high-.001 and -.001<v.z<top-.001
    for pos,normal in (((0,-low,0),(0,1,0)),((0,-high,0),(0,1,0)),((0,0,top),(0,0,1))):
        faces=[f for f in bm.faces if relevant(f) and min(v.co.z for v in f.verts)<top+.01 and
               max(-v.co.y for v in f.verts)>low-.02 and min(-v.co.y for v in f.verts)<high+.02]
        geom=set(faces)
        for f in faces:
            geom.update(f.verts);geom.update(f.edges)
        bmesh.ops.bisect_plane(bm,geom=list(geom),dist=.00015,plane_co=pos,plane_no=normal)
    killed=[f for f in bm.faces if point_inside(f)]
    print('Opening',obj.name,len(killed),'faces',flush=True)
    assert len(killed)>=4
    bmesh.ops.delete(bm,geom=killed,context='FACES')
    bm.normal_update()
    bm.transform(mat.inverted())
    bm.to_mesh(me)
    me.update()
    bm.free()
    if hasattr(me,'free_normals_split'):me.free_normals_split()

hall=load('SM_DockLinkF01')
obj,=[o for o in hall if o.name.startswith('walls')]
tunnel(obj,(1014.,1183.,255.),1179.,True)
save('Hall')
dock=load('SM_StationDockF02')
assert len(dock)==1
tunnel(dock[0],(534.,666.,252.),1120.,False)
save('Dock')
