"""Fixed-pose stock and work-cell photos. Only an editor capture uses this module."""
from pathlib import Path
import json,unreal as u,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
data=root/'Saved'
series=(data/'work-series.txt').read_text('utf8').strip()
assert series.isidentifier() and series.startswith('stock')
site=json.loads((root/'SourceArt/Press/Flow/site.json').read_text('utf8'))
where={row['key']:row['xyz'] for row in site['actors']}
views=[]
def add(label,eye,aim,lens=61):
    views.append((label,eye,aim,lens))
add('entry',site['entry'],site['look'],90)
for i,(k,l) in enumerate(zip([23,25,28,31],[24,26,29,32]),1):
    for key,noun in [(k,'flat'),(l,'formed')]:
        x,y,z=where['Prop_%03d'%key]
        at=noun+str(i)
        if noun=='flat':add(at,[x+132,y-51,155],[x,y,31],53)
        else:add(at,[x+88,y+37,149],[x,y,33],52)
add('lot',[-453,-225,118],[-557,-194,37],46)
add('bin',[-439,-573,118],[-495,-556,37],53)
add('source',[-209,-1311,162],[-233,-1612,56],66)
add('cell',[-274,-363,161],[-598,-373,97],74)
add('side',[-421,144,171],[-566,331,48],69)
add('die',[-431,-380,124],[-611,-398,106],44)
add('roller',[-222,-232,143],[-48,-188,98],62)
add('gage',[472,849,150],[623,768,91],67)
add('work',[-318,671,156],[-605,602,116],87)
add('packing',[405,-901,144],[751,-1310,100],67)
high=series.startswith('stockBench')
if high:
    views=[]
    for i,(k,l) in enumerate(zip([23,25,28,31],[24,26,29,32]),1):
        for key,noun in [(k,'flat'),(l,'formed')]:
            x,y,z=where['Prop_%03d'%key]
            if noun=='flat':
                add(noun+str(i),[x+148,y-36,211],[x,y,60],65)
            else:
                add(noun+str(i),[x+106,y+18,186],[x,y,68],70)
    add('intake',[-464,-154,154],[-536,-196,79],44)
    add('dispatch',[-425,-569,138],[-488,-553,79],44)
    add('line',[-287,526,169],[-546,719,80],78)
    add('change',[-363,-313,154],[-571,-113,83],62)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lev=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
assert not ed.get_game_world()
log=data/'stock-capture.log'
log.write_text(series+'\n','utf8')
def note(val):
    with log.open('a',encoding='utf8') as f:f.write(str(val)+'\n')
def file(label):return root/'Review'/(series+'_'+label+'.png')
for label,_,_,_ in views:assert not file(label).exists(),label
gs=u.GameplayStatics
lev.editor_request_begin_play()
frame=timeout=0
rows=[]
def cleanup(dt):
    if not ed.get_game_world():
        u.unregister_slate_post_tick_callback(tail)
        note('closed')
def tick(dt):
    global frame,timeout,tail
    try:
        w=ed.get_game_world()
        if not w:
            timeout+=1
            if timeout>400:raise RuntimeError('PIE did not start')
            return
        frame+=1
        if frame<10:return
        pc=gs.get_player_controller(w,0)
        pawn=gs.get_player_pawn(w,0)
        def run(cmd):u.SystemLibrary.execute_console_command(w,cmd,pc)
        if frame==10:
            run('DisableAllScreenMessages');run('ShowHUD')
            run('r.AntiAliasingMethod 2');run('r.TemporalAA.Quality 2');run('r.Tonemapper.Sharpen 0.38')
            pawn.get_editor_property('character_movement').disable_movement()
        if frame<14:return
        idx,phase=divmod(frame-14,44)
        if idx<len(views):
            label,p,t,fov=views[idx]
            if phase==0:
                pawn.set_actor_location(u.Vector(*p)-u.Vector(0,0,73.85),False,True)
                pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(u.Vector(*p),u.Vector(*t)))
                run('FOV '+str(fov))
            if phase==39:
                cam=gs.get_player_camera_manager(w,0)
                pos=cam.get_camera_location();r=cam.get_camera_rotation()
                row=[label]+[round(float(x),3) for x in (pos.x,pos.y,pos.z,r.pitch,r.yaw,r.roll,cam.get_fov_angle())]
                rows.append(row)
                note(row)
                run('Shot filename='+file(label).as_posix()+' -nosuffix')
            return
        if idx==len(views) and phase<5:return
        assert len(rows)==len(views) and all(file(v[0]).is_file() for v in views)
        (data/(series+'_poses.json')).write_text(json.dumps(rows,indent=1),'utf8')
        reference='stockBench0' if high else 'stock0'
        if series!=reference:assert rows==json.loads((data/(reference+'_poses.json')).read_text('utf8'))
        note('PASSED')
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    lev.editor_request_end_play()
    tail=u.register_slate_post_tick_callback(cleanup)
handle=u.register_slate_post_tick_callback(tick)

