"""Apply and verify the truck's sound cues without touching the original shift."""
from pathlib import Path
import unreal as u,json,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
db=json.loads((root/'SourceArt/Press/Crew/dock.json').read_text('utf8'))
file=root/'SourceArt/Press/Audio'/('Dock'+db['sound']+'.json')
cfg=dict(version=db['sound'],roles={'Dock':db['truck']})
events=json.loads(file.read_text('utf8'))
for event in events['tracks']['Dock']:
    assert event['bone'] in db['truck']['bones'],event
runpy.run_path(str(root/'Tools/sound_install.py'),init_globals={
    'audio_config':cfg,'audio_spec':events,'audio_tag':'dock'})
