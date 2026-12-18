"""Compile the map overlay against a probe before touching the player HUD."""
from pathlib import Path
import unreal as u,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
command=root/'Tools/training_press.py'
assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
for probe in (True,False):
    runpy.run_path(str(command),init_globals=dict(probe_only=probe,refresh_campus=True,refresh_operator_hud=True))
