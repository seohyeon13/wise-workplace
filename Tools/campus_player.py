"""Handle an operator interaction without replacing CharacterMovement or the existing pose graph.
The door runs in PrePhysics before its user. A phase target feeds the existing world-space
elbow IK and a grip pose sampled from the operator's own skinned finger rig.
"""
import json, runpy
from pathlib import Path
ANIM=('BreathTime StepPhase MoveAlpha RunAlpha LowAlpha AirAlpha AirPhase JumpDriveAlpha LeadRightAlpha GatherAlpha LandAlpha LandPhase '
      'BackAlpha SideAlpha RightAlpha TurnAlpha TurnPhase TurnRightAlpha '
      'ActionTime ActionAlpha BodyAlpha PreviousTime PreviousAlpha ReachAlpha AimAlpha LookBias PointAim BodyLean '
      'WristTarget LandingOffset StepShiftL StepShiftR HipShift')
ACT='/Game/SafeFactory/Press/Training/BP_FloorOperator'
def fields(editor,u,pawn):
    old=list(map(str,editor.list_member_variable_names(pawn)))
    for k,vs in {'float':'DoorYaw DoorAge DoorLens','int':'DoorMode DoorGrip','vector':'DoorStand'}.items():
        typ=editor.get_struct_type(u.Vector.static_struct()) if k=='vector' else editor.get_basic_type_by_name(k)
        for v in vs.split():
            if v not in old:assert editor.add_member_variable(pawn,v,typ),v
def extend(src,tracks):
    def swap(a,b):
        nonlocal src
        assert src.count(a)==1,(a,src.count(a))
        src=src.replace(a,b)
    def pre(a,b):swap(a,b+a)
    def post(a,b):swap(a,a+b)
    # No discontinuous repositioning. Move through normal acceleration, release
    # under braking, turn and transfer weight before initiating the reach.
    pre('(bind _manualPoint ','''(bind _onDoor (> (`self.DoorMode`) 0))
    (bind _approachDoor (== (`self.DoorMode`) 1))
    (bind _trackGrip (and _onDoor (or _approachDoor (< (`self.DoorAge`) 0.933))))
    (bind _faceDoor (`KismetMathLibrary.MakeRotator` 0.0 0.0 (`self.DoorYaw`)))
    (bind (_slX _slY _slZ) (`KismetMathLibrary.BreakVector` (- (`self.DoorStand`) (`self.K2_GetActorLocation`))))
    (bind _walkToDoor (`KismetMathLibrary.MakeVector` _slX _slY 0.0))
    (bind _leftToDoor (`KismetMathLibrary.VSizeXY` _walkToDoor))
    (if _onDoor
        (`self.UnCrouch`)
        (`self.K2_SetActorRotation` (`KismetMathLibrary.RInterpTo_Constant` (`self.K2_GetActorRotation`) _faceDoor DeltaSeconds 392.0) false)
        (bind _eyeFirst (`KismetMathLibrary.SelectFloat` -19.0 -37.0 _approachDoor))
        (bind _eyeThird (`KismetMathLibrary.SelectFloat` -11.0 -17.0 _approachDoor))
        (bind _aimFirst (`KismetMathLibrary.SelectFloat` 9.0 23.0 _approachDoor))
        (bind _atGrip (== (`self.DoorGrip`) 1))
        (bind _aimThird (`KismetMathLibrary.SelectFloat` -11.0
            (`KismetMathLibrary.SelectFloat` -15.5 -27.0 _atGrip) _approachDoor))
        (bind _eyeDoor (`KismetMathLibrary.MakeRotator` 0.0
            (`KismetMathLibrary.SelectFloat` (`KismetMathLibrary.SelectFloat` _eyeFirst _eyeThird (`self.FirstPerson`)) -8.0 _trackGrip)
            (+ (`self.DoorYaw`) (`KismetMathLibrary.SelectFloat`
                (`KismetMathLibrary.SelectFloat` _aimFirst _aimThird (`self.FirstPerson`)) 0.0 _trackGrip))))
        (`Controller.SetControlRotation` (`self.GetController`)
            (`KismetMathLibrary.RInterpTo` (`self.GetControlRotation`) _eyeDoor DeltaSeconds 7.35)))
    ''')
    swap('(bind _face (or _manualPoint (or (`self.FirstPerson`) (`self.HeldRightMouseButton`))))',
         '(bind _face (and (not _onDoor) (or _manualPoint (or (`self.FirstPerson`) (`self.HeldRightMouseButton`)))))')
    swap('`CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (not _face)',
         '`CharacterMovementComponent.bOrientRotationToMovement` (`self.CharacterMovement`) (and (not _onDoor) (not _face))')
    swap('(if (and (not _face) (and (< (`self.Pace`)', '(if (and (not (or _onDoor _face)) (and (< (`self.Pace`)')
    i=src.index('(if (or (`self.HeldW`) (`self.HeldUp`))')
    j=src.index('(bind _intent',i)
    src=src[:i]+'''(if _onDoor
        (if (and _approachDoor (> _leftToDoor 2.05))
            (`self.AddMovementInput` (* _walkToDoor (/ 1.0 (`KismetMathLibrary.FMax` _leftToDoor 0.001))) 1.0)
            (else (`MovementComponent.StopMovementImmediately` (`self.CharacterMovement`))))
        (else
            '''+src[i:j]+'''))
    '''+src[j:]
    post('(`KismetMathLibrary.SelectFloat` _turnLimit _limitSpeed _stepping))','''
    (if _onDoor
        (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`)
            (`KismetMathLibrary.FClamp` (* _leftToDoor 5.3) 16.0 152.0)))''')
    # The body points at the door during alignment. Drive lateral and backward
    # strides from actual velocity, including while backing up to the switch.
    swap('(bind _sideIntent (`KismetMathLibrary.SelectFloat` 1.0 0.0 _face))',
         '(bind _sideIntent (`KismetMathLibrary.SelectFloat` 1.0 0.0 (or _face _onDoor)))')
    swap('(and _face (< _forward 0.0))','(and (or _face _onDoor) (< _forward 0.0))')
    for k in ('C','SpaceBar','Q','F'):
        v='(if (not (`self.Pressed'+k+'`))'
        swap(v,'(if (and (not (`self.Pressed'+k+'`)) (== (`self.DoorMode`) 0))')
    # The grip is held just before the twist of the maintenance action. The
    # four knuckles wrap around the vertical bar, then unwind on release.
    lock=tracks['Lock'][0];touch=tracks['Use'][0]
    override=f'''(if (== (`self.DoorMode`) 2)
        (bind _dT (`self.DoorAge`))
        (bind _inHand (`KismetMathLibrary.FClamp` (/ _dT 0.485) 0.0 1.0))
        (bind _outHand (`KismetMathLibrary.FClamp` (/ (- _dT 0.88) 0.52) 0.0 1.0))
        (bind _pull (* _inHand (- 1.0 _outHand)))
        (bind _inIK (`KismetMathLibrary.FClamp` (/ (- _dT 0.096) 0.365) 0.0 1.0))
        (bind _outIK (`KismetMathLibrary.FClamp` (/ (- _dT 0.889) 0.368) 0.0 1.0))
        (bind _ikLevel (* _inIK (- 1.0 _outIK)))
        (bind _doorIK (* (* _ikLevel _ikLevel) (- 3.0 (* 2.0 _ikLevel))))
        (bind _holdGrip (== (`self.DoorGrip`) 1))
        (bind _timePull (+ {lock:.7f} (* _pull 0.4)))
        (bind _timeTouch (+ {touch:.7f} (* _pull 0.455)))
        (set `self.ActionTime` (`KismetMathLibrary.SelectFloat` _timePull _timeTouch _holdGrip))
        (set `self.ReachAlpha` _doorIK)
        (set `self.AimAlpha` 0.0)
        (set `self.LookBias` (`KismetMathLibrary.RInterpTo` (`self.LookBias`)
            (`KismetMathLibrary.MakeRotator` 0.0 (* -17.0 _pull) (* _dy 0.46)) DeltaSeconds 8.0)))
    '''
    pre('(bind _anim (cast `/Game/SafeFactory/Press/Training/ABP_Operator`',override)
    pre('(bind _arm (`self.ViewArm`))','''(set `self.DoorLens` (`KismetMathLibrary.FInterpTo_Constant` (`self.DoorLens`)
        (`KismetMathLibrary.SelectFloat` 1.0 0.0 _trackGrip) DeltaSeconds 2.03))
    (bind _lensPhase (`self.DoorLens`))
    (bind _dLens (* _third (* (* _lensPhase _lensPhase) (- 3.0 (* 2.0 _lensPhase)))))
    ''')
    swap('(* _third (- 320.0 (* 194.0 _focus)))',
         '(* _third (`KismetMathLibrary.Lerp` (- 320.0 (* 194.0 _focus)) 157.0 _dLens))')
    # The base camera is centered. Preserve the campus shoulder offset.
    swap('0.0 0.0 (* _third (+ -5.0', '0.0 (* _third (+ (+ 44.0 (* 3.0 _focus)) (* 4.0 _dLens))) (* _third (+ -5.0')
    swap('(* _third (* 27.0 _focus))','(* _third (+ (* 27.0 _focus) (* 47.0 _dLens)))')
    swap('(- (+ 84.0 (* 6.0 _view)) (* 19.0 _focus))',
         '(`KismetMathLibrary.Lerp` (- (+ 84.0 (* 6.0 _view)) (* 19.0 _focus)) 72.0 _dLens)')
    assert src.count('(')==src.count(')'),(src.count('('),src.count(')'))
    return src
def apply(env):
    u=env['u'];edit=env['edit'];root=env['root']
    pawn=env['assets'].load_asset(ACT)
    fields(edit,u,pawn)
    edit.compile_blueprint(pawn)
    data=json.loads((root/'SourceArt/Press/Crew/operator.json').read_text('utf8'))
    g=runpy.run_path(str(root/'Tools/player_graph.py'))
    aisle=runpy.run_path(str(root/'Tools/aisle_graph.py'))
    base=g['source'](data['tracks'],ANIM,'/Game/SafeFactory/Press/Training/ABP_Operator',data['strides'],aisle)
    tokens=['OP_READY','DoorAge','DoorStand','DoorLens','WristTarget','PassRunner','GestureLength']
    env['write'](pawn,extend(base,data['tracks']),'campus-player',tokens+[f'SW_OperatorBoot{i}' for i in range(9)])
