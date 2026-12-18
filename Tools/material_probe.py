"""Rebuild a named material in place, preserving animation, LOD and collision data."""
import unreal as u,runpy,json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'SourceArt/Press/Crew'
folder=runpy.run_path(str(root/'Tools/crew_fbx.py'))['ns']
assets=u.EditorAssetLibrary
def asset(path):
    return assets.load_asset(path) if assets.does_asset_exist(path) else None
db=json.loads((source/'shift.json').read_text('utf8'))
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
refresh=('SFRead',)
materials=runpy.run_path(str(root/'Tools/crew_materials.py'))['make'](globals())
for key in refresh:
    m=materials[key]
    assert m.get_name()=='M_'+key+db['version']
    u.log('Shift surface rebuilt '+m.get_name())
