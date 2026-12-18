"""One reusable Blueprint per pair of sliding leaves. The handle drives the glove in world space."""
def logic(tracks):
    p='/Game/SafeFactory/Press/Training/BP_FloorOperator'
    hud='/Game/SafeFactory/Press/Training/BP_PressHUD'
    def field(k):return '(`'+p+'.'+k+'` _op)'
    def setp(k,v):return '(set `'+p+'.'+k+'` _op '+str(v)+')'
    def gui(k):return '(`'+hud+'.'+k+'` _hud)'
    def seth(k,v):return '(set `'+hud+'.'+k+'` _hud '+str(v)+')'
    def say(m):return '(`KismetSystemLibrary.PrintString` "'+m+'" false true)'
    def choose(t,a,b):return f'(`KismetMathLibrary.SelectFloat` {a} {b} {t})'
    def norm(v):return f'(`KismetMathLibrary.FClamp` {v} 0.0 1.0)'
    def sound(name,gain=1.,pitch='1.0'):
        return f'(`GameplayStatics.PlaySoundAtLocation` "/Game/SafeFactory/Press/Audio/SW_Floor_{name}.SW_Floor_{name}" _origin (`KismetMathLibrary.MakeRotator` 0.0 0.0 0.0) {gain} {pitch})'
    lock,press=tracks['Lock'][0],tracks['Use'][0]
    def stop():
        return f'''{setp('DoorMode',0)}
                {setp('DoorAge','0.0')}
                {setp('AtPanel','false')}
                {setp('GestureClock','2.0')}
                (set `self.Stage` 0)
                (set `self.Age` 0.0)'''
    def align():
        return f'''
                (set `self.Side` {choose('(< _along 0.0)','-1.0','1.0')})
                (set `self.WantsOpen` (not (`self.Opened`)))
                (set `self.Stage` 1)
                (set `self.Age` 0.0)
                (bind _openNow (`self.WantsOpen`))
                (bind _frontNow (`self.Side`))
                (bind _reachX {choose('_openNow','69.2',choose('(> _frontNow 0.0)','89.2','(+ (`self.BackSwitch`) 56.0)'))})
                (bind _reachY {choose('_openNow','3.3','(- (`self.Travel`) 17.5)')})
                (bind _spot (+ _origin (- (* _forward (* _frontNow _reachX)) (* _right (* _frontNow _reachY)))))
                {setp('DoorStand','_spot')}
                {setp('DoorYaw','(`KismetMathLibrary.NormalizeAxis` (+ _doorYaw '+choose('(> _frontNow 0.0)','180.0','0.0')+'))')}
                {setp('DoorMode',1)}
                {setp('AtPanel','false')}
                {setp('IsPointing','false')}
                {setp('GestureLength','0.0')}
                {say('SF_DOOR_APPROACH')}'''
    def contact():
        return f'''
                (set `self.Stage` 2)
                (set `self.Age` 0.0)
                {setp('DoorMode',2)}
                {setp('DoorAge','0.0')}
                {setp('PreviousTime',field('ActionTime'))}
                {setp('PreviousAlpha',field('ActionAlpha'))}
                {setp('AtPanel','true')}
                {setp('IsPointing','false')}
                {setp('GestureYaw',field('DoorYaw'))}
                {setp('GestureLength','1.46')}
                {setp('GestureClock','0.0')}
                {setp('GripOffset','0.0')}
                (if (`self.WantsOpen`)
                    {setp('DoorGrip',1)}
                    {setp('GripPad','(6.38 -6.17 -0.51)')}
                    {setp('GestureStart',f'{lock:.7f}')}
                    {say('SF_DOOR_GRASP')}
                    (else
                    {setp('DoorGrip',0)}
                    {setp('GripPad','(15.893 -5.624 0.637)')}
                    {setp('GestureStart',f'{press:.7f}')}
                    {say('SF_DOOR_BUTTON')}))'''
    def slide(t):
        return f'''
                (bind _ease {norm(t)})
                (bind _fraction (* (* _ease _ease) (- 3.0 (* 2.0 _ease))))
                (set `self.Gap` {choose('(`self.WantsOpen`)','_fraction','(- 1.0 _fraction)')})
                (bind _span (* (`self.Travel`) (`self.Gap`)))
                (bind _dx (* _right _span))
                (`Actor.K2_SetActorLocation` (`self.LeftPanel`) (- _origin _dx) false true)
                (`Actor.K2_SetActorLocation` (`self.RightPanel`) (+ _origin _dx) false true)'''
    def position():
        return f'''
                (bind _side (`self.Side`))
                (bind _pickup (`self.WantsOpen`))
                (bind _grabStop {norm('(/ 0.351 (`self.Seconds`))')})
                (bind _maxMove (* (`self.Travel`) (* (* _grabStop _grabStop) (- 3.0 (* 2.0 _grabStop)))))
                (bind _letGo {norm('(/ (- (`self.Age`) 0.879) 0.292)')})
                (bind _pullAway (* 13.7 (* (* _letGo _letGo) (- 3.0 (* 2.0 _letGo)))))
                (bind _buttonX {choose('(> _side 0.0)','33.25','(`self.BackSwitch`)')})
                (bind _whereX (+ _pullAway {choose('_pickup','12.0','_buttonX')}))
                (bind _whereY {choose('_pickup','(+ 12.0 (`KismetMathLibrary.FMin` _span _maxMove))','(+ (`self.Travel`) 15.0)')})
                (bind _whereZ {choose('_pickup','125.0','123.0')})
                (bind _handTarget (+ (+ _origin (- (* _forward (* _side _whereX)) (* _right (* _side _whereY))))
                                     (`KismetMathLibrary.MakeVector` 0.0 0.0 _whereZ)))
                {setp('PanelTarget','_handTarget')}
                {setp('DoorAge','(`self.Age`)')}'''
    # A pure FInterp node re-evaluates on every execution pin. Read back Gap
    # after the write so the two leaves and the terminal check use exactly one step.
    close_guard=f'''
                (if (and _inPassage (not (`self.WantsOpen`)))
                    (set `self.Stage` 3)
                    (set `self.WantsOpen` true)
                    (set `self.Age` 0.0)
                    (set `self.ReturnFrom` (`self.Gap`))
                    {setp('DoorMode',0)}
                    {setp('AtPanel','false')}
                    {setp('GestureClock','2.0')}
                    {say('SF_DOOR_CLEARANCE')})'''
    # The controller never teleports the character. Travel and hand pose share
    # the same age and travel values, and the two actor references are saved on
    # the controller, so no global search or line trace is needed each frame.
    return f'''(event `self.ReceiveBeginPlay`
    (bind _user (`GameplayStatics.GetPlayerPawn` 0))
    (if (`KismetSystemLibrary.IsValid` _user)
        (`Actor.AddTickPrerequisiteActor` _user (`ActorComponent.GetOwner` (`self.RootComponent`)))))
(event `self.ReceiveTick` (params (DeltaSeconds))
    (bind _op (cast `{p}` (`GameplayStatics.GetPlayerPawn` 0)))
    (bind _hud (cast `{hud}` (`PlayerController.GetHUD` (`GameplayStatics.GetPlayerController` 0))))
    (if (and (`KismetSystemLibrary.IsValid` _op) (`KismetSystemLibrary.IsValid` _hud))
        (bind _origin (`self.K2_GetActorLocation`))
        (bind _forward (`self.GetActorForwardVector`))
        (bind _right (`self.GetActorRightVector`))
        (bind (_roll _pitch _doorYaw) (`KismetMathLibrary.BreakRotator` (`self.K2_GetActorRotation`)))
        (bind _where (`Actor.K2_GetActorLocation` _op))
        (bind _delta (- _where _origin))
        (bind _distance (`KismetMathLibrary.VSizeXY` _delta))
        (bind _along (`KismetMathLibrary.Dot_VectorVector` _forward _delta))
        (bind _across (`KismetMathLibrary.Dot_VectorVector` _right _delta))
        (bind _near (and (< _distance (`self.Radius`)) (< (`KismetMathLibrary.Abs` _across) (+ (`self.Travel`) 87.0))))
        (bind _inPassage (and (< (`KismetMathLibrary.Abs` _along) 59.0) (< (`KismetMathLibrary.Abs` _across) (+ (`self.Travel`) 26.0))))
        (if _near
            {seth('DoorKey','(`self.DoorNumber`)')}
            (if (== (`self.Stage`) 0)
                (if (`self.Opened`)
                    (if _inPassage {seth('DoorHint',4)}
                        (else {seth('DoorHint',1)}))
                    (else {seth('DoorHint',0)}))
                (elif (`self.WantsOpen`) {seth('DoorHint',2)}
                    (else {seth('DoorHint',3)})))
            (elif (== {gui('DoorKey')} (`self.DoorNumber`)) {seth('DoorKey',0)}))
        (if (!= (`self.Pulse`) {gui('DoorPulse')})
            (set `self.Pulse` {gui('DoorPulse')})
            (if (and _near (and (== (`self.Stage`) 0) (== {field('DoorMode')} 0)))
                (if (and (`self.Opened`) _inPassage)
                    {say('SF_DOOR_OCCUPIED')}
                    (else {align()}))))
        (if (> (`self.Stage`) 0)
            (set `self.Age` (+ (`self.Age`) DeltaSeconds))
            (if (and (> _distance 396.0) (< (`self.Stage`) 3))
                (set `self.Stage` 3)
                (set `self.ReturnFrom` (`self.Gap`))
                (set `self.WantsOpen` (`self.Opened`))
                (set `self.Age` 0.0)
                {setp('DoorMode',0)}
                {setp('AtPanel','false')}
                {setp('GestureClock','2.0')})
            (if (== (`self.Stage`) 1)
                (bind _remaining (`KismetMathLibrary.VSizeXY` (- {field('DoorStand')} _where)))
                (bind (_r0 _p0 _bodyYaw) (`KismetMathLibrary.BreakRotator` (`Actor.K2_GetActorRotation` _op)))
                (bind _errorYaw (`KismetMathLibrary.Abs` (`KismetMathLibrary.NormalizeAxis` (- _bodyYaw {field('DoorYaw')}))))
                (if (and (and (< _remaining 4.9) (< _errorYaw 4.5)) (and (> (`self.Age`) 0.184) (< {field('Pace')} 23.0)))
                    {contact()}
                    (elif (> (`self.Age`) 3.8)
                        {stop()}
                        {say('SF_DOOR_CANCEL')})))
            (if (== (`self.Stage`) 2)
                {close_guard})
            (if (== (`self.Stage`) 2)
                {slide('(/ (- (`self.Age`) 0.512) (`self.Seconds`))')}
                {position()}
                (if (and (>= (`self.Age`) 0.475) (< (- (`self.Age`) DeltaSeconds) 0.475))
                    {sound('Latch',.245)}
                    {sound('Slide',.14,'0.82')}
                    {say('SF_DOOR_SLIDE')})
                (if (>= (`self.Age`) (+ 0.512 (`self.Seconds`)))
                    (set `self.Opened` (`self.WantsOpen`))
                    {sound('Contact',.145,'0.83')}
                    (if (`self.Opened`) {say('SF_DOOR_OPEN')} (else {say('SF_DOOR_CLOSED')}))
                    {stop()}))
            (if (== (`self.Stage`) 3)
                (bind _back (`KismetMathLibrary.FInterpTo_Constant` (`self.Gap`) {choose('(`self.WantsOpen`)','1.0','0.0')} DeltaSeconds 1.62))
                (set `self.Gap` _back)
                (bind _adjust (* _right (* (`self.Travel`) (`self.Gap`))))
                (`Actor.K2_SetActorLocation` (`self.LeftPanel`) (- _origin _adjust) false true)
                (`Actor.K2_SetActorLocation` (`self.RightPanel`) (+ _origin _adjust) false true)
                (if (or (>= (`self.Gap`) 1.0) (<= (`self.Gap`) 0.0))
                    (set `self.Stage` 0)
                    (set `self.Opened` (`self.WantsOpen`)))))))
'''
