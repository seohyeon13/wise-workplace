"""Verify the shipping bay using the default playable character in Play In Editor."""
from pathlib import Path
import unreal as u,json,math,time,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved'/'dock-pass.log'
log.write_text('start\n','utf8')
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
gs=u.GameplayStatics
assert not ed.get_game_world()
def script():
    def wait(count):
        for _ in range(count):yield
    yield from wait(18)
    w=ed.get_game_world()
    pc=gs.get_player_controller(w,0)
    pawn=gs.get_player_pawn(w,0)
    cam=gs.get_player_camera_manager(w,0)
    def run(txt):u.SystemLibrary.execute_console_command(w,txt,pc)
    def pos():return pawn.get_actor_location()
    def vec(o):return [round(v,4) for v in (o.x,o.y,o.z)]
    def down(k):run('Input.+key '+k)
    def up(k):run('Input.-key '+k)
    def tap(k):
        down(k)
        yield
        up(k)
        yield from wait(10)
    def look(y,p=-7.):pc.set_control_rotation(u.Rotator(yaw=y,pitch=p))
    actors={a.get_actor_label():a.get_component_by_class(u.SkeletalMeshComponent)
            for a in gs.get_all_actors_of_class(w,u.SkeletalMeshActor) if a.get_actor_label().startswith('Dock_')}
    driver=actors['Dock_FL01']
    truck=actors['Dock_Forklift']
    run('DisableAllScreenMessages')
    run('t.OverrideFPS 24')
    run('t.MaxFPS 36')
    yield from wait(10)
    report={'spawn':vec(pos()),'path':[],'fence':[],'drift':0.,'surface':[]}
    def walk(targetX,targetY,ticks,rail=False):
        start=vec(pos())
        d=math.hypot(start[0]-targetX,start[1]-targetY)
        yaw=math.degrees(math.atan2(targetY-start[1],targetX-start[0]))
        look(yaw)
        yield from wait(3)
        down('W')
        for i in range(ticks):
            yield
            p=pos()
            report['drift']=max(report['drift'],abs(driver.get_position()-truck.get_position()))
            if -2200.<p.y<-1710.:report['surface'].append(round(p.z,4))
            if math.hypot(targetX-p.x,targetY-p.y)<(41. if ticks==250 else 19.):break
        up('W')
        yield from wait(8)
        p=pos()
        record=dict(start=start,target=[targetX,targetY],end=vec(p),ticks=i+1)
        note('walk',record)
        report['path'].append(record)
        if rail:
            assert -2228.<p.y<-2180.,record
        else:assert math.hypot(targetX-p.x,targetY-p.y)<32.,record
    assert not pawn.get_editor_property('FirstPerson')
    down('LeftShift')
    yield from walk(-329.,-1260.,250)
    up('LeftShift')
    yield from wait(6)
    yield from walk(300.,-1260.,121)
    yield from tap('V')
    assert pawn.get_editor_property('FirstPerson')
    yield from walk(300.,-2430.,207,True)
    c=vec(cam.get_camera_location())
    note('observer',vec(pos()),c)
    report['observer']=c
    assert -2256.<c[1]<-2120. and 150<c[2]<189.
    yield from walk(300.,-2126.,30)
    yield from tap('V')
    yield from walk(-767.,-2126.,185)
    yield from walk(792.,-2126.,275)
    yield from walk(300.,-2126.,98)
    yield from walk(300.,-1668.,103)
    assert len(report['surface'])>25 and max(report['surface'])-min(report['surface'])<3.
    report['heightDelta']=max(report['surface'])-min(report['surface'])
    del report['surface']
    assert report['drift']<.001
    pawn.character_movement.disable_movement()
    for x in range(-1050,1100,75):
        for z in (91.,148.):
            pawn.set_actor_location(u.Vector(x,-2124.,z),False,True)
            pawn.set_actor_location(u.Vector(x,-2497.,z),True,True)
            p=pos()
            assert -2234.<p.y<-2171.,(x,z,p)
            report['fence'].append(vec(p))
    note('rail sweeps',len(report['fence']))
    (root/'Review/dock-passage.json').write_text(json.dumps(report,indent=1),'utf8')
    note('PASSED')
def finish(dt):
    if ed.get_game_world():return
    u.unregister_slate_post_tick_callback(cleanup)
    note('closed')
last=None
def tick(dt):
    global last,cleanup
    w=ed.get_game_world()
    if not w or gs.get_time_seconds(w)==last:return
    last=gs.get_time_seconds(w)
    try:
        next(job)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    for cmd in ('Input.-key W','Input.-key LeftShift','t.OverrideFPS 0','t.MaxFPS 16'):
        u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    ls.editor_request_end_play()
    cleanup=u.register_slate_post_tick_callback(finish)
job=script()
ls.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
