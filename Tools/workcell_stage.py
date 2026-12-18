"""Refresh the readouts on an existing operator and check the map on disk."""
from pathlib import Path
import runpy,json,unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
data=root/'SourceArt/Press/Crew'
db=json.loads((data/'shift.json').read_text('utf8'))
mesh=actors['Shift_Press'].get_component_by_class(u.SkeletalMeshComponent).get_skeletal_mesh_asset()
cells=json.loads((data/'workcells.json').read_text('utf8'))
materials=runpy.run_path(str(root/'Tools/shift_materials.py'))
if 'collector' in db:materials['collector'](root,runpy.run_path(str(root/'Tools/crew_fbx.py'))['ns'],db)
if mesh.get_name()!=db['roles']['Press']['mesh'] or not materials['prepared'](root,db,cells):
    folder=runpy.run_path(str(root/'Tools/crew_fbx.py'))['ns']
    runpy.run_path(str(root/'Tools/press_finish.py'))['apply'](actors,prepare=True,install=False)
    _,_,screens=materials['library'](root,folder,db,cells,True)
    if mesh.get_name()==db['roles']['Press']['mesh']:
        runpy.run_path(str(root/'Tools/press_counts.py'))['fit'](actors,screens)
        assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
else:
    runpy.run_path(str(root/'Tools/training_press.py'),init_globals={'refresh_operator_hud':True})
    runpy.run_path(str(root/'Tools/player_contacts.py'))
    runpy.run_path(str(root/'Tools/crew_reload.py'))
