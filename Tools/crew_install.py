"""Apply a self-contained, synchronized shift to the saved production level."""
from pathlib import Path
import runpy,unreal as u,json
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
tools=runpy.run_path(str(root/'Tools/crew_fbx.py'))
bind_worker=runpy.run_path(str(root/'Tools/worker_bounds.py'))['bind']
assets=u.EditorAssetLibrary
editor=u.BlueprintEditorLibrary
manager=u.AssetToolsHelpers.get_asset_tools()
source=root/'SourceArt/Press/Crew'
db=json.loads((source/'shift.json').read_text('utf8'))
folder=tools['ns']
training='/Game/SafeFactory/Press/Training'
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
mesh_api=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press' and not ed.get_game_world()
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
note=tools['note']
def asset(path):return assets.load_asset(path) if assets.does_asset_exist(path) else None
def bp_type(role):
    if role not in ['Service','Signed']:return u.SkeletalMeshActor
    name='BP_Shift'+role
    bp=asset(training+'/'+name)
    if not bp:
        factory=u.BlueprintFactory()
        factory.set_editor_property('parent_class',u.SkeletalMeshActor)
        bp=manager.create_asset(name,training,u.Blueprint,factory)
        editor.compile_blueprint(bp)
        assert assets.save_loaded_asset(bp,False)
    return bp.generated_class()
def add(key,cls,org):
    pos=u.Vector(*org)
    act=actors.get(key)
    if not act:act=ea.spawn_actor_from_class(cls,pos,u.Rotator())
    assert act,key
    act.modify()
    act.set_actor_label(key)
    act.set_folder_path('Press/Shift')
    act.set_actor_location_and_rotation(pos,u.Rotator(),False,True)
    act.set_actor_scale3d(u.Vector(1.,1.,1.))
    act.set_editor_property('tags',[key])
    act.set_actor_hidden_in_game(key=='Shift_Signed')
    act.set_is_temporarily_hidden_in_editor(key=='Shift_Signed')
    return act
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
note('Begin shift',db['version'])
if not assets.does_directory_exist(folder):assets.make_directory(folder)
materials=runpy.run_path(str(root/'Tools/crew_materials.py'))['make'](globals())
if db.get('castRevision'):
    materials.update(runpy.run_path(str(root/'Tools/player_materials.py'))['make'](root,folder,True))
note('surfaces ready')
presets={}
for name,row in db['fixtures'].items():
    m=fetch(source/(row['mesh']+'.fbx'),folder)
    kind=row['collision']
    if kind=='box' and mesh_api.get_simple_collision_count(m)==0:
        assert mesh_api.add_simple_collisions(m,u.ScriptingCollisionShapeType.BOX)>=0
        assets.save_loaded_asset(m,False)
    if kind=='complex':
        bs=m.get_editor_property('body_setup')
        bs.modify();bs.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assets.save_loaded_asset(m,False)
    slots=[str(e.get_editor_property('material_slot_name')) for e in m.get_editor_property('static_materials')]
    assert set(slots).issubset(materials),(name,slots)
    presets[name]=m,slots
    note('station',name,slots)
rigs={}
for role,row in db['roles'].items():
    m,clip=tools['take'](row['mesh'],db['fps'])
    assert abs(clip.get_play_length()-db['period_s'])<.05,(role,clip.get_play_length())
    cls=bp_type(role)
    rigs[role]=cls,m,clip
    slots=[str(e.get_editor_property('material_slot_name')) for e in m.get_editor_property('materials')]
    assert set(slots).issubset(materials),(role,slots)
    note('rig',role,slots)
# All animations and the actors controlling the maintenance display are available.
for name,(m,slots) in presets.items():
    row=db['fixtures'][name]
    actor=add('Station_'+name,u.StaticMeshActor,row['origin'])
    comp=actor.get_component_by_class(u.StaticMeshComponent);comp.modify()
    comp.set_editor_property('override_materials',[])
    comp.set_static_mesh(m)
    for i,k in enumerate(slots):comp.set_material(i,materials[k])
    comp.set_cast_shadow(False)
    comp.set_collision_profile_name('NoCollision' if row['collision']=='none' else 'BlockAll')
    center,extent=actor.get_actor_bounds(False)
    for value,expected in zip([center-extent,center+extent],row['bounds']):
        assert (value-u.Vector(*expected)).length()<.24,(name,value,expected)
    note('placed station',name)
for role,(cls,m,clip) in rigs.items():
    row=db['roles'][role]
    actor=add('Shift_'+role,cls,row['origin'])
    c=actor.get_component_by_class(u.SkeletalMeshComponent)
    c.modify()
    c.set_editor_property('override_materials',[])
    if c.get_skeletal_mesh_asset() and c.get_skeletal_mesh_asset()!=m:
        c.set_physics_asset(None,True)
    tools['dress'](c,m,clip)
    c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    c.set_editor_property('bounds_scale',{'Runner':28.,'Dispatch':34.,'Trace':1.22,'Press':5.2,'First':5.2,'Packing':5.6,'Quality':2.5,'Line':5.5}.get(role,1.25))
    physics=asset(folder+'/PH_'+m.get_name()[3:])
    if physics:
        bind_worker(c,physics,role)
    slots=list(map(str,c.get_material_slot_names()))
    assert set(slots).issubset(materials),slots
    for i,k in enumerate(slots):c.set_material(i,materials[k])
    assert c.get_editor_property('animation_data').get_editor_property('anim_to_play')==clip
    assert c.get_num_bones()>=(7 if role=='Hydro' else 14),(role,c.get_num_bones())
    note(role,c.get_num_bones(),c.get_editor_property('animation_data').export_text())
note('writing state controller')
runpy.run_path(str(root/'Tools/training_press.py'))
assert ls.save_current_level()
runpy.run_path(str(root/'Tools/check_press.py'))
note('shift saved',db['version'])
