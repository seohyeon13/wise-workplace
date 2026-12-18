"""Apply the annex and powered industrial truck to L_Press without rebuilding the line."""
import json,runpy
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'SourceArt'/'Press'/'Crew'
db=json.loads((source/'dock.json').read_text('utf8'))
log=root/'Saved'/'dock-install.log'
log.write_text(db['version']+'\n','utf8')
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
def mod(name):return runpy.run_path(str(root/'Tools'/(name+'.py')))
assets=u.EditorAssetLibrary
def asset(path):return assets.load_asset(path) if assets.does_asset_exist(path) else None
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not ed.get_game_world()
main='/Game/SafeFactory/Press/L_Press'
if ed.get_editor_world().get_path_name()!=main+'.L_Press':lv.load_level(main)
assert ed.get_editor_world().get_path_name()==main+'.L_Press'
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
base='/Game/SafeFactory/Press/'
folder=base+'Crew'
fetch=mod('press_fbx')['import_model']
take=mod('crew_fbx')
def comp(key,T=u.StaticMeshComponent):return actors[key].get_component_by_class(T)
def prior(c):return dict(zip(map(str,c.get_material_slot_names()),c.get_materials()))
def stage(label,T,xyz):
    location=u.Vector(*xyz)
    a=actors.get(label)
    if not a:
        a=ea.spawn_actor_from_class(T,location,u.Rotator())
        a.set_actor_label(label)
        a.set_folder_path('Press/Shipping')
        actors[label]=a
    a.modify()
    a.set_actor_location_and_rotation(location,u.Rotator(),False,True)
    a.set_editor_property('tags',[label])
    return a
donor=prior(comp('Shift_'+db['driver']['driverMaterial'],u.SkeletalMeshComponent))
hall=prior(comp('Factory_Hall'))
note('materials',list(donor),list(hall))
assert all(donor.values()) and all(hall.values())
rev=db['revision']
mats=mod('crew_materials')['make'](dict(source=source,folder=folder,assets=assets,
    fetch=fetch,asset=asset,root=root,kinds=('SFTrace','DockGlow'),
    db=dict(version=rev,atlas=db['atlas'])))
common=dict(SFCloth=asset(folder+'/M_SFClothD'),SFShadow=asset(folder+'/M_SFShadowD'),**mats)
donor['SFTrace']=common['SFTrace']
assert all(common.values())
note('slab')
floor=mod('flow_materials')['install'](dict(root=root,art=source,base=base,folder=folder,
    ss=folder,fetch=fetch,asset=asset,dock=db['floorVersion']))
surfaces=dict(DockGround=floor['Slab'],DockWhite=floor['White'],DockAmber=floor['Amber'])
def imported(tag):
    note('fetch',tag)
    sm=fetch(source/(tag+'.fbx'),folder)
    assert sm.get_name()==tag
    body=sm.get_editor_property('body_setup')
    if body.get_editor_property('collision_trace_flag')!=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        sm.modify()
        body.modify()
        body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assert assets.save_loaded_asset(sm,False)
    return sm
link=imported(db['link'])
building=imported(db['bay']['mesh'])
slab=imported(db['slab']['mesh'])
queue={}
for label,key,materials in (('Dock_Forklift','truck',common),('Dock_FL01','driver',donor)):
    row=db[key]
    note('skeletal',row['mesh'])
    mesh,clip=take['take'](row['mesh'],db['fps'])
    slots=list(mesh.get_editor_property('materials'))
    names=[str(s.get_editor_property('material_slot_name')) for s in slots]
    note('take',clip.get_name(),clip.get_play_length(),names)
    assert abs(clip.get_play_length()-db['period'])<.004
    assert set(row['slots'])==set(names) and all(materials[n] for n in names)
    if any(s.get_editor_property('material_interface')!=materials[n] for s,n in zip(slots,names)):
        mesh.modify()
        for slot,n in zip(slots,names):slot.set_editor_property('material_interface',materials[n])
        mesh.set_editor_property('materials',slots)
        assert assets.save_loaded_asset(mesh,False)
    queue[label]=mesh,clip,materials

def apply(key,sm,materials,walkable):
    a=actors[key]
    a.modify()
    c=comp(key)
    c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(sm)
    slots=list(map(str,c.get_material_slot_names()))
    note('applied',key,slots)
    assert set(slots)==set(materials),(key,slots,list(materials))
    for i,k in enumerate(slots):c.set_material(i,materials[k])
    c.set_cast_shadow(False)
    c.set_collision_profile_name('BlockAll')
    c.set_editor_property('can_character_step_up_on',u.CanBeCharacterBase.ECB_YES if walkable else u.CanBeCharacterBase.ECB_NO)
apply('Factory_Hall',link,hall,True)
stage('Dock_Bay',u.StaticMeshActor,db['origin'])
apply('Dock_Bay',building,common,False)
stage('Dock_Slab',u.StaticMeshActor,db['origin'])
apply('Dock_Slab',slab,surfaces,True)
door=actors['LoadingShutter']
door.modify()
door.set_actor_scale3d(u.Vector(1.,1.,.134))
note('door',door.get_actor_bounds(False))
for label,(mesh,clip,materials) in queue.items():
    a=stage(label,u.SkeletalMeshActor,db['origin'])
    c=comp(label,u.SkeletalMeshComponent)
    c.modify()
    c.set_editor_property('override_materials',[])
    take['dress'](c,mesh,clip)
    c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
    c.set_editor_property('enable_update_rate_optimizations',False)
    c.set_editor_property('bounds_scale',3.01 if label=='Dock_Forklift' else 21.5)
    for i,k in enumerate(c.get_material_slot_names()):c.set_material(i,materials[str(k)])
    assert c.get_editor_property('animation_data').get_editor_property('anim_to_play')==clip
    note(label,mesh.get_name(),c.get_num_bones(),a.get_actor_bounds(False))
for i,xyz in enumerate(db['lights']):
    label='Dock_Light_%02d'%i
    a=stage(label,u.PointLight,xyz)
    lamp=comp(label,u.PointLightComponent)
    lamp.modify()
    lamp.set_mobility(u.ComponentMobility.MOVABLE)
    lamp.set_cast_shadows(False)
    lamp.set_light_color(u.LinearColor(*((.85,.941,1.,1.) if i%3!=1 else (1.,.93,.81,1.))))
    lamp.set_intensity((1890.,1955.,1970.,2030.,1880.,1970.)[i])
    lamp.set_attenuation_radius(913.)
note('lighting ready')
if db.get('sound'):mod('dock_sound')
assert lv.save_current_level()
note('PASSED')
