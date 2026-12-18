"""Player-aware passing on the two long aisles and the north crossover.

The single-node production clips keep their original clocks. Post-process
poses add the same offset to the handler and the one carried sheet.
"""
roles=('Runner','Dispatch','Trace')
# Seconds on each original 120 s clip with clearance for an approach and a
# return before the hand-offs. X increases east, Y increases north.
periods={
    'Runner':dict(north=[(25.4,34.65),(101.9,110.9)],
                  south=[(58.4,65.8),(73.4,78.1),(85.5,92.9)],
                  east=[(33.96,40.69)],west=[(45.85,48.0),(54.1,58.4)]),
    'Dispatch':dict(north=[(15.5,21.44),(27.5,35.6),(45.7,50.6)],
                    south=[(72.,91.16)],east=[],west=[])}
# Limits for the centre of a carrier, in game cm. Leave space for both
# the load and the worker at the adjacent benches.
limits={'Runner':((-390.,-182.),(884.,1262.)),
        'Dispatch':((247.,442.),(884.,1262.))}
def asset(role):return '/Game/SafeFactory/Press/Training/ABP_Pass'+role
def component(role):return '(`self.Pass'+role+'`)'
def install_fields(edit,u,pawn):
    current=set(map(str,edit.list_member_variable_names(pawn)))
    def add(key,typ):
        if key not in current:assert edit.add_member_variable(pawn,key,typ),key
    for role in roles:
        add('Pass'+role,edit.get_object_reference_type(u.SkeletalMeshComponent.static_class()))
        if role=='Trace':continue
        for key in ('LastClock','Steer','LaneX','GoalX','RateX')+(('LaneY','GoalY','RateY') if periods[role]['east'] else ()):
            add(key+role,edit.get_basic_type_by_name('float'))
        for side in 'LR':
            for key in ('Marker','Sole'):
                add(key+role+side,edit.get_struct_type(u.Vector.static_struct()))
            for key in ('Swing','Toe'):
                add(key+role+side,edit.get_basic_type_by_name('float'))
    edit.compile_blueprint(pawn)
def pose_graph(role):
    nodes=['(bind Incoming (`LinkedInputPose`))',
           '(bind World (`LocalToComponentSpace` :`LocalPose` Incoming))']
    bone='formed' if role=='Trace' else 'root'
    nodes.append(f'(bind Shifted (`ModifyBone` :`ComponentPose` World :`BoneToModify` (struct :`BoneName` "{bone}") '
                 ':`TranslationMode` BMM_Additive :`TranslationSpace` BCS_ComponentSpace :`Translation` (`self.PassOffset`)))')
    last='Shifted'
    if role!='Trace':
        # Orient the steps into the lane, leaving the torso and hand positions
        # unchanged relative to the workpiece. A smaller turn leads the gaze.
        def ref(bone):
            return '(struct :`bUseSocket` false :`BoneReference` (struct :`BoneName` "'+bone+'"))'
        for s in 'LR':
            nodes.append(f'(bind Lock{s} (`TwoBoneIK` :`ComponentPose` {last} :`IKBone` (struct :`BoneName` "boot{s}") '
                f':`EffectorLocationSpace` BCS_BoneSpace :`EffectorTarget` {ref("boot"+s)} :`EffectorLocation` (`self.Effector{s}`) '
                f':`JointTargetLocationSpace` BCS_BoneSpace :`JointTarget` {ref("shin"+s)} :`JointTargetLocation` (`self.Bend{s}`) '
                f':`bAllowStretching` true :`StartStretchRatio` 1.0 :`MaxStretchScale` 1.038 '
                f':`bTakeRotationFromEffectorSpace` true :`bMaintainEffectorRelRot` false :`Alpha` (`self.Weight{s}`)))')
            nodes.append(f'(bind Print{s} (`ModifyBone` :`ComponentPose` Lock{s} :`BoneToModify` (struct :`BoneName` "shade{s}") '
                         f':`TranslationMode` BMM_Additive :`TranslationSpace` BCS_ComponentSpace :`Translation` (`self.Sole{s}`)))')
            last='Print'+s
        for name,field in (('bootL','FootHeadingL'),('bootR','FootHeadingR'),('head','LookHeading')):
            nodes.append(f'(bind Face{name} (`ModifyBone` :`ComponentPose` {last} :`BoneToModify` (struct :`BoneName` "{name}") '
                         f':`RotationMode` BMM_Additive :`RotationSpace` BCS_ComponentSpace :`Rotation` (`self.{field}`)))')
            last='Face'+name
    nodes+=['(bind Local (`ComponentToLocalSpace` :`ComponentPose` '+last+'))','(bind Result (`Root` :`Result` Local))']
    return '(animgraph `AnimGraph`\n  '+'\n  '.join(nodes)+')'
def begin():
    def cache(role):
        return f"""
        (bind _found{role} (`GameplayStatics.GetAllActorsWithTag` "Shift_{role}"))
        (for _link{role} _found{role}
            (bind _mesh{role} (cast `SkeletalMeshComponent` (`Actor.GetComponentByClass` _link{role} "/Script/Engine.SkeletalMeshComponent")))
            (set `self.Pass{role}` _mesh{role})
            (`ActorComponent.AddTickPrerequisiteActor` _mesh{role} (`ActorComponent.GetOwner` (`self.Mesh`))))"""
    return ''.join(cache(role) for role in roles)
def choose(test,a,b):return f'(`KismetMathLibrary.SelectFloat` {a} {b} {test})'
def gate(clock,intervals):
    test='false'
    for a,b in intervals:
        hit=f'(and (>= {clock} {float(a)}) (< {clock} {float(b)}))'
        test=hit if test=='false' else f'(or {hit} {test})'
    return test
def vector(role):
    y=f'(`self.LaneY{role}`)' if periods[role]['east'] else '0.0'
    return f'(`KismetMathLibrary.MakeVector` (`self.LaneX{role}`) {y} 0.0)'
def lane(role,axis):
    x=axis=='X'
    name=axis+role
    lo,hi=limits[role][0 if x else 1]
    actual='_px' if x else '_py'
    velocity='_vx' if x else '_vy'
    lateral='_predicted'+name
    along='_py' if x else '_px'
    body='_base'+axis+role
    path='_base'+('Y' if x else 'X')+role
    old=f'(`self.Lane{name}`)'
    # In the north-west bend the handler can take the inside of the
    # curve instead of changing sides just before he reaches the player.
    ceiling=resume='104.0'
    bend=''
    if role=='Runner':
        if x:
            ceiling=resume=choose('_roundingRunner',63.0,104.0)
            bend='(if _insideBend (set `self.GoalXRunner` 0.0))'
        else:
            # The loaded gait moves north at 112 cm/s, then turns east
            # at y=1010. Look ahead by half a second and ease back into
            # the original lane over the following steps.
            ceiling=choose('_bendPace',53.0,104.0)
            resume=choose('_bendPace',41.0,104.0)
            bend="""
        (if _insideBend
            (bind _aheadY (`KismetMathLibrary.FMin` 1010.0 (+ _baseYRunner 57.0)))
            (bind _inset (`KismetMathLibrary.FClamp` (- (- _py _aheadY) 81.0) -104.0 0.0))
            (set `self.GoalYRunner` (* _wYRunner _inset)))"""
    # Look ahead only when the player is coming into the handler's lane.
    # Stop the projection at its centre so that the chosen side cannot
    # flip when the two people cross. Both axes can react in the bend.
    return f"""
        (bind _toLane{name} (- {body} {actual}))
        (bind {lateral} (+ {actual} (`KismetMathLibrary.FClamp` (* {velocity} 0.55)
            (`KismetMathLibrary.FMin` _toLane{name} 0.0) (`KismetMathLibrary.FMax` _toLane{name} 0.0))))
        (bind _near{name} (`KismetMathLibrary.FClamp` (/ (- 247.0 (`KismetMathLibrary.Abs` (- {along} {path}))) 178.0) 0.0 1.0))
        (bind _w{name} (* (* _near{name} _near{name}) (- 3.0 (* 2.0 _near{name}))))
        (bind _toward{name} (or (> {old} 12.0) (and (>= {old} -12.0) (< {lateral} {body}))))
        (bind _plus{name} (and (< {lateral} {hi-81.0}) (or _toward{name} (< {lateral} {lo+81.0}))))
        (bind _space{name} (- {lateral} {body}))
        (bind _hi{name} (`KismetMathLibrary.FClamp` (+ _space{name} 81.0) 0.0 108.0))
        (bind _lo{name} (`KismetMathLibrary.FClamp` (- _space{name} 81.0) -108.0 0.0))
        (bind _candidate{name} {choose('_plus'+name,'_hi'+name,'_lo'+name)})
        (bind _want{name} (* _w{name} (`KismetMathLibrary.FClamp` _candidate{name} (- {lo} {body}) (- {hi} {body}))))
        (set `self.Goal{name}` {choose('(and _on'+name+' (< (`KismetMathLibrary.Abs` _space'+name+') 99.0))','_want'+name,'0.0')})
        {bend}
        (bind _request{name} (`KismetMathLibrary.FClamp` (* (- (`self.Goal{name}`) {old}) 8.4) (- 0.0 {ceiling}) {resume}))
        (set `self.Rate{name}` (`KismetMathLibrary.FInterpTo_Constant` (`self.Rate{name}`) _request{name} _passDt 710.0))
        (bind _change{name} (`KismetMathLibrary.FClamp` (`self.Rate{name}`) -104.0 104.0))"""
def foot_bindings(role,side):
    """Integrate the lateral movement at a planted sole.

    The shade bone follows the source heel-to-toe contact point at floor
    height. Remove last frame's correction before measuring its movement.
    Only advance to the next lateral target while the foot is swinging.
    """
    name=role+side
    comp=component(role)
    change_y='_changeY'+role if periods[role]['east'] else '0.0'
    old=f'(`self.Sole{name}`)'
    return f"""
        (bind _marker{name} (- (- (`SkinnedMeshComponent.GetSocketLocation` {comp} "shade{side}") {vector(role)}) {old}))
        (bind _speed{name} (/ (`KismetMathLibrary.VSizeXY` (- _marker{name} (`self.Marker{name}`)))
            (`KismetMathLibrary.FMax` 0.001 DeltaSeconds)))
        (set `self.Swing{name}` (* (`KismetMathLibrary.FClamp` (/ (- _speed{name} 45.0) 90.0) 0.0 1.0)
            (`KismetMathLibrary.FMin` 1.0 (* 12.0 _passDt))))
        (set `self.Marker{name}` _marker{name})
        (bind _lateral{name} (`KismetMathLibrary.MakeVector` _changeX{role} {change_y} 0.0))
        (bind _planted{name} (- {old} (* _lateral{name} _passDt)))
        (bind _new{name} (`KismetMathLibrary.VLerp` _planted{name} (* _lateral{name} 0.19) (`self.Swing{name}`)))
        (bind _reset{name} (and (< (`KismetMathLibrary.VSizeXY` {vector(role)}) 0.2) (< (`KismetMathLibrary.VSizeXY` _lateral{name}) 1.75)))
        (bind _relax{name} {choose('_reset'+name,'(- 1.0 (* 4.0 _passDt))',1.0)})
        (set `self.Sole{name}` (* (`KismetMathLibrary.Vector_ClampSizeMax` _new{name} 18.8) _relax{name}))
        (set `self.Toe{name}` (* (`KismetMathLibrary.Lerp` (`self.Toe{name}`) (`self.Steer{role}`) (`self.Swing{name}`)) _relax{name}))"""
def foot_output(role,side):
    name=role+side
    target=f'`{asset(role)}.'
    post='_adjust'+role
    return f"""
      (bind _footLocal{name} (`KismetMathLibrary.LessLess_VectorRotator` (`self.Sole{name}`)
          (`SkinnedMeshComponent.GetSocketRotation` {component(role)} "shade{side}")))
      (bind (_along{name} _out{name} _lift{name}) (`KismetMathLibrary.BreakVector` _footLocal{name}))
      (set {target}Sole{side}` {post} (`self.Sole{name}`))
      (set {target}Effector{side}` {post} _footLocal{name})
      (set {target}Bend{side}` {post} (`KismetMathLibrary.MakeVector` 20.0 (+ (* _out{name} 0.5) (* (`self.Steer{role}`) 0.35)) 0.0))
      (set {target}Weight{side}` {post} (`KismetMathLibrary.FClamp` (* 2.0 (`KismetMathLibrary.VSizeXY` _footLocal{name})) 0.0 1.0))
      (set {target}FootHeading{side}` {post} (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.Toe{name}`)))"""
def foot_reset(role):
    return '\n'.join(f'(set `self.Sole{role}{side}` (0.0 0.0 0.0)) (set `self.Toe{role}{side}` 0.0)' for side in 'LR')
def remember_stance(role):
    # The very first moving frame must see a real previous contact, even
    # after seeking a frozen animation to a different part of its path.
    return '\n'.join(f'(set `self.Marker{role}{s}` (- (- (`SkinnedMeshComponent.GetSocketLocation` {component(role)} "shade{s}") {vector(role)}) (`self.Sole{role}{s}`)))' for s in 'LR')
def handler(role):
    comp=component(role)
    post='_adjust'+role
    clock='_clock'+role
    phase=lambda k:gate(clock,periods[role][k])
    across=move_y=reset_y=bend_timing=''
    angle=f"(* _changeX{role} {choose('_north'+role,-0.46,0.46)})"
    if periods[role]['east']:
        bend_timing=f"""
        (bind _roundingRunner {gate(clock,[(32.4,37.85)])})
        (bind _bendPace (and _roundingRunner (< _px -115.0)))
        (bind _insideBend (and (and _bendPace {gate(clock,[(33.45,35.05)])})
            (and (> _px -365.0) (and (> _py 963.0) (< _py 1122.0)))))"""
        across=f"""
        (bind _east{role} {phase('east')})
        (bind _west{role} {phase('west')})
        (bind _onY{role} (or _east{role} _west{role}))
        {lane(role,'Y')}"""
        angle=f"(+ {angle} (* _changeY{role} {choose('_onX'+role,0.0,choose('_east'+role,0.46,-0.46))}))"
        move_y=f'(set `self.LaneY{role}` (+ (`self.LaneY{role}`) (* _changeY{role} _passDt)))'
        reset_y=f'(set `self.LaneY{role}` 0.0) (set `self.RateY{role}` 0.0)'
    # Both the post-process pose and the driver sample the same main clip.
    # A jump in its clock is an editor seek, not a movement down the aisle.
    return f"""
    (if (`KismetSystemLibrary.IsValid` {comp})
      (bind {post} (cast `{asset(role)}` (`SkeletalMeshComponent.GetPostProcessInstance` {comp})))
      (bind {clock} (`SkeletalMeshComponent.GetPosition` {comp}))
      (bind _elapsed{role} (- {clock} (`self.LastClock{role}`)))
      (if (and (> _elapsed{role} 0.0001) (< _elapsed{role} 0.3))
        (bind (_baseX{role} _baseY{role} _baseZ{role}) (`KismetMathLibrary.BreakVector`
            (- (`SkinnedMeshComponent.GetSocketLocation` {comp} "belt") {vector(role)})))
        (bind _north{role} {phase('north')})
        (bind _south{role} {phase('south')})
        (bind _onX{role} (or _north{role} _south{role}))
        {bend_timing}
        {lane(role,'X')}
        {across}
        (bind _veer{role} {angle})
        (set `self.Steer{role}` (`KismetMathLibrary.FInterpTo` (`self.Steer{role}`)
            (`KismetMathLibrary.FClamp` _veer{role} -34.0 34.0) DeltaSeconds 10.0))
        {foot_bindings(role,'L')}
        {foot_bindings(role,'R')}
        (set `self.LaneX{role}` (+ (`self.LaneX{role}`) (* _changeX{role} _passDt)))
        {move_y}
        (else
          (if (or (< _elapsed{role} 0.0) (>= _elapsed{role} 0.3))
            (set `self.LaneX{role}` 0.0)
            (set `self.RateX{role}` 0.0)
            {reset_y}
            {foot_reset(role)}
            (set `self.Steer{role}` 0.0))
          {remember_stance(role)}))
      (set `self.LastClock{role}` {clock})
      (set `{asset(role)}.PassOffset` {post} {vector(role)})
      {foot_output(role,'L')}
      {foot_output(role,'R')}
      (set `{asset(role)}.LookHeading` {post} (`KismetMathLibrary.MakeRotator` 0.0 0.0 (* 0.54 (`self.Steer{role}`)))))"""
def tick():
    trace=component('Trace')
    key=asset('Trace')
    return f"""
    (bind _passDt (`KismetMathLibrary.FMin` DeltaSeconds 0.1))
    {handler('Runner')}
    {handler('Dispatch')}
    (if (`KismetSystemLibrary.IsValid` {trace})
        (bind _parts (cast `{key}` (`SkeletalMeshComponent.GetPostProcessInstance` {trace})))
        (bind _partClock (`SkeletalMeshComponent.GetPosition` {trace}))
        (if {gate('_partClock',[(22.326,43.908)])}
            (set `{key}.PassOffset` _parts {vector('Runner')})
            (else (if {gate('_partClock',[(68.722,95.261)])}
                (set `{key}.PassOffset` _parts {vector('Dispatch')})
                (else (set `{key}.PassOffset` _parts (0.0 0.0 0.0)))))))"""

