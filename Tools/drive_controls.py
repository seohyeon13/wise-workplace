"""Compile and read back the shift HUD against a private unreferenced asset."""
from pathlib import Path
import runpy,unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
runpy.run_path(str(root/'Tools/training_press.py'),init_globals={'probe_only':True})
