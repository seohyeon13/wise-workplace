"""Direct PIE capture of door mechanics and campus travel. All input shots are real CharacterMovement."""
from pathlib import Path
import unreal as u
import time,json,traceback,math
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
log=saved/'campus-reel.log'
folder=saved/'CampusReel'/time.strftime('%Y%m%d-%H%M%S')
folder.mkdir(parents=True)
log.write_text(folder.as_posix()+'\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
def vec(p):return [round(z,4) for z in (p.x,p.y,p.z)]
def demo():
    def wait(n):
        for _ in range(n):yield
    yield from wait(20)
    world=ed.get_game_world()
    pc=gs.get_player_controller(world,0)
    hud=pc.get_hud()
    pawn=gs.get_player_pawn(world,0)
    cam=gs.get_player_camera_manager(world,0)
    rig=pawn.get_component_by_class(u.SkeletalMeshComponent)
    mov=pawn.character_movement
    actors={a.get_actor_label():a for a in gs.get_all_actors_of_class(world,u.Actor)}
    cell=actors['Campus_RollerCell00'].get_component_by_class(u.SkeletalMeshComponent)
    def run(cmd):u.SystemLibrary.execute_console_command(world,cmd,pc)
    def key(k,on):run(('Input.+key ' if on else 'Input.-key ')+k)
    def tap(k):
        key(k,True);yield
        key(k,False);yield
    def look(yaw,pitch):pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
    def state(k):return hud.get_editor_property(k)
    def op(k):return pawn.get_editor_property(k)
    def scene(k):
        nonlocal section
        section=k
        note('scene',k,len(samples))
    def pos():return pawn.get_actor_location()
    def snap(x,y,yaw,p=-5.):
        mov.stop_movement_immediately()
        pawn.set_actor_location_and_rotation(u.Vector(x,y,94.),u.Rotator(yaw=yaw),False,True)
        look(yaw,p)
    for cmd in ('DisableAllScreenMessages','t.MaxFPS 40','t.OverrideFPS 30','r.AntiAliasingMethod 2','r.TemporalAA.Quality 2','r.Tonemapper.Sharpen 0.38'):run(cmd)
    section='initial'
    samples=[]
    def frame(command=''):
        for entry in command.split():
            key(entry.lstrip('-'),not entry.startswith('-'))
        i=len(samples)
        o=folder/f'{i:05d}.png'
        run('Shot filename='+o.as_posix()+' -nosuffix')
        samples.append(dict(i=i,scene=section,t=round(gs.get_time_seconds(world),6),
                  player=vec(pos()),eye=vec(cam.get_camera_location()),hand=vec(rig.get_socket_location('gloveR')),
                  target=vec(op('PanelTarget')),age=round(op('DoorAge'),4),mode=op('DoorMode'),
                  finger=op('DoorGrip'),first=op('FirstPerson'),door=state('DoorKey'),hint=state('DoorHint'),
                  pace=round(op('Pace'),3),step=round(op('StepPhase'),6),roller=round(cell.get_position(),6),input=command))
        yield
    def take(n,events={}):
        for i in range(n):yield from frame(events.get(i,''))
    def play(name,want=True,then=None):
        door=actors['Access_'+name]
        assert door.get_editor_property('Opened')!=want
        assert state('DoorKey')==door.get_editor_property('DoorNumber'),(name,state('DoorKey'),pos())
        started=len(samples)
        yield from frame('E')
        yield from frame('-E')
        for i in range(150):
            yield from frame()
            if not op('DoorMode') and door.get_editor_property('Opened')==want:break
        else:raise AssertionError((name,op('DoorMode'),pos(),door.get_editor_property('Stage')))
        assert len(samples)-started>40
        note(name,want,len(samples)-started,vec(pos()))
        if then:
            yield from frame('W')
            for j in range(145):
                yield from frame()
                if pos().x>then:break
            else:raise AssertionError((name,then,pos()))
            yield from frame('-W')
    def walk(x):
        yield from frame('W')
        for tick in range(160):
            if pos().x>=x:break
            yield from frame()
        else:raise AssertionError((x,pos()))
        yield from frame('-W')
    def checkpoint():
        (folder/'trace.json').write_text(json.dumps(samples,separators=(',',':')),'utf8')
    # Approach, turn, grip and pass through using W and E only.
    snap(781.,1100.,0.,-6.)
    yield from wait(25)
    scene('A1')
    yield from take(13)
    yield from walk(1051.)
    yield from take(11)
    yield from play('East',True,1715.)
    yield from take(23)
    checkpoint()
    yield from tap('V')
    snap(3234.,1100.,0.,-6.)
    yield from wait(26)
    scene('C1')
    yield from take(10)
    yield from walk(3504.)
    yield from take(10)
    yield from play('Office',True,3862.)
    yield from take(15)
    # Turn in place before activating the inside call button.
    for i in range(39):
        q=(i+1)/39.;q=q*q*(3.-2.*q)
        look(180.*q,-7.)
        yield from frame()
    yield from take(8)
    scene('Button')
    yield from play('Office',False)
    yield from take(24)
    checkpoint()
    assert op('FirstPerson')
    yield from tap('V')
    yield from tap('G')
    yield from wait(20)
    assert abs(pos().y-6885.)<10.,pos()
    scene('Gate')
    yield from take(38)
    yield from take(63,{0:'M',2:'-M'})
    yield from take(22,{0:'M',2:'-M'})
    yield from tap('H')
    look(-90.,-4.)
    yield from wait(10)
    scene('Walk')
    yield from take(130,{1:'W',40:'LeftShift',114:'-LeftShift',116:'-W'})
    assert pos().y<6180.,pos()
    yield from wait(4)
    checkpoint()
    # Architectural shots use first-person camera only. No actors are posed.
    yield from tap('V')
    yield from wait(12)
    mov.disable_movement()
    pawn.set_actor_enable_collision(False)
    pawn.set_actor_hidden_in_game(True)
    run('ShowHUD')
    def glide(k,a,b,c,d,deg,n):
        run('FOV '+str(deg))
        run('r.ViewDistanceScale '+('8' if a[2]>1800 else '1'))
        scene(k)
        def place(q):
            eye=u.Vector(*a)*(1.-q)+u.Vector(*b)*q
            tgt=u.Vector(*c)*(1.-q)+u.Vector(*d)*q
            pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(eye,tgt))
            pawn.set_actor_location(eye-offset,False,True)
            return eye
        offset=u.Vector(0.,0.,74.)
        start=place(0.)
        yield from wait(8)
        for _ in range(3):
            offset=cam.get_camera_location()-pos()
            place(0.)
            yield from wait(4)
        assert (cam.get_camera_location()-start).length()<.2
        for j in range(n):
            q=j/(n-1)
            place(.82*q+.18*q*q*(3.-2.*q))
            yield from frame()
        checkpoint()
    yield from glide('Site',[-11203.,13974.,10327.],[-8572.,13430.,8744.],[-100.,-623.,491.],[100.,-661.,380.],66,119)
    yield from glide('B1',[-3995.,1014.,184.],[-4528.,1110.,205.],[-5275.,124.,145.],[-5415.,13.,166.],73,105)
    yield from glide('Transfer',[-4502.,664.,213.],[-4698.,718.,185.],[-4948.,326.,162.],[-5021.,313.,146.],60,112)
    yield from glide('D2',[3157.,-644.,194.],[3644.,-941.,184.],[5354.,-3509.,343.],[5768.,-3428.,315.],68,82)
    yield from glide('R1',[3216.,4895.,171.],[3690.,4842.,165.],[4623.,5411.,171.],[4840.,5319.,163.],76,78)
    yield from glide('Courtyard',[-1350.,3860.,180.],[-683.,3860.,166.],[197.,1411.,263.],[75.,1446.,201.],76,84)
    yield from wait(10)
    trace=[b['t']-a['t'] for a,b in zip(samples,samples[1:]) if a['scene']==b['scene']]
    assert min(trace)>.031 and max(trace)<.036,(min(trace),max(trace))
    assert all((folder/f'{k:05d}.png').is_file() for k in range(len(samples)))
    note('PASSED',len(samples))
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
    for cmd in ('Input.-key E','Input.-key W','Input.-key LeftShift','r.ViewDistanceScale 1','t.OverrideFPS 0','t.MaxFPS 16'):
        u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    ls.editor_request_end_play()
    cleanup=u.register_slate_post_tick_callback(finish)
assert not ed.get_game_world()
seq=demo()
ls.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
