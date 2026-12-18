"""Matched PIE captures for S01. Physical key events are used, including the retry/reset cases."""
from pathlib import Path
import unreal as u, json,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
data=root/'Saved'
review=root/'Review'
edition=(data/'lesson-series.txt').read_text('utf8').strip()
assert edition.isidentifier() and edition.startswith('panel')
old=edition=='panel0'
out=data/'lesson-test.txt'
out.write_text('start '+edition+'\n','utf8')
def note(x):
    with out.open('a',encoding='utf8') as f:f.write(str(x)+'\n')
camlist={'detail':([-517,-286,136],[-585,-290,125],60),
         'oblique':([-488,-218,151],[-589,-299,128],58),
         'bay':([-342,-256,161],[-630,-389,144],70)}
keys={83:'Three',114:'One',150:'Two',188:'Three',306:'R',347:'Two'}
shots={68:('detail',0),102:('wrong',0),138:('off',1),173:('lock',2),
       217:('tag',3),257:('oblique',3),296:('bay',3),337:('reset',0)}
moves={12:'detail',222:'oblique',262:'bay',300:'detail'}
aux=edition.startswith('panelRow')
if aux:
    shots={};moves={};keys={67:'One',111:'R'}
    camlist['screen']=([-506,-330,121],[-590,-334,113],45)
    camlist['screenOff']=camlist['screen']
    for i,y in [(1,-910),(3,115),(4,621)]:
        camlist['cp0'+str(i)]=([-463,y+161,146],[-592,y+90,120],55)
    camlist['line']=([-328,998,164],[-304,-206,151],90)
    for i,key in enumerate(('screen','screenOff','cp01','cp03','cp04','line')):
        moves[12+48*i]=key
        shots[53+48*i]=(key,int(i==1))
targets=('Live','Stop','Lock','Tag')
classes={} if old else {name:u.EditorAssetLibrary.load_blueprint_class(
    '/Game/SafeFactory/Press/Training/BP_Panel'+name) for name in targets}
assert all(classes.values())
for name,state in shots.values():assert not (review/(edition+'_'+name+'.png')).exists(),name
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not ed.get_game_world()
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
gs=u.GameplayStatics
level.editor_request_begin_play()
frame=0
timeout=0
row=[]
def finish(dt):
    if not ed.get_game_world():
        u.unregister_slate_post_tick_callback(cleanup)
        note('closed')
def tick(dt):
    global frame,timeout,cleanup
    try:
        w=ed.get_game_world()
        if not w:
            timeout+=1
            if timeout>520:raise ValueError('PIE did not start')
            return
        frame+=1
        if frame<10:return
        pc=gs.get_player_controller(w,0)
        pawn=gs.get_player_pawn(w,0)
        hud=pc.get_hud()
        def run(cmd):u.SystemLibrary.execute_console_command(w,cmd,pc)
        if frame==10:
            assert pawn.get_class().get_name()=='BP_FloorOperator_C'
            if edition not in ('panel0','panel1','panelRow1','panel2','panelRow2','panel3','panelRow3'):
                run('r.AntiAliasingMethod 2')
                run('r.TemporalAA.Quality 2')
                run('r.Tonemapper.Sharpen 0.38')
            run('DisableAllScreenMessages');run('ShowHUD')
            pawn.get_editor_property('character_movement').disable_movement()
        if frame in moves:
            key=moves[frame]
            p,t,fov=camlist[key]
            pawn.set_actor_location(u.Vector(p[0],p[1],p[2]-73.85),False,True)
            pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(u.Vector(*p),u.Vector(*t)))
            run('FOV '+str(fov))
        if frame in keys:run('Input.+key '+keys[frame])
        if frame-1 in keys:run('Input.-key '+keys[frame-1])
        if frame in shots:
            label,expect=shots[frame]
            cam=gs.get_player_camera_manager(w,0)
            p=cam.get_camera_location();r=cam.get_camera_rotation()
            actual=[hud.get_editor_property(k) for k in ('Progress','Mistakes','Notice')]
            state=[]
            if not old:
                for key in targets:
                    cls=classes[key]
                    entity=gs.get_actor_of_class(w,cls)
                    assert entity,key
                    state.append(not bool(entity.get_editor_property('hidden')))
            pose=[round(x,3) for x in (p.x,p.y,p.z,r.yaw,r.pitch,r.roll,cam.get_fov_angle())]
            row.append(dict(label=label,camera=pose,hud=actual,visible=state))
            note(row[-1])
            if not old:assert state==[expect==0,expect>=1,expect>=2,expect==3],row[-1]
            assert actual==[expect,0 if aux or label in ('detail','reset') else 1,2 if label=='wrong' else 0],row[-1]
            file=review/(edition+'_'+label+'.png')
            run('Shot filename='+file.as_posix()+' -nosuffix')
        if frame<365:return
        assert hud.get_editor_property('Progress')==0 and hud.get_editor_property('Mistakes')==int(not aux)
        assert len(row)==len(shots)
        assert all((review/(edition+'_'+r['label']+'.png')).is_file() for r in row)
        if not old and edition!='panelRow1':
            base=json.loads((data/('panelRow1_poses.json' if aux else 'panel0_poses.json')).read_text('utf8'))
            assert [(r['label'],r['camera']) for r in row]==[(r['label'],r['camera']) for r in base]
        (data/(edition+'_poses.json')).write_text(json.dumps(row,indent=1),'utf8')
        note('PASSED')
    except Exception: note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    level.editor_request_end_play()
    cleanup=u.register_slate_post_tick_callback(finish)
handle=u.register_slate_post_tick_callback(tick)
