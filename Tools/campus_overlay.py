"""Extension to the existing UE Canvas HUD. All game logic lives in cooked Blueprints."""
def variables(editor,hud):
    import unreal as u
    keys=list(map(str,editor.list_member_variable_names(hud)))
    if 'SiteRadar' not in keys:
        assert editor.add_member_variable(hud,'SiteRadar',editor.get_object_reference_type(u.MaterialInstanceDynamic.static_class()))
    for k in ('SiteMap','SiteInit','MapHeld','GateHeld','DoorPulse','DoorKey','DoorHint','EntryHeld'):
        if k not in keys:assert editor.add_member_variable(hud,k,editor.get_basic_type_by_name('int')),k
def extend(text,color,db):
    def log(m):return f'(`KismetSystemLibrary.PrintString` "{m}" false true)'
    mint=color(.22,.95,.68)
    white=color(.976,.989,1.)
    panel=color(.009,.027,.039,.88)
    dark=color(.004,.014,.022,.691)
    yellow=color(1.,.714,.205)
    def rect(col,x,y,w,h):return f'(`self.DrawRect` {col} {x} {y} {w} {h})'
    def title(t,tip):
        return f'''(`self.DrawText` "{t}" {mint} 38.0 30.0 :`Scale` 1.25)
                    (`self.DrawText` "{tip}" {white} 38.0 60.0 :`Scale` 1.17)'''
    # North is -Y.  The physical signs and this texture use the same affine map.
    tx=db['assets']['Plan']
    path='/Game/SafeFactory/Press/Campus/'+tx+'.'+tx
    sub=rect(dark,'0.0','0.0','_winW','_winH')
    map_overlay=f'''
        (bind _winW (`KismetMathLibrary.Conv_IntToDouble` SizeX))
        (bind _winH (`KismetMathLibrary.Conv_IntToDouble` SizeY))
        (bind _mapH (`KismetMathLibrary.FMin` (* _winH 0.852) (* _winW 0.748)))
        (bind _mapW (* _mapH 1.25))
        (bind _mapLeft (* (- _winW _mapW) 0.5))
        (bind _mapTop (* (- _winH _mapH) 0.416))
        (bind _mapX (+ _mapLeft (* _mapW (/ (+ 86.0 (* 0.1012 (+ 9070.0 _yardX))) 2560.0))))
        (bind _mapY (+ _mapTop (* _mapH (/ (+ 312.0 (* 0.1012 (+ 8240.0 _yardY))) 2048.0))))
        {sub}
        (`self.DrawTexture` "{path}" _mapLeft _mapTop _mapW _mapH 0.0 0.0 1.0 1.0)
        (bind (_cRoll _cPitch _cYaw) (`KismetMathLibrary.BreakRotator` (`Controller.GetControlRotation` (`GameplayStatics.GetPlayerController` 0))))
        (bind (_dirX _dirY _dirZ) (`KismetMathLibrary.BreakVector` (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 _cYaw))))
        (`self.DrawLine` _mapX _mapY (+ _mapX (* _dirX 22.0)) (+ _mapY (* _dirY 22.0)) {white} 6.7)
        (`self.DrawLine` _mapX _mapY (+ _mapX (* _dirX 21.0)) (+ _mapY (* _dirY 21.0)) {color(1.,.038,.008)} 3.4)
        {rect(panel,'(- _mapX 8.5)','(- _mapY 8.5)','17.0','17.0')}
        {rect(white,'(- _mapX 7.0)','(- _mapY 7.0)','14.0','14.0')}
        {rect(color(1.,.025,.006),'(- _mapX 5.0)','(- _mapY 5.0)','10.0','10.0')}
        (`self.DrawText` "M   지도 닫기          G   정문 · 프레스동 바로 이동          H   안내 숨김" {white} _mapLeft (+ (+ _mapTop _mapH) 9.0) :`Scale` 1.23)'''
    radar=f'''
        (bind _radW (`KismetMathLibrary.Conv_IntToDouble` SizeX))
        (bind _radH (`KismetMathLibrary.Conv_IntToDouble` SizeY))
        (bind _radar (`self.SiteRadar`))
        (if (`KismetSystemLibrary.IsValid` _radar)
            (bind (_radRoll _radPitch _radYaw) (`KismetMathLibrary.BreakRotator` (`Controller.GetControlRotation` (`GameplayStatics.GetPlayerController` 0))))
            (bind (_radCX _radCY _radCZ) (`KismetMathLibrary.BreakVector` (`KismetMathLibrary.GetForwardVector` (`KismetMathLibrary.MakeRotator` 0.0 0.0 _radYaw))))
            (bind (_radFX _radFY _radFZ) (`KismetMathLibrary.BreakVector` (`Actor.GetActorForwardVector` (`GameplayStatics.GetPlayerPawn` 0))))
            (bind _radSize (`KismetMathLibrary.FClamp` (`KismetMathLibrary.FMin` (* _radH 0.286) (* _radW 0.209)) 124.0 344.0))
            (bind _radLeft (- (- _radW _radSize) 13.0))
            (bind _radTop (- (- _radH _radSize) 13.0))
            (bind _radOut (`KismetMathLibrary.FMax` (- (`KismetMathLibrary.Abs` _yardX) 1200.0) (- (`KismetMathLibrary.Abs` (+ _yardY 750.0)) 2750.0)))
            (bind _radRange (`KismetMathLibrary.FClamp` (+ 2650.0 (* _radOut 0.9)) 2650.0 4060.0))
            (`MaterialInstanceDynamic.SetVectorParameterValue` _radar "SiteCentre" (`KismetMathLibrary.MakeColor` _yardX _yardY _radRange 1.0))
            (`MaterialInstanceDynamic.SetVectorParameterValue` _radar "SiteSight" (`KismetMathLibrary.MakeColor` _radCX _radCY _radSize 1.0))
            (`MaterialInstanceDynamic.SetVectorParameterValue` _radar "SiteBody" (`KismetMathLibrary.MakeColor` _radFX _radFY (`KismetMathLibrary.Conv_IntToDouble` (`self.DoorKey`)) 1.0))
            (`self.DrawMaterialSimple` _radar _radLeft _radTop _radSize _radSize))'''
    def region(x0,x1,y0,y1):
        return f'(and (and (> _yardX {float(x0)}) (< _yardX {float(x1)})) (and (> _yardY {float(y0)}) (< _yardY {float(y1)})))'
    hall=region(-1206,1206,-2004,2006)
    at_gate=region(-1550,1630,4710,8000)
    zones=[
        (region(-1214,1214,-3551,-1998),'D1    /    출하 물류동','파레트 이송 관람로     ·     동문으로 나가면 D2 물류센터'),
        (region(-7510,-3670,-2870,2400),'B1    /    조립동','롤러 조립     ·     자동 이송     ·     외관 검사'),
        (region(3610,8140,-7204,-1622),'D2    /    물류센터','왼쪽 출하 대기실     ·     화물 상차 구역  01 – 04'),
        (region(3660,7201,273,2640),'C1    /    기술사무동','방문객 안내 데스크     ·     임직원 라운지'),
        (region(-7984,-3190,-7844,-3666),'B2    /    금형동','금형 입출고 구역     ·     남쪽으로 가면 B1 조립동'),
        (region(-3240,3392,-8324,-5040),'E1    /    동력동','냉각설비와 압축공기 공급 구역     ·     동쪽은 D2 물류센터'),
        (region(-8472,-1830,4160,7251),'P1    /    주차장','방문객 주차 구역     ·     동쪽으로 가면 G1 정문'),
        (region(1613,8980,4030,7350),'R1    /    휴게공원','자전거 보관소     ·     쉼터     ·     비상 집결지'),
        (region(-1870,1606,3996,7424),'G1    /    정문','보행로를 따라 횡단보도를 건너면 A1 프레스동'),
        (region(-3245,3232,2092,3973),'세이프팩토리    /    중앙 광장','A1  프레스동은 양쪽 측면 출입구로 들어갈 수 있습니다'),
        (region(-3577,-1210,-3101,2268),'서쪽 보행로    /    조립동 방면','B1  조립동과 A1  프레스동은 횡단보도로 이어집니다'),
        (region(1210,3581,-1885,2020),'동쪽 보행로    /    기술사무동 방면','북쪽은 D1  출하 물류동     ·     남쪽은 G1  정문')]
    zone=title('세이프팩토리    /    산업단지','초록색 보행로를 따라 이동하세요.')
    for q,t,tip in zones[::-1]:zone='(if '+q+'\n                '+title(t,tip)+'\n                (else '+zone+'))'
    area=f'''
            {rect(panel,'20.0','20.0','446.0','78.0')}
            {rect(mint,'20.0','20.0','4.0','78.0')}
            {zone}'''
    def hop(gate):
        gate_at='('+' '.join(str(float(v)) for v in db['entry'])+')'
        pos,yaw,pitch,mark=(gate_at,-90.,5.5,'GATE') if gate else ('(-328.0 998.0 93.0)',-97.45,-10.,'SHOP')
        return f'''
        (`Actor.K2_TeleportTo` (`GameplayStatics.GetPlayerPawn` 0) {pos}
           (`KismetMathLibrary.MakeRotator` 0.0 0.0 {yaw}))
        (`Controller.SetControlRotation` (`GameplayStatics.GetPlayerController` 0)
           (`KismetMathLibrary.MakeRotator` 0.0 {pitch} {yaw}))
        {log('SF_CAMPUS_'+mark)}'''
    loc='(bind (_yardX _yardY _yardZ) (`KismetMathLibrary.BreakVector` (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerPawn` 0))))'
    tick='(event `self.ReceiveTick` (params (DeltaSeconds))'
    boot=f'''
    (if (< (`self.SiteInit`) 4)
        (set `self.SiteInit` (+ 1 (`self.SiteInit`)))
        (if (== (`self.SiteInit`) 1)
            (set `self.SiteRadar` (`KismetMaterialLibrary.CreateDynamicMaterialInstance` "/Game/SafeFactory/Press/Campus/M_SiteRadarY01.M_SiteRadarY01"))
            (if (`KismetSystemLibrary.IsValid` (`self.SiteRadar`)) {log("SF_RADAR_READY")}))
        (if (and (== (`self.SiteInit`) 4) (`KismetSystemLibrary.ParseParam` (`KismetSystemLibrary.GetCommandLine`) "Campus"))
            {hop(True)}))'''
    assert text.count(tick)==1
    text=text.replace(tick,tick+boot)
    pressed='(event `Key|E` (params (Key)) (:`Pressed`'
    assert text.count(pressed)==1
    i=text.index(pressed)+len(pressed)
    j=text.index('(event ',i)
    original=text[i:j].strip()
    assert original.endswith('))')
    text=text[:i]+f'''
        (if (and (== (`self.EntryHeld`) 0) (== (`self.SiteMap`) 0))
            (if (> (`self.DoorKey`) 0) (set `self.EntryHeld` 1))
            (if (and (> (`self.DoorKey`) 0)
                     (not (or (== (`self.DoorHint`) 2) (== (`self.DoorHint`) 3))))
                (set `self.DoorPulse` (+ (`self.DoorPulse`) 1)))
            {original[:-2]}))
    (:`Released` (set `self.EntryHeld` 0)))
''' + text[j:]
    a=text.index('(event `self.ReceiveDrawHUD`')
    b=text.index('(event `Key|R`',a)
    orig=text[a:b].strip()
    marker='(if (== (`self.Quiet`) 0)'
    orig=orig[orig.index(marker)+len(marker):].rstrip()[:-2]
    cut=orig.index('(bind _here')
    foot,commands=orig[:cut],orig[cut:]
    foot=foot[foot.index('(`self.DrawRect`'):]
    foot=f'''
        (bind _bottom (`KismetMathLibrary.Conv_IntToDouble` SizeY))
        (if (> SizeX 950) {foot}
        (else {rect(panel,'20.0','(- _bottom 60.0)','306.0','39.0')}
            {rect(mint,'20.0','(- _bottom 60.0)','4.0','39.0')}
            (`self.DrawText` "V   시점 전환     C   앉기     Shift   달리기" {mint} 36.0 (- _bottom 51.0) :`Scale` 1.12)))'''
    flags=f'''
        {rect(panel,'20.0','(- _bottom 97.0)','306.0','32.0')}
        {rect(yellow,'20.0','(- _bottom 97.0)','4.0','32.0')}
        (`self.DrawText` "M   단지 지도     G   정문 · 프레스동     H   안내" {yellow} 36.0 (- _bottom 92.0) :`Scale` 1.12)'''
    def prompt(t,ink,scale=1.35):
        return f'(`self.DrawText` "{t}" {ink} 39.0 (- _entryHeight 57.0) :`Scale` {scale})'
    captions='\n'.join(f'''(if (== (`self.DoorKey`) {r['index']})
                    (`self.DrawText` "{r['caption']}" {mint} 39.0 (- _entryHeight 87.0) :`Scale` 1.12))'''
                       for r in db['access'].values())
    # Keep the lower-middle and right of the camera completely clear for the hand.
    entry=f'''
            (bind _entryHeight (`KismetMathLibrary.Conv_IntToDouble` SizeY))
            {rect(panel,'20.0','(- _entryHeight 98.0)','262.0','78.0')}
            {rect(mint,'20.0','(- _entryHeight 98.0)','4.0','78.0')}
            {captions}
            (if (== (`self.DoorHint`) 1) {prompt('[ E ]    문 닫기',white)}
            (elif (== (`self.DoorHint`) 2) {prompt('문 여는 중',white)}
            (elif (== (`self.DoorHint`) 3) {prompt('문 닫는 중',white)}
            (elif (== (`self.DoorHint`) 4) {prompt('문에서 한 걸음 벗어나세요',yellow,1.2)}
            (else {prompt('[ E ]    문 열기',white)})))))'''
    # Only one of the two layers renders. Existing press controls, counters,
    # crouch hint and the training state are preserved intact in the A1 zone.
    overlay=f'''
(event `Key|G` (params (Key))
    (:`Pressed`
        (if (== (`self.GateHeld`) 0)
            (set `self.GateHeld` 1)
            (set `self.SiteMap` 0)
            {loc}
            (if {at_gate} {hop(False)}
                (else {hop(True)}))))
    (:`Released` (set `self.GateHeld` 0)))
(event `Key|M` (params (Key))
    (:`Pressed` (if (== (`self.MapHeld`) 0)
        (set `self.MapHeld` 1)
        (set `self.SiteMap` (- 1 (`self.SiteMap`)))
        (if (== (`self.SiteMap`) 1) {log('SF_MAP_OPEN')} (else {log('SF_MAP_CLOSED')}))))
    (:`Released` (set `self.MapHeld` 0)))
(event `self.ReceiveDrawHUD` (params (SizeX) (SizeY))
    {loc}
    (if (== (`self.SiteMap`) 1)
        {map_overlay}
        (elif (== (`self.Quiet`) 0)
            {radar}
            (if (> (`self.DoorKey`) 0)
                {entry}
                (else
            {foot}
            {flags}
            (if {hall}
                {commands}
                (else {area})))))))
'''
    out=text[:a]+overlay+text[b:]
    assert out.count('(')==out.count(')'),(out.count('('),out.count(')'))
    return out
