"""Observe the entire press and forklift cycle together at the source sampling rate."""
from pathlib import Path
import unreal as u,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
runpy.run_path(str(root/'Tools/drive_probe.py'),init_globals={'dock_sample':True})
