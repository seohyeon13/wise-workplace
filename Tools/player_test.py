"""Exercise the cooked Blueprint paths in PIE using key down/up, independent of frame rate."""
import unreal as u,traceback,json,runpy
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved/operator-test.txt'
log.write_text('START\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f: print(*a,file=f)
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
samples=[]
def v(x):return [round(y,2) for y in (x.x,x.y,x.z)]
def get(obj,k):return obj.get_editor_property(k)
def script():
    for _ in range(16):yield
    world=ed.get_game_world()
    player=gs.get_player_pawn(world,0)
    pc=gs.get_player_controller(world,0)
    hud=pc.get_hud()
    cam=gs.get_player_camera_manager(world,0)
    rig=player.mesh
    arm=player.get_component_by_class(u.SpringArmComponent)
    view=player.get_component_by_class(u.CameraComponent)
    anim=rig.get_anim_instance()
    note(player,rig,arm,view,anim)
    assert anim and view and arm
    def run(cmd):u.SystemLibrary.execute_console_command(world,cmd,pc)
    def down(k):run('Input.+key '+k)
    def up(k):run('Input.-key '+k)
    def tap(k):
        down(k)
        yield
        up(k)
        yield
    def wait(t):
        start=gs.get_time_seconds(world)
        while gs.get_time_seconds(world)-start<t:yield
    def state(key):
        pos=player.get_actor_location()
        p=cam.get_camera_location()
        delta=(p-pos).length()
        out=dict(action=key,player=v(pos),velocity=v(player.get_velocity()),camera=v(p),distance=round(delta,2),
                 yaw=round(player.get_actor_rotation().yaw,2),camera_yaw=round(cam.get_camera_rotation().yaw,2),
                 fov=round(cam.get_fov_angle(),2),radius=player.capsule_component.get_unscaled_capsule_radius(),
                 height=player.capsule_component.get_unscaled_capsule_half_height(),
                 hand=v(rig.get_socket_location('gloveR')-pos),boot=v(rig.get_socket_location('bootR')-pos),
                 head=v(rig.get_socket_location('head')-pos),mesh=v(rig.get_world_location()-pos),
                 progress=get(hud,'Progress'),first=get(player,'FirstPerson'),head_off=get(player,'HeadOff'),
                 anim={k:round(get(anim,k),4) for k in 'MoveAlpha RunAlpha LowAlpha AirAlpha StepPhase ActionTime ActionAlpha'.split()})
        note(out)
        samples.append(out)
        return out
    run('DisableAllScreenMessages')
    run('t.MaxFPS 30')
    run('t.OverrideFPS 24')
    yield from wait(.5)
    initial=state('third')
    assert initial['distance']>125 and not initial['head_off']
    yaw=initial['camera_yaw']
    def look(deg,pitch=-10):pc.set_control_rotation(u.Rotator(yaw=deg,pitch=pitch))
    look(yaw+130)
    yield from wait(.42)
    orbit=state('orbit')
    assert abs(orbit['yaw']-initial['yaw'])<2 and orbit['player']==initial['player']
    yield from tap('V')
    yield from wait(.4)
    first=state('first')
    assert first['first'] and first['head_off'] and first['distance']<90 and first['player']==initial['player']
    down('RightMouseButton')
    yield from wait(.35)
    assert state('inspect')['fov']<first['fov']-10
    up('RightMouseButton')
    yield from tap('C')
    yield from wait(.4)
    low=state('crouch')
    assert low['height']<first['height']-12 and low['camera'][2]<first['camera'][2]-23
    yield from tap('V')
    yield from wait(.4)
    low3=state('crouch third')
    assert low3['anim']['LowAlpha']>.97 and not low3['head_off']
    look(-90,12)
    down('W')
    yield from tap('Q')
    yield from wait(.52)
    sneak=state('sneak')
    assert 85<abs(sneak['velocity'][1])<97
    assert sneak['anim']['LowAlpha']>.95 and sneak['anim']['ActionAlpha']>.95
    assert 26<sneak['hand'][2]<51 and sneak['hand'][1]<-44
    assert abs(sneak['player'][2]-low['player'][2])<2
    up('W')
    yield from wait(.92)
    yield from tap('C')
    yield from wait(.41)
    normal=state('stand')
    assert normal['height']==initial['height']
    yield from tap('C')
    yield from wait(.31)
    assert state('low before shift')['height']==low['height']
    yield from tap('LeftShift')
    yield from wait(.32)
    tall=state('shift to stand')
    assert tall['height']==initial['height'] and tall['anim']['LowAlpha']==0
    assert tall['head'][2]>61.5
    down('W')
    yield from tap('F')
    yield from wait(.53)
    walking=state('walk')
    assert 162<abs(walking['velocity'][1])<180
    assert walking['anim']['ActionAlpha']>.95 and walking['hand'][2]>58
    down('LeftShift')
    yield from wait(.53)
    running=state('run')
    assert abs(running['velocity'][1])>292 and running['anim']['RunAlpha']>.9
    assert running['anim']['ActionAlpha']>.95 and running['hand'][2]>35
    down('SpaceBar')
    # Include loading the launch leg, then inspect the full airborne pose.
    yield from wait(.34)
    jump=state('jump')
    assert jump['player'][2]>normal['player'][2]+25 and jump['anim']['AirAlpha']>.9
    up('SpaceBar')
    yield from tap('V')
    yield from wait(.79)
    land=state('land first')
    assert abs(land['player'][2]-normal['player'][2])<3 and abs(land['velocity'][1])>290
    up('LeftShift')
    up('W')
    yield from wait(.4)
    yield from tap('V')
    yield from wait(.37)
    for k in ['F','Q']:
        yield from tap(k)
        yield from wait(.44)
        pose=state(k)
        assert pose['anim']['ActionAlpha']>.9 and pose['hand'][2]>34
        yield from wait(1.44)
    assert state('idle')['anim']['ActionAlpha']<.1
    def warp(x,y,z=90.15):
        player.set_actor_location(u.Vector(x,y,z),False,True)
    warp(-345,-280)
    look(-155)
    yield from wait(.46)
    for i,k in enumerate(('One','Two','Three'),1):
        yield from tap(k)
        yield from wait(.23)
        p=state(k)
        if i==1:assert abs(abs(p['yaw'])-177)<10,p
        assert p['progress']==i and p['anim']['ActionAlpha']>.88
        if i==2:
            yield from tap('V')
            yield from wait(.25)
            assert state('lock first')['progress']==2
        yield from wait(.8)
    yield from tap('R')
    assert state('reset')['progress']==0
    warp(-244,-485)
    look(10)
    yield from wait(.32)
    yield from tap('E')
    yield from wait(.23)
    assert get(hud,'Run5')>0 and state('station')['anim']['ActionAlpha']>.85
    yield from tap('R')
    yield from tap('V')
    warp(-1000,1100)
    look(0)
    yield from wait(.35)
    # Back up along the transverse aisle to check spring-arm retraction.
    down('S')
    yield from wait(2.35)
    up('S')
    yield from wait(.3)
    wall=state('wall')
    assert wall['distance']<initial['distance']-30 and -1200<wall['player'][0]<-1050
    assert wall['camera'][0]>-1200
    down('W')
    yield from wait(1.85)
    up('W')
    yield from wait(.25)
    restored=state('restored')
    assert restored['distance']>270 and not restored['head_off']
    extra=runpy.run_path(str(root/'Tools/player_motion_test.py'))
    yield from extra['exercise'](root,world,player,look,warp,down,up,tap,wait,note)
    (root/'Review/operator-input.json').write_text(json.dumps(samples,indent=2),'utf8')
    note('PASSED')
last_frame=None
def tick(dt):
    global frames,last_frame
    try:
        world=ed.get_game_world()
        if not world:return
        t=gs.get_time_seconds(world)
        if t==last_frame:return
        last_frame=t
        frames+=1
        if frames>1900:raise RuntimeError('player test timed out')
        next(sequence)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(callback)
    w=ed.get_game_world()
    for cmd in ('t.OverrideFPS 0','t.MaxFPS 16'):u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    lv.editor_request_end_play()
if ed.get_editor_world().get_path_name()=='/Engine/Maps/Entry.Entry':
    assert lv.load_level('/Game/SafeFactory/Press/L_Press')
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
assert not ed.get_game_world()
frames=0
sequence=script()
lv.editor_request_begin_play()
callback=u.register_slate_post_tick_callback(tick)
