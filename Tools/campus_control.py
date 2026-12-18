"""PIE checks of the map, live marker and travel controls in the real HUD."""
from pathlib import Path
import unreal as u,json,traceback,math
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
gs=u.GameplayStatics
db=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))
folder=root/'Review'/('Campus-'+db['revision'])
folder.mkdir(exist_ok=True)
test_radar=globals().get('radar_test',False)
log=saved/('campus-map.log' if test_radar else 'campus-control.log')
log.write_text('start\n',encoding='utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
def vec(o):return [round(v,4) for v in (o.x,o.y,o.z)]
def script():
    def wait(n):
        for _ in range(n):yield
    yield from wait(28)
    world=ed.get_game_world()
    pc=gs.get_player_controller(world,0)
    hud=pc.get_hud()
    cam=gs.get_player_camera_manager(world,0)
    pawn=gs.get_player_pawn(world,0)
    def run(cmd):u.SystemLibrary.execute_console_command(world,cmd,pc)
    report={}
    def state(k):return hud.get_editor_property(k)
    def pos():return pawn.get_actor_location()
    def look(y,p=-7.):pc.set_control_rotation(u.Rotator(yaw=y,pitch=p))
    def tap(k,n=8):
        run('Input.+key '+k);yield
        run('Input.-key '+k)
        yield from wait(n)
    def shot(key,n=10):
        yield from wait(n)
        p=pos()
        report[key]=dict(player=vec(p),camera=vec(cam.get_camera_location()),map=state('SiteMap'),
            hud=1-state('Quiet'),first=pawn.get_editor_property('FirstPerson'),
            viewYaw=round(pc.get_control_rotation().yaw,3),bodyYaw=round(pawn.get_actor_rotation().yaw,3),
            door=state('DoorKey'),hint=state('DoorHint'))
        note(key,report[key])
        o=folder/(key+'.png')
        old=o.stat().st_mtime_ns if o.exists() else None
        run('Shot filename='+o.as_posix()+' -nosuffix')
        for _ in range(150):
            yield
            try:
                if o.stat().st_mtime_ns==old:continue
                with o.open('rb') as f:
                    f.seek(-8,2)
                    if f.read(4)==b'IEND':break
            except OSError:pass
        else:raise AssertionError(o)
    run('DisableAllScreenMessages')
    run('t.OverrideFPS 24')
    assert state('SiteInit')==4 and not state('SiteMap')
    material=state('SiteRadar')
    assert material and material.get_editor_property('parent').get_name()=='M_SiteRadarY01'
    if test_radar:
        # Isolate heading from position and pitch at the same point on the shop floor.
        start=pos()
        for k,heading in [('North',-90.),('East',0.),('South',90.),('West',180.),('Tilt',-90.)]:
            look(heading,-47. if k=='Tilt' else -7.)
            yield from shot('radar'+k)
            assert abs((pc.get_control_rotation().yaw-heading+180.)%360.-180.)<.25
            assert (pos()-start).length()<3.
        look(-90.)
        run('Input.+key A')
        yield from shot('radarStrafe',30)
        run('Input.-key A')
        yield from wait(18)
        assert pos().x < start.x-85.,pos()
        # The same runtime material is reused during interaction and travel.
        pawn.character_movement.stop_movement_immediately()
        pawn.set_actor_location_and_rotation(u.Vector(-1055.,1100.,94.),u.Rotator(yaw=180.),False,True)
        look(-180.)
        yield from shot('radarWestDoor')
        assert state('DoorKey')==2
        yield from tap('E',25)
        yield from shot('radarReach',9)
        assert state('DoorHint')==2
        yield from wait(47)
        yield from tap('V',10)
        yield from shot('radarEye')
        assert state('DoorHint')==1
        run('Input.+key W')
        yield from shot('radarOutside',65)
        run('Input.-key W')
        yield from wait(10)
        assert pos().x < -1480.,pos()
        yield from tap('H')
        yield from shot('radarHidden')
        yield from tap('M')
        yield from shot('radarFull')
        assert state('SiteMap')==1 and state('Quiet')==1
        yield from tap('M')
        yield from tap('H')
        yield from tap('G',21)
        yield from shot('radarGate')
        assert state('SiteRadar')==material
        for name,x,y,deg in [('Park',-3074,5560,-167.),('Dispatch',3765,-1983,17.),
                 ('Courtyard',-558,2955,-125.),('B1',-4410,1100,-106.),('C1',4012,1555,16.),
                 ('D1',402,-2175,87.),('E1',-1621,-5230,-77.),('R1',3892,4743,17.),('B2',-4651,-4031,-176.)]:
            pawn.set_actor_location_and_rotation(u.Vector(x,y,93.),u.Rotator(yaw=deg),False,True)
            look(deg)
            yield from shot('radar'+name,15)
        (root/'Review/Campus-Radar.json').write_text(json.dumps(report,indent=1),'utf8')
        note('PASSED',len(report))
        return
    yield from shot('startHud')
    yield from tap('M')
    assert state('SiteMap')==1
    yield from shot('mapShop')
    yield from tap('G',21)
    yield from shot('gateHud')
    assert not state('SiteMap') and math.hypot(pos().x+738.,pos().y-6885.)<18.,pos()
    assert abs((pc.get_control_rotation().yaw+270.)%360.-180.)<.05,pc.get_control_rotation()
    yield from tap('M')
    yield from shot('mapGate')
    yield from tap('M')
    assert not state('SiteMap')
    yield from tap('H')
    assert state('Quiet')==1
    yield from shot('playerGate')
    yield from tap('V')
    assert pawn.get_editor_property('FirstPerson')
    yield from shot('eyeGate')
    yield from tap('V')
    yield from tap('G',21)
    yield from shot('returnShop')
    assert not state('SiteMap') and math.hypot(pos().x+328.,pos().y-998.)<18.,pos()
    yield from tap('H')
    assert not state('Quiet')
    for k,x,y,yaw,pitch in [
       ('playerCross',-1943.,1086.,178.,-8.),
       ('playerLine',-4251.,993.,-127.,-10.),
       ('playerEast',2677.,1100.,-3.,-5.),
       ('playerShipping',3633.,-1807.,-42.,-6.),
       ('playerPark',3266.,4976.,23.,-8.)]:
        pawn.character_movement.stop_movement_immediately()
        pawn.set_actor_location_and_rotation(u.Vector(x,y,93.),u.Rotator(yaw=yaw),False,True)
        look(yaw,pitch)
        yield from wait(24)
        yield from shot(k)
    yield from tap('M')
    yield from shot('mapGarden')
    (root/'Review/Campus-Controls.json').write_text(json.dumps(report,indent=1),'utf8')
    note('PASSED',len(report))
def finish(dt):
    if ed.get_game_world():return
    u.unregister_slate_post_tick_callback(cleanup);note('closed')
last=None
def tick(dt):
    global last,cleanup
    w=ed.get_game_world()
    if not w or gs.get_time_seconds(w)==last:return
    last=gs.get_time_seconds(w)
    try:
        next(job);return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    u.SystemLibrary.execute_console_command(w,'t.OverrideFPS 0',gs.get_player_controller(w,0))
    ls.editor_request_end_play()
    cleanup=u.register_slate_post_tick_callback(finish)
assert not ed.get_game_world()
job=script()
ls.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
