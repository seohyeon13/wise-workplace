"""Inventory the active production set without changing assets or their screen sizes."""
import unreal as u,json
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Saved'
actors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
static=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
rig=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
report=[]
def call(f,*args):
    try:return f(*args)
    except Exception as e:return str(e)
def record(k,*v):
    with (base/'profile-props.txt').open('a',encoding='utf8') as f:f.write(k+' '+' '.join(str(s) for s in v)+'\n')
def methods(ob,k):
    record(k,*[s for s in dir(ob) if any(z in s for z in ['lod','number','draw','vertex','triang','screen','bound','reduce'])])
methods(rig,'rig');methods(static,'static')
for n in ['SkeletalMeshLODInfo','SkeletalMeshOptimizationSettings','StaticMeshReductionOptions','MeshReductionSettings','PerPlatformFloat']:
    cls=getattr(u,n,None)
    if cls:
        ins=cls()
        record(n,ins.export_text(),*[k for k in dir(ins) if not k.startswith('_')])
for key in ['regenerate_lod','get_num_verts','set_lods','set_lod_screen_sizes']:
    ob=getattr(rig,key,None) or getattr(static,key,None)
    if ob:record(key,ob.__doc__)
for a in actors:
    tag=a.get_actor_label()
    for C in [u.StaticMeshComponent,u.SkeletalMeshComponent]:
        for c in a.get_components_by_class(C):
            human=C==u.SkeletalMeshComponent
            m=c.get_editor_property('skeletal_mesh_asset' if human else 'static_mesh')
            if not m:continue
            center,half=c.get_owner().get_actor_bounds(False)
            if human:
                n=rig.get_lod_count(m)
                if tag=='Shift_Press':
                    methods(m,'SK')
                    methods(c,'SKcomponent')
                    record('lod_info',call(m.get_editor_property,'lod_info'))
                    record('details',call(lambda:m.get_editor_property('lod_info')[0].export_text()))
                    record('options',call(lambda:m.get_editor_property('lod_info')[0].get_editor_property('reduction_settings').export_text()))
                sizes=[]
                verts=[call(rig.get_num_verts,m,i) for i in range(n)] if hasattr(rig,'get_num_verts') else []
                tris=[]
            else:
                n=static.get_lod_count(m)
                sizes=list(static.get_lod_screen_sizes(m))
                verts=[static.get_number_verts(m,i) for i in range(n)] if hasattr(static,'get_number_verts') else []
                tris=[m.get_num_triangles(i) for i in range(n)] if hasattr(m,'get_num_triangles') else []
            report.append(dict(actor=tag,path=m.get_path_name().split('.')[0],human=human,verts=verts,tris=tris,
                bounds_scale=c.get_editor_property('bounds_scale'),lods=n,sizes=sizes,
                center=list(center.to_tuple()),half=list(half.to_tuple()),materials=c.get_num_materials()))
            if tag=='Shift_Line':record('line bounds',center,half)
(base/'shift-cost.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
