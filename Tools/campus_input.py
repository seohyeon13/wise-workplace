"""Re-enter, operate sideways/while moving, change camera, drop keys and interrupt from the map."""
import unreal as u,json,traceback,math
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
log=saved/'campus-input.log'
log.write_text('start\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
db=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))
def vec(p):return [round(z,3) for z in (p.x,p.y,p.z)]
def demo():
    def wait(n):
        for _ in range(n):yield
    yield from wait(24)
    w=ed.get_game_world()
    pc=gs.get_player_controller(w,0)
    pawn=gs.get_player_pawn(w,0)
    hud=pc.get_hud()
    actors={a.get_actor_label():a for a in gs.get_all_actors_of_class(w,u.Actor)}
    def op(k):return pawn.get_editor_property(k)
    def state(k):return hud.get_editor_property(k)
    def run(cmd):u.SystemLibrary.execute_console_command(w,cmd,pc)
    def key(k,on):run(('Input.+key ' if on else 'Input.-key ')+k)
    def tap(k,n=3):
        key(k,True);yield
        key(k,False)
        yield from wait(n)
    def pos():return pawn.get_actor_location()
    def snap(x,y,yaw):
        pawn.character_movement.stop_movement_immediately()
        r=u.Rotator(yaw=yaw)
        pawn.set_actor_location_and_rotation(u.Vector(x,y,94.),r,False,True)
        pc.set_control_rotation(r)
    def stage(k):return actors['Access_'+k].get_editor_property('Stage')
    def ready(k):
        a=actors['Access_'+k]
        r=db['access'][k]
        gap=a.get_editor_property('Gap')
        offset=a.get_actor_right_vector()*(r['travel']*gap)
        left=actors['Campus_'+r['left']].get_actor_location()
        right=actors['Campus_'+r['right']].get_actor_location()
        error=max((left+offset-a.get_actor_location()).length(),(right-offset-a.get_actor_location()).length())
        return dict(gap=round(gap,4),stage=stage(k),alignError=round(error,4),opened=a.get_editor_property('Opened'),player=vec(pos()),
                    hand=op('DoorMode'),pulse=state('DoorPulse'),camera=op('FirstPerson'),prompt=state('DoorKey'))
    run('DisableAllScreenMessages')
    run('t.OverrideFPS 16')
    run('t.MaxFPS 36')
    press_state=(state('Run5'),state('Run6'))
    report={}
    def verify(label,k,want=True):
        report[label]=r=ready(k)
        note(label,r)
        ok=not r['stage'] and r['opened']==want and r['gap']==float(want) and r['alignError']<.1 and not r['hand']
        r['pass']=ok
        return ok
    def until(k,s,limit=96):
        for j in range(limit):
            if stage(k)==s:return
            yield
        raise AssertionError((k,s,ready(k)))
    # Combinations must never activate the press controls or the nearest other door.
    snap(1063.,1100.,0.)
    yield from wait(10)
    yield from tap('M')
    yield from tap('E')
    assert state('SiteMap') and state('DoorPulse')==0
    yield from tap('M')
    assert verify('mapBlocksE','East',False)
    yield from tap('C',7)
    key('E',True)
    yield from until('East',2)
    yield from tap('F',1)
    yield from tap('Q',1)
    yield from tap('V',1)
    yield from until('East',0)
    yield from wait(5);key('E',False)
    note('after V and held E',ready('East'),op('PressedV'))
    assert op('FirstPerson') and state('DoorPulse')==1
    verify('crouchHoldTurn','East')
    # Approach an open door from a moving player looking away.
    key('W',True)
    for i in range(45):
        yield
        if pos().x>1340.:break
    key('W',False)
    note('exit',vec(pos()),pc.get_control_rotation())
    assert pos().x>1340. and abs(pos().y-1100.)<26.
    yield from tap('E')
    yield from until('East',0)
    verify('fromBack','East',False)
    # A second press, then a jump to the gate mid-stroke: no desynchronised panels.
    snap(1352.,1114.,180.)
    yield from wait(8)
    yield from tap('E')
    yield from until('East',2)
    yield from wait(16)
    note('interrupt',ready('East'))
    yield from tap('G',27)
    verify('gateRestoresClosed','East',False)
    assert abs(pos().y-6885.)<20.
    yield from tap('G',18)
    assert abs(pos().y-998.)<18.
    yield from tap('V',11)
    # Test representative jamb layouts when not approaching straight along the aisle.
    for k,x,y,facing in [('East',1028.,1169.,-73.),('West',-1144.,1133.,170.),
            ('Shipping',1110.,-2118.,81.),('Office',3515.,983.,17.),
            ('OfficeSouth',4342.,2775.,55.),('Gatehouse',1262.,5661.,179.),
            ('Assembly',-3546.,1197.,118.),('Distribution',4082.,-2943.,-112.)]:
        snap(x,y,facing)
        yield from wait(6)
        note('start',k,vec(pos()),state('DoorKey'))
        yield from tap('E')
        yield from until(k,0)
        verify('angle'+k,k)
    if report['angleEast']['pass']:
        snap(1393.,1093.,0.)
        yield from wait(7)
        yield from tap('E')
        yield from until('East',2)
        yield from wait(14)
        snap(1232.,1100.,0.)
        yield from wait(23)
        verify('reverseClosing','East')
    assert (state('Run5'),state('Run6'))==press_state
    (root/'Review/Campus-Inputs.json').write_text(json.dumps(report,indent=1),'utf8')
    assert all(r['pass'] for r in report.values()),[k for k,r in report.items() if not r['pass']]
    note('PASSED',len(report))
last=None
def finish(dt):
    if ed.get_game_world():return
    u.unregister_slate_post_tick_callback(cleanup)
    note('closed')
def tick(dt):
    global last,cleanup
    w=ed.get_game_world()
    if not w or gs.get_time_seconds(w)==last:return
    last=gs.get_time_seconds(w)
    try:next(seq);return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    for cmd in ('Input.-key E','Input.-key W','t.OverrideFPS 0','t.MaxFPS 16'):
        u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    ls.editor_request_end_play()
    cleanup=u.register_slate_post_tick_callback(finish)
assert not ed.get_game_world()
seq=demo()
ls.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
