"""Refresh moving shop equipment without regenerating character LODs."""
from pathlib import Path
import json,runpy,unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
data=root/'SourceArt/Press/Crew'
cfg=json.loads((data/'shift.json').read_text('utf8'))
world=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not world.get_game_world()
assert world.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
by_name={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
for role,row in cfg['roles'].items():
    if role not in ('Feed','Trace') and not (role=='Hydro' and 'collector' in cfg):
        comp=by_name['Shift_'+role].get_component_by_class(u.SkeletalMeshComponent)
        assert comp.get_skeletal_mesh_asset().get_name()==row['mesh']
cells=json.loads((data/'workcells.json').read_text('utf8'))
if not runpy.run_path(str(root/'Tools/shift_materials.py'))['prepared'](root,cfg,cells):
    runpy.run_path(str(root/'Tools/workcell_stage.py'))
runpy.run_path(str(root/'Tools/shift_install.py'),init_globals={'equipment_only':True})
runpy.run_path(str(root/'Tools/crew_reload.py'))
