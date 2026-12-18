"""Generate a fixed-size, local HUD and two independent cycle-stop controls.
Use the authored 4/8 second work envelopes. No scanning the world in Tick.
"""
from pathlib import Path
import runpy
COUNTERS=runpy.run_path(str(Path(__file__).with_name('press_counts.py')))['METERS']
CELLS=((5,'Feed',-49,-444,4.,'코일 자동 프레스'),(6,'Hydro',-14,531,8.,'2차 성형 프레스'))
def add(editor,u,hud):
    current=set(map(str,editor.list_member_variable_names(hud)))
    for key in ('Run5','Run6','Quiet','Motor5','Motor6','Screen5','Screen6','MotorQC','ScreenQC','ScreenBand',*('Screen'+x for x in COUNTERS)):
        if key in current:continue
        if key.startswith('Motor'):typ=editor.get_object_reference_type(u.SkeletalMeshComponent.static_class())
        elif key.startswith('Screen'):typ=editor.get_object_reference_type(u.StaticMeshComponent.static_class())
        else:typ=editor.get_basic_type_by_name('int')
        assert editor.add_member_variable(hud,key,typ),key
def log(message):return f'(`KismetSystemLibrary.PrintString` "{message}" false true)'
def motor(i):return f'(`self.Motor{i}`)'
def valid(i):return f'(`KismetSystemLibrary.IsValid` {motor(i)})'
def speed(i,v):return f'(`SkeletalMeshComponent.SetPlayRate` {motor(i)} {v}.0)'
def near(i):return f'(< _dist{i} 288.0)'
def distance(i,role,x,y,period,name):
    return f'(bind _dist{i} (`KismetMathLibrary.Vector_Distance` _here ({x}.0 {y}.0 90.0)))'
def locate():
    return '(bind _here (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerPawn` 0)))\n'+'\n'.join(distance(*r) for r in CELLS)
def connect(i,role,*_):
    return f'''
    (bind _list{i} (`GameplayStatics.GetAllActorsWithTag` "Shift_{role}"))
    (for _cell{i} _list{i}
        (bind _comp{i} (cast `SkeletalMeshComponent` (`Actor.GetComponentByClass` _cell{i} "/Script/Engine.SkeletalMeshComponent")))
        (set `self.Motor{i}` _comp{i}))
    (if {valid(i)} {log(f"S01_CONNECTED{i}")}
        (else {log(f"S01_MOTOR_MISSING{i}")}))'''
def instrument(i):
    return f'''
    (bind _hosts{i} (`GameplayStatics.GetAllActorsWithTag` "Station_Read{i}"))
    (for _host{i} _hosts{i}
        (bind _face{i} (cast `StaticMeshComponent` (`Actor.GetComponentByClass` _host{i} "/Script/Engine.StaticMeshComponent")))
        (set `self.Screen{i}` _face{i}))
    (if (`KismetSystemLibrary.IsValid` (`self.Screen{i}`))
        {log(f'S01_PANEL_ONLINE{i}')}
        (else {log(f'S01_PANEL_OFFLINE{i}')}))'''
def cell_connect():
    # Resolve once. All readings use the very same animation position as
    # the tool in the scene, including when a review pauses or seeks a take.
    return connect('QC','Trace')+''.join(instrument(x) for x in ('QC','Band',*COUNTERS))
def cell_update():
    return ''.join(f"""
    (if (and {valid(track)} (`KismetSystemLibrary.IsValid` (`self.Screen{screen}`)))
        (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Screen{screen}`) "Clock" (`SkeletalMeshComponent.GetPosition` {motor(track)})))"""
        for screen,track in [('QC','QC'),('Band',5),*((name,'QC') for name in COUNTERS)])
def tablet(step):
    return f'''
    (bind _observer{step} (`GameplayStatics.GetActorOfClass` "/Game/SafeFactory/Press/Training/BP_ShiftService.BP_ShiftService_C"))
    (if (`KismetSystemLibrary.IsValid` _observer{step})
        (bind _recorder{step} (cast `SkeletalMeshComponent` (`Actor.GetComponentByClass` _observer{step} "/Script/Engine.SkeletalMeshComponent")))
        (`MeshComponent.SetScalarParameterValueOnMaterials` _recorder{step} "Checklist" {step}.0))'''
def repaint(i):
    return f'''
    (if (and {valid(i)} (`KismetSystemLibrary.IsValid` (`self.Screen{i}`)))
        (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Screen{i}`) "Clock" (`SkeletalMeshComponent.GetPosition` {motor(i)}))
        (`MeshComponent.SetScalarParameterValueOnMaterials` (`self.Screen{i}`) "Mode" (`KismetMathLibrary.Conv_IntToDouble` (`self.Run{i}`))))'''
def mixer_test():
    # Optional, development-only integration test. Capture game mixer output
    # alone, never a capture device. The default path never enters this branch.
    return f'''
    (if (`KismetSystemLibrary.ParseParam` (`KismetSystemLibrary.GetCommandLine`) "SFMonitorMix")
        (`AudioMixerBlueprintLibrary.StartRecordingOutput` 16.0)
        {log("S01_AUDIO_TEST_BEGIN")}
        (`KismetSystemLibrary.Delay` 14.5)
        (`AudioMixerBlueprintLibrary.StopRecordingOutput` "WavFile" "ShiftOutput" "")
        {log("S01_AUDIO_TEST_END")})'''
def request(i):
    return f'''
    (if (and {near(i)} {valid(i)})
        (if (== (`self.Run{i}`) 0)
            (set `self.Run{i}` 1)
            {log(f'S01_REQUEST{i}')}
            (elif (== (`self.Run{i}`) 1)
                (set `self.Run{i}` 0)
                {log(f'S01_CANCEL{i}')}
                (else
                    {speed(i,1)}
                    (set `self.Run{i}` 0)
                    {log(f'S01_RESTART{i}')}))))'''
def poll(i,role,x,y,period,name):
    # Slide clear, part discharged, and not yet feeding. Neither the fan nor
    # the packaging drive is attached to these two single-node components.
    gate='(or (> _phase5 3.345) (< _phase5 0.138))' if i==5 else '(< _phase6 0.446)'
    return f'''
    (if (and (== (`self.Run{i}`) 1) {valid(i)})
        (bind _phase{i} (mod (`SkeletalMeshComponent.GetPosition` {motor(i)}) {period}))
        (if {gate}
            {speed(i,0)}
            (set `self.Run{i}` 2)
            {log(f'S01_HOLD{i}')}))'''
def reset(i):
    return f'''
    (if {valid(i)}
        {speed(i,1)}
        (set `self.Run{i}` 0))'''
def enhance(base,color,draw):
    start=base.index('(event `self.ReceiveDrawHUD`')
    end=base.index('(event `Key|R`')
    old=base[start:end]
    body=old[old.index('(if (== (`self.Progress`)'):].rstrip()[:-1]
    mint=color(.19,.93,.66)
    grey=color(.57,.73,.74)
    amber=color(1.,.66,.23)
    white=color(.96,.988,1.)
    def rect(x,y,w,h,tint):
        return f'(`self.DrawRect` {tint} {x}.0 {y}.0 {w}.0 {h}.0)'
    def card(h,tint,width=438):
        return rect(20,20,width,h,color(.006,.019,.023,.875))+'\n    '+rect(20,20,4,h,tint)
    def machine(i,role,x,y,period,name):
        def state(status,tip,tint):
            return f'''{card(80,tint,363)}
            {draw('P–0'+str(i)+'    /    '+name+'     ·     '+status,31,tint,1.18)}
            {draw(tip,61,white,1.25)}'''
        return f'''(if (== (`self.Run{i}`) 0)
            {state('가동 중','E    이 사이클을 마치고 정지',mint)}
            (elif (== (`self.Run{i}`) 1)
                {state('정지 대기','E    정지 요청 취소',amber)}
                (else {state('정지','E    가동 재개',grey)})))'''
    general=f'''
        {card(78,mint,408)}
        {draw('01    /    프레스 작업장    ·    정비 전 점검',30,mint,1.17)}
        (if (== (`self.Notice`) 1)
            {draw('정비 중인 프레스 가까이 이동하세요.',60,white,1.19)}
            (else {draw('정비 중인 프레스 찾기      ·      H   안내 숨김',60,white,1.19)}))'''
    near_lesson='(< (`KismetMathLibrary.Vector_Distance` _here (-640.0 -400.0 140.0)) 371.0)'
    lesson=f'''
        {card(107,mint,476)}
        {draw('01    /    프레스 작업장       ·       정비 전 점검',31,mint)}
        {body}'''
    control=f'''
(event `Key|H` (params (Key)) (:`Pressed`
    (set `self.Quiet` (- 1 (`self.Quiet`)))))
(event `Key|E` (params (Key)) (:`Pressed`
    {locate()}
    {request(5)}
    {request(6)}))
(event `self.ReceiveTick` (params (DeltaSeconds))
    {poll(*CELLS[0])}
    {poll(*CELLS[1])}
    {repaint(5)}
    {repaint(6)}
    {cell_update()})
(event `self.ReceiveDrawHUD` (params (SizeX) (SizeY))
    (if (== (`self.Quiet`) 0)
        {locate()}
        (if (and {near(5)} {valid(5)})
            {machine(*CELLS[0])}
            (elif (and {near(6)} {valid(6)})
                {machine(*CELLS[1])}
            (elif (or {near_lesson} (> (`self.Progress`) 0))
                {lesson}
            (else {general}))))))
'''
    first=base[:start].replace(log('S01_READY'),connect(*CELLS[0])+connect(*CELLS[1])+instrument(5)+instrument(6)+cell_connect()+'\n    '+log('S01_READY')+mixer_test())
    rest=base[end:].replace('(set `self.Progress` 0)',reset(5)+reset(6)+'\n    (set `self.Quiet` 0) (set `self.Progress` 0)')
    rest=rest.replace('(set `self.Progress` 0)',tablet(0)+'\n    (set `self.Progress` 0)')
    for i in (1,2,3):
        event=log(f'S01_STEP_{i}')
        assert rest.count(event)==1
        rest=rest.replace(event,tablet(i)+'\n    '+event)
    return first+control+rest

