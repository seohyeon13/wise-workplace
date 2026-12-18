"""Rebuild the shift fabric only. All old outfits default to a white helmet."""
from pathlib import Path
import runpy
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder='/Game/SafeFactory/Press/Crew'
assert u.EditorAssetLibrary.does_asset_exist(folder+'/M_ShiftFabric')
out=runpy.run_path(str(root/'Tools/player_materials.py'))['make'](root,folder,shift=True,only=('ShiftFabric',))
assert list(out)==['ShiftFabric']
u.log('SF_LEAD_SHELL '+out['ShiftFabric'].get_path_name())