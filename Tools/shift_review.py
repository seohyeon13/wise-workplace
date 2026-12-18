"""Review the actual imported shift through a temporary first-person game camera.
Matching camera placements for the baseline and new cast, with sampled UE grips.
"""
from pathlib import Path
import unreal as u
import json,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
detail=globals().get('cell_views')
dock=globals().get('dock_views')
prefix='dock' if dock else 'cells' if detail else 'cast'
log=saved/(prefix+'-photos.log')
log.write_text('start\n','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
def shots():
    def wait(n):
        for _ in range(n):yield
    yield from wait(16)
    world=ed.get_game_world()
    pc=gs.get_player_controller(world,0)
    cam=gs.get_player_camera_manager(world,0)
    pawn=gs.get_player_pawn(world,0)
    def run(cmd):u.SystemLibrary.execute_console_command(world,cmd,pc)
    for cmd in ('DisableAllScreenMessages','ShowHUD','r.AntiAliasingMethod 2','r.TemporalAA.Quality 2',
                'r.Tonemapper.Sharpen 0.38','t.OverrideFPS 24','t.MaxFPS 30'):run(cmd)
    actors={}
    background=[]
    for actor in gs.get_all_actors_of_class(world,u.SkeletalMeshActor):
        k=actor.get_actor_label()
        if not k.startswith(('Shift_','Dock_')):continue
        comp=actor.get_component_by_class(u.SkeletalMeshComponent)
        comp.set_play_rate(0.)
        # Through the open portal the truck must match the floor clock,
        # even in closeups whose numeric readback covers floor actors only.
        if not dock and k.startswith('Dock_'):
            background.append(comp)
            continue
        actors[k[6:] if k.startswith('Shift_') else k]=comp
    mesh=actors['Press'].get_skeletal_mesh_asset().get_name()
    rev=mesh[len('SK_ShiftPress'):]
    folder=root/'Review'/(('Workcells-' if detail else 'Crew-')+rev)
    if dock:
        rev=json.loads((root/'SourceArt/Press/Crew/dock.json').read_text('utf8'))['version']
        folder=root/'Review'/('Dock-'+rev)
    folder.mkdir(exist_ok=True)
    note(folder,len(actors))
    assert len(actors)==(16 if dock else 14)
    pawn.character_movement.disable_movement()
    pawn.set_actor_enable_collision(False)
    pawn.set_actor_hidden_in_game(True)
    run('Input.+key V')
    yield
    run('Input.-key V')
    yield from wait(13)
    assert pawn.get_editor_property('FirstPerson')
    def views(file):
        return {v[0]:v[1:5] for v in json.loads((root/'SourceArt/Press/Crew'/file).read_text('utf8'))}
    all_views=views('views.json')
    selection={k:all_views[k] for k in ['line','face','toPress','load','north','qcDesk','south','close','assembly','service']}
    selection.update({
        'first':[1.58,[-355,-547,145],[-493,-706,101],60.],
        'press':[8.59,[-401,268,147],[-519,109,105],57.],
        'check':[8.49,[-571,235,154],[-492,116,129],54.],
        'bench':[8.2,[743,404,157],[693,549,128],50.],
        'inspectDesk':[55.57,[710,999,149],[685,857,116],56.],
        'runner':[31.1,[-112,903,153],[-226,763,97],68.],
        'cornerIn':[33.5,[28,1236,143],[-164,972,94],48.],
        'cornerMid':[34.76,[28,1236,143],[-164,972,94],48.],
        'cornerOut':[36.,[28,1236,143],[-164,972,94],48.],
        'cornerSide':[34.79,[-372,1214,144],[-166,952,90],51.],
        'wrist':[9.2,[-394,-240,166],[-390,-368,126],62.],
        'packing':[105.9,[749,-1237,148],[677,-1099,118],54.],
        'foldStart':[104.75,[728,-1189,161],[707,-1102,107],39.],
        'foldSide':[105.54,[748,-1193,158],[708,-1102,107],38.],
        'foldEnd':[106.4,[728,-1189,161],[707,-1102,107],39.],
        'withdraw':[106.92,[728,-1189,161],[707,-1102,107],39.],
        'send':[109.97,[734,-1189,143],[710,-1102,96],41.],
        'visor':[3.64,[-562,777,157],[-498,821,153],43.],
        'inspection':[3.72,[-562,-403,160],[-484,-280,131],56.],
        'aisle':[2.12,[-331,1012,159],[-470,521,118],77.]
    })
    grip=views('grip-views.json')
    tests='button hold screw1 screwside screw2 drillbit inspect inspect2 inspect3 inspect4 terminal logbook2 logbook3'.split()
    if not dock and rev!='D':
        for k in tests:selection[k]=grip[k]
        tests+=['foldStart','foldSide','foldEnd','withdraw','send']
    if detail:
        selection=detail
        tests=set(selection)
    if dock:
        selection=dock
        tests=set(selection)
    snapshots={}
    cameras=[]
    def coords(p):return [round(q,4) for q in (p.x,p.y,p.z)]
    for label,(t,position,focus,fov) in selection.items():
        for c in (*actors.values(),*background):c.set_position(t,False)
        eye=u.Vector(*position)
        target=u.MathLibrary.find_look_at_rotation(eye,u.Vector(*focus))
        pawn.set_actor_location(eye-u.Vector(0,0,74.),False,True)
        pc.set_control_rotation(target)
        run('FOV '+str(float(fov)))
        yield from wait(3)
        for _ in range(6):
            offset=eye-cam.get_camera_location()
            if offset.length()<.02:break
            pawn.set_actor_location(pawn.get_actor_location()+offset,False,True)
            yield from wait(3)
        yield from wait(9)
        p=cam.get_camera_location()
        note(label,t,coords(p),cam.get_fov_angle())
        assert (p-eye).length()<.12,(label,p,eye)
        angle=cam.get_camera_rotation()
        cameras.append([label,t,coords(p),[round(angle.yaw,4),round(angle.pitch,4)],cam.get_fov_angle()])
        if label in tests:
            actors_at={}
            for role,c in actors.items():
                if dock and not role.startswith('Dock_'):continue
                if not detail and role in ('Drive','Hydro','Feed','Signed'):continue
                transforms={str(c.get_bone_name(i)):c.get_socket_transform(c.get_bone_name(i),u.RelativeTransformSpace.RTS_WORLD)
                            for i in range(c.get_num_bones())}
                def quat(q):return [round(z,7) for z in (q.x,q.y,q.z,q.w)]
                actors_at[role]=dict(time=c.get_position(),bones={k:coords(v.translation) for k,v in transforms.items()},
                        quat={k:quat(v.rotation) for k,v in transforms.items()},scale={k:coords(v.scale3d) for k,v in transforms.items()})
            if detail:
                hud=pc.get_hud()
                for ident,role in [('QC','Trace'),('Band','Feed'),('Count01','Trace'),('Count03','Trace'),('Count04','Trace')]:
                    face=hud.get_editor_property('Screen'+ident).get_material(0)
                    assert isinstance(face,u.MaterialInstanceDynamic),(ident,face)
                    clock=face.get_scalar_parameter_value('Clock')
                    note('dials',ident,round(clock,4))
                    assert abs(clock-actors_at[role]['time'])<.005,(role,clock,t)
                    actors_at[role]['screenTime']=clock
            snapshots[label]=actors_at
        output=folder/(label+'.png')
        previous=output.stat().st_mtime_ns if output.is_file() else None
        run('Shot filename='+output.as_posix()+' -nosuffix')
        # The render thread may be several ticks behind under memory pressure.
        # Wait for the new file to finish before changing the view or exiting PIE.
        for _ in range(160):
            yield
            try:
                if output.stat().st_mtime_ns==previous:continue
                with output.open('rb') as f:
                    f.seek(-8,2)
                    if f.read(4)==b'IEND':break
            except OSError:pass
        else:raise AssertionError(output)
    if snapshots:(saved/(prefix+rev+'_actors.json')).write_text(json.dumps(snapshots),'utf8')
    (folder/'cameras.json').write_text(json.dumps(cameras,indent=1),'utf8')
    note('PASSED',len(cameras))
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
    for cmd in ('t.OverrideFPS 0','t.MaxFPS 16'):u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    levels.editor_request_end_play()
assert not ed.get_game_world()
seq=shots()
levels.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
