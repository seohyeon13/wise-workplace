"""Import the player's non-spatial boot cues and rebuild just the campus pawn in UE."""
import runpy
from pathlib import Path

import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder = '/Game/SafeFactory/Press/Audio'
names = [f'SW_OperatorBoot{i}' for i in range(9)]
tasks = []
for name in names:
    source = root/'SourceArt/Press/Audio'/(name+'.wav')
    assert source.is_file(), source
    task = u.AssetImportTask()
    task.set_editor_property('filename', str(source))
    task.set_editor_property('destination_path', folder)
    task.set_editor_property('destination_name', name)
    task.set_editor_property('automated', True)
    task.set_editor_property('replace_existing', True)
    task.set_editor_property('save', True)
    tasks.append(task)

u.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for name, task in zip(names, tasks):
    assert task.get_editor_property('imported_object_paths'), name
    wave = u.EditorAssetLibrary.load_asset(folder+'/'+name)
    assert isinstance(wave, u.SoundWave), name
    assert not wave.get_editor_property('looping'), name
    assert .30 < wave.get_editor_property('duration') < .38, name

env = runpy.run_path(str(root/'Tools/campus_access.py'), run_name='campus_access_library')
env['mod']('campus_player')['apply'](env)
u.log('OPERATOR_AUDIO_READY')
