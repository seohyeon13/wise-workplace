"""Fit the stationary shop fittings to the revised, collision-equivalent catalog."""
import unreal as u,json,runpy
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'SourceArt/Press'
base='/Game/SafeFactory/Press/'
def read(q):return json.loads((art/q).read_text('utf8'))
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert ed.get_editor_world().get_path_name()==base+'L_Press.L_Press' and not ed.get_game_world()
refresh=root/'Saved/refresh-readout.txt'
if refresh.is_file() and refresh.read_text('ascii').strip()=='SFRead':
    runpy.run_path(str(root/'Tools/material_probe.py'))
    refresh.unlink()
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
ms=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assets=u.EditorAssetLibrary
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
lookup={a.get_actor_label():a for a in actors.get_all_level_actors()}
services=read('Flow/revisions.json')
models=read('Catalog/models.json')
new=read('Catalog/workbench-D.json')
bench='SM_workbench_26'
assert new['bounds']==models[bench]['bounds']
def slots(m):
    return [str(s.get_editor_property('material_slot_name')) for s in m.get_editor_property('static_materials')]
work=[]
for key,folder,name,prior in [
    ('Factory_Overhead','Flow','SM_ServiceFlowD','SM_ServiceFlow'),
    *[('Prop_%03d_'%i+bench,'Catalog',new['name'],'SM_Photo_workbench_26') for i in (39,42,45)]]:
    a=lookup[key]
    c=a.get_component_by_class(u.StaticMeshComponent)
    old=c.static_mesh
    assert old.get_name() in (prior,name),(prior,old)
    palette=dict(zip(slots(old),c.get_materials()))
    model=fetch(art/folder/(name+'.fbx'),base+folder)
    assert model and model.get_name()==name
    tags=slots(model)
    assert set(tags)<=set(palette),(tags,list(palette))
    colors=[palette[tag] for tag in tags]
    assert all(colors)
    if folder=='Catalog' and not ms.get_simple_collision_count(model):
        assert ms.add_simple_collisions(model,u.ScriptingCollisionShapeType.BOX)>=0
        assert assets.save_loaded_asset(model,False)
    assert ms.get_simple_collision_count(old)==ms.get_simple_collision_count(model)
    work.append((a,c,model,colors,a.get_actor_bounds(False)))
for a,c,model,colors,(pos,half) in work:
    a.modify();c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(model)
    for i,color in enumerate(colors):c.set_material(i,color)
    p,h=a.get_actor_bounds(False)
    assert (p-pos).length()+(h-half).length()<.125,(a.get_actor_label(),pos,half,p,h)
    assert list(c.get_materials())==colors
models[bench]=new
services['SM_ServiceFlow']='SM_ServiceFlowD'
for file,obj in [('Flow/revisions.json',services),('Catalog/models.json',models)]:
    (art/file).write_text(json.dumps(obj,ensure_ascii=False,indent=1),'utf8')
assert level.save_current_level()
runpy.run_path(str(root/'Tools/check_press.py'))

