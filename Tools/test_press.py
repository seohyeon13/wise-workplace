"""PIE test for S01. Runs only in Editor, never included in the game."""
import unreal as u, traceback
import runpy,json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved/pie.txt'
log.write_text('',encoding='utf8')
def report(value):
    with log.open('a',encoding='utf8') as f: f.write(str(value)+'\n')
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
runpy.run_path(str(root/'Tools/check_press.py'))
series='workshop' if any(a.get_actor_label()=='Factory_Overhead' for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()) else 'game'
preview='surface_session.py' in u.SystemLibrary.get_command_line()
if preview and (root/'Saved/series.txt').exists():
    series=(root/'Saved/series.txt').read_text().strip()
    assert series.isidentifier()
flow=any(a.get_actor_label()=='Flow_Crown' for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors())
if flow:
    flow_site=json.loads((root/'SourceArt/Press/Flow/site.json').read_text('utf8'))
walk_path=root/'SourceArt/Press/Flow/walk.json'
walking=json.loads(walk_path.read_text('utf8')) if flow and walk_path.exists() else None
camera_log=[]
walker=None
u.EditorPythonScripting.set_keep_python_script_alive(True)
results=[]
crew_rec=[]
report(str(ed.get_editor_world().get_world_settings().get_editor_property('default_game_mode')))
levels.editor_request_begin_play()
frame=0
waiting=0
def test(dt):
    global frame,waiting,walker
    try:
        world=ed.get_game_world()
        if not world:
            waiting+=1
            if waiting>350: raise RuntimeError('No PIE world')
            return
        frame+=1
        if frame<10:return
        gs=u.GameplayStatics
        pc=gs.get_player_controller(world,0)
        pawn=gs.get_player_pawn(world,0)
        hud=pc.get_hud()
        def fixed_view(here,there):
            # Only the reproducible close-up and catalogue cameras are locked.
            # The initial shot and the separate real-input walk test use physics.
            origin=u.Vector(*here)
            loc=u.Vector(*here)
            if walking:
                pawn.get_editor_property('character_movement').disable_movement()
                loc.z-=walking['eye']
            pawn.set_actor_location(loc,False,True)
            pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(origin,u.Vector(*there)))
        def camera(name):
            cam=gs.get_player_camera_manager(world,0)
            point=cam.get_camera_location();r=cam.get_camera_rotation()
            camera_log.append([name,[point.x,point.y,point.z],[r.pitch,r.yaw,r.roll],cam.get_fov_angle()])
        def execute(cmd):
            u.SystemLibrary.execute_console_command(world,cmd,pc)
        if frame==10:
            report((str(world),str(pawn),str(hud),str(pawn.get_actor_location())))
            if walking:assert pawn.get_class().get_name()==walking['operator'],pawn.get_class().get_name()
            execute('DisableAllScreenMessages')
            execute('ShowHUD')
        if frame in [36,68,122,174] or (series.startswith('mill') and frame==216):
            name={36:'before',68:'after',122:'retry',174:'complete',216:'equipment'}[frame]
            camera(name)
            dest=root/'Review'/f'{series}_{name}.png'
            if dest.exists(): dest=root/'Saved'/f'retest_{name}.png'
            execute(f'Shot filename={dest.as_posix()} -nosuffix')
        if frame==44:execute('ShowHUD')
        if series.startswith('mill') and frame in [198,227]:execute('ShowHUD')
        if frame==94:
            if walking:fixed_view([-345,-280,160],[-635,-380,145])
            else:pawn.set_actor_location(u.Vector(-345,-280,160),False,True)
            if flow:
                pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(u.Vector(*flow_site['original_entry']),u.Vector(*flow_site['original_look'])))
        for at,key in [(77,'One'),(102,'Three'),(128,'One'),(141,'Two'),(154,'Three'),(182,'R'),(195,'One'),(210,'Two'),(225,'Three'),(245,'R')]:
            if frame==at: execute('Input.+key '+key)
            if frame==at+1: execute('Input.-key '+key)
            if frame==at+8:
                result=[hud.get_editor_property(p) for p in ['Progress','Mistakes','Notice']]
                report([at,key]+result)
                results.append(result)
                if (root/'SourceArt/Press/Crew/shift.json').is_file():
                    rig={}
                    for actor in gs.get_all_actors_of_class(world,u.SkeletalMeshActor):
                        tags=[str(a) for a in actor.get_editor_property('tags') if str(a).startswith('Shift_')]
                        if not tags:continue
                        role=tags[0][6:]
                        c=actor.get_component_by_class(u.SkeletalMeshComponent)
                        loc=c.get_socket_location('belt' if c.does_socket_exist('belt') else 'root')
                        rig[role]=[round(c.get_position(),5),bool(actor.get_editor_property('hidden')),
                                  [round(v,3) for v in (loc.x,loc.y,loc.z)]]
                    if rig:
                        crew_rec.append(dict(at=at,key=key,progress=result[0],actors=rig))
                        assert rig['Signed'][1]==(result[0]!=3) and rig['Service'][1]==(result[0]==3),(at,result,rig)
        if flow and series.startswith('millFlow'):
            if frame==255:execute('ShowHUD')
            extras=[('banks',[-301,-1201,167],[-253,276,151]),('auto',[-326,-801,162],[-10,-569,146]),
                    ('freight',[275,987,166],[296,-1157,128]),('join',[385,-953,165],[679,-81,142]),
                    ('oldview',flow_site['original_entry'],flow_site['original_look'])]
            for ii,(name,here,there) in enumerate(extras):
                at=260+ii*51
                if frame==at:
                    fixed_view(here,there)
                if frame==at+44:
                    camera(name)
                    dest=root/'Review'/f'{series}_{name}.png'
                    if dest.exists():dest=root/'Saved'/f'retest_{name}.png'
                    execute(f'Shot filename={dest.as_posix()} -nosuffix')
            if frame<519:return
            if walking:
                if walker is None:
                    run_controller=runpy.run_path(str(root/'Tools/flow_play.py'))['Walker']
                    walker=run_controller(root,pawn,pc,hud,execute,walking)
                if not walker.step():return
        if frame<260:return
        expected=[[0,0,1],[0,1,2],[1,1,0],[2,1,0],[3,1,0],[0,0,0],[1,0,0],[2,0,0],[3,0,0],[0,0,0]]
        assert results==expected,results
        if crew_rec:
            (root/'Review/crew-input.json').write_text(json.dumps(crew_rec,indent=1),'utf8')
            assert len(crew_rec)==10
            assert len({tuple(s['actors']['Press'][2]) for s in crew_rec})>=6
            for s in crew_rec:
                times=[s['actors'][k][0] for k in ['Runner','Press','Quality','Trace','Service','Signed','Packing','Dispatch']]
                assert max(times)-min(times)<.04,times
        (root/'Saved'/(series+'_poses.json')).write_text(json.dumps(camera_log,indent=1),'utf8')
        report('PASSED')
    except Exception: report(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    levels.editor_request_end_play()
    global cleanup
    cleanup=u.register_slate_post_tick_callback(finish)
def finish(dt):
    if not ed.get_game_world():
        u.unregister_slate_post_tick_callback(cleanup)
        if not preview:u.EditorPythonScripting.set_keep_python_script_alive(False)
handle=u.register_slate_post_tick_callback(test)
