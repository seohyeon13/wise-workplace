"""Capture the running player camera in the live map, with deterministic clock and framing."""
from pathlib import Path
import unreal as u, json,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
log=saved/'campus-photos.log'
log.write_text('start\n','utf8')
site=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))
folder=root/'Review'/('Campus-'+site['revision'])
folder.mkdir(exist_ok=True)
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
presets={
 'south':(1.,[9100.,15450.,8744.],[0.,-717.,140.],63.),
 'overview':(2.,[-10843.,14117.,10448.],[-91.,-650.,499.],65.),
 'gate':(1.,[-714.,7076.,161.],[45.,5465.,381.],86.),
 'entrance':(1.,[2284.,8128.,374.],[-368.,5645.,294.],56.),
 'welcoming':(1.,[920.,5200.,163.],[146.,1662.,377.],65.),
 'headquarters':(2.,[874.,3769.,198.],[5084.,1519.,547.],56.),
 'lobby':(1.,[4057.,1383.,163.],[4846.,1049.,124.],71.),
 'lounge':(2.,[4190.,1011.,167.],[4439.,2183.,121.],75.),
 'courtyard':(2.,[-1140.,3873.,177.],[221.,1476.,249.],69.),
 'east':(1.,[2697.,696.,168.],[1200.,1107.,235.],64.),
 'exit':(2.,[790.,1100.,164.],[1989.,1100.,142.],69.),
 'workshop':(6.,[-211.,901.,173.],[-43.,-565.,161.],67.),
 'dock':(16.,[828.,-2162.,155.],[207.,-3036.,122.],73.),
 'dockDoor':(17.,[1761.,-2101.,164.],[748.,-2162.,106.],66.),
 'walk':(1.,[-1731.,2469.,161.],[-1861.,-822.,196.],72.),
 'west':(1.,[-1761.,2268.,164.],[-3737.,806.,286.],65.),
 'assembly':(1.,[-3911.,1066.,176.],[-5350.,-422.,181.],72.),
 'automation':(3.,[-4275.,1109.,266.],[-5509.,-435.,169.],67.),
 'robot':(2.6,[-4518.,678.,209.],[-4940.,319.,170.],54.),
 'assemblyNorth':(5.,[-4236.,-2177.,163.],[-3123.,-2158.,153.],65.),
 'tooling':(1.,[-3370.,-2774.,217.],[-5765.,-5003.,264.],63.),
 'power':(1.,[1616.,-3732.,201.],[-378.,-6303.,617.],73.),
 'cooling':(1.,[3491.,-4788.,1306.],[259.,-6579.,806.],59.),
 'shipping':(1.,[3107.,-435.,231.],[5462.,-3078.,336.],67.),
 'freight':(1.,[6722.,-1874.,163.],[5128.,-3818.,196.],61.),
 'storage':(2.,[7748.,-1884.,162.],[6064.,-617.,184.],73.),
 'park':(2.,[3227.,4933.,171.],[4669.,5555.,166.],74.),
 'bike':(2.,[1267.,5367.,158.],[2212.,4645.,123.],61.),
 'parking':(1.,[-2279.,5367.,166.],[-5136.,5526.,144.],67.),
 'directory':(1.,[1456.,5005.,148.],[1112.,4816.,151.],56.),
 'aerial':(2.,[136.,6211.,14407.],[0.,-987.,0.],71.),
 'north':(2.,[6861.,-13325.,6713.],[0.,-698.,24.],74.),
 'approach':(1.,[-1100.,7708.,232.],[-174.,4180.,279.],61.),
 'entryPath':(1.,[-688.,4762.,180.],[-570.,1950.,295.],69.),
 'guard':(1.,[1844.,6083.,165.],[846.,5770.,173.],58.),
 'receiving':(1.,[3917.,-3048.,155.],[4172.,-4580.,131.],72.),
 'cart':(1.,[-4606.,-1762.,234.],[-4955.,-1273.,159.],55.),
}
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
    subjects={}
    for a in gs.get_all_actors_of_class(world,u.SkeletalMeshActor):
        k=a.get_actor_label()
        if not k.startswith(('Shift_','Dock_','Campus_')):continue
        c=a.get_component_by_class(u.SkeletalMeshComponent);c.set_play_rate(0.)
        subjects[k]=c
    assert 'Campus_RollerCell00' in subjects,list(subjects)
    pawn.character_movement.disable_movement()
    pawn.set_actor_enable_collision(False)
    pawn.set_actor_hidden_in_game(True)
    run('Input.+key V')
    yield
    run('Input.-key V')
    yield from wait(16)
    assert pawn.get_editor_property('FirstPerson')
    jobs=saved/'campus-cameras.json'
    views=presets
    if jobs.exists():
        spec=json.loads(jobs.read_text('utf-8-sig'))
        views={k:presets[k] for k in spec} if isinstance(spec,list) else spec
    manifest=folder/'cameras.json'
    heights={}
    index=json.loads(manifest.read_text('utf8')) if manifest.is_file() else {}
    for label,(t,position,focus,fov) in views.items():
        run('r.ViewDistanceScale '+('8' if position[2]>1960. else '1'))
        for k,c in subjects.items():
            u0=t
            if k.startswith('Campus_Cooling'):u0=(t+int(k[-1])*.133)%1.
            if k.startswith('Campus_Roller'):u0=(t+int(k[-1])*2.461)%7.
            c.set_position(u0,False)
        eye=u.Vector(*position)
        target=u.MathLibrary.find_look_at_rotation(eye,u.Vector(*focus))
        pawn.set_actor_location(eye-u.Vector(0,0,74.),False,True)
        pc.set_control_rotation(target)
        run('FOV '+str(float(fov)))
        yield from wait(4)
        for _ in range(8):
            offset=eye-cam.get_camera_location()
            if offset.length()<.025:break
            pawn.set_actor_location(pawn.get_actor_location()+offset,False,True)
            yield from wait(3)
        yield from wait(26 if position[2]>2400. else 15)
        p=cam.get_camera_location()
        err=(p-eye).length()
        note(label,t,str(p),cam.get_fov_angle(),err)
        assert err<.4,(label,p,eye)
        output=folder/(label+'.png')
        before=output.stat().st_mtime_ns if output.is_file() else None
        run('Shot filename='+output.as_posix()+' -nosuffix')
        for _ in range(180):
            yield
            try:
                if output.stat().st_mtime_ns==before:continue
                with output.open('rb') as f:
                    f.seek(-8,2)
                    if f.read(4)==b'IEND':break
            except OSError:pass
        else:raise AssertionError(output)
        index[label]=views[label]
        manifest.write_text(json.dumps(index,indent=1),'utf8')
    note('PASSED',len(views))
last_frame=None
def tick(dt):
    global last_frame
    try:
        world=ed.get_game_world()
        if not world:return
        t=gs.get_time_seconds(world)
        if t==last_frame:return
        last_frame=t
        next(seq);return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    world=ed.get_game_world()
    if world:
        for cmd in ('t.OverrideFPS 0','t.MaxFPS 16','r.ViewDistanceScale 1'):u.SystemLibrary.execute_console_command(world,cmd,gs.get_player_controller(world,0))
    levels.editor_request_end_play()
assert not ed.get_game_world()
seq=shots()
levels.editor_request_begin_play()
handle=u.register_slate_post_tick_callback(tick)
