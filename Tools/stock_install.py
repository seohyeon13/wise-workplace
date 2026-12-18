"""Apply the stock models and their baked floor response to the existing level."""
import unreal as u,runpy,json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'SourceArt/Press/Flow'
d=art.parent/'Stock'
steel=json.loads((d/'sets.json').read_text('utf8'))
base='/Game/SafeFactory/Press/'
folder=base+'Flow'
ss=base+'Surfaces'
pack=base+'Stock'
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
assert not ed.get_game_world() and ed.get_editor_world().get_path_name()==base+'L_Press.L_Press'
assets=u.EditorAssetLibrary
meshes=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
def asset(path):return assets.load_asset(path) if assets.does_asset_exist(path) else None
def note(line):
    with (root/'Saved/stock-install.log').open('a',encoding='utf8') as f:f.write(str(line)+'\n')
note('install '+steel['version'])
if not assets.does_directory_exist(pack):assets.make_directory(pack)
mats=runpy.run_path(str(root/'Tools/flow_materials.py'))['install'](globals())
skins={'StockCoat':asset(ss+'/MI_Process_Coat'),'StockInk':mats['Ink']}
ready={}
for key,row in steel['sets'].items():
    m=fetch(d/(row['name']+'.fbx'),pack)
    names=[str(s.get_editor_property('material_slot_name')) for s in m.get_editor_property('static_materials')]
    assert set(names)==set(skins),names
    if meshes.get_simple_collision_count(m)==0:
        assert meshes.add_simple_collisions(m,u.ScriptingCollisionShapeType.BOX)>=0
        assets.save_loaded_asset(m,False)
    target=actors[key]
    assert (target.get_actor_location()-u.Vector(*row['place'])).length()<.05,key
    assert abs(target.get_actor_rotation().yaw-row['yaw'])<.01
    ready[key]=m,[skins[s] for s in names]
    note(key+' prepared')
def component(actor):
    actor.modify();comp=actor.get_component_by_class(u.StaticMeshComponent)
    comp.modify()
    return comp
if steel.get('aisle'):
    aisle=steel['aisle']
    c=component(actors['Flow_Parts'])
    c.set_static_mesh(fetch(art/(aisle['mats']+'.fbx'),folder))
    c.set_material(0,skins['StockCoat'])
    c.set_collision_profile_name('NoCollision')
    fan=actors['Flow_PressFan']
    fan.modify()
    component(fan)
    fan.set_actor_location(u.Vector(*aisle['fan']),False,True)
    assert (fan.get_actor_location()-u.Vector(*aisle['fan'])).length()<.01
    note('aisle clear')
for key,(mesh,materials) in ready.items():
    c=component(actors[key])
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(mesh)
    for i,m in enumerate(materials):c.set_material(i,m)
    c.set_collision_profile_name('BlockAll')
    c.set_cast_shadow(False)
    assert len(c.get_materials())==len(materials)
    note(key+' done')
floor=component(actors['Factory_Hall'])
slots=[str(k) for k in floor.get_material_slot_names()]
index,=[i for i,s in enumerate(slots) if s.endswith('epoxy_green')]
floor.set_material(index,mats['Slab'])
lines=component(actors['Markings_Lines'])
for i,s in enumerate(lines.get_material_slot_names()):
    lines.set_material(i,mats[str(s).rsplit('_',1)[1]])
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
note('saved '+steel['version'])
runpy.run_path(str(root/'Tools/check_press.py'))
note('checked '+steel['version'])
