"""Single-take walk from the real spawn to the rail. Only W, Shift, V,
mouse look, camera zoom and HUD toggle are applied to the normal player.
No actor transforms, clock seeks or edits to the active map.
"""
from pathlib import Path
import unreal as u, json, math, time, traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
out=root/'Saved'/'GalleryWalk'/time.strftime('%Y%m%d-%H%M%S')
out.mkdir(parents=True)
log=root/'Saved/dock-play.log'
log.write_text(out.as_posix()+'\n','utf8')
def note(*msg):
    with log.open('a',encoding='utf8') as f:print(*msg,file=f)
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
def vec(p):return [round(x,4) for x in (p.x,p.y,p.z)]
frames=[]
def demo():
    for _ in range(18):yield
    world=ed.get_game_world()
    pc=gs.get_player_controller(world,0)
    player=gs.get_player_pawn(world,0)
    cam=gs.get_player_camera_manager(world,0)
    def command(txt):u.SystemLibrary.execute_console_command(world,txt,pc)
    def down(k):command('Input.+key '+k)
    def up(k):command('Input.-key '+k)
    def look(yaw,pitch):pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
    members={a.get_actor_label():a.get_component_by_class(u.SkeletalMeshComponent)
             for a in gs.get_all_actors_of_class(world,u.SkeletalMeshActor) if a.get_actor_label().startswith('Dock_')}
    truck=members['Dock_Forklift']
    rider=members['Dock_FL01']
    for cmd in ('DisableAllScreenMessages','r.AntiAliasingMethod 2','r.TemporalAA.Quality 2',
                'r.TemporalAACurrentFrameWeight 0.15','r.TemporalAAFilterSize 0.88',
                'r.MotionBlurQuality 0','r.Tonemapper.Sharpen 0.38','t.MaxFPS 30','t.OverrideFPS 30'):
        command(cmd)
    look(-90.,-8.)
    down('H')
    yield
    up('H')
    for _ in range(11):yield
    assert not player.get_editor_property('FirstPerson')
    assert abs(player.get_actor_location().y-998.)<2.
    def capture(name):
        frame=len(frames)
        p=player.get_actor_location()
        at=cam.get_camera_location()
        rot=cam.get_camera_rotation()
        row=dict(i=frame,part=name,t=round(gs.get_time_seconds(world),5),position=vec(p),eye=vec(at),
                view=bool(player.get_editor_property('FirstPerson')),angle=[round(rot.yaw,3),round(rot.pitch,3)],
                fov=round(cam.get_fov_angle(),3),speed=round(player.get_velocity().length(),2),
                truck=round(truck.get_position(),5),driver=round(rider.get_position(),5),
                vehicle=vec(truck.get_socket_location('truck')))
        if frame%45==0:note(frame,row['t'],name,row['position'],row['angle'],row['truck'])
        frames.append(row)
        command(f'Shot filename={out.as_posix()}/{frame:04d}.png -nosuffix')
    def hold(name,n):
        for _ in range(n):
            capture(name)
            yield
    def turn(name,angle,pitch,n):
        r=pc.get_control_rotation()
        initial=((r.yaw+180.)%360.-180.,(r.pitch+180.)%360.-180.)
        for i in range(n):
            t=(i+1.)/n
            t=t*t*(3.-2.*t)
            look(initial[0]+(angle-initial[0])*t,initial[1]+(pitch-initial[1])*t)
            capture(name)
            yield
        yield from hold(name,4)
    def move(name,x,y,sprint=False):
        p=player.get_actor_location()
        yaw=math.degrees(math.atan2(y-p.y,x-p.x))
        look(yaw,-5. if player.get_editor_property('FirstPerson') else -8.)
        if sprint:down('LeftShift')
        down('W')
        for i in range(325):
            capture(name)
            yield
            p=player.get_actor_location()
            if math.hypot(p.x-x,p.y-y)<(44. if sprint else 18.):break
        up('W')
        if sprint:up('LeftShift')
        yield from hold(name,8)
        p=player.get_actor_location()
        assert math.hypot(p.x-x,p.y-y)<47.,(p,x,y)
    yield from hold('start',23)
    yield from move('aisle',-329.,-1260.,True)
    yield from turn('right',0.,-8.,31)
    yield from move('cross',300.,-1260.)
    yield from turn('door',-90.,-5.,30)
    down('V')
    yield from hold('view',2)
    up('V')
    yield from hold('view',10)
    assert player.get_editor_property('FirstPerson')
    yield from move('enter',300.,-2203.)
    p=player.get_actor_location()
    assert -2225.<p.y<-2160.
    note('at gallery',vec(p),truck.get_position())
    # Follow the moving load by eye using the camera controls. Apply a
    # short rate limit on the initial pan to keep the motion comfortable.
    yaw,pitch=-90.,-5.
    until=min(38.6,truck.get_position()+13.0)
    for i in range(430):
        if i==24:down('RightMouseButton')
        a=truck.get_socket_location('truck')
        b=truck.get_socket_location('cargo1')
        f=min(1.,max(0.,(truck.get_position()-28.)/5.))
        target=u.Vector(a.x+(b.x-a.x)*(.18+.36*f),a.y+(b.y-a.y)*(.18+.36*f),94.-12.*f)
        desired=u.MathLibrary.find_look_at_rotation(cam.get_camera_location(),target)
        yaw+=min(1.7,max(-1.7,((desired.yaw-yaw+180.)%360.-180.)*.22))
        pitch+=min(.5,max(-.5,((desired.pitch-pitch+180.)%360.-180.)*.21))
        look(yaw,pitch)
        capture('watch')
        yield
        if truck.get_position()>until:break
    up('RightMouseButton')
    yield from hold('out',24)
    for _ in range(9):yield
    (out/'trace.json').write_text(json.dumps(frames,indent=1),'utf8')
    for i,row in enumerate(frames):
        with (out/f'{i:04d}.png').open('rb') as file:
            file.seek(-8,2)
            assert file.read(4)==b'IEND',i
        assert abs(row['driver']-row['truck'])<.001
        if i:
            prior=frames[i-1]
            assert .032<row['t']-prior['t']<.035
            assert .032<row['truck']-prior['truck']<.035
            assert math.dist(row['position'],prior['position'])<12.
    assert min(s['fov'] for s in frames if s['part']=='watch') < frames[-1]['fov']-10.
    note('PASSED',len(frames))
def finish(dt):
    if ed.get_game_world():return
    u.unregister_slate_post_tick_callback(close)
    note('closed')
previous=None
def tick(dt):
    global previous,close
    w=ed.get_game_world()
    if not w or previous==gs.get_time_seconds(w):return
    previous=gs.get_time_seconds(w)
    try:
        next(job)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    for cmd in ('Input.-key W','Input.-key V','Input.-key LeftShift','Input.-key RightMouseButton','t.OverrideFPS 0','t.MaxFPS 16'):
        u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    ls.editor_request_end_play()
    close=u.register_slate_post_tick_callback(finish)
assert not ed.get_game_world()
job=demo()
ls.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
