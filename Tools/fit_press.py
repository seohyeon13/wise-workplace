"""Install photo-study static meshes while preserving actor transforms and interactions."""
from pathlib import Path
import unreal as u, json, runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'SourceArt/Press/Catalog'
project='/Game/SafeFactory/Press/'
models=json.loads((art/'models.json').read_text())
ref=json.loads((art/'prior.json').read_text('utf8'))['objects']
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert ed.get_editor_world().get_path_name()==project+'L_Press.L_Press'
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
table={a.get_actor_label():a for a in actors.get_all_level_actors()}
api=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assets=u.EditorAssetLibrary
mel=u.MaterialEditingLibrary
surfaces=project+'Surfaces/'
def finish(name,rgb,m,r):
    path=surfaces+'MI_Shop_'+name
    if assets.does_asset_exist(path):return
    mi=u.AssetToolsHelpers.get_asset_tools().create_asset('MI_Shop_'+name,surfaces.rstrip('/'),u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi,assets.load_asset(project+'Detail/M_Shop_coating'))
    mel.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(*rgb,1.))
    mel.set_material_instance_scalar_parameter_value(mi,'Metal',m)
    mel.set_material_instance_scalar_parameter_value(mi,'Rough',r)
    mel.update_material_instance(mi)
    assert assets.save_loaded_asset(mi,False)
finish('Porcelain',(.514,.49,.386),.16,.436)
finish('Signal',(.41,.024,.014),.17,.336)
finish('Tool',(.238,.194,.143),.64,.351)
import_model=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
def fetch(name):return import_model(art/(name+'.fbx'),project+'Catalog')
cache={}
def resolve(slot,old,k):
    name='MI_Shop_'+slot[4:] if slot.startswith('Trim') else old.get(slot)
    if k in ['SM_press_0','SM_press_14']:
        if slot=='TrimEnamel' or slot.endswith('_press_green'):name='MI_Shop_Porcelain'
    if slot=='TrimPipe' or slot.endswith(('_cabinet_31_red','_ext_9_red')):name='MI_Shop_Signal'
    if 'die_rack' in k and slot=='TrimNickel':name='MI_Shop_Tool'
    if slot.endswith('steel_sheet_edge'):name='MI_Shop_Steel'
    if not name:raise ValueError((slot,k,old))
    if name not in cache:
        cache[name]=assets.load_asset(surfaces+name)
        assert cache[name],name
    return cache[name]
def prepare(k,mesh,previous):
    if previous.get('simple_shapes',0)>0 and api.get_simple_collision_count(mesh)==0:
        assert api.add_simple_collisions(mesh,u.ScriptingCollisionShapeType.BOX)>=0
        assert assets.save_loaded_asset(mesh,False)
    old=dict(zip(previous.get('slots',[]),previous.get('materials',[])))
    slots=[str(s.get_editor_property('material_slot_name')) for s in mesh.get_editor_property('static_materials')]
    return mesh,[resolve(s,old,k) for s in slots]
jobs={}
assignments={}
for label,previous in ref.items():
    if label in ('Factory_Hall','Markings_Lines'):continue
    k='SM_'+label.partition('_SM_')[2]
    assert k in models and label in table,label
    assignments[label]=k
    if k not in jobs:
        jobs[k]=prepare(k,fetch(models[k]['name']),previous)
assert set(jobs)==set(models) and len(assignments)==52
shutter=prepare('',fetch('SM_LoadingShutter'),{})
def apply(a,pair):
    mesh,mats=pair
    a.modify()
    c=a.get_component_by_class(u.StaticMeshComponent)
    c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(mesh)
    for i,m in enumerate(mats):c.set_material(i,m)
    assert len(c.get_materials())==len(mats)
for label,key in assignments.items():
    apply(table[label],jobs[key])
a=table.get('LoadingShutter') or actors.spawn_actor_from_class(u.StaticMeshActor,u.Vector(300,-1978,485))
a.set_actor_label('LoadingShutter')
a.set_folder_path('Press/Factory')
apply(a,shutter)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
u.log('Catalog saved '+str(len(jobs)))
