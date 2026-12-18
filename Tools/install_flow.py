"""Install the authored layout on L_Press. Existing gameplay and source actors keep their identities."""
from pathlib import Path
import json,runpy,unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'SourceArt/Press/Flow'
base='/Game/SafeFactory/Press/'
folder=base+'Flow'
ss=base+'Surfaces'
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=ed.get_editor_world()
assert world.get_path_name()==base+'L_Press.L_Press'
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
assets=u.EditorAssetLibrary
mesh_api=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
def asset(path):return assets.load_asset(path) if assets.does_asset_exist(path) else None
def load(name):return json.loads((art/(name+'.json')).read_text('utf8'))
site=load('site')
models=load('models')
charted=load('atlas')['machines']
replacements=load('revisions') if (art/'revisions.json').is_file() else {}
def name_for(n):return replacements.get(n,n)
log=root/'Saved/flow-install.txt'
def note(s):
    with log.open('a',encoding='utf8') as f:f.write(s+'\n')
note('begin layout')
mats=runpy.run_path(str(root/'Tools/flow_materials.py'))['install'](globals())
note('materials')
def meshpair(name,collision='none'):
    n=name_for(name)
    mesh=fetch(art/(n+'.fbx'),folder)
    assert mesh,n
    if collision=='box' and mesh_api.get_simple_collision_count(mesh)==0:
        assert mesh_api.add_simple_collisions(mesh,u.ScriptingCollisionShapeType.BOX)>=0
        assets.save_loaded_asset(mesh,False)
    if collision=='complex':
        setup=mesh.get_editor_property('body_setup')
        setup.modify()
        setup.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        assets.save_loaded_asset(mesh,False)
    skins=[]
    for item in mesh.get_editor_property('static_materials'):
        k=str(item.get_editor_property('material_slot_name'))
        if k=='Print':m=asset(ss+'/MI_Mill_Print_Type')
        elif k.startswith('Trim'):m=asset(ss+'/MI_Shop_'+k[4:])
        elif k.startswith('Line_'):m=mats[k[5:]]
        else:m=mats.get(k[4:])
        assert m,(n,k)
        skins.append(m)
    note(n+' '+str(len(skins)))
    return mesh,skins
# Asset preparation completes before any change is made to the live map.
jobs={k:meshpair(row['mesh'],row['physics']) for k,row in models.items()}
for k,row in models.items():
    assert len(jobs[k][1])==row['sections'],k
    if hasattr(jobs[k][0],'get_num_uv_channels'):assert jobs[k][0].get_num_uv_channels()>=(5 if k in charted else 4),k
    if k in charted:assert jobs[k][1][0].get_name()=='MI_Process_Iron',k
original={'Factory_Overhead':meshpair('SM_ServiceFlow'),'Printed_Plates':meshpair('SM_CellLabels'),'Markings_Lines':meshpair('SM_FlowMark')}
def apply(actor,pair,collision):
    mesh,skins=pair
    actor.modify()
    c=actor.get_component_by_class(u.StaticMeshComponent)
    c.modify();c.set_editor_property('override_materials',[])
    c.set_static_mesh(mesh)
    for i,m in enumerate(skins):c.set_material(i,m)
    assert len(skins)==len(c.get_materials())
    c.set_collision_profile_name('NoCollision' if collision=='none' else 'BlockAll')
    return c
def move(a,p,yaw,sc=(1,1,1)):
    a.modify()
    a.set_actor_location_and_rotation(u.Vector(*p),u.Rotator(yaw=yaw),False,True)
    a.set_actor_scale3d(u.Vector(*sc))
    delta=a.get_actor_location()-u.Vector(*p)
    assert delta.length()<.05,a.get_actor_label()
for row in site['actors']:
    k=row['key'];label=k+'_'+row['asset'];a=actors[label]
    move(a,row['xyz'],row['yaw'],row.get('scale',(1,1,1)))
    c=a.get_component_by_class(u.StaticMeshComponent)
    if k in ['Prop_022','Prop_027','Prop_030','Factory']:
        c.modify()
        for i,s in enumerate(c.get_material_slot_names()):
            s=str(s)
            if s=='TrimEnamel' or s.endswith('_press_green'):
                c.set_material(i,mats['Chalk'])
            if s=='TrimDeep' or s.endswith('_press_green_dark'):
                c.set_material(i,mats['Apron'])
            if s.endswith('epoxy_green'):c.set_material(i,mats['Slab'])
            if s.endswith('window_glass'):c.set_material(i,mats['Glass'])
for k,pair in original.items():apply(actors[k],pair,'none')
for k,row in models.items():
    label='Flow_'+k
    a=actors.get(label) or ea.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*row['pos']))
    a.set_actor_label(label)
    a.set_folder_path('Press/Process/'+row['zone'])
    move(a,row['pos'],0)
    c=apply(a,jobs[k],row['physics'])
    # Small pieces stay bundled per machine. No per-bolt light or tick overhead.
    c.set_cast_shadow(False)
    actors[label]=a
# Preserve the old observation camera for documentation. Begin actual play at eye level.
player,=[a for a in ea.get_all_level_actors() if isinstance(a,u.PlayerStart)]
loc=u.Vector(*site['entry'])
look=u.MathLibrary.find_look_at_rotation(loc,u.Vector(*site['look']))
player.modify()
spawn=u.Vector(*load('walk')['spawn']) if (art/'walk.json').is_file() else loc
player.set_actor_location_and_rotation(spawn,look,False,True)
u.get_editor_subsystem(u.UnrealEditorSubsystem).set_level_viewport_camera_info(loc,look)
lights=load('lighting')
for i,amount in enumerate(lights['intensity']):
    bulb=actors['Ceiling_%02d'%i].get_component_by_class(u.PointLightComponent)
    bulb.modify()
    bulb.set_intensity(amount)
    bulb.set_attenuation_radius(lights['radius'][i])
    bulb.set_light_color(u.LinearColor(*lights['tints'][lights['circuits'][i]],1.))
    bulb.set_editor_property('source_radius',27.)
    bulb.set_cast_shadows(False)
sky=actors['InteriorFill'].get_component_by_class(u.SkyLightComponent)
sky.modify();sky.set_intensity(lights['fill'])
vol=actors['PressExposure']
vol.modify();cfg=vol.get_editor_property('settings')
for k,v in lights['post'].items():
    cfg.set_editor_property('override_'+k,True);cfg.set_editor_property(k,float(v))
vol.set_editor_property('settings',cfg)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
note('saved layout')

