"""Record the complete FL-01 trip using the playable level and natural clock."""
from pathlib import Path
import json,unreal as u,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
cuts=json.loads((root/'SourceArt/Press/Crew/dock-shots.json').read_text('utf8'))
runpy.run_path(str(root/'Tools/player_reel.py'),init_globals={'worker_cuts':cuts,'dock_only':True})
