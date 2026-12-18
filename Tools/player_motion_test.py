"""Inspect the live skeletal pose in PIE after the basic control checks."""
import json, math
import unreal as u

def exercise(root,world,player,look,warp,down,up,tap,wait,note):
    gs=u.GameplayStatics
    anim=player.mesh.get_anim_instance()
    rig=player.mesh
    report={}
    def get(k):return anim.get_editor_property(k)
    def pos(k):return rig.get_socket_location(k)
    def local(k):
        tr=rig.get_socket_transform(k,u.RelativeTransformSpace.RTS_COMPONENT)
        return tr.translation
    def xyz(v):return [round(a,3) for a in (v.x,v.y,v.z)]
    def log(key,value):
        note(key,value)
        report[key]=value
    def clock():return gs.get_time_seconds(world)
    def sample(t,func):
        start=clock()
        rows=[]
        while clock()-start<t:
            rows.append(func())
            yield
        return rows
    def foot():
        return dict(time=round(clock(),4),phase=round(get('StepPhase'),4),left=xyz(pos('bootL')),right=xyz(pos('bootR')),
                    arm=xyz(local('gloveL')),wave=xyz(local('gloveR')),root=xyz(player.get_actor_location()))
    for bone,parent in [('bootL','shinL'),('gloveR','sleeveR'),('sleeveL','armL'),('vest','belt'),('Index2R','Index1R')]:
        assert str(rig.get_parent_bone(bone))==parent,bone
    slot=list(map(str,rig.get_material_slot_names())).index('OperatorFabric')
    variants=[]
    for expected in (1.,2.,0.):
        down('K')
        for _ in range(3):yield
        up('K')
        yield from wait(.12)
        assert player.get_editor_property('Outfit')==expected
        active=rig.get_material(slot).get_scalar_parameter_value('Workwear')
        assert active==expected,active
        variants.append(active)
    log('uniformCycle',variants)
    warp(-328,998)
    look(-90)
    for key,field,expected in (('C','is_crouched',True),('C','is_crouched',False),('V','FirstPerson',True)):
        down(key)
        for _ in range(4):yield
        up(key)
        yield from wait(.36)
        value=(player.capsule_component.get_unscaled_capsule_half_height()<75.
               if key=='C' else bool(player.get_editor_property(field)))
        assert value==expected,(field,value)
    log('heldControls',['K','C','V'])
    # Face down the aisle during strafing and backpedalling.
    for key in ('A','D','S'):
        down(key)
        yield from wait(.44)
        v=player.get_velocity()
        data={k:round(get(k),3) for k in ('BackAlpha','SideAlpha','RightAlpha','StepPhase')}
        data['velocity']=xyz(v)
        data['yaw']=round(player.get_actor_rotation().yaw,2)
        log(key,data)
        assert abs(data['yaw']+90)<2
        if key=='S':assert data['BackAlpha']>.95 and data['SideAlpha']<.05 and v.y>126
        else:
            assert data['SideAlpha']>.95 and abs(v.x)>100
            assert data['RightAlpha']<.05 if key=='A' else data['RightAlpha']>.95
        up(key)
        yield from wait(.39)
    down('W')
    yield from wait(.42)
    yield from tap('F')
    yield from wait(.39)
    rows=yield from sample(.84,foot)
    up('W')
    log('stride',rows)
    left=[r['arm'][0] for r in rows]
    log('leftHandRangeCm',round(max(left)-min(left),2))
    assert max(left)-min(left)>26.
    stance=[]
    for a,b in zip(rows,rows[1:]):
        for key,offset in [('left',0),('right',.5)]:
            if .1<(a['phase']+offset)%1<(b['phase']+offset)%1<.35:
                stance.append(round(math.dist(a[key],b[key]),3))
    log('flatSoleDeltaCm',stance)
    assert len(stance)>=2 and max(stance)<.65,stance
    yield from wait(.75)
    # Change gesture in mid-wave, then follow the pitch of the camera.
    yield from tap('F')
    yield from wait(.58)
    look(-90,21)
    down('Q')
    yield
    up('Q')
    changes=yield from sample(.35,lambda:[round(get('PreviousAlpha'),3),round(local('gloveR').z,2)])
    log('waveToPoint',changes)
    assert max(s[0] for s in changes)>.2
    yield from wait(.13)
    high=local('gloveR').z
    look(-90,-24)
    yield from wait(.27)
    low=local('gloveR').z
    log('aimHeightsCm',[round(high,2),round(low,2)])
    assert high-low>23.
    yield from wait(.68)
    look(0)
    turns=yield from sample(.48,lambda:round(get('TurnAlpha'),3))
    log('pivot',turns)
    assert max(turns)>.25
    yield from tap('SpaceBar')
    # The sample starts at the key press, before compression and liftoff.
    landing=yield from sample(1.42,lambda:[round(z,3) for z in (get('AirPhase'),get('AirAlpha'),get('LandAlpha'),local('belt').z)])
    log('landing',landing)
    assert max(s[2] for s in landing)>.42 and not landing[-1][2]
    yield from tap('V')
    yield from wait(.34)
    warp(-510,-333)
    look(147,-10)
    yield from wait(.56)
    hud=gs.get_player_controller(world,0).get_hud()
    actors={a.get_class().get_name():a for a in gs.get_all_actors_of_class(world,u.StaticMeshActor)
            if a.get_class().get_name().startswith('BP_Panel')}
    note('panel actors',list(actors))
    parts=[actors['BP_Panel'+kind+'_C'] for kind in ('Live','Stop','Lock','Tag')]
    observers={a.get_actor_label():a for a in gs.get_all_actors_of_class(world,u.SkeletalMeshActor)
               if a.get_actor_label() in ('Shift_Service','Shift_Signed')}
    def observer(step,complete):
        models=[observers['Shift_'+name] for name in ('Service','Signed')]
        visible=[not a.get_editor_property('hidden') for a in models]
        assert visible==[not complete,complete],(step,visible)
        a,b=[v.get_component_by_class(u.SkeletalMeshComponent) for v in models]
        errors={key:round((a.get_socket_location(key)-b.get_socket_location(key)).length(),4)
                for key in ('head','tablet','gloveL','gloveR','Index3R','bootL')}
        phase=round(abs(a.get_position()-b.get_position()),5)
        log(step,dict(visible=visible,phaseDifference=phase,poseErrorCm=errors))
        assert max(errors.values())<.25 and phase<.01,(step,errors,phase)
    def shown():return int(hud.get_editor_property('PanelShown'))
    def visibility():return [not part.get_editor_property('hidden') for part in parts]
    def expected(n):return [n==0,n>=1,n>=2,n==3]
    def hand():
        shaft=rig.get_socket_transform('Index3R',u.RelativeTransformSpace.RTS_WORLD)
        # Finger rays in the T-pose reference extend along the right arm's Y axis.
        tip=shaft.transform_location(u.Vector(0.,1.62,0.))
        target=player.get_editor_property('PanelTarget')
        error=(tip-target).length()
        phase=player.get_editor_property('GestureClock')/player.get_editor_property('GestureLength')
        return dict(time=round(clock(),3),alpha=round(get('ReachAlpha'),3),display=shown(),phase=round(phase,4),
                    error=round(error,2),tip=xyz(tip),target=xyz(target),player=xyz(player.get_actor_location()))
    # A reset arriving before contact cancels the pending visual change.
    yield from tap('One')
    assert hud.get_editor_property('Progress')==1 and shown()==0 and visibility()==expected(0)
    yield from tap('R')
    yield from wait(.65)
    assert shown()==0 and visibility()==expected(0)
    observer('beforeChecklist',False)
    for i,key in enumerate(('One','Two','Three'),1):
        yield from tap(key)
        assert hud.get_editor_property('Progress')==i and shown()==i-1 and visibility()==expected(i-1)
        touch=yield from sample(1.4,hand)
        closest=min(touch,key=lambda x:x['error'])
        change=next(row for row in touch if row['display']==i)
        log(key+'Contact',change)
        assert change['alpha']>.7 and change['error']<1.5 and visibility()==expected(i),change
        held=[s['error'] for s in touch if .39<=s['phase']<=.63 and s['alpha']>.98]
        log(key+'HeldErrorCm',held)
        assert len(held)>=2 and max(held)<1.5,held
        log('near'+key,closest)
        log(key+'Peak',max(s['alpha'] for s in touch))
        assert closest['error']<2.0 and closest['alpha']>.8,closest
    observer('completedChecklist',True)
    yield from tap('R')
    observer('afterChecklistReset',False)
    warp(-345,-280)
    look(-177,-7)
    yield from wait(.6)
    yield from tap('One')
    yield from wait(.52)
    log('far',dict(point=get('AimAlpha'),contact=get('ReachAlpha')))
    assert get('AimAlpha')>.84 and get('ReachAlpha')<.05 and visibility()==expected(1)
    yield from tap('R')
    (root/'Review/operator-motion.json').write_text(json.dumps(report,indent=1),'utf8')
    note('Motion checks finished')
