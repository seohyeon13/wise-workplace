"""Record the live game camera, body, poses and HUD through actual game bindings."""
import unreal as u, json, traceback
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved/operator-views.log'
log.write_text('START\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
folder=root/'Saved/ReviewAttempts'
folder.mkdir(parents=True,exist_ok=True)
prefix='operator'
def demo():
    for _ in range(16):yield
    w=ed.get_game_world()
    pawn=gs.get_player_pawn(w,0)
    pc=gs.get_player_controller(w,0)
    cam=gs.get_player_camera_manager(w,0)
    def run(cmd):u.SystemLibrary.execute_console_command(w,cmd,pc)
    def down(k):run('Input.+key '+k)
    def up(k):run('Input.-key '+k)
    def tap(k):
        down(k)
        yield
        up(k)
        yield
    def look(y,p=-10.):pc.set_control_rotation(u.Rotator(yaw=y,pitch=p))
    def wait(t):
        start=gs.get_time_seconds(w)
        while gs.get_time_seconds(w)-start<t:yield
    def shot(k,after=.6):
        yield from wait(after)
        out=folder/(prefix+'_'+k+'.png')
        previous=out.stat().st_mtime_ns if out.is_file() else None
        run(f'Shot filename={out.as_posix()} -nosuffix')
        note(k,cam.get_camera_location(),cam.get_camera_rotation(),cam.get_fov_angle())
        for _ in range(160):
            yield
            try:
                if out.stat().st_mtime_ns==previous:continue
                with out.open('rb') as f:
                    f.seek(-8,2)
                    if f.read(4)==b'IEND':break
            except OSError:pass
        else:raise AssertionError(out)
        for _ in range(2):yield
    for cmd in ('DisableAllScreenMessages','r.AntiAliasingMethod 2','r.TemporalAA.Quality 2',
                'r.TemporalAACurrentFrameWeight 0.15','r.TemporalAAFilterSize 0.88','r.MotionBlurQuality 0',
                'r.Tonemapper.Sharpen 0.38','t.OverrideFPS 24'):run(cmd)
    yield from shot('entry',1.2)
    yield from tap('H')
    pawn.set_actor_location(u.Vector(-248,1140,90.15),False,True)
    look(61,-10)
    yield from shot('front',1.)
    yield from tap('F')
    yield from shot('wave',.51)
    yield from wait(1.)
    look(83,-7)
    yield from tap('K')
    yield from shot('lime')
    look(-108,-12)
    yield from tap('K')
    yield from shot('blue')
    yield from tap('K')
    pawn.set_actor_location(u.Vector(-328,998,90.15),False,True)
    look(-77,-13)
    yield from tap('C')
    yield from shot('low')
    yield from tap('C')
    look(-90,-11)
    down('W')
    yield from shot('walk',.85)
    down('LeftShift')
    yield from shot('run',.61)
    down('SpaceBar')
    yield from shot('jump',.29)
    up('SpaceBar')
    up('LeftShift')
    up('W')
    yield from wait(.65)
    yield from tap('V')
    yield from shot('first')
    look(-90,-80)
    yield from shot('boots')
    look(-90,-16)
    yield from tap('Q')
    yield from shot('point',.57)
    yield from wait(1.2)
    pawn.set_actor_location(u.Vector(-510,-333,90.15),False,True)
    look(147,-23)
    yield from tap('H')
    yield from shot('panel',.94)
    yield from tap('One')
    yield from shot('use',.45)
    yield from wait(.74)
    yield from tap('Two')
    yield from shot('lock',.62)
    yield from wait(.72)
    yield from tap('V')
    yield from shot('thirdpanel')
    down('RightMouseButton')
    yield from shot('zoom',.54)
    up('RightMouseButton')
    note('PASSED')
last_frame=None
def tick(dt):
    global last_frame
    try:
        world=ed.get_game_world()
        if not world:return
        now=gs.get_time_seconds(world)
        if now==last_frame:return
        last_frame=now
        next(seq)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    w=ed.get_game_world()
    u.SystemLibrary.execute_console_command(w,'t.OverrideFPS 0',gs.get_player_controller(w,0))
    levels.editor_request_end_play()
assert not ed.get_game_world()
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
seq=demo()
levels.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
