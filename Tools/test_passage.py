"""Sweep the real in-game operator against moving workers and the vacated positions.
Production animation is paused only in this temporary, disposable PIE test.
"""
from pathlib import Path
import unreal as u,json,time,traceback,math,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved/passage-test.log'
log.write_text('starting\n','utf8')
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
gs=u.GameplayStatics
assert not ed.get_game_world()
begin=time.monotonic()
def tests():
    for i in range(18):yield
    world=ed.get_game_world()
    pawn=gs.get_player_pawn(world,0)
    pc=gs.get_player_controller(world,0)
    c=pawn.get_editor_property('character_movement')
    c.disable_movement()
    radius=pawn.get_capsule_component().get_scaled_capsule_radius() if hasattr(pawn,'get_capsule_component') else pawn.get_component_by_class(u.CapsuleComponent).get_scaled_capsule_radius()
    act={}
    for actor in gs.get_all_actors_of_class(world,u.SkeletalMeshActor):
        k=actor.get_actor_label()
        if k.startswith('Shift_'):
            m=actor.get_component_by_class(u.SkeletalMeshComponent)
            act[k[6:]]=m
            m.set_play_rate(0.)
    note('radius',radius,'tracked',list(act))
    stage=[]
    def xy(p):return [round(p.x,3),round(p.y,3)]
    def dist(t,u):return round(math.dist(t,u),3)
    def move(name,src,target,expected,role):
        start=u.Vector(*src,92.)
        end=u.Vector(*target,92.)
        pawn.set_actor_location(start,False,True)
        hit=pawn.set_actor_location(end,True,True)
        final=xy(pawn.get_actor_location())
        data=dict(sweep=name,origin=src,destination=target,result=final,clearance_cm=dist(final,target),expected=expected,role=role)
        note(data,str(hit)[:194])
        stage.append(data)
        if not expected:assert data['clearance_cm']<.12,data
        else:assert radius+4.1<data['clearance_cm']<radius+57.,data
    def at(t):
        for m in act.values():m.set_position(t,False)
    at(.104)
    for _ in range(12):yield
    if act['Hydro'].does_socket_exist('filled06'):
        # Confirm the new transfer bed stops the capsule without taking
        # space away from the clear north/south transport route.
        for y in (451.,531.,611.,691.):
            move('collector '+str(int(y)),[-252.,y],[-124.5,y],True,'Collector')
            assert stage[-1]['result'][0]<-172.
        move('clear past lift',[-193.,377.],[-193.,762.],False,'Collector')
    belt0=xy(act['Runner'].get_socket_location('belt'))
    move('operator approaches handler',[belt0[0]+108,belt0[1]],belt0,True,'Runner')
    p=xy(act['Service'].get_socket_location('belt'))
    move('maintenance observer',[p[0]+104,p[1]],p,True,'Service')
    pawn.set_actor_location(u.Vector(-252,378,94),False,True)
    at(34.21)
    for _ in range(12):yield
    belt1=xy(act['Runner'].get_socket_location('belt'))
    assert dist(belt1,belt0)>575.
    move('old start released',[belt0[0]+108,belt0[1]],belt0,False,'Runner')
    move('handler in transit',[belt1[0]-97,belt1[1]],belt1,True,'Runner')
    # A/B with the same pawn trace and no worker collision. If the table or
    # guard were the object being detected, these two tests could not differ.
    act['Runner'].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
    move('empty transit path',[belt1[0]-97,belt1[1]],belt1,False,'Runner')
    act['Runner'].set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
    crossings=runpy.run_path(str(root/'Tools/crossing_motion.py'))['crossings']
    moving=yield from crossings(world,pawn,pc,act,note)
    for m in moving:
        assert not m['airborneFrames'] and m['maxLiftCm']<.2,m
        assert m['maxCameraStepCm']<.2 and m['totalPushCm']<.2 and m['maxPushPerFrameCm']<.2,m
        assert m['minBeltGapCm']>60.,m
        if m['walking']:assert m['maxPathErrorCm']<.2 and m['travelCm']>185.,m
        if m['route']=='open':assert m['maxYieldCm']<.1,m
        else:assert m['maxYieldCm']>40.,m
    (root/'Review/crew-passage.json').write_text(json.dumps(dict(pawn_radius=radius,checks=stage,crossings=moving),indent=1),'utf8')
    note('PASSED')
def tail(dt):
    if ed.get_game_world():return
    u.unregister_slate_post_tick_callback(ending)
    note('closed')
last_frame=None
def tick(dt):
    global ending,last_frame
    try:
        if time.monotonic()-begin>365.:raise RuntimeError('Timeout')
        world=ed.get_game_world()
        if not world:return
        # Slate may keep running during editor saves or while PIE is
        # suspended. Never dispatch keys or sample joints twice per frame.
        now=u.GameplayStatics.get_time_seconds(world)
        if now==last_frame:return
        last_frame=now
        next(job);return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(h)
    ls.editor_request_end_play()
    ending=u.register_slate_post_tick_callback(tail)
job=tests()
ls.editor_request_begin_play()
h=u.register_slate_post_tick_callback(tick)

