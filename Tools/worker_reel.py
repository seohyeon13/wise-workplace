"""Record the cast in the playable level with the normal game materials and animations."""
import runpy,unreal as u
from pathlib import Path
scripts=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))/'Tools'
cuts=runpy.run_path(str(scripts/'worker_cuts.py'))['cuts']
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
if world:
    # When the same recording is already running, report progress. Starting
    # a second click handler here would overwrite the active take's log.
    import time,json
    saved=scripts.parent/'Saved'
    log=saved/'worker-reel.log'
    rows=log.read_text('utf8').splitlines()
    folder=Path(rows[0])
    assert folder.parent==saved/'WorkerReel' and time.time()-log.stat().st_mtime<120.
    assert not any(k.startswith(('PASSED','Traceback')) for k in rows[-5:])
    frame=int(next(s for s in reversed(rows) if s.startswith('frame ')).split()[1])
    current=next(s for s in reversed(rows) if s.startswith('scene ')).split()[1]
    if frame>0:
        with (folder/f'{frame-1:04d}.png').open('rb') as png:
            png.seek(-8,2)
            assert png.read(4)==b'IEND'
    report=dict(take=folder.name,lastFrame=frame,total=sum(s[2] for s in cuts),
                current=current,gameSeconds=round(u.GameplayStatics.get_time_seconds(world),4))
    (folder/'progress.json').write_text(json.dumps(report,indent=1),'utf8')
else:
    runpy.run_path(str(scripts/'player_reel.py'),init_globals={'worker_cuts':cuts})
