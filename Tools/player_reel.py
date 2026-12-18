"""Capture consecutive PIE game frames using the same inputs as the player.
The temporary clock override affects this editor recording only.
"""
import unreal as u
import json, math, time, traceback
from pathlib import Path

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
worklist=globals().get('worker_cuts')
with_dock=bool(worklist and any(c[0].startswith('FL-') for c in worklist))
which='dock' if globals().get('dock_only') else 'worker' if worklist else 'operator'
folder=root/'Saved'/(which.title()+'Reel')/time.strftime('%Y%m%d-%H%M%S')
folder.mkdir(parents=True)
log=root/'Saved'/(which+'-reel.log')
log.write_text(folder.as_posix()+'\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
samples=[]
def demo():
    for _ in range(18):yield
    world=ed.get_game_world()
    player=gs.get_player_pawn(world,0)
    pc=gs.get_player_controller(world,0)
    cam=gs.get_player_camera_manager(world,0)
    rig=player.mesh
    def run(cmd):u.SystemLibrary.execute_console_command(world,cmd,pc)
    def down(key):run('Input.+key '+key)
    def up(key):run('Input.-key '+key)
    def pause(n):
        for _ in range(n):yield
    def tap(key):
        down(key)
        yield
        up(key)
        yield
    def look(yaw,pitch=-10.):pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=pitch))
    def reset(x,y,yaw):
        player.character_movement.stop_movement_immediately()
        player.set_actor_location(u.Vector(x,y,90.15),False,True)
        player.set_actor_rotation(u.Rotator(yaw=yaw),True)
    def v(p):return [round(x,3) for x in (p.x,p.y,p.z)]
    def record(title,n,keys=None,orbit=None,track=0.):
        note('scene',title,len(samples),n)
        start=player.get_actor_location()
        for j in range(n):
            if keys and j in keys:
                for k in keys[j].split():(up if k.startswith('-') else down)(k.strip('-'))
            if orbit:look(*orbit(j/(n-1)))
            if track and not isinstance(track,list):player.set_actor_location(start+u.Vector(0,track*j/30.,0),False,True)
            frame=len(samples)
            out=folder/f'{frame:04d}.png'
            run(f'Shot filename={out.as_posix()} -nosuffix')
            samples.append(dict(i=frame,scene=title,t=round(gs.get_time_seconds(world),5),
                player=v(player.get_actor_location()),cam=v(cam.get_camera_location()),
                rig=v(rig.get_socket_location('gloveR')),foot=v(rig.get_socket_location('bootL')),
                speed=round(player.get_velocity().length(),2),view=bool(player.get_editor_property('FirstPerson')),
                low=player.capsule_component.get_unscaled_capsule_half_height()<75.,
                shown=int(pc.get_hud().get_editor_property('PanelShown')),
                palette=int(player.get_editor_property('Outfit'))))
            if worklist:
                sample=samples[-1]
                sample['shift']=round(crew['Trace'].get_position(),5)
                sample['feed']=round(crew['Feed'].get_position(),5)
                if with_dock:
                    truck,person=crew['Dock_Forklift'],crew['Dock_FL01']
                    sample['truck']=round(truck.get_position(),6)
                    sample['rider']=round(person.get_position(),6)
                    if title.startswith('FL-'):
                        sample['truckPosition']=v(truck.get_socket_location('truck'))
                        sample['eyeDelta']=(u.Vector(*track[j][0])-cam.get_camera_location()).length()
                        sample['hand']=v(person.get_socket_location('gloveL'))
                        sample['handR']=v(person.get_socket_location('gloveR'))
                        sample['fork']=v(truck.get_socket_location('slide'))
                        sample['cargo']=v(truck.get_socket_location('cargo1'))
                        sample['next']=v(truck.get_socket_location('cargo2'))
                for ident in ['QC','Band','Count01','Count03','Count04']:
                    dynamic=pc.get_hud().get_editor_property('Screen'+ident).get_material(0)
                    sample[ident]=round(dynamic.get_scalar_parameter_value('Clock'),5)
            # The first-person lens updates on the next camera tick.
            # Position it now, retaining the captured pose for the current
            # frame. Never drive a bone from the recording script.
            if isinstance(track,list) and j+1<len(track):
                e,aim=track[j+1]
                eye=u.Vector(*e)
                aim=u.Vector(*aim)
                rot=u.MathLibrary.find_look_at_rotation(eye,aim)
                pc.set_control_rotation(rot)
                yaw=math.radians(rot.yaw)
                offset=u.Vector(13.5*math.cos(yaw),13.5*math.sin(yaw),74.)
                player.set_actor_location(eye-offset,False,True)
            if title=='passing':
                handler=crew['Runner']
                samples[-1].update(runner=v(handler.get_socket_location('belt')),
                                   passOffset=v(handler.get_post_process_instance().get_editor_property('PassOffset')))
            yield
            if frame%30==0:note('frame',frame,samples[-1]['t'],samples[-1]['player'])
    for cmd in ('DisableAllScreenMessages','r.AntiAliasingMethod 2','r.TemporalAA.Quality 2',
                'r.TemporalAACurrentFrameWeight 0.15','r.TemporalAAFilterSize 0.88','r.MotionBlurQuality 0',
                'r.Tonemapper.Sharpen 0.38','t.MaxFPS 30','t.OverrideFPS 30'):run(cmd)
    yield from tap('H')
    if worklist:
        yield from tap('V')
        yield from pause(16)
        assert player.get_editor_property('FirstPerson')
    else:
        reset(-248,1140,-99.)
        look(61,-11)
        yield from pause(28)
        yield from record('greeting',77,{7:'F',9:'-F'},lambda f:(61.+29.*f,-11.+2.*f))
        # Camera stays on the side to make footfalls and the rest-to-walk transition visible.
        reset(-602,1038,0)
        look(-90,-8)
        yield from pause(19)
        yield from record('walk',84,{6:'D',69:'-D'})
        reset(-328,998,-90)
        look(-90,-11)
        yield from tap('K')
        yield from pause(19)
        yield from record('run',128,{3:'C',5:'-C',16:'W',40:'LeftShift',68:'SpaceBar',72:'-SpaceBar',
                                     98:'-LeftShift',111:'-W'})
        yield from tap('K')
        reset(-328,648,-90)
        look(-90,-13)
        yield from pause(19)
        yield from record('view',93,{8:'V',10:'-V',24:'Q',68:'-Q'},lambda f:(-90+18*f,-13+7*f))
        yield from record('lookdown',61,orbit=lambda f:(-72.,-6.-75.*math.sin(math.pi*f)**2))
        yield from tap('K')
        reset(-510,-333,147)
        look(147,-23)
        yield from pause(21)
        yield from record('panel',141,{7:'One',8:'-One',49:'Two',50:'-Two',93:'Three',94:'-Three'})
    # The same game world keeps playing. Move only the spectator camera and
    # the shift clock between takes. Never pose the cast during a recorded frame.
    crew={a.get_actor_label()[6:]:a.get_component_by_class(u.SkeletalMeshComponent)
          for a in gs.get_all_actors_of_class(world,u.SkeletalMeshActor) if a.get_actor_label().startswith('Shift_')}
    assert len(crew)==14
    if with_dock:
        crew.update({a.get_actor_label():a.get_component_by_class(u.SkeletalMeshComponent)
                for a in gs.get_all_actors_of_class(world,u.SkeletalMeshActor) if a.get_actor_label().startswith('Dock_')})
        assert len(crew)==16
    player.character_movement.disable_movement()
    player.set_actor_enable_collision(False)
    player.set_actor_hidden_in_game(True)
    def shift(title,seconds,n,at,target,fov,track=0.):
        for c in crew.values():
            c.set_play_rate(0.)
            c.set_position(seconds,False)
        eye=u.Vector(*at)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(eye,u.Vector(*target)))
        player.set_actor_location(eye-u.Vector(0,0,74.),False,True)
        run('FOV '+str(float(fov)))
        yield from pause(4)
        for _ in range(2):
            player.set_actor_location(player.get_actor_location()+eye-cam.get_camera_location(),False,True)
            yield from pause(3)
        yield from pause(6)
        assert (cam.get_camera_location()-eye).length()<.14
        for c in crew.values():c.set_play_rate(1.)
        yield from record(title,n,track=track)
        for role,c in crew.items():
            assert abs(c.get_position()-seconds-n/30.)<.065,(role,c.get_position(),seconds,n)
    if worklist:
        models={k:c.get_skeletal_mesh_asset().get_name() for k,c in crew.items()}
        (folder/'models.json').write_text(json.dumps(models,indent=1),'utf8')
        for cut in worklist:
            yield from shift(*cut)
        yield from pause(8)
        (folder/'trace.json').write_text(json.dumps(samples,indent=1),'utf8')
        for row in samples:
            with (folder/f"{row['i']:04d}.png").open('rb') as f:
                f.seek(-8,2)
                assert f.read(4)==b'IEND',row['i']
            assert row['view'] and abs(row['shift']-row['feed'])<.005,row
            if with_dock:
                assert abs(row['truck']-row['rider'])<.001 and abs(row['truck']-row['shift'])<.005,row
                if 'eyeDelta' in row:assert row['eyeDelta']<2.,row
            for ident in ('QC','Count01','Count03','Count04'):
                assert abs(row[ident]-row['shift'])<.05,(ident,row)
            assert abs(row['Band']-row['feed'])<.05,row
        for a,b in zip(samples,samples[1:]):
            if a['scene']==b['scene']:
                assert all(.032 < b[k]-a[k] < .035 for k in ('t','shift','feed')),(a,b)
        note('PASSED',len(samples))
        return
    yield from shift('carry',30.1,90,(-92,685,135),(-225,465,89),77.,112.3)
    yield from shift('corner',33.18,90,(32,1252,141),(-164,972,84),77.)
    yield from shift('assembly',3.5,105,(743,404,155),(700,550,124),53.)
    yield from shift('inspection',2.84,78,(-562,-403,160),(-484,-280,139),60.)
    yield from shift('packing',104.5,85,(749,-1237,148),(677,-1099,124),60.)
    # Resume regular third-person movement, including the weight shift
    # when the player releases forward and immediately holds back.
    reset(-328.,998.,-90.)
    look(-90.,-12.)
    player.set_actor_hidden_in_game(False)
    player.set_actor_enable_collision(True)
    player.character_movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
    yield from tap('V')
    run('FOV 84')
    yield from pause(20)
    assert not player.get_editor_property('FirstPerson')
    yield from record('reversal',108,{6:'W',49:'-W S',86:'-S'})
    assert player.get_actor_forward_vector().y>.95
    # Let the loaded handler choose his path relative to the stationary
    # player, with both collisions enabled.
    for c in crew.values():
        c.set_play_rate(0.)
        c.set_position(35.2,False)
    reset(71.,1000.,-90.)
    look(-90.,-36.)
    yield from pause(20)
    for c in crew.values():c.set_play_rate(1.)
    yield from record('passing',138)
    yield from pause(4)
    (folder/'trace.json').write_text(json.dumps(samples,indent=1),'utf8')
    absent=[i for i in range(len(samples)) if not (folder/f'{i:04d}.png').is_file()]
    assert not absent,absent[:30]
    d=[b['t']-a['t'] for a,b in zip(samples,samples[1:]) if a['scene']==b['scene']]
    note('frames',len(samples),'clock',min(d),max(d))
    assert min(d)>.032 and max(d)<.035
    assert {s['palette'] for s in samples}=={0,1,2}
    assert all(s['view'] for s in samples if s['scene'] in ('carry','corner','assembly','inspection','packing'))
    passed=[s for s in samples if s['scene']=='passing']
    assert len(passed)==138 and not any(s['view'] for s in passed)
    assert max(s['passOffset'][1] for s in passed)>60.
    assert max(math.dist(s['player'],passed[0]['player']) for s in passed)<.2
    assert max(math.dist(s['cam'],passed[0]['cam']) for s in passed)<.2
    assert pc.get_hud().get_editor_property('Progress')==3
    changes=[s['shown'] for s in samples if s['scene']=='panel']
    assert sorted(set(changes))==[0,1,2,3] and changes==sorted(changes)
    assert 17<=changes.index(1)<=23 and 62<=changes.index(2)<=68 and 106<=changes.index(3)<=112
    assert any(s['low'] for s in samples) and not samples[-1]['low']
    assert max(s['player'][2] for s in samples if s['scene']=='run')>144.
    assert max(s['speed'] for s in samples if s['scene']=='walk')>162.
    note('PASSED')

last_frame=None
def tick(dt):
    global last_frame
    try:
        world=ed.get_game_world()
        if not world:return
        t=gs.get_time_seconds(world)
        if t==last_frame:return
        last_frame=t
        next(seq)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    w=ed.get_game_world()
    for cmd in ('t.OverrideFPS 0','t.MaxFPS 16'):
        u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    levels.editor_request_end_play()
assert not ed.get_game_world()
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
seq=demo()
levels.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
