"""PIE regression: upright character movement under input through each building door.
Also probe the boundaries at two heights, run the interbuilding walks and measure the
animated wrist and workpiece tracks from the imported UE skeleton.
"""
from pathlib import Path
import unreal as u,json,math,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
gs=u.GameplayStatics
db=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))
log=root/'Saved/campus-pass.log'
out=root/'Review/Campus-Passage.json'
log.write_text('start\n',encoding='utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
def xyz(p):return [round(v,3) for v in (p.x,p.y,p.z)]
def script():
    def wait(n):
        for _ in range(n):yield
    yield from wait(21)
    world=ed.get_game_world()
    pc=gs.get_player_controller(world,0)
    cam=gs.get_player_camera_manager(world,0)
    pawn=gs.get_player_pawn(world,0)
    mov=pawn.character_movement
    def run(cmd):u.SystemLibrary.execute_console_command(world,cmd,pc)
    def pos():return pawn.get_actor_location()
    def button(k,down):run(('Input.+key ' if down else 'Input.-key ')+k)
    def look(y,p=-7.):pc.set_control_rotation(u.Rotator(yaw=y,pitch=p))
    def tap(k):
        button(k,True);yield
        button(k,False);yield from wait(8)
    def snap(x,y,yaw=0.,z=96.):
        mov.stop_movement_immediately()
        pawn.set_actor_location_and_rotation(u.Vector(x,y,z),u.Rotator(yaw=yaw),False,True)
        look(yaw)
    run('DisableAllScreenMessages')
    run('t.OverrideFPS 24')
    run('t.MaxFPS 38')
    yield from wait(6)
    report=dict(revision=db['revision'],spawn=xyz(pos()),doors=[],routes=[],boundaries=[],failed=[],robots={},drift=0.)
    def record(d):
        out.write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
    bodies={a.get_actor_label():a.get_component_by_class(u.SkeletalMeshComponent) for a in gs.get_all_actors_of_class(world,u.SkeletalMeshActor) if a.get_actor_label().startswith(('Dock_','Campus_'))}
    driver,truck=bodies['Dock_FL01'],bodies['Dock_Forklift']
    note('begin',report['spawn'],len(bodies))
    assert len(bodies)==9,bodies.keys()
    samples=[]
    for i in range(2):
        name='Campus_RollerCell%02d'%i
        c=bodies[name]
        c.set_play_rate(0.)
        for t in (0.,1.,1.43,2.18,2.72,3.83,4.32,5.07,6.13):
            c.set_position(t,False)
            yield from wait(3)
            pts={k:xyz(c.get_socket_transform(k,u.RelativeTransformSpace.RTS_WORLD).translation)
                for k in ('south_wrist','south_part','south_jawL','south_jawR','north_wrist','north_part','north_part01')}
            if t>=1. and t<4.34:
                for k in ('south','north'):
                    hand=pts[k+'_wrist'];part=pts[k+'_part']
                    delta=math.dist(hand,[part[0],part[1],part[2]+65.])
                    samples.append(delta)
            report['robots'].setdefault(name,[]).append([t,pts])
        c.set_play_rate(1.)
    report['gripMaxCm']=max(samples)
    note('grip',max(samples),report['robots']['Campus_RollerCell00'][0])
    if max(samples)>1.25:report['failed'].append('grip')
    record(report)
    def walk(key,target,group='routes',runfast=True):
        start=pos();x,y=target
        dist=math.hypot(x-start.x,y-start.y)
        bearing=math.degrees(math.atan2(y-start.y,x-start.x))
        look(bearing)
        yield from wait(4)
        if runfast:button('LeftShift',True)
        button('W',True)
        heights=[];progress=[]
        for j in range(int(24+dist/(6.3 if runfast else 3.7))):
            yield
            p=pos()
            remain=math.hypot(x-p.x,y-p.y)
            heights.append(p.z)
            progress.append(remain)
            report['drift']=max(report['drift'],abs(driver.get_position()-truck.get_position()))
            if remain< (32. if runfast else 14.):break
            if j>23 and progress[-15]-remain<2.:break
            if j%4==2:look(math.degrees(math.atan2(y-p.y,x-p.x)))
        button('W',False)
        if runfast:button('LeftShift',False)
        yield from wait(10)
        p=pos()
        err=math.hypot(p.x-x,p.y-y)
        ok=err<(61. if runfast else 35.) and min(heights)>64. and max(heights)<131.
        state=dict(key=key,passed=ok,start=xyz(start),end=xyz(p),goal=list(target),errorCm=round(err,2),
                   feet=[round(min(heights),3),round(max(heights),3)],ticks=j+1,firstPerson=pawn.get_editor_property('FirstPerson'))
        if not ok:report['failed'].append(key)
        note('walk',key,'ok' if ok else 'BLOCKED',state['end'],state['errorCm'],state['feet'])
        report[group].append(state)
        record(report)
        return ok
    doors={
     'East':((748.,1100.),(1696.,1100.)),
     'West':((-748.,1100.),(-1696.,1100.)),
     'Shipping':((742.,-2143.),(1697.,-2143.)),
     'Office':((3240.,1100.),(4331.,1100.)),
     'OfficeSouth':((4450.,2871.),(4450.,2118.)),
     'Gatehouse':((1388.,5558.),(900.,5558.)),
     'Distribution':((3985.,-2180.),(3985.,-3340.)),
     'Assembly':((-3235.,1100.),(-4298.,1100.)),
     'AssemblyNorth':((-3235.,-2160.),(-4211.,-2160.))}
    assert set(db['doors'])==set(doors)
    actuators={a.get_actor_label()[7:]:a for a in gs.get_all_actors_of_class(world,u.Actor) if a.get_actor_label().startswith('Access_')}
    assert set(actuators)==set(doors)
    for label,(a,b) in doors.items():
        # Leave the doors open for continuous walks across the entire site.
        door=actuators[label]
        normal=door.get_actor_forward_vector()
        side=normal.x*(a[0]-door.get_actor_location().x)+normal.y*(a[1]-door.get_actor_location().y)
        offset=normal*(168. if side>0. else -168.)
        entry=door.get_actor_location()+offset
        snap(entry.x,entry.y,math.degrees(math.atan2(-offset.y,-offset.x)))
        yield from wait(9)
        assert pc.get_hud().get_editor_property('DoorKey')==db['access'][label]['index'],label
        yield from tap('E')
        for j in range(144):
            if door.get_editor_property('Opened'):break
            yield
        if not door.get_editor_property('Opened'):report['failed'].append(label+'-open')
        note('entrance',label,door.get_editor_property('Opened'),xyz(pos()))
        for side,(p,q) in enumerate(((a,b),(b,a))):
            if bool(side)!=pawn.get_editor_property('FirstPerson'):yield from tap('V')
            snap(*p,math.degrees(math.atan2(q[1]-p[1],q[0]-p[0])))
            yield from wait(7)
            yield from walk(label+('_in' if not side else '_back'),q,'doors',False)
    if pawn.get_editor_property('FirstPerson'):yield from tap('V')
    routes={
        'GateToA1West':[(-738.,6861.),(-738.,2481.),(-1701.,2481.),(-1701.,1100.),(-796.,1100.)],
        'A1toB1':[(-806.,1100.),(-4111.,1100.),(-4104.,-2142.),(-3181.,-2151.)],
        'A1toC1':[(749.,1100.),(4424.,1100.),(4450.,2890.),(3234.,2890.),(3234.,4148.)],
        'D1toD2':[(801.,-2140.),(3985.,-2159.),(3985.,-3572.)],
        'A1toD1East':[(1699.,1100.),(1699.,-2140.),(801.,-2140.)],
        'GateToR1':[(1390.,6858.),(1390.,6240.),(5730.,6240.),(5730.,5421.),(6780.,5414.)],
    }
    for k,route in routes.items():
        snap(*route[0])
        yield from wait(6)
        for i,p in enumerate(route[1:]):
            if not (yield from walk(k+'_'+str(i),p)):break
    mov.disable_movement()
    for key,a,b in [
        ('west',(-8700.,2180.),(-9320.,2180.)),('east',(8466.,120.),(9320.,120.)),
        ('north',(-1866.,-7970.),(-1866.,-8678.)),('south',(-119.,6982.),(-119.,7521.)),
        ('west-side',(-8291.,6702.),(-8291.,7476.)),('R1-boundary',(6265.,6782.),(6265.,7512.)),
        ('robot',(-4093.,-814.),(-5002.,-814.)),('robot-side',(-5510.,1078.),(-5510.,381.))]:
        for h in (103.,148.):
            pawn.set_actor_location(u.Vector(*a,h),False,True)
            pawn.set_actor_location(u.Vector(*b,h),True,True)
            p=pos()
            blocked=math.hypot(p.x-b[0],p.y-b[1])>=70.
            if not blocked:report['failed'].append('fence_'+key)
            report['boundaries'].append(dict(label=key,z=h,stopped=xyz(p),blocked=blocked))
    report['passed']=not report['failed'] and report['drift']<.001
    record(report)
    note('result',report['failed'],report['drift'])
    assert report['passed'],report['failed']
    note('PASSED',len(report['doors']),len(report['routes']),len(report['boundaries']))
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
        next(job);return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    for cmd in ('Input.-key W','Input.-key LeftShift','t.OverrideFPS 0','t.MaxFPS 16'):
        u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    ls.editor_request_end_play()
    cleanup=u.register_slate_post_tick_callback(finish)
assert not ed.get_game_world()
job=script()
ls.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
