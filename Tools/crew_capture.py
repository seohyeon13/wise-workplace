"""Freeze only the inspection copy of the shift for matched UE photographs.
The release level starts all clips on its own. No capture data is a runtime dependency.
"""
import unreal as u,json,traceback
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
data=root/'Saved'
series=(data/'crew-series.txt').read_text('utf8').strip()
assert series.isidentifier() and series.startswith('crew')
source=root/'SourceArt/Press'
fields=series.split('_')
name=fields[0]
drive=name.startswith('crewDrive')
timeline=name.startswith('crewPhase')
gate=name.startswith('crewGate')
file=source/('Crew/gate-views.json' if gate else 'Crew/phase-views.json' if timeline else 'Crew/drive-views.json' if drive else 'Crew/views.json')
guard=name.startswith('crewGuard')
if guard:file=source/'Crew/guard-views.json'
grip=name.startswith('crewGrip')
if grip:file=source/'Crew/grip-views.json'
demo=name.startswith('crewDemo')
shop=name.startswith('crewShop')
focus=name.startswith('crewFocus')
if focus:file=source/'Crew/focus-views.json'
deck=name.startswith('crewDeck')
if deck:file=source/'Crew/deck-views.json'
tablet=name.startswith('crewLog')
if tablet:file=source/'Crew/log-views.json'
if demo:file=source/'Crew/demo-views.json'
if shop:file=source/'Crew/shop-views.json'
views=json.loads(file.read_text('utf8'))
layout=json.loads((source/'Flow/site.json').read_text('utf8'))
for row in views:
    if row[2] is None:row[2:4]=[layout['entry'],layout['look']]
if len(fields)>1:views=[v for v in views if v[0] in fields[1:]]
assert views
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lev=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
assert not ed.get_game_world()
log=data/'crew-capture.log'
log.write_text(series+'\n','utf8')
def note(*vals):
    with log.open('a',encoding='utf8') as f:f.write(' '.join(map(str,vals))+'\n')
def photo(label):return root/'Review'/(name+'_'+label+'.png')
for label,*_ in views:assert not photo(label).exists(),label
gs=u.GameplayStatics
if name=='crewGuard0':
    previous_rig='/Game/SafeFactory/Press/Crew/SK_ShiftTraceB'
    old_mesh=u.EditorAssetLibrary.load_asset(previous_rig)
    old_clip=u.EditorAssetLibrary.load_asset(previous_rig+'_Anim')
    assert old_mesh and old_clip and old_clip.get_editor_property('skeleton')==old_mesh.get_editor_property('skeleton'),(old_mesh,old_clip)
lev.editor_request_begin_play()
frame=timeout=0
rows=[];detail={};rigs={}
def roll(v):return [round(q,4) for q in (v.x,v.y,v.z)]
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
            if timeout>750:raise RuntimeError('PIE did not start')
            return
        frame+=1
        if frame<10:return
        pc=gs.get_player_controller(w,0)
        pawn=gs.get_player_pawn(w,0)
        def run(cmd):u.SystemLibrary.execute_console_command(w,cmd,pc)
        if frame==10:
            run('DisableAllScreenMessages')
            if not demo:run('ShowHUD')
            run('r.AntiAliasingMethod 2');run('r.TemporalAA.Quality 2');run('r.Tonemapper.Sharpen 0.38')
            pawn.get_editor_property('character_movement').disable_movement()
            for actor in gs.get_all_actors_of_class(w,u.SkeletalMeshActor):
                roles=[str(tag)[6:] for tag in actor.get_editor_property('tags') if str(tag).startswith('Shift_')]
                if not roles:continue
                comp=actor.get_component_by_class(u.SkeletalMeshComponent)
                if name=='crewGuard0' and roles[0]=='Trace':
                    # Additional clear sight line for the previous version, in the
                    # temporary PIE copy only. Preserve both original on-disk takes.
                    materials=comp.get_materials()
                    comp.set_skeletal_mesh_asset(old_mesh)
                    comp.override_animation_data(old_clip,True,True,0.,1.)
                    for j,item in enumerate(materials):comp.set_material(j,item)
                comp.set_play_rate(0.)
                rigs[roles[0]]=comp
            note('Found actors',sorted(rigs))
        if frame<14:return
        idx,phase=divmod(frame-14,36)
        if idx<len(views):
            label,t,p,aim,fov,_=views[idx]
            if phase==0:
                pawn.set_actor_location(u.Vector(*p)-u.Vector(0,0,73.85),False,True)
                pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(u.Vector(*p),u.Vector(*aim)))
                run('FOV '+str(fov))
                for role,c in rigs.items():c.set_position(t,False)
            if tablet:
                button,expected={'wrong':('Three',0),'off':('One',1),'lock':('Two',2),
                    'tag':('Three',3),'reset':('R',0)}.get(label,('',0))
                if phase in (3,4) and button:run(('Input.+key ' if phase==3 else 'Input.-key ')+button)
                if phase==29:
                    progress=pc.get_hud().get_editor_property('Progress')
                    assert progress==expected,(label,progress,expected)
                    note('tablet',label,button,progress)
            if phase==31:
                cam=gs.get_player_camera_manager(w,0)
                pos=cam.get_camera_location();r=cam.get_camera_rotation()
                row=[label]+[round(float(x),3) for x in (pos.x,pos.y,pos.z,r.pitch,r.yaw,r.roll,cam.get_fov_angle())]
                rows.append(row)
                note(idx,label,round(t,3))
                if rigs:
                    detail[label]={}
                    for role,c in rigs.items():
                        bones=[str(c.get_bone_name(i)) for i in range(c.get_num_bones())]
                        record=dict(time=c.get_position(),bones={b:roll(c.get_socket_location(b)) for b in bones})
                        mid,radius=c.get_owner().get_actor_bounds(False)
                        record['bounds']=[roll(mid),roll(radius)]
                        if hasattr(c,'get_predicted_lod_level'):record['lod']=c.get_predicted_lod_level()
                        if role in ('Feed','Drive','Hydro','Trace') or grip:
                            transforms={k:c.get_socket_transform(k,u.RelativeTransformSpace.RTS_WORLD) for k in bones}
                            def quat(q):return [round(v,7) for v in (q.x,q.y,q.z,q.w)]
                            record['quat']={k:quat(v.rotation) for k,v in transforms.items()}
                            record['scale']={k:roll(v.scale3d) for k,v in transforms.items()}
                        detail[label][role]=record
                run('Shot filename='+photo(label).as_posix()+' -nosuffix')
            return
        if idx==len(views) and phase<5:return
        assert len(rows)==len(views) and all(photo(v[0]).is_file() for v in views)
        for typ,values in [('poses',rows),('actors',detail)]:
            f=data/(name+'_'+typ+'.json')
            if f.is_file():
                previous=json.loads(f.read_text('utf8'))
                if isinstance(values,dict):values=dict(previous,**values)
                else:values=previous+values
            f.write_text(json.dumps(values,indent=1),'utf8')
        default=next((v[0] for v in views if v[0]=='entry'),'')
        ref='crewGate0' if gate else 'crewPhase0' if timeline else 'crewDrive0' if drive else 'crew0'
        if guard:ref='crewGuard0'
        if grip:ref='crewGrip0'
        if demo:ref='crewDemo0'
        if shop:ref='crewShop0'
        if focus:ref='crewFocus0'
        if deck:ref='crewDeck0'
        if tablet:ref='crewLog0'
        if name!=ref and (data/(ref+'_poses.json')).is_file():
            baseline={r[0]:r for r in json.loads((data/(ref+'_poses.json')).read_text('utf8'))}
            for r in rows:
                if r[0] in baseline:assert r==baseline[r[0]],(r,baseline[r[0]])
        note('PASSED')
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(handle)
    lev.editor_request_end_play()
    tail=u.register_slate_post_tick_callback(cleanup)
handle=u.register_slate_post_tick_callback(tick)

