"""Run repeatable inputs and sample actual AnimBP poses and landing clearances."""
from pathlib import Path
import unreal as u
import json,math,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
gs=u.GameplayStatics
log=root/'Saved/operator-series.log'
log.write_text('start\n','utf8')
def note(*v):
    with log.open('a',encoding='utf8') as f:print(*v,file=f)
bones='belt vest head thighL shinL bootL thighR shinR bootR armL sleeveL gloveL armR sleeveR gloveR'.split()
values='StepPhase MoveAlpha RunAlpha BackAlpha SideAlpha LowAlpha AirAlpha AirPhase LandAlpha ActionAlpha TurnAlpha'.split()

def tests():
    for _ in range(17):yield
    world=ed.get_game_world()
    pawn=gs.get_player_pawn(world,0)
    pc=gs.get_player_controller(world,0)
    cam=gs.get_player_camera_manager(world,0)
    rig=pawn.mesh
    anim=rig.get_anim_instance()
    model=rig.get_skeletal_mesh_asset().get_name()
    try:anim.get_editor_property('LandingOffset')
    except Exception:has_landing=False
    else:has_landing=True
    try:anim.get_editor_property('StepShiftL')
    except Exception:has_anchor=False
    else:has_anchor=True
    fields=list(values)
    if model!='SK_Operator04':
        fields.extend('GatherAlpha JumpDriveAlpha LeadRightAlpha'.split())
    note(model)
    def command(s):u.SystemLibrary.execute_console_command(world,s,pc)
    def keys(commands):
        for key in commands.split():
            up=key.startswith('-')
            command(('Input.-key ' if up else 'Input.+key ')+key.lstrip('-'))
    def xyz(p):return [round(n,4) for n in (p.x,p.y,p.z)]
    def snapshot():
        def transform(k):
            t=rig.get_socket_transform(k,u.RelativeTransformSpace.RTS_WORLD)
            q=t.rotation
            return xyz(t.translation)+[round(n,6) for n in (q.x,q.y,q.z,q.w)]
        return dict(t=round(gs.get_time_seconds(world),6),pose={k:transform(k) for k in bones},
            pos=xyz(pawn.get_actor_location()),vel=xyz(pawn.get_velocity()),
            lift=round(anim.get_editor_property('LandingOffset').z,5) if has_landing else 0.,
            soles=[xyz(anim.get_editor_property('StepShift'+s)) for s in 'LR'] if has_anchor else [],
            settle=round(anim.get_editor_property('HipShift').z,5) if has_anchor else 0.,
            rot=round(pawn.get_actor_rotation().yaw,4),camera=xyz(cam.get_camera_location()),
            first=pawn.get_editor_property('FirstPerson'),
            alpha={k:round(anim.get_editor_property(k),5) for k in fields})
    def reset():
        pawn.character_movement.stop_movement_immediately()
        pawn.set_actor_location(u.Vector(-328,998,90.15),False,True)
        pawn.set_actor_rotation(u.Rotator(yaw=-90),True)
        pc.set_control_rotation(u.Rotator(yaw=-90,pitch=-10))
    command('t.MaxFPS 30')
    command('DisableAllScreenMessages')
    routes=[
      ('walk',3.12,[(.24,'W'),(2.47,'-W')]),
      ('sprint',4.04,[(.23,'W'),(1.45,'LeftShift'),(3.31,'-LeftShift -W')]),
      ('hop',1.87,[(.36,'SpaceBar'),(.52,'-SpaceBar')]),
      ('leap',3.14,[(.2,'W LeftShift'),(1.07,'SpaceBar'),(1.26,'-SpaceBar'),(2.48,'-W -LeftShift')]),
      ('other',3.34,[(.2,'W LeftShift'),(1.41,'SpaceBar'),(1.6,'-SpaceBar'),(2.72,'-W -LeftShift')]),
      ('corner',3.43,[(.22,'W'),(.94,'D'),(1.34,'-W'),(1.83,'-D S'),(2.76,'-S')]),
      ('low',3.4,[(.19,'C'),(.25,'-C'),(.64,'W'),(1.78,'LeftShift'),(2.68,'-LeftShift -W')]),
      ('signal',4.42,[(.22,'W'),(.46,'F'),(.58,'-F'),(1.31,'Q'),(2.18,'-W'),(3.24,'-Q')]),
      ('side',4.04,[(.03,'V'),(.09,'-V'),(.54,'D'),(1.5,'-D S'),(2.36,'-S'),(2.84,'V'),(2.93,'-V')]),
      ('reverse',3.61,[(.19,'W'),(1.62,'-W S'),(2.85,'-S')]),
      ('arc',3.5,[(.19,'W'),(2.83,'-W')]),
      ('arcLeft',3.5,[(.19,'W'),(2.83,'-W')])]
    data={}
    # Check the short interval before the capsule reaches walking mode
    # at several additional step sizes, including high refresh rates.
    # Also exercise the slowest observed 720p playback on the integrated GPU.
    for fps in ((30,17,14,15,20,24,60,90) if has_landing else (30,17)):
        command('t.OverrideFPS '+str(fps))
        samples={}
        for name,duration,events in routes:
            if fps not in (30,17,14) and name!='hop' and not (fps in (15,20,60) and name=='leap'):continue
            reset()
            for _ in range(round(.5*fps)):yield
            press={}
            for t,key in events:press.setdefault(round(t*fps),[]).append(key)
            frames=[]
            for i in range(round(duration*fps)):
                for action in press.get(i,[]):keys(action)
                if name in ('arc','arcLeft'):
                    t=max(0.,min(1.,(i/fps-.43)/2.16))
                    yaw=-90.+(43. if name=='arc' else -43.)*math.sin(2.*math.pi*t)
                    pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=-10.))
                yield
                frames.append(snapshot())
            assert not frames[-1]['first'],name
            samples[name]=frames
            note(fps,name,len(frames),frames[-1]['pos'])
        data[fps]=samples
        (root/'Saved'/(model+'-poses.json')).write_text(json.dumps(data,separators=(',',':')),'utf8')
    note('PASSED')
last_frame=None
def tick(dt):
    global last_frame
    try:
        world=ed.get_game_world()
        if not world:return
        # Slate can tick while the simulation is suspended for an editor save.
        # Dispatch inputs only once per game frame.
        t=gs.get_time_seconds(world)
        if t==last_frame:return
        last_frame=t
        next(sequence)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    w=ed.get_game_world()
    for s in ('t.OverrideFPS 0','t.MaxFPS 16'):u.SystemLibrary.execute_console_command(w,s,gs.get_player_controller(w,0))
    levels.editor_request_end_play()
assert not ed.get_game_world()
sequence=tests()
levels.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
