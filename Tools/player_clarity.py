"""Compare motion trails on the same gameplay path at 24 Hz."""
from pathlib import Path
import time,traceback,unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder=root/'Saved/Clarity'/time.strftime('%Y%m%d-%H%M%S')
folder.mkdir(parents=True)
log=root/'Saved/operator-clarity.log'
log.write_text(folder.as_posix()+'\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
gs=u.GameplayStatics
sys=u.SystemLibrary
original={}
def record():
    for _ in range(18):yield
    world=ed.get_game_world()
    player=gs.get_player_pawn(world,0)
    pc=gs.get_player_controller(world,0)
    crew=[a.get_component_by_class(u.SkeletalMeshComponent)
          for a in gs.get_all_actors_of_class(world,u.SkeletalMeshActor) if a.get_actor_label().startswith('Shift_')]
    def run(s):sys.execute_console_command(world,s,pc)
    for s in ('DisableAllScreenMessages','r.AntiAliasingMethod 2','r.TemporalAA.Quality 2',
              'r.Tonemapper.Sharpen 0.38','t.OverrideFPS 24','t.MaxFPS 30','Input.+key H'):run(s)
    yield
    run('Input.-key H')
    blur='r.MotionBlurQuality'
    weight='r.TemporalAACurrentFrameWeight'
    radius='r.TemporalAAFilterSize'
    focus='r.DepthOfFieldQuality'
    method='r.AntiAliasingMethod'
    for k in (blur,focus,method):original[k]=sys.get_console_variable_int_value(k)
    for k in (weight,radius):original[k]=sys.get_console_variable_float_value(k)
    note('inherited',original)
    frames=[]
    configs=[('base',{blur:4,weight:.04,radius:1.}),('clean',{blur:0,weight:.04,radius:1.}),
             ('edge',{blur:0,weight:.15,radius:.88}),('focus',{blur:0,focus:0,weight:.15,radius:.88}),
             ('fine',{blur:0,weight:.23,radius:.80}),('fx',{blur:0,focus:0,method:1})]
    for tag,options in configs:
        for k,v in {**original,**options}.items():run(k+' '+str(v))
        for c in crew:
            c.set_play_rate(0.)
            c.set_position(1.78,False)
        player.character_movement.stop_movement_immediately()
        player.set_actor_location(u.Vector(-328,998,90.15),False,True)
        player.set_actor_rotation(u.Rotator(yaw=-90),True)
        pc.set_control_rotation(u.Rotator(yaw=-90,pitch=-11.))
        for j in range(19):yield
        for c in crew:c.set_play_rate(1.)
        run('Input.+key W')
        run('Input.+key LeftShift')
        for j in range(49):
            if j in (10,17,23,24,25,36,44):
                out=folder/(tag+'_'+str(j)+'.png')
                run(f'Shot filename={out.as_posix()} -nosuffix')
                frames.append(out)
                note(tag,j,round(player.get_actor_location().y,2),round(player.get_editor_property('StepPhase'),3))
            yield
        run('Input.-key LeftShift')
        run('Input.-key W')
        for _ in range(14):yield
    assert all(p.stat().st_size>30000 for p in frames)
    note('PASSED')
previous=None
def tick(dt):
    global previous
    try:
        w=ed.get_game_world()
        if not w:return
        stamp=gs.get_time_seconds(w)
        if stamp==previous:return
        previous=stamp
        next(seq)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    w=ed.get_game_world()
    for k,v in {**original,'t.MaxFPS':16,'t.OverrideFPS':0}.items():
        sys.execute_console_command(w,k+' '+str(v),gs.get_player_controller(w,0))
    levels.editor_request_end_play()
assert not ed.get_game_world()
seq=record()
levels.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)

