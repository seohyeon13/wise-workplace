"""Blueprint source for the operator. Native CharacterMovement owns movement and collision."""
directions=[('W','Up','Forward',1),('S','Down','Forward',-1),('A','Left','Right',-1),('D','Right','Right',1)]
held=[k for a,b,_,_ in directions for k in (a,b)]+['LeftShift','RightShift','RightMouseButton']
single=('V','K','SpaceBar','C','F','Q')
point_lift_deg=12.2
flags='FirstPerson HeadOff Started OnGround QuietBody AtPanel IsPointing Winding '+' '.join('Pressed'+k for k in single)
numbers='Outfit ViewBlend FocusBlend Pace PrevPace JumpWait LastPhase LastX LastY LastYaw GripOffset GestureYaw GestureStart GestureLength GestureClock SupportSide'
# Wrist-to-index offsets in cm at contact, with the Lock pose unrolled.
# check_player_motion samples the exported fingertips against these values.
pads={'Use':(15.893,-5.624,.637),'Lock':(8.2244,-9.632,1.7244),'Tag':(15.779,-5.992,1.059)}
twist_axis=(.1549121,-.0217715,.9876883)
def vector(v):return '('+' '.join(map(str,v))+')'
def ref(k):return f'(`self.{k}`)'
def assign(k,v):return f'(set `self.{k}` {v})'
def choose(test,a,b):return f'(`KismetMathLibrary.SelectFloat` {a} {b} {test})'
def clamp(v):return f'(`KismetMathLibrary.FClamp` {v} 0.0 1.0)'
def glide(k,target,speed):
    return assign(k,f'(`KismetMathLibrary.FInterpTo_Constant` {ref(k)} {target} DeltaSeconds {speed})')
def log(s):return f'(`KismetSystemLibrary.PrintString` "{s}" false true)'
def button(k,pressed,released=''):
    # A simulated or repeated press must not toggle again before key-up.
    if k in single:
        lock='Pressed'+k
        pressed=f"(if (not {ref(lock)}) {assign(lock,'true')} {pressed})"
        released=assign(lock,'false')
    tail=f' (:`Released` {released})' if released else ''
    return f'(event `Key|{k}` (params (Key)) (:`Pressed` {pressed}){tail})'
def gesture(tracks,name):
    start,duration=tracks[name]
    aim='(`self.GetControlRotation`)' if name=='Point' else '(`self.K2_GetActorRotation`)'
    return f"""(bind (_roll _pitch _yaw) (`KismetMathLibrary.BreakRotator` {aim}))
        (set `self.PreviousTime` (`self.ActionTime`))
        (set `self.PreviousAlpha` (`self.ActionAlpha`))
        (set `self.AtPanel` false)
        (set `self.IsPointing` {'true' if name=='Point' else 'false'})
        (set `self.GestureYaw` _yaw)
        (set `self.GestureStart` {start:.7f})
        (set `self.GestureLength` {duration:.7f})
        (set `self.GestureClock` (* {duration*.22:.7f} (`self.ActionAlpha`)))
        {log('OP_'+name.upper())}"""
def controls(tracks,passing):
    events=[]
    for k in held:
        press=assign('Held'+k,'true')
        if k.endswith('Shift'):press+=' (`self.UnCrouch`)'
        events.append(button(k,press,assign('Held'+k,'false')))
    events+=[button('V','''(set `self.FirstPerson` (not (`self.FirstPerson`)))
        (if (`self.FirstPerson`)
            (`KismetSystemLibrary.PrintString` "OP_FIRST" false true)
            (else (`KismetSystemLibrary.PrintString` "OP_THIRD" false true)))'''),
        button('K','''(set `self.Outfit` (mod (+ (`self.Outfit`) 1.0) 3.0))
        (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Mesh`) "Workwear" (`self.Outfit`))
        (`KismetSystemLibrary.PrintString` "OP_OUTFIT" false true)'''),
        button('SpaceBar','''(if (and (`self.OnGround`) (not (`self.Winding`)))
            (`self.UnCrouch`)
            (set `self.Winding` true)
            (set `self.JumpWait` (`KismetMathLibrary.SelectFloat` 0.058 0.096 (> (`self.Pace`) 82.0))))'''),
        button('C','''(if (`self.bIsCrouched`)
            (`self.UnCrouch`)
            (else (`self.Crouch`)))''')]
    for k,action in [('F','Wave'),('Q','Point')]:
        events.append(button(k,gesture(tracks,action)))
    events+=['''(event `InputAxisKey|MouseX` (params (AxisValue))
        (`self.AddControllerYawInput` AxisValue))
    (event `InputAxisKey|MouseY` (params (AxisValue))
        (`self.AddControllerPitchInput` (* AxisValue -1.0)))
    (event `self.ReceiveBeginPlay`
        (`ActorComponent.AddTickPrerequisiteActor` (`self.Mesh`) (`ActorComponent.GetOwner` (`self.Mesh`)))
        (`ActorComponent.AddTickPrerequisiteActor` (`self.ViewArm`) (`ActorComponent.GetOwner` (`self.Mesh`)))
        '''+passing['begin']()+'''
        (`KismetSystemLibrary.PrintString` "S01_WALK_READY" false true)
        (`KismetSystemLibrary.PrintString` "OP_READY" false true))''']
    return '\n'.join(events)
def move():
    rows=['''(bind (_roll _pitch _yaw) (`KismetMathLibrary.BreakRotator` (`self.GetControlRotation`)))
    (bind (_vx _vy _vz) (`KismetMathLibrary.BreakVector` (`self.GetVelocity`)))
    (bind (_px _py _pz) (`KismetMathLibrary.BreakVector` (`self.K2_GetActorLocation`)))
    (bind (_ar _ap _ay) (`KismetMathLibrary.BreakRotator` (`self.K2_GetActorRotation`)))
    (bind _flat (`KismetMathLibrary.MakeRotator` 0.0 0.0 _yaw))
    (if (not (`self.Started`))
        (set `self.Started` true)
        (set `self.OnGround` true)
        (set `self.LastX` _px) (set `self.LastY` _py) (set `self.LastYaw` _ay)
        (set `self.StepPhase` 0.226)
        (set `self.LandPhase` 1.0)
        (`Controller.SetControlRotation` (`self.GetController`)
           (`KismetMathLibrary.MakeRotator` 0.0 -10.0 _yaw)))
    (bind _manualPoint (and (and (`self.IsPointing`) (not (`self.AtPanel`))) (< (`self.GestureClock`) (`self.GestureLength`))))
    (bind _face (or _manualPoint (or (`self.FirstPerson`) (`self.HeldRightMouseButton`))))
    (set `CharacterMovementComponent.bUseControllerDesiredRotation` (`self.CharacterMovement`) _face)
    (set `CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not _face))
    (if (and (not _face) (and (< (`self.Pace`) 12.0) (< (`self.GestureClock`) (`self.GestureLength`))))
        (`self.K2_SetActorRotation` (`KismetMathLibrary.RInterpTo_Constant` (`self.K2_GetActorRotation`)
            (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.GestureYaw`)) DeltaSeconds 425.0) false))
    (bind _fast (or (`self.HeldLeftShift`) (`self.HeldRightShift`)))
    (bind _backing (and _face (or (`self.HeldS`) (`self.HeldDown`))))
    (bind _strafe (and _face (or (or (`self.HeldA`) (`self.HeldLeft`)) (or (`self.HeldD`) (`self.HeldRight`)))))
    (bind _longSpeed (`KismetMathLibrary.SelectFloat` 308.0 164.0 _fast))
    (bind _sideSpeed (`KismetMathLibrary.SelectFloat` 166.0 112.0 _fast))
    (bind _backSpeed (`KismetMathLibrary.SelectFloat` 210.0 136.0 _fast))
    (bind _limitSpeed (`KismetMathLibrary.SelectFloat` _sideSpeed (`KismetMathLibrary.SelectFloat` _backSpeed _longSpeed _backing) _strafe))''']
    for a,b,d,sign in directions:
        rows.append(f'''(if (or (`self.Held{a}`) (`self.Held{b}`))
            (`self.AddMovementInput` (`KismetMathLibrary.Get{d}Vector` _flat) {sign}.0))''')
    # On sharp changes of direction give the supporting foot time for
    # a pivot before accelerating. A camera-facing strafe remains free.
    rows.append('''(bind _intent (`self.GetPendingMovementInputVector`))
    (bind _facingInput (/ (`KismetMathLibrary.Dot_VectorVector` _intent (`self.GetActorForwardVector`))
        (`KismetMathLibrary.FMax` 0.001 (`KismetMathLibrary.VSizeXY` _intent))))
    (bind _stepping (and (not _face) (> (`KismetMathLibrary.VSizeXY` _intent) 0.1)))
    (bind _recover (`KismetMathLibrary.FClamp` (+ 0.26 (* 1.4 _facingInput)) 0.0 1.0))
    (bind _turnLimit (`KismetMathLibrary.Lerp` 32.0 _limitSpeed _recover))
    (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`)
        (`KismetMathLibrary.SelectFloat` _turnLimit _limitSpeed _stepping))''')
    return '\n'.join(rows)
def camera():
    return f"""
    {glide('ViewBlend',choose(ref('FirstPerson'),1.0,0.0),3.85)}
    {glide('FocusBlend',choose(ref('HeldRightMouseButton'),1.0,0.0),4.7)}
    (bind _v (`self.ViewBlend`))
    (bind _z (`self.FocusBlend`))
    (bind _view (* (* _v _v) (- 3.0 (* 2.0 _v))))
    (bind _third (- 1.0 _view))
    (bind _arc (* (* (`self.AirPhase`) (- 1.0 (`self.AirPhase`))) (* _third (`self.AirAlpha`))))
    (bind _focus (* (* _z _z) (- 3.0 (* 2.0 _z))))
    (bind _duck (`self.LowAlpha`))
    (bind _down {clamp('(/ (- -36.0 (`KismetMathLibrary.NormalizeAxis` _pitch)) 39.0)')})
    (bind _lean (* (* 11.5 (- 1.0 _duck)) (* _down (* _down (- 3.0 (* 2.0 _down))))))
    (bind _arm (`self.ViewArm`))
    (bind _camera (`self.OperatorCamera`))
    (set `SpringArmComponent.TargetArmLength` _arm (* _third (- 320.0 (* 194.0 _focus))))
    (set `SpringArmComponent.SocketOffset` _arm
        (`KismetMathLibrary.MakeVector` 0.0 0.0 (* _third (+ -5.0 (* 14.0 _focus)))))
    (set `SpringArmComponent.TargetOffset` _arm
        (+ (* (`KismetMathLibrary.GetForwardVector` _flat) (* _view (+ (+ 13.5 _lean) (* 13.0 _duck))))
        (`KismetMathLibrary.MakeVector` 0.0 0.0
            (- (+ (+ 32.0 {choose(ref('bIsCrouched'),19.0,0.0)}) (+ (* 41.85 _view) (* _third (* 27.0 _focus)))) (+ (* 36.0 _duck) (* 96.0 _arc))))))
    (`CameraComponent.SetFieldOfView` _camera (- (+ 84.0 (* 6.0 _view)) (* 19.0 _focus)))
    (bind _gap (`KismetMathLibrary.Vector_Distance` (`SceneComponent.K2_GetComponentLocation` _camera)
        (`SkinnedMeshComponent.GetSocketLocation` (`self.Mesh`) "head")))
    (bind _hide (or (> _view 0.84) (< _gap 45.0)))
    (if (!= _hide (`self.HeadOff`))
        (set `self.HeadOff` _hide)
        (if _hide
            (`SkinnedMeshComponent.HideBoneByName` (`self.Mesh`) "head" "PBO_None")
            (else (`SkinnedMeshComponent.UnHideBoneByName` (`self.Mesh`) "head"))))
    (bind _inside (and (< _view 0.966) (or (> _view 0.84) (< _gap 47.0))))
    (if (!= _inside (`self.QuietBody`))
        (set `self.QuietBody` _inside)
        (`SceneComponent.SetHiddenInGame` (`self.Mesh`) _inside false))"""
def shoes():
    # Read both half-cycle crossings before advancing the animation. Sprint.inl
    # can replace the phase between ticks when a running stride exceeds the walk filter.
    def sound(i,volume):
        asset=f'/Game/SafeFactory/Press/Audio/SW_OperatorBoot{i}.SW_OperatorBoot{i}'
        return f'(`GameplayStatics.PlaySound2D` "{asset}" {volume} (`KismetMathLibrary.RandomFloatInRange` 0.975 1.025))'
    def step(foot):
        def pick(a,b):
            return f'(if (< (`KismetMathLibrary.RandomFloatInRange` 0.0 1.0) 0.5) {a} (else {b}))'
        a,b,c,d=(sound(i,'_gain') for i in range(foot,8,2))
        return pick(pick(a,b),pick(c,d))
    return f"""
    (if (not _fall)
        (if (`self.OnGround`)
            (if (> (`self.Pace`) 35.0)
                (bind _gain (`KismetMathLibrary.FClamp` (+ 0.20 (* 0.00074 (`self.Pace`))) 0.20 0.60))
                (if (and (>= (`self.LastPhase`) 0.5) (< (`self.StepPhase`) 0.5))
                    {step(0)}
                    (elif (and (< (`self.LastPhase`) 0.5) (>= (`self.StepPhase`) 0.5))
                        {step(1)})))
            (else {sound(8,0.52)})))"""
def attention():
    # The gesture overlay tracks a camera ray or a particular control. Restrict
    # the offsets so free orbit never makes the head or shoulder spin around.
    return f"""
    (bind _use (and (`self.AtPanel`) (> _remain 0.0)))
    (bind _eye (+ (`self.K2_GetActorLocation`) (`KismetMathLibrary.MakeVector` 0.0 0.0 (- 54.0 (* 18.0 (`self.LowAlpha`))))))
    (bind (_gr _gp _gy) (`KismetMathLibrary.BreakRotator` (`KismetMathLibrary.FindLookAtRotation` _eye (`self.PanelTarget`))))
    (bind _dy (`KismetMathLibrary.NormalizeAxis` (- {choose('_use','_gy','_yaw')} _ay)))
    (bind _dp (`KismetMathLibrary.NormalizeAxis` {choose('_use','_gp','_pitch')}))
    (bind _absYaw (`KismetMathLibrary.Abs` _dy))
    (bind _lookWeight {clamp('(/ (- 146.0 _absYaw) 62.0)')})
    (bind _look (`KismetMathLibrary.MakeRotator` 0.0
        (`KismetMathLibrary.FClamp` (* 0.42 _dp) -21.0 18.0)
        (* _lookWeight (`KismetMathLibrary.FClamp` (* _dy 0.47) -37.0 37.0))))
    (set `self.LookBias` (`KismetMathLibrary.RInterpTo` (`self.LookBias`) _look DeltaSeconds 7.45))
    (bind _ratio (/ (`self.GestureClock`) (`KismetMathLibrary.FMax` 0.001 (`self.GestureLength`))))
    (bind _extend (* {clamp('(* 5.0 (- _ratio 0.16))')} {clamp('(* 5.0 (- 0.87 _ratio))')}))
    (bind _activeArm (* _extend (- 1.0 (`self.AirAlpha`))))
    (bind _eyePitch {choose('_manualPoint',f'(* {point_lift_deg} (`self.ViewBlend`))',0.0)})
    (bind _aim (`KismetMathLibrary.MakeRotator` 0.0
        (`KismetMathLibrary.FClamp` (+ _dp _eyePitch) -42.0 40.0)
        (`KismetMathLibrary.FClamp` _dy -43.0 43.0)))
    (set `self.PointAim` (`KismetMathLibrary.RInterpTo` (`self.PointAim`) _aim DeltaSeconds 10.0))
    {glide('AimAlpha',choose(ref('IsPointing'),'_activeArm',0.0),6.1)}
    (bind _nearPanel (and _use (not (`self.IsPointing`))))
    (if _nearPanel
        (bind _twistIn {clamp('(* 4.0 (- _ratio 0.31))')})
        (bind _twistOut {clamp('(/ (- 0.839 _ratio) 0.209)')})
        (bind _turn (* (* _twistIn _twistIn) (- 3.0 (* 2.0 _twistIn))))
        (bind _release (* (* _twistOut _twistOut) (- 3.0 (* 2.0 _twistOut))))
        (bind _pad (`KismetMathLibrary.RotateAngleAxis` (`self.GripPad`)
            (* (`self.GripOffset`) (* _turn _release)) {vector(twist_axis)}))
        (bind (_forwardPad _sidePad _heightPad) (`KismetMathLibrary.BreakVector` _pad))
        (bind _finger (+ (* (`self.GetActorForwardVector`) _forwardPad)
            (+ (* (`self.GetActorRightVector`) _sidePad) (`KismetMathLibrary.MakeVector` 0.0 0.0 _heightPad))))
        (set `self.WristTarget` (- (`self.PanelTarget`) _finger)))
    (bind _range (`KismetMathLibrary.VSizeXY` (- (`self.PanelTarget`) (`self.K2_GetActorLocation`))))
    (bind _insideArm (* {clamp('(* 0.1 (- 92.0 _range))')} {clamp('(* 0.07 (- 56.0 _absYaw))')}))
    {glide('ReachAlpha',choose('_nearPanel','(* _activeArm _insideArm)',0.0),6.1)}"""

def stance_correction(stride):
    """Keep a loaded foot near its world contact through a turning stride.

    During the flat section of Walk the ankle travels backwards exactly
    one stride per phase unit. Change XY on the ankle guide, leaving the
    original roll, lift, pole vector and limb lengths to the existing IK.
    For an extended leg, the hip may need to settle a little. Estimate
    the change in squared horizontal reach divided by twice the 82 cm
    standing height of the leg. In the contact clip, the hip follows
    about 5% of the fore-aft step and is 4.1 cm wider than the ankle.
    """
    return f"""
    (bind _rightStep (>= (`self.StepPhase`) 0.5))
    (bind _stepSign {choose('_rightStep',1.0,-1.0)})
    (bind _footPhase (mod (`self.StepPhase`) 0.5))
    (bind _onSole (and (>= _footPhase 0.071) (< _footPhase 0.39)))
    (bind _walking (and (> (`self.MoveAlpha`) 0.985) (< (+ (`self.RunAlpha`) (`self.LowAlpha`)) 0.015)))
    (bind _straight (and (< (+ (`self.BackAlpha`) (`self.SideAlpha`)) 0.015) (not _fall)))
    (bind _weight (and _onSole (and _straight (and _walking (< (+ (`self.LandAlpha`) (`self.GatherAlpha`)) 0.01)))))
    (bind _free (- 1.0 (`KismetMathLibrary.FMin` 1.0 (* DeltaSeconds 11.0))))
    (set `self.StepShiftL` (* (`self.StepShiftL`) _free))
    (set `self.StepShiftR` (* (`self.StepShiftR`) _free))
    (set `self.HipShift` (* (`self.HipShift`) _free))
    (if _weight
        (bind _contactX (- 36.6 (* _footPhase {float(stride)})))
        (bind _frontAxis (`self.GetActorForwardVector`))
        (bind _sideAxis (`self.GetActorRightVector`))
        (bind _heel (+ (`self.K2_GetActorLocation`) (+ (* _frontAxis _contactX) (* _sideAxis (* _stepSign 7.1)))))
        (if (or (< (* _stepSign (`self.SupportSide`)) 0.5) (> _travel 24.0))
            (set `self.PlantAnchor` _heel))
        (bind _drift (- (`self.PlantAnchor`) _heel))
        (bind _dx (`KismetMathLibrary.FClamp` (`KismetMathLibrary.Dot_VectorVector` _drift _frontAxis) -5.8 6.6))
        (bind _footY (* _stepSign (`KismetMathLibrary.FClamp` (* _stepSign (`KismetMathLibrary.Dot_VectorVector` _drift _sideAxis)) -4.0 10.5)))
        (bind _reach (- (`KismetMathLibrary.FClamp` (+ _contactX _dx) -25.0 25.9) _contactX))
        (bind _offset (`KismetMathLibrary.MakeVector` _reach _footY 0.0))
        (if _rightStep (set `self.StepShiftR` _offset) (else (set `self.StepShiftL` _offset)))
        (bind _moreX (* _reach (+ _reach (* 1.9 _contactX))))
        (bind _moreY (* _footY (- _footY (* 8.2 _stepSign))))
        (bind _drop (`KismetMathLibrary.FClamp` (/ (+ _moreX _moreY) 164.0) 0.0 1.6))
        (set `self.HipShift` (`KismetMathLibrary.MakeVector` 0.0 0.0 (- 0.0 _drop)))
        (set `self.SupportSide` _stepSign)
        (else (set `self.SupportSide` 0.0)))"""

def animation(variables,ab,strides):
    outputs='\n    '.join(f'(set `{ab}.{name}` _anim {ref(name)})' for name in variables.split())
    def length(a,b,c):
        return f'(`KismetMathLibrary.Lerp` (`KismetMathLibrary.Lerp` {strides[a]} {strides[b]} (`self.RunAlpha`)) {strides[c]} (`self.LowAlpha`))'
    # At the end of a fall the capsule can dip below the normal 2.15 cm
    # walking clearance for a frame. Only compensate that lost clearance on
    # a walkable floor. The capsule and the camera keep their physics path.
    # Use measured displacement for gait phase. Input cannot make feet run in
    # place against a wall. Ignore discontinuities from a warp or a level reset.
    return f"""
    (set `self.PrevPace` (`self.Pace`))
    (set `self.Pace` (`KismetMathLibrary.VSizeXY` (`self.GetVelocity`)))
    (bind _fall (`NavMovementComponent.IsFalling` (`self.CharacterMovement`)))
    (set `self.LandingOffset` (0.0 0.0 0.0))
    (if (and _fall (< _vz 0.0))
        (bind _floor (`CharacterMovementComponent.K2_FindFloor` (`self.CharacterMovement`) (`self.K2_GetActorLocation`)))
        (bind (_blocking _walkable _line _sweepDist _lineDist _floorHit) (break `FindFloorResult` _floor))
        (if _walkable
            (bind _floorGap (`KismetMathLibrary.SelectFloat` _lineDist _sweepDist _line))
            (bind _lift (`KismetMathLibrary.FClamp` (- 2.15 _floorGap) 0.0 2.15))
            (set `self.LandingOffset` (`KismetMathLibrary.MakeVector` 0.0 0.0 _lift))))
    (if (`self.Winding`)
        (set `self.JumpWait` (- (`self.JumpWait`) DeltaSeconds))
        (if (or _fall (<= (`self.JumpWait`) 0.0))
            (set `self.Winding` false)
            (if (not _fall) (`self.Jump`))))
    {glide('GatherAlpha',choose(ref('Winding'),choose('(> (`self.Pace`) 82.0)',.135,.47),0.0),6.8)}
    (bind _delta (`KismetMathLibrary.MakeVector` (- _px (`self.LastX`)) (- _py (`self.LastY`)) 0.0))
    (bind _travel (`KismetMathLibrary.VSizeXY` _delta))
    (bind _vel (`self.GetVelocity`))
    (bind _forward (`KismetMathLibrary.Dot_VectorVector` _vel (`self.GetActorForwardVector`)))
    (bind _right (`KismetMathLibrary.Dot_VectorVector` _vel (`self.GetActorRightVector`)))
    (bind _sideIntent {choose('_face',1.0,0.0)})
    (bind _ax (`KismetMathLibrary.Lerp` (`self.Pace`) (`KismetMathLibrary.Abs` _forward) _sideIntent))
    (bind _ayv (* _sideIntent (`KismetMathLibrary.Abs` _right)))
    (bind _angle (`KismetMathLibrary.NormalizeAxis` (- _ay (`self.LastYaw`))))
    (bind _turnRate (/ (`KismetMathLibrary.Abs` _angle) (`KismetMathLibrary.FMax` 0.001 DeltaSeconds)))
    (bind _turnVel (/ _angle (`KismetMathLibrary.FMax` 0.001 DeltaSeconds)))
    (bind _accel (/ (- (`self.Pace`) (`self.PrevPace`)) (`KismetMathLibrary.FMax` 0.001 DeltaSeconds)))
    (bind _loaded (* (- 1.0 (`self.AirAlpha`)) (- 1.0 (`self.ActionAlpha`))))
    (bind _bank (* (* _loaded {clamp('(/ (`self.Pace`) 262.0)')}) (`KismetMathLibrary.FClamp` (* _turnVel 0.029) -7.75 7.75)))
    (bind _nose (* _loaded (`KismetMathLibrary.FClamp` (* _accel -0.0064) -5.3 3.75)))
    (set `self.BodyLean` (`KismetMathLibrary.RInterpTo` (`self.BodyLean`) (`KismetMathLibrary.MakeRotator` _bank _nose 0.0) DeltaSeconds 7.7))
    (set `self.BreathTime` (mod (+ (`self.BreathTime`) DeltaSeconds) 7.0))
    {glide('LowAlpha',choose(ref('bIsCrouched'),1.0,0.0),4.6)}
    (if (or (not _face) (> (`KismetMathLibrary.Abs` _forward) 7.0))
        {glide('BackAlpha',choose('(and _face (< _forward 0.0))',1.0,0.0),8.6)})
    (if (> (`KismetMathLibrary.Abs` _right) 7.0)
        {glide('RightAlpha',choose('(> _right 0.0)',1.0,0.0),8.6)})
    (bind _fwdLen {length('Walk','Run','LowWalk')})
    (bind _backLen {length('Back','FastBack','LowBack')})
    (bind _sideLen {length('Side','FastSide','LowSide')})
    (bind _longLen (`KismetMathLibrary.Lerp` _fwdLen _backLen (`self.BackAlpha`)))
    (bind _xRate (/ _ax _longLen))
    (bind _yRate (/ _ayv _sideLen))
    (bind _freq (+ _xRate _yRate))
    (if (> (`self.Pace`) 7.0)
        {glide('SideAlpha','(/ _yRate (`KismetMathLibrary.FMax` 0.001 _freq))',6.8)})
    (bind _walkSpeed (`KismetMathLibrary.Lerp` (`KismetMathLibrary.Lerp` 164.0 136.0 (`self.BackAlpha`)) 112.0 (`self.SideAlpha`)))
    (bind _fastSpeed (`KismetMathLibrary.Lerp` (`KismetMathLibrary.Lerp` 308.0 210.0 (`self.BackAlpha`)) 166.0 (`self.SideAlpha`)))
    (bind _sprint {clamp('(/ (- (`self.Pace`) _walkSpeed) (- _fastSpeed _walkSpeed))')})
    {glide('RunAlpha','(* _sprint (- 1.0 (`self.LowAlpha`)))',4.95)}
    (bind _moveSpeed (`KismetMathLibrary.Lerp` (* _walkSpeed 0.79) 73.0 (`self.LowAlpha`)))
    {glide('MoveAlpha',clamp('(/ (`self.Pace`) _moveSpeed)'),5.5)}
    {shoes()}
    (set `self.LastPhase` (`self.StepPhase`))
    (if (and (not _fall) (< _travel (+ 5.0 (* 360.0 DeltaSeconds))))
        (bind _advance (* _travel (/ _freq (`KismetMathLibrary.FMax` 1.0 (`self.Pace`)))))
        (set `self.StepPhase` (mod (+ (`self.StepPhase`) (`KismetMathLibrary.FMin` 0.23 _advance)) 1.0)))
    (if (and (not _fall) (< (`self.MoveAlpha`) 0.005))
        (set `self.StepPhase` {choose('(< (`self.StepPhase`) 0.5)',0.226,0.726)}))
    (bind _pivoting (and (not _fall) (and (< (`self.Pace`) 61.0) (> _turnRate 33.0))))
    {glide('TurnAlpha',choose('_pivoting',clamp('(/ _turnRate 155.0)'),0.0),6.0)}
    (if _pivoting
        {glide('TurnRightAlpha',choose('(> _angle 0.0)',1.0,0.0),8.0)}
        (set `self.TurnPhase` (mod (+ (`self.TurnPhase`) (`KismetMathLibrary.FMin` 0.20 (/ (`KismetMathLibrary.Abs` _angle) 126.0))) 1.0)))
    (set `self.LastYaw` _ay)
    (set `self.LastX` _px)
    (set `self.LastY` _py)
    {glide('AirAlpha',choose('_fall',1.0,0.0),9.0)}
    (if _fall
        (if (`self.OnGround`)
            (set `self.JumpDriveAlpha` {clamp('(/ (- _forward 81.0) 119.0)')})
            (set `self.LeadRightAlpha` {choose('(and (>= (`self.StepPhase`) 0.12) (< (`self.StepPhase`) 0.62))',1.,0.)}))
        (set `self.AirPhase` {clamp('(/ (- 375.0 _vz) 750.0)')})
        (set `self.LandPhase` 1.0)
        (else
            (if (and (not (`self.OnGround`)) (> (`self.AirPhase`) 0.64))
                (if (> (`self.JumpDriveAlpha`) 0.42)
                    (set `self.StepPhase` (+ 0.072 (* 0.5 (`self.LeadRightAlpha`)))))
                (set `self.LandPhase` 0.0))
            (set `self.LandPhase` {clamp('(+ (`self.LandPhase`) (* 2.68 DeltaSeconds))')})))
    (bind _restore {clamp('(* 1.54 (- 1.0 (`self.LandPhase`)))')})
    (set `self.LandAlpha` (* _restore (* (- 1.0 (* 0.75 (`self.MoveAlpha`))) (- 1.0 (`self.LowAlpha`)))))
    (set `self.GestureClock` (+ (`self.GestureClock`) DeltaSeconds))
    (if (and _manualPoint (`self.PressedQ`))
        (set `self.GestureClock` (`KismetMathLibrary.FMin` (`self.GestureClock`) (* 0.545 (`self.GestureLength`)))))
    (if (> (`self.GestureLength`) 0.0)
        (set `self.ActionTime` (+ (`self.GestureStart`) (`KismetMathLibrary.FMin` (`self.GestureClock`) (`self.GestureLength`)))))
    {glide('PreviousAlpha',0.0,choose(ref('AtPanel'),4.45,3.26))}
    (bind _remain (- (`self.GestureLength`) (`self.GestureClock`)))
    (bind _easeOut {clamp('(* _remain 4.35)')})
    {glide('ActionAlpha','_easeOut',6.85)}
    (set `self.BodyAlpha` (* (`self.ActionAlpha`) (- 1.0 (* 0.69 (`self.MoveAlpha`)))))
    {stance_correction(strides['Walk'])}
    {attention()}
    (set `self.OnGround` (not _fall))
    (bind _anim (cast `{ab}` (`SkeletalMeshComponent.GetAnimInstance` (`self.Mesh`))))
    {outputs}"""
def source(tracks,variables,ab,strides,passing):
    return (controls(tracks,passing)+'\n(event `self.ReceiveTick` (params (DeltaSeconds))\n'+
            move()+animation(variables,ab,strides)+camera()+passing['tick']()+')')

"""Bind gestures only after the lesson or production cell accepts the input."""
def enhance_hud(source,tracks,color,panel_changes=()):
    pawn='/Game/SafeFactory/Press/Training/BP_FloorOperator'
    def call(action,key):
        start,duration=tracks[action]
        point,hold=tracks['Point']
        v='_operator'+key
        # Locations are the panel faces, not the centre of each whole machine.
        # Keep the lesson's distance checks intact. From beyond arm's reach,
        # indicate the control rather than playing a button press in mid-air.
        targets={'1':'(-575.65 -290.0 128.0)','2':'(-575.3 -284.2 124.6)',
                 '3':'(-574.2 -289.9 122.0)',
                 '5':'(-138.0 -359.28 120.31)','6':'(-76.0 625.01 127.84)'}
        target=targets[key[-1]]
        if key.startswith('REQUEST'):
            target={'5':'(-138.0 -367.83 120.31)','6':'(-76.0 617.03 127.84)'}[key[-1]]
        near='_close'+key
        return f"""
        (bind {v} (cast `{pawn}` (`GameplayStatics.GetPlayerPawn` 0)))
        (bind _from{key} (`Actor.K2_GetActorLocation` {v}))
        (bind (_roll{key} _pitch{key} _yaw{key}) (`KismetMathLibrary.BreakRotator`
            (`KismetMathLibrary.FindLookAtRotation` _from{key} {target})))
        (bind {near} (< (`KismetMathLibrary.VSizeXY` (- {target} _from{key})) 86.0))
        (set `{pawn}.PreviousTime` {v} (`{pawn}.ActionTime` {v}))
        (set `{pawn}.PreviousAlpha` {v} (`{pawn}.ActionAlpha` {v}))
        (set `{pawn}.AtPanel` {v} true)
        (set `{pawn}.IsPointing` {v} (not {near}))
        (set `{pawn}.PanelTarget` {v} {target})
        (set `{pawn}.GestureYaw` {v} _yaw{key})
        (set `{pawn}.GripPad` {v} {vector(pads[action])})
        (set `{pawn}.GripOffset` {v} {49.0 if action=='Lock' else 0.0})
        (set `{pawn}.GestureStart` {v} {choose(near,round(start,7),round(point,7))})
        (set `{pawn}.GestureLength` {v} {choose(near,round(duration,7),hold)})
        (set `{pawn}.GestureClock` {v} (* (* 0.22 (`{pawn}.GestureLength` {v})) (`{pawn}.ActionAlpha` {v})))"""
    for i,name in enumerate(('Use','Lock','Tag'),1):
        step=log(f'S01_STEP_{i}')
        assert source.count(step)==1
        cue=call(name,str(i))
        if panel_changes:
            # Keep the input decision immediate. Present the hardware changes
            # at full reach, compensating for gestures that were interrupted.
            length=f'(`{pawn}.GestureLength` _operator{i})'
            elapsed=f'(`{pawn}.GestureClock` _operator{i})'
            cue+=assign('PanelWait',choose('_close'+str(i),f'(- (* 0.391 {length}) {elapsed})',0.0))
        source=source.replace(step,step+cue)
    if panel_changes:
        tick='(event `self.ReceiveTick` (params (DeltaSeconds))'
        assert source.count(tick)==1
        # Apply all accepted steps if several inputs occur in the same frame.
        parts='\n'.join(f'(if (and (< (`self.PanelShown`) {i}) (>= (`self.Progress`) {i})) {change})'
                          for i,change in enumerate(panel_changes,1))
        source=source.replace(tick,tick+f"""
    (if (< (`self.PanelShown`) (`self.Progress`))
        (set `self.PanelWait` (- (`self.PanelWait`) DeltaSeconds))
        (if (<= (`self.PanelWait`) 0.0)
            {parts}
            (set `self.PanelShown` (`self.Progress`))))""")
        reset=assign('Progress','0')
        source=source.replace(reset,reset+assign('PanelShown','0')+assign('PanelWait','0.0'))
    for k in ('REQUEST','CANCEL','RESTART'):
        for station in ('5','6'):
            step=log('S01_'+k+station)
            assert source.count(step)==1
            source=source.replace(step,step+call('Use',k+station))
    reset=assign('Progress','0')
    source=source.replace(reset,reset+f"""
        (bind _resetPlayer (cast `{pawn}` (`GameplayStatics.GetPlayerPawn` 0)))
        (set `{pawn}.GestureLength` _resetPlayer 0.0)""")
    slot='(if (== (`self.Quiet`) 0)'
    assert source.count(slot)==1
    guide=f"""
        (bind _bottom (`KismetMathLibrary.Conv_IntToDouble` SizeY))
        (`self.DrawRect` {color(.006,.019,.023,.82)} 20.0 (- _bottom 60.0) 708.0 39.0)
        (`self.DrawRect` {color(.19,.93,.66)} 20.0 (- _bottom 60.0) 4.0 39.0)
        (`self.DrawText` "V  시점 전환" {color(.19,.93,.66)} 36.0 (- _bottom 51.0) :`Scale` 1.15)
        (if (`Character.bIsCrouched` (`GameplayStatics.GetPlayerCharacter` 0))
            (`self.DrawText` "앉은 상태     C  일어서기     Shift  일어나 달리기     F  인사     Q  가리키기     K  조끼 색"
              {color(1.,.77,.36)} 141.0 (- _bottom 51.0) :`Scale` 1.15)
            (else (`self.DrawText` "Shift  달리기     Space  점프     C  앉기     F  인사     Q  가리키기     우클릭  확대     K  조끼 색"
              {color(.96,.988,1.)} 141.0 (- _bottom 51.0) :`Scale` 1.15)))"""
    return source.replace(slot,slot+guide)
