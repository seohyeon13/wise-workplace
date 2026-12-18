"""Observe a full, unpaused PIE cycle including rollover. Do not seek or inject any transforms."""
from pathlib import Path
import json,unreal as u,traceback,time,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
save=root/'Saved'
meters=runpy.run_path(str(root/'Tools/press_counts.py'))['METERS']
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
level=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not ed.get_game_world() and ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
cfg=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
log=save/'drive-probe.log';log.write_text('Observing version '+cfg['version']+'\n','utf8')
def note(*vals):
    with log.open('a',encoding='utf8') as f:f.write(' '.join(map(str,vals))+'\n')
watch={
 'Feed':['mandrel','feedUpper','nip3_123','slide05','bp00','slope5','lug00'],
 'Drive':['slide06','rod06','at06','PressFanRotor','SideFanRotor','parcel0','parcel1','strapHead','strapReel','bandRoll12'],
 'Trace':['capL','capR','nest','shoe','shoe01','shoe04','formed','caliper','box','driver','driverBit'],
 'First':['gloveL','gloveR'],'Press':['gloveL','gloveR'],'Line':['gloveL','gloveR'],
 'Quality':['gloveR'],'Runner':['belt'],'Dispatch':['belt'],'Packing':['gloveR'],'Assembly':['gloveR']}
if 'inspection' in cfg:
    watch['Trace']+=['dial','studA1','studA2','studB1','studB2','marker','scanner','scanLine','scanFlag']
if 'Hydro' in cfg['roles']:
    watch['Hydro']=watch['Drive'][:3]+['feed06','eject06']
    watch['Drive']=watch['Drive'][3:]
    if 'collector' in cfg:
        watch['Hydro']=['slide06','rod06','feed06','eject06','filled06','door06_In','door06_Out',
                        'fork06_L','fork06_R','lift06_L','lift06_R','roller06_07']
        watch['Hydro']+=['tray06_%d'%j for j in range(1,4)]
        watch['Hydro']+=[prefix+'%02d'%j for prefix in ('part06_','core06_') for j in range(1,16)]
frames=[];actors={};static={}
# Optional fixed-step pass is separate from normal wall-clock sampling.
dock_sample=bool(globals().get('dock_sample',False))
dock={}
if dock_sample:
    dock_cfg=json.loads((root/'SourceArt/Press/Crew/dock.json').read_text('utf8'))
    limbs={'Dock_Forklift':('truck','steering','lever','slide','cargo1','cargo2','rearL','rearR','gateA','gateB'),
           'Dock_FL01':('belt','head','gloveL','gloveR','bootL','bootR')}
frame=0;begin=time.monotonic()
def pose(x):
    p=x.translation;q=x.rotation;s=x.scale3d
    return [round(f,5) for f in (p.x,p.y,p.z,q.x,q.y,q.z,q.w,s.x,s.y,s.z)]
def clean(dt):
    if not ed.get_game_world():
        u.unregister_slate_post_tick_callback(tail)
        note('closed')
def tick(dt):
    global frame,tail,started,epoch
    frame+=1
    try:
        w=ed.get_game_world()
        if not w:
            if frame>750:raise RuntimeError('No PIE world')
            return
        if not actors:
            for a in gs.get_all_actors_of_class(w,u.SkeletalMeshActor):
                if dock_sample and a.get_actor_label() in limbs:
                    dock[a.get_actor_label()]=a.get_component_by_class(u.SkeletalMeshComponent)
                for tag in a.get_editor_property('tags'):
                    if str(tag).startswith('Shift_'):
                        c=a.get_component_by_class(u.SkeletalMeshComponent)
                        actors[str(tag)[6:]]=c
            assert set(actors)==set(cfg['roles']),list(actors)
            for a in gs.get_all_actors_of_class(w,u.StaticMeshActor):
                if a.get_actor_label().startswith(('Hazard_SM_press_0','Flow_Crown','Flow_Fixture','Station_Collector','Flow_Packing','Prop_027_SM_press_14')):
                    static[a.get_actor_label()]=(a,pose(a.get_actor_transform()))
            assert 'Hazard_SM_press_0' in static,list(static)
            for role,names in watch.items():
                for key in names:assert actors[role].does_socket_exist(key),(role,key)
            if dock_sample:
                assert set(dock)==set(limbs)
                for key,c in dock.items():
                    assert all(c.does_socket_exist(k) for k in limbs[key])
                rate=dock_cfg['fps']
                gsplayer=gs.get_player_controller(w,0)
                for cmd in ['t.MaxFPS 30','t.OverrideFPS '+str(rate)]:
                    u.SystemLibrary.execute_console_command(w,cmd,gsplayer)
                note('observing complete FL-01 cycle at',rate,'Hz')
            started=time.monotonic()
            epoch=0
            note('watching',len(actors),'tracks and',len(static),'frames')
        times={k:round(c.get_position(),6) for k,c in actors.items()}
        t=times['Trace']
        if frames and t<frames[-1]['times']['Trace']-.5:epoch+=1
        clock=epoch*cfg['period_s']+t
        if frames and clock<frames[-1]['clock']+.031:
            if time.monotonic()-started>560.:raise RuntimeError('Playback stalled')
            return
        for key,(a,m) in static.items():assert pose(a.get_actor_transform())==m,key
        d={role:{key:pose(actors[role].get_socket_transform(key,u.RelativeTransformSpace.RTS_WORLD)) for key in names} for role,names in watch.items()}
        if not frames or int(clock/10)!=int(frames[-1]['clock']/10):note('time',round(clock,2),'samples',len(frames),'elapsed',round(time.monotonic()-started,2))
        frame_data=dict(clock=clock,times=times,pose=d)
        if dock_sample:
            frame_data['dock']={label:dict(time=round(c.get_position(),6),
                bones={key:pose(c.get_socket_transform(key,u.RelativeTransformSpace.RTS_WORLD))[:7]
                       for key in limbs[label]}) for label,c in dock.items()}
            for label,take in frame_data['dock'].items():
                assert abs(take['time']-t)<.001,(label,take['time'],t)
        if 'display' in cfg and clock>.216:
            hud=gs.get_player_controller(w,0).get_hud()
            display={}
            for ident,role in [('5','Feed'),('6','Hydro')]:
                face=hud.get_editor_property('Screen'+ident).get_material(0)
                assert isinstance(face,u.MaterialInstanceDynamic)
                seconds=face.get_scalar_parameter_value('Clock')
                mode=face.get_scalar_parameter_value('Mode')
                assert mode==0.,(ident,seconds,mode)
                display[role]=round(seconds,6)
            if 'inspection' in cfg:
                for key in ['QC','Band',*meters]:
                    screen=hud.get_editor_property('Screen'+key).get_material(0)
                    assert isinstance(screen,u.MaterialInstanceDynamic),key
                    display[key]=round(screen.get_scalar_parameter_value('Clock'),6)
            frame_data['display']=display
        frames.append(frame_data)
        if clock<cfg['period_s']+max(1.5,frames[0]['clock']):return
        summary=dict(version=cfg['version'],castRevision=cfg.get('castRevision'),collector=cfg.get('collector'),fixed={k:p for k,(a,p) in static.items()},frames=frames,elapsed=round(time.monotonic()-started,3))
        if dock_sample:
            summary.update(dock_revision=dock_cfg['version'],step_hz=dock_cfg['fps'])
        (save/'drive-probe.json').write_text(json.dumps(summary,separators=(',',':')),'utf8')
        note('PASSED',len(frames),'samples')
    except Exception:note(traceback.format_exc())
    if dock_sample and ed.get_game_world():
        for cmd in ['t.OverrideFPS 0','t.MaxFPS 16']:
            u.SystemLibrary.execute_console_command(w,cmd,gs.get_player_controller(w,0))
    u.unregister_slate_post_tick_callback(h)
    level.editor_request_end_play()
    tail=u.register_slate_post_tick_callback(clean)
level.editor_request_begin_play()
h=u.register_slate_post_tick_callback(tick)

