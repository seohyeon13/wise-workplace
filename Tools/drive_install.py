"""Bind the structural shells and the three guarded work cells, then save their synchronized rigs."""
from pathlib import Path
import unreal as u,json,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'SourceArt/Press'
def read(p):return json.loads(p.read_text('utf8'))
def write(p,v):p.write_text(json.dumps(v,indent=1,ensure_ascii=False),'utf8')
def note(*vals):
    with (root/'Saved/drive-install.log').open('a',encoding='utf8') as f:f.write(' '.join(map(str,vals))+'\n')
a=u.EditorAssetLibrary
sm=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press' and not ed.get_game_world()
actors={v.get_actor_label():v for v in ea.get_all_level_actors()}
get=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
spec=read(source/'Drive/units.json')
motions=read(source/'Drive/motions.json')
casting=read(source/'Drive/casting.json')
cfg=read(source/'Crew/shift.json')
models=read(source/'Flow/models.json')
versions=read(source/'Flow/revisions.json')
press=read(source/'Patina/models.json')
assert set(motions['rigs'])<=set(cfg['roles'])
for key,r in cfg['roles'].items():assert (source/'Crew'/(r['mesh']+'.fbx')).is_file(),key
assert motions['source_groups']==sum(len(a['groups']) for a in spec['units'].values())
note('stage',spec['version'],cfg['version'])
def fetch(kind,name):
    m=get(source/kind/(name+'.fbx'),'/Game/SafeFactory/Press/'+kind)
    if not sm.get_simple_collision_count(m):
        assert sm.add_simple_collisions(m,u.ScriptingCollisionShapeType.BOX)>=0
        assert a.save_loaded_asset(m,False)
    assert sm.get_simple_collision_count(m)>0
    return m
def prepare(key,m):
    obj=actors[key]
    c=obj.get_component_by_class(u.StaticMeshComponent)
    old=dict(zip(map(str,c.get_material_slot_names()),c.get_materials()))
    slots=[str(s.get_editor_property('material_slot_name')) for s in m.get_editor_property('static_materials')]
    note(key,m.get_name(),slots)
    assert set(slots)==set(old) and all(old.values()),(key,slots,old)
    return obj,c,m,[old[k] for k in slots]
queue=[]
for key,unit in spec['units'].items():
    row=models[key]
    assert unit['source']==row['mesh']
    assert unit['origin']==row['pos']
    assert row['physics']=='box' and row['sections']==len(unit['slots']),key
    mesh=fetch('Flow',unit['mesh'])
    queue.append(prepare('Flow_'+key,mesh))
    row['bounds']=unit['bounds'];row['quads']=unit['fixed']
    versions[row['mesh']]=unit['mesh']
cast=fetch('Patina',casting['mesh'])
for key in ['Prop_022_SM_press_14','Prop_027_SM_press_14','Prop_030_SM_press_14']:
    queue.append(prepare(key,cast))
press['SM_press_14']['name']=casting['mesh']
for obj,c,m,surfaces in queue:
    obj.modify();c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(m)
    for i,val in enumerate(surfaces):c.set_material(i,val)
    c.set_collision_profile_name('BlockAll')
    assert c.static_mesh==m
    if obj.get_actor_label().startswith('Flow_'):
        org,ext=obj.get_actor_bounds(False)
        expect=models[obj.get_actor_label()[5:]]['bounds']
        for d,g in zip((org-ext,org+ext),expect):
            assert (d-u.Vector(*g)).length()<.45,(obj.get_actor_label(),d,g)
    else:
        org,ext=obj.get_actor_bounds(False)
        assert abs(ext.z*2.-280.11)<.2,(obj.get_actor_label(),ext)
    note('assigned',obj.get_actor_label())
# Make the current validation metadata match the saved map and the archive manifest.
write(source/'Flow/models.json',models)
write(source/'Flow/revisions.json',versions)
write(source/'Patina/models.json',press)
note('static ready')
runpy.run_path(str(root/'Tools/crew_install.py'))
note('finished',cfg['version'])

