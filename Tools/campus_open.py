"""Play the same E input the ship build receives. Sample the actual AnimBP and moving mesh, not the target variables alone."""
from pathlib import Path
import unreal as u,json,math,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
gs=u.GameplayStatics
db=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))
folder=root/'Review'/('Campus-'+db['revision'])
folder.mkdir(exist_ok=True)
full=globals().get('complete_cycle',False)
log=saved/('campus-close.log' if full else 'campus-open.log')
out=root/'Review'/('Campus-Entrances.json' if full else 'Campus-Grip.json')
log.write_text('start\n',encoding='utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
def vec(o):return [round(v,3) for v in (o.x,o.y,o.z)]
def save(rec):out.write_text(json.dumps(rec,ensure_ascii=False,indent=1),'utf8')
def script():
    def wait(n):
        for _ in range(n):yield
    yield from wait(24)
    w=ed.get_game_world()
    pc=gs.get_player_controller(w,0)
    hud=pc.get_hud()
    cam=gs.get_player_camera_manager(w,0)
    pawn=gs.get_player_pawn(w,0)
    rig=pawn.get_component_by_class(u.SkeletalMeshComponent)
    actors={a.get_actor_label():a for a in gs.get_all_actors_of_class(w,u.Actor) if a.get_actor_label().startswith(('Access_','Campus_Slider'))}
    def run(cmd):u.SystemLibrary.execute_console_command(w,cmd,pc)
    def state(k):return hud.get_editor_property(k)
    def op(k):return pawn.get_editor_property(k)
    def pos():return pawn.get_actor_location()
    def look(y,p=-7.):pc.set_control_rotation(u.Rotator(yaw=y,pitch=p))
    def tap(k,n=6):
        run('Input.+key '+k);yield
        run('Input.-key '+k)
        yield from wait(n)
    def shot(tag):
        if not full:
            target=folder/(tag+'.png')
            run('Shot filename='+target.as_posix()+' -nosuffix')
    def snap(pt,y):
        pawn.character_movement.stop_movement_immediately()
        pawn.set_actor_location_and_rotation(pt,u.Rotator(yaw=y),False,True)
        look(y)
    def bone(k):return rig.get_socket_transform(k,u.RelativeTransformSpace.RTS_WORLD).translation
    up=u.Vector(0.,0.,1.)
    run('DisableAllScreenMessages')
    run('t.OverrideFPS 30')
    run('t.MaxFPS 38')
    run('r.AntiAliasingMethod 2')
    run('r.TemporalAA.Quality 2')
    run('r.Tonemapper.Sharpen 0.38')
    yield from wait(8)
    note(len(actors),'actors',pos(),op('DoorMode'),state('DoorPulse'))
    assert len(actors)==4*len(db['access']),list(actors)
    assert rig.does_socket_exist('gloveR')
    info=dict(failed=[],entries={},peak=0.,maxPanelError=0.,allClosed=True)
    def fail(k,s):
        info['failed'].append((k,s))
        note('FAIL',k,s)
    for name,r in db['access'].items():
        if not full and name!='East':continue
        door=actors['Access_'+name]
        forward=door.get_actor_forward_vector()
        right=door.get_actor_right_vector()
        origin=door.get_actor_location()
        def val(k):return door.get_editor_property(k)
        a=val('LeftPanel');b=val('RightPanel')
        assert a==actors['Campus_'+r['left']] and b==actors['Campus_'+r['right']]
        record=info['entries'][name]={}
        for view,side in enumerate((-1.,1.)):
            if bool(view)!=op('FirstPerson'):yield from tap('V',13)
            tag=name+('Eye' if view else 'Body')
            yaw=r['yaw']+(180. if side>0. else 0.)
            sideShift=0. if not full else (-31. if side<0 else 28.)
            start=origin+forward*(side*167.)+right*sideShift+up*96.
            snap(start,yaw+(20. if full else 0.))
            yield from wait(16)
            note('approach',tag,vec(pos()),state('DoorKey'),state('DoorHint'),val('Stage'),val('Opened'))
            if state('DoorKey')!=r['index'] or state('DoorHint')!=0:fail(tag,'missing open prompt')
            shot(tag+'Ready')
            # Sweep through the centre with collision enabled, then restore pose.
            dst=origin-forward*(side*175.)+up*91.
            pawn.set_actor_location(dst,True,True)
            p=pos()-origin
            stop=side*(p.x*forward.x+p.y*forward.y)
            record[tag+'Stop']=round(stop,2)
            if stop<23. or stop>130.:fail(tag,'closed door sweep '+str(stop))
            snap(start,yaw+(20. if full else 0.))
            yield from wait(8)
            for opening in (True,False):
                key=tag+('Open' if opening else 'Close')
                if val('Opened')==opening:fail(key,'unexpected prior state');break
                values=[]; errors=[];track=[];rates=[]
                frames=record[key]=dict(samples=track)
                marks=[(.198,'Reach'),(.476,'Grip'),(.64,'Pull'),(.776,'Slide'),(.982,'Release'),(1.265,'Parted')]
                oldPulse=state('DoorPulse')
                run('Input.+key E')
                triggered=False;reached=False
                for j in range(204):
                    yield
                    if j==2:run('Input.-key E')
                    stage=val('Stage');gap=val('Gap');age=val('Age')
                    if stage:triggered=True
                    if j==5:note('pulse',key,oldPulse,state('DoorPulse'),op('DoorMode'),val('Pulse'),vec(op('DoorStand')),op('DoorYaw'))
                    if j==8:shot(key+'Approach')
                    if j%27==20:
                        note(key,j,stage,round(age,2),vec(pos()),round(pawn.get_actor_rotation().yaw,1),round(op('Pace'),2),round(gap,4),round(op('ReachAlpha'),3))
                    if not stage and triggered:break
                    if not triggered and j>16:break
                    if stage!=2:continue
                    reached=True
                    point=(a if side>0 else b).get_actor_location()+forward*(12.*side)-right*(12.*side)+up*125.
                    if not opening:
                        point=origin+forward*(side*(33.25 if side>0 else r['backSwitch']))-right*(side*(r['travel']+15.))+up*123.
                    hand=bone('gloveR')
                    pad=op('GripPad')
                    grip=hand+pawn.get_actor_forward_vector()*pad.x+pawn.get_actor_right_vector()*pad.y+up*pad.z
                    target=op('PanelTarget')
                    err=(point-grip).length()
                    requested=(point-target).length()
                    alpha=op('ReachAlpha')
                    span=right*(r['travel']*gap)
                    pe=max((a.get_actor_location()-origin+span).length(),(b.get_actor_location()-origin-span).length())
                    info['maxPanelError']=max(info['maxPanelError'],pe)
                    values.append(gap)
                    if .492<=age<=.857:errors.append(err);rates.append(alpha)
                    if not full or .466<=age<=.891:
                        track.append(dict(age=round(age,4),panel=vec(point),grip=vec(grip),wrist=vec(hand),target=vec(target),
                            contactError=round(err,3),targetError=round(requested,3),alpha=round(alpha,3),
                            time=round(op('ActionTime'),4),gap=round(gap,4),position=vec(pos()),camera=vec(cam.get_camera_location())))
                    if marks and age>=marks[0][0]:
                        shot(key+marks.pop(0)[1])
                run('Input.-key E')
                yield from wait(12)
                frames.update(ticks=j,active=triggered,reached=reached,opened=val('Opened'),end=vec(pos()),maxCm=max(errors,default=None),
                              gap=val('Gap'),alpha=min(rates,default=None),hint=state('DoorHint'))
                note(key,'end',j,val('Opened'),val('Stage'),state('DoorHint'),vec(pos()),'distance',max(errors,default=None),'alpha',min(rates,default=None))
                if not reached or op('DoorMode') or val('Opened')!=opening or abs(val('Gap')-int(opening))>.001:fail(key,'incomplete')
                if state('DoorPulse')!=oldPulse+1:fail(key,'repeat')
                if state('DoorHint')!=int(opening):fail(key,'prompt')
                if not errors or max(errors)>4.0 or min(rates)<.96:fail(key,'grip')
                info['peak']=max(info['peak'],max(errors,default=0.))
                if any((y-x)*(1 if opening else -1)<-.0002 for x,y in zip(values,values[1:])):fail(key,'stutter')
                shot(key+'Done')
                if not full:yield from wait(3)
                save(info)
                if opening and val('Opened'):
                    # The threshold must block a close request without moving the pawn.
                    before=pos()
                    snap(origin+up*95.,yaw)
                    yield from wait(6)
                    yield from tap('E')
                    if state('DoorHint')!=4 or not val('Opened') or val('Stage') or op('DoorMode'):fail(key,'threshold')
                    shot(tag+'Crossing')
                    if not full:yield from wait(3)
                    snap(before,yaw)
                    yield from wait(10)
                if not reached:break
            if val('Opened'):info['allClosed']=False
    info['passed']=not info['failed'] and info['maxPanelError']<.1 and info['allClosed']
    note('finish',info['peak'],info['maxPanelError'],info['failed'])
    save(info)
    assert info['passed'],info['failed']
    note('PASSED',len(info['entries']))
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
    try:next(job);return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    for cmd in ('Input.-key E','t.OverrideFPS 0','t.MaxFPS 16'):
        u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    ls.editor_request_end_play()
    cleanup=u.register_slate_post_tick_callback(finish)
assert not ed.get_game_world()
job=script()
ls.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
