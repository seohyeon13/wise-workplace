"""Install the linked crew, rebind the carried parts, sound and collision.

The level, places, puzzle graph, animated machinery and player remain intact.
A plain import can be resumed safely before any changes to level actors.
"""
import unreal as u
from pathlib import Path
import json,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
data=root/'SourceArt/Press/Crew'
db=json.loads((data/'shift.json').read_text('utf8'))
assets=u.EditorAssetLibrary
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
assert not ed.get_game_world()
main='/Game/SafeFactory/Press/L_Press'
if ed.get_editor_world().get_path_name()!=main+'.L_Press':lv.load_level(main)
assert ed.get_editor_world().get_path_name()==main+'.L_Press'
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
equipment_only=globals().get('equipment_only',False)
log=root/'Saved'/('equipment-install.log' if equipment_only else 'cast-install.log')
log.write_text(db['castRevision']+'\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
tools=runpy.run_path(str(root/'Tools/crew_fbx.py'))
folder=tools['ns']
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
workcells=json.loads((data/'workcells.json').read_text('utf8'))
surfaces=runpy.run_path(str(root/'Tools/shift_materials.py'))
library=surfaces['library']
headless='-nullrhi' in u.SystemLibrary.get_command_line().lower()
# Equipment-only updates can reuse the saved material manifest. Never
# reimport the crew to change only the feed, housings or handheld tools.
outfits,prints,screens=library(root,folder,db,workcells,not headless and not equipment_only)
receiver=surfaces['collector'](root,folder,db)
equipment={'Feed','Trace'}
if receiver:equipment.add('Hydro')
def material(slot,worker,group):
    if receiver and group in ('Hydro','Collector') and slot=='SFTrace':return receiver
    if worker and slot in prints:return prints[slot]
    if slot in screens:return screens[slot]
    if slot in outfits:return outfits[slot]
    m=assets.load_asset(folder+'/M_'+slot+db['version'])
    assert m,slot
    return m
queue={}
for role,row in db['roles'].items():
    if equipment_only and role not in equipment:continue
    if 'style' not in row and role not in equipment:continue
    name=row['mesh']
    note('import',role,name)
    mesh,clip=tools['take'](name,db['fps'])
    assert abs(clip.get_play_length()-db['period_s'])<.01,role
    a=actors['Shift_'+role]
    assert (a.get_actor_location()-u.Vector(*row['origin'])).length()<.02
    slots=list(mesh.get_editor_property('materials'))
    tags=[str(slot.get_editor_property('material_slot_name')) for slot in slots]
    assert set(tags)==set(row['slots']),(role,tags,row['slots'])
    use_new='style' in row or role=='Trace'
    if any(slot.get_editor_property('material_interface')!=material(label,use_new,role) for slot,label in zip(slots,tags)):
        mesh.modify()
        for slot,label in zip(slots,tags):slot.set_editor_property('material_interface',material(label,use_new,role))
        mesh.set_editor_property('materials',slots)
        assert assets.save_loaded_asset(mesh,False)
    queue[role]=(a,mesh,clip)
    note('ready',name,tags,clip.get_play_length())
assert len(queue)==len(equipment)+(0 if equipment_only else sum(1 for row in db["roles"].values() if "style" in row))
# Prepare local workcell mesh replacements before mutating any level actors.
prepared={}
for name,row in workcells['meshes'].items():
    if equipment_only and name not in ('Crown','Fixture'):continue
    sm=fetch(data.parent/'Flow'/(row['mesh']+'.fbx'),'/Game/SafeFactory/Press/Flow')
    a=actors['Flow_'+name]
    c=a.get_component_by_class(u.StaticMeshComponent)
    old=dict(zip(map(str,c.get_material_slot_names()),c.get_materials()))
    assert set(old)==set(row['slots']),(old,row)
    assert sm.get_name()==row['mesh']
    prepared[name]=(a,c,sm,old)
fixtures=[] if equipment_only else ['Gauge','Jig','ReadQC']
if receiver:fixtures.append('Collector')
for name in fixtures:
    row=db['fixtures'][name]
    assert row['collision'] in ('none','complex')
    sm=fetch(data/(row['mesh']+'.fbx'),folder)
    label='Station_'+name
    a=actors.get(label)
    if a is None:
        a=ea.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*row['origin']),u.Rotator())
        a.set_actor_label(label)
        a.set_folder_path('Press/Shift')
        actors[label]=a
    a.modify()
    a.set_editor_property('tags',[label])
    a.set_actor_location_and_rotation(u.Vector(*row['origin']),u.Rotator(),False,True)
    c=a.get_component_by_class(u.StaticMeshComponent)
    c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(sm)
    for i,k in enumerate(c.get_material_slot_names()):c.set_material(i,material(str(k),True,name))
    if row['collision']=='complex':
        body=sm.get_editor_property('body_setup')
        if body.get_editor_property('collision_trace_flag')!=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
            sm.modify()
            body.modify()
            body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
            assert assets.save_loaded_asset(sm,False)
        c.set_collision_profile_name('BlockAll')
        c.set_editor_property('can_character_step_up_on',u.CanBeCharacterBase.ECB_NO)
    else:c.set_collision_profile_name('NoCollision')
    c.set_cast_shadow(False)
    note('fixture',label,sm.get_name(),list(map(str,c.get_material_slot_names())))
for name,(a,c,sm,old) in prepared.items():
    a.modify();c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(sm)
    if name in ('Metrology','Crown','Fixture') and not u.get_editor_subsystem(u.StaticMeshEditorSubsystem).get_simple_collision_count(sm):
        assert u.get_editor_subsystem(u.StaticMeshEditorSubsystem).add_simple_collisions(sm,u.ScriptingCollisionShapeType.BOX)>=0
        assert assets.save_loaded_asset(sm,False)
    if name=='Strip':
        a.set_editor_property('tags',list(dict.fromkeys([*map(str,a.get_editor_property('tags')),'Station_ReadBand'])))
        old['FlowIron']=screens['MillBand']
        c.set_editor_property('bounds_scale',1.92)
    for i,k in enumerate(c.get_material_slot_names()):c.set_material(i,old[str(k)])
    note('cell',name,sm.get_name())

runpy.run_path(str(root/'Tools/sound_install.py'),init_globals={'existing_sounds':True,'new_clips':set(queue)})
note('sound')
finish=runpy.run_path(str(root/'Tools/press_finish.py'))
note('finish',finish['apply'](actors,prepare=not (equipment_only or headless)))
runpy.run_path(str(root/'Tools/press_counts.py'))['fit'](actors,screens)
for role,(a,m,clip) in queue.items():
    c=a.get_component_by_class(u.SkeletalMeshComponent)
    a.modify()
    c.modify()
    c.set_editor_property('override_materials',[])
    c.set_physics_asset(None,True)
    tools['dress'](c,m,clip)
    c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    c.set_editor_property('enable_update_rate_optimizations',False)
    for i,k in enumerate(c.get_material_slot_names()):c.set_material(i,material(str(k),'style' in db['roles'][role] or role=='Trace',role))
    if role=='Trace':c.set_editor_property('bounds_scale',1.23)
    if role=='Hydro':c.set_editor_property('bounds_scale',1.55)
    assert c.get_editor_property('animation_data').get_editor_property('anim_to_play')==clip
    if 'style' in db['roles'][role]:assert c.get_num_bones()>=49
    note('installed',role,c.get_num_bones())
# Save the map after fitting collision shapes to the new skin. The posture in
# the editor can be paused without affecting the stored, looping game takes.
if equipment_only:
    assert lv.save_current_level()
else:
    runpy.run_path(str(root/'Tools/shift_scene.py'),init_globals={'lod_mode':'workers'})
    note('LODs ready')
runpy.run_path(str(root/'Tools/check_press.py'))
note('PASSED')
