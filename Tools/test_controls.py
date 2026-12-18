"""Use real game bindings. Never set an animation time or a Blueprint state in this test."""
from pathlib import Path
import unreal as u,json,traceback,time
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved/controls-test.log'
log.write_text('start\n','utf8')
def note(*msg):
    with log.open('a',encoding='utf8') as f:print(*msg,file=f)
gs=u.GameplayStatics
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press' and not ed.get_game_world()
period=120.
fps=24
stamps=[]
motions={}
actors={}
def elapsed(c,t):return (c.get_position()-t)%period
def script():
    global pc,hud,pawn,commands
    for _ in range(24):yield
    w=ed.get_game_world()
    pc=gs.get_player_controller(w,0)
    hud=pc.get_hud()
    pawn=gs.get_player_pawn(w,0)
    def call(cmd):u.SystemLibrary.execute_console_command(w,cmd,pc)
    call('DisableAllScreenMessages')
    pawn.get_editor_property('character_movement').disable_movement()
    for a in gs.get_all_actors_of_class(w,u.SkeletalMeshActor):
        for tag in a.get_editor_property('tags'):
            if str(tag).startswith('Shift_'):actors[str(tag)[6:]]=a.get_component_by_class(u.SkeletalMeshComponent)
    feed=actors['Feed'];hydro=actors['Hydro'];drive=actors['Drive'];trace=actors['Trace']
    assert hud.get_editor_property('Motor5')==feed and hud.get_editor_property('Motor6')==hydro
    screens=[hud.get_editor_property('Screen'+str(i)).get_material(0) for i in (5,6)]
    assert all(isinstance(m,u.MaterialInstanceDynamic) for m in screens),screens
    note('readback',*[m.get_name() for m in screens],[k for k in dir(screens[0]) if 'scalar' in k])
    def read(m,k):return m.get_scalar_parameter_value(k)
    def move(pos,target):
        loc=u.Vector(*pos)
        pawn.set_actor_location(loc-u.Vector(0,0,73.85),False,True)
        pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(loc,u.Vector(*target)))
    def key(k):
        call('Input.+key '+k)
        yield
        call('Input.-key '+k)
        for _ in range(2):yield
    def clock():return {k:round(c.get_position(),6) for k,c in actors.items()}
    def q(c,b):return c.get_socket_transform(b,u.RelativeTransformSpace.RTS_WORLD)
    def coords(c,b):
        a=q(c,b);p=a.translation;r=a.rotation
        return [round(v,5) for v in [p.x,p.y,p.z,r.x,r.y,r.z,r.w]]
    def state():return [hud.get_editor_property(p) for p in ['Run5','Run6','Quiet','Progress']]
    def confirm(name,a,b,h=0):
        row=dict(action=name,state=state(),rate=[feed.get_play_rate(),hydro.get_play_rate()],
            time=clock(),p05_z=coords(feed,'slide05')[2],p06_z=coords(hydro,'slide06')[2])
        row['display']=[]
        for i,(mat,role) in enumerate(zip(screens,['Feed','Hydro'])):
            mode=read(mat,'Mode')
            pos=read(mat,'Clock')
            assert mode==row['state'][i],(name,role,mode,row['state'])
            dt=abs((pos-row['time'][role]+60.)%120.-60.)
            assert dt<.59,(name,role,pos,row['time'])
            row['display'].append(dict(mode=mode,clock=round(pos,6),difference_s=round(dt,6)))
        note(name,row['state'],row['rate'],round(feed.get_position(),3),round(hydro.get_position(),3))
        stamps.append(row)
        assert row['state']==[a,b,h,0],row
        assert row['rate']==[float(a!=2),float(b!=2)],row
    def stable(cycle,lo,hi,c):
        count=0
        while not lo<c.get_position()%cycle<hi:
            count+=1
            if count>530:raise RuntimeError(('phase not reached',lo,hi,c.get_position()))
            yield
    def rest(i):
        n=0
        while state()[i]!=2:
            assert state()[i]==1
            n+=1
            assert n<500
            yield
    def observe(key,hold,active,seconds=1.65):
        before=clock()
        stationary={'Feed':['slide05','mandrel','slope5'],'Hydro':['slide06','rod06','feed06','eject06']}
        if hydro.does_socket_exist('filled06'):
            stationary['Hydro']+=['door06_In','door06_Out','fork06_R','fork06_L','tray06_1','tray06_2','tray06_3']
            stationary['Hydro']+=['part06_%02d'%i for i in range(1,16)]
        fixed={(k,b):coords(actors[k],b) for k in hold for b in stationary[k]}
        base={k:coords(drive,k) for k in ['PressFanRotor','SideFanRotor']}
        peak={k:0. for k in base}
        samples=0
        prev=drive.get_position()
        while elapsed(drive,prev)<seconds:
            yield
            samples+=1
            for (k,b),p in fixed.items():assert coords(actors[k],b)==p,(k,b,p,coords(actors[k],b))
            for k,p in base.items():peak[k]=max(peak[k],max(abs(x-y) for x,y in zip(coords(drive,k),p)))
        for k in hold:assert abs(actors[k].get_position()-before[k])<.0001,k
        moving={k:round(elapsed(actors[k],before[k]),5) for k in active+['Drive','Trace','Assembly','Dispatch','Press']}
        assert all(seconds-.02<v<seconds+1.4 for v in moving.values()),moving
        assert min(peak.values())>.36,peak
        motions[key]=dict(samples=samples,elapsed=moving,stopped_bones=len(fixed),fan_rotation_change=peak)
        note('motion',key,samples,'independent',moving)
    p5=([-244.,-485.,162.],[-42.,-444.,156.])
    p6=([-242.,441.,163.],[-35.,541.,149.])
    off=([-248.,-68.,161.],[-623.,-365.,126.])
    move(*off)
    yield from key('E')
    confirm('out-of-range',0,0)
    yield from key('H')
    confirm('hide',0,0,1)
    yield from key('H')
    confirm('show',0,0)
    move(*p5)
    yield from stable(4.,.31,.76,feed)
    yield from key('E')
    confirm('queue5',1,0)
    yield from key('E')
    confirm('cancel5',0,0)
    yield from key('E')
    yield from rest(0)
    confirm('hold5',2,0)
    assert feed.get_position()%4.>3.34 or feed.get_position()%4.<.143
    assert coords(feed,'slide05')[2]>182.6
    yield from observe('feed_stopped',['Feed'],['Hydro'])
    move(*off)
    yield from key('E')
    confirm('cannot_resume_from_aisle',2,0)
    move(*p6)
    yield from stable(8.,1.,2.65,hydro)
    yield from key('E')
    confirm('queue6',2,1)
    yield from key('E')
    confirm('cancel6',2,0)
    yield from key('E')
    yield from rest(1)
    confirm('hold_both',2,2)
    assert hydro.get_position()%8.<.456 and coords(hydro,'slide06')[2]>199.86
    yield from observe('both_stopped',['Feed','Hydro'],[])
    move(*p5)
    yield from key('E')
    confirm('restart5',0,2)
    yield from observe('hydro_stopped',['Hydro'],['Feed'],4.45)
    move(*p6)
    yield from key('E')
    confirm('restart6',0,0)
    yield from observe('both_resumed',[],['Feed','Hydro'],3.68)
    yield from key('E')
    yield from rest(1)
    confirm('stop6_again',0,2)
    yield from key('R')
    confirm('reset',0,0)
    yield from observe('reset',[],['Feed','Hydro'])
    version=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))['version']
    (root/'Review/line-controls.json').write_text(json.dumps(dict(version=version,keys=['E','H','R'],
        fields=['P05','P06','hide','lesson'],states=['running','pending','stopped'],samples=stamps,observation=motions),indent=1),'utf8')
    note('PASSED')
def closed(dt):
    if ed.get_game_world():return
    u.unregister_slate_post_tick_callback(end)
    note('closed')
last_frame=None
def tick(dt):
    global end,last_frame
    try:
        if time.monotonic()-start>290.:raise RuntimeError('PIE timeout')
        world=ed.get_game_world()
        if not world:return
        now=gs.get_time_seconds(world)
        if now==last_frame:return
        last_frame=now
        next(job)
        return
    except StopIteration:pass
    except Exception:note(traceback.format_exc())
    u.unregister_slate_post_tick_callback(h)
    ls.editor_request_end_play()
    end=u.register_slate_post_tick_callback(closed)
start=time.monotonic();job=script()
ls.editor_request_begin_play()
h=u.register_slate_post_tick_callback(tick)

