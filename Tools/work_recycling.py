"""F1 normal shift. Auxiliary sorting, monitoring, flotation and re-use."""
from work_samples import *
from work_inspect import scan_head, process_panel

def materials():
    with cell(2,'QS-02','자력 선별 금속의 샘플 계량','선별품 중량',(-15143,-6487,0),4.) as c:
        sample_test(c,0,[(0.,'용기 번호 확인','01','번'),(1.74,'계량대 준비','0.0','g'),
            (4.26,'시료 계량','542.8','g'),(5.57,'측정값 저장','542.8','g'),(7.1,'이력 대조','01','건'),
            (10.97,'용기 원위치','OK','')])
    with cell(4,'SC-04','선별기 진동값과 구동부 점검','진동 감시',(-13689,-9770,0),-19.) as c:
        process_panel(c,[(0.,'계측 대기','04','호기'),(2.48,'진동 폭','2.4','cm'),
                 (5.83,'구동부 온도','39.5','°C'),(9.29,'기록 전송','1 / 1','건'),(11.07,'다음 측정','대기','')],'운전',0,'apricot')
        with c.block('상태 계측선'):
            B('rail',0.,-86.,196.,4.,5.,46.)
            poster('선별기   /   진동 감시',0.,-82.,214.,183.,29.,90,'navy')
            hose('iron',[(-58.,-91.,61.),(-103.,-94.,61.),(-103.,-97.,8.),(-124.,-244.,8.),(-286.,-391.,7.)],3.,11)
            X('nickel',-84.,-92.,61.,9.,5.,8)
            for k in [-1,1]:
                Z('stripe',84*k,-24.,48.,88.,5.,11)
                Z('iron',84*k,-24.,77.,8.,5.1,11)
                Z('iron',84*k,-24.,5.,6.,11.,11)
        c.view((-95.,398.,229.),(-226.,-380.,175.),67.,'SC-04-floor')
    with cell(12,'FL-12','분리된 수지 조각의 건조 시료 계량','PP 시료',(-11997,-9521,0),-7.) as c:
        sample_test(c,1,[(0.,'건조 시료 대기','01','번'),(1.76,'저울 영점','0.0','g'),
            (4.17,'선별 시료','184.3','g'),(5.66,'측정값 저장','184.3','g'),
            (7.04,'분리 이력 대조','확인',''),(10.89,'시료 보관','완료','')])

def barrel(c):
    # Reconditioned empty shells in a separate surface inspection bay.
    # An axial line-scan head follows the turn and parks above the guarded bed.
    process_panel(c,[(0.,'원통 대기','01','EA'),(2.49,'가이드 정렬','01','EA'),
           (3.54,'원주 촬영','060','°'),(5.76,'표면 검사','227','°'),
           (7.83,'한 바퀴 완료','360','°'),(9.31,'기록 대조','OK',''),(10.56,'정지 확인','0','rpm')],'외관',2,'enzyme')
    with c.block('드럼 검사대',3930):
        solid('teal',164.,-85.,47.,187.,142.,91.,2.3,trace=2)
        B('darkSteel',165.,-81.,91.,174.,126.,4.)
        B('wire',163.,-13.,48.,151.,3.,65.)
        for j in [-1,1]:
            B('enzyme',164.+j*37.,-10.,49.,72.,5.,64.,.63)
            B('nickel',163.+j*13.,-6.,53.,7.,5.,16.,1.)
            for k in range(4):B('iron',164.+j*39,-7.,28.+k*4.8,41.,1.6,2.2)
            B('rail',164.+j*79.,-134.,152.,9.,9.,174.)
            for s in [-1,1]:
                B('slat',164.+j*54.,-80.+s*26.,101.,18.,23.,16.,1.)
                X('rail',164.+j*54.,-80.+26.*s,108.,18.,12.,13)
                X('zinc',164.+j*65.,-80.+s*26.,108.,7.,6.,6)
                B('iron',164.+j*79.,-81.+s*62.,91.,8.,8.,167.)
            B('saffron',164.+j*79.,-81.,169.,11.,135.,11.,1.33)
        for v in [94.,152.,177.]:
            B('stripe',164.,-17.,v,164.,6.,6.,.76)
        for j in range(15):B('darkSteel',94.+10*j,-16.,135.,1.82,3.,79.)
        for z in [113.,131.,142.,166.]:B('darkSteel',164.,-16.,z,157,3.,1.27)
        for z in [108.,214.]:B('rail',164.,-128.,z,171.,11.,14.)
        B('iron',164.,-90.,219.,151.,27.,17.,1.1)
        X('chrome',164.,-75.,214.,146.,4.,16)
        for k in range(2):
            B('day',164.,-123.,183.+22.*k,118.,7.,8.,1.7)
        poster('재생 용기   /   외관 검사',159.,-119.,242.,188.,29.,90,'kelp')
        X('skyblue',236.,-75.,109.,21.,18.,23)
        B('iron',252.,-78.,88.,27.,51.,36.)
        hit(164.,-81.,157.,188.,137.,139.,trace=3)
        hose('wire',[(53.,-92.,33.),(66.,-95.,14.),(87.,-96.,17.),(121.,-96.,91.)],2.23,9)
        for index in range(3):
            with local((313.,-134+index*66.,0.),index*20.):
                drum(0.,0.,0.,['skyblue','teal','ocean'][index])
        hit(314.,-68.,48.,68.,205.,96.,trace=3)
    # Acceleration is smoothed over each end of the sweep.
    u=ramp(2.39,7.88)
    phase=np.where(u<.125,u*u*4.,np.where(u<.875,u-.0625,.875-(1.-u)**2*4.))/.875
    for s in (-1,1):
        with c.part('지지 롤러 '+str(s),(164.,-80.+s*26.,108.),rx(-3.*360.*phase),freeze=False):
            X('rubber',0.,0.,0.,97.,10.,17)
            for x in range(-36,47,18):
                X('iron',x,0.,0.,6.,10.37,14)
                B('stripe',x,0.,10.23,7.,2.3,.57)
    with c.part('재생 드럼',(164.,-80.,139.),rx(360.*phase),freeze=False):
        X('ocean',0.,0.,0.,89.,30.,38)
        for r in (-1,1):
            for x in [14.3,43.8]:X('skyblue',x*r,0.,0.,3.,31.41,33)
            X('foundry',44.64*r,0.,0.,1.28,28.,29)
            X('nickel',46.*r,0.,-23.,3.,4.,16)
            X('darkSteel',47.*r,0.,-23.,2.31,2.83,6)
            for x in [22.,26.,30.,34.,38.]:ring('skyblue',(x*r,0.,0.),29.7,30.51,.98,0,31)
        barcode(-.5,30.31,0.,21.,15.,'R11-068')
        # Distinct registration stripes also show the rotation from the end.
        for v in [0.,90.,180.,270.]:
            with local((0.,0.,0.),v,0):
                B('stripe' if v==0 else 'ice',-45.46,20.,0.,.27,10.,1.44)
                B('stripe' if v==0 else 'ice',45.46,20.,0.,.27,10.,1.44)
        for x in [-43.8,43.8]:
            with local((x,0.,0.),-36.,0):
                B('stripe',0.,31.43,0.,3.04,.28,4.87)
        with local((0.,0.,0.),-118.,0):
            barcode(.5,30.33,0.,18.,12.,'검사  11')
        with local((0.,0.,0.),121.,0):
            poster('재 생',.5,30.,0.,19.,8.,90,'ice',t=.87)
    walk=-47.+94.*bell(2.51,7.79,8.43,10.37)
    with c.part('표면 촬영 헤드',V(164.+walk,-79.,199.),freeze=False):
        B('rail',0.,0.,13.,21.,28.,22.,1.13)
        for u in (-1.,1.):
            B('wire',u*10.,0.,-5.7,4.4,19.,3.34,.4)
            B('day',u*10.,0.,-7.49,3.,17.,.45)
        poster('VI   11',0.,12.1,2.,16.,5.5,90,'navy',t=.43)
        B('pvcWhite',0.,0.,2.,27.,24.,14.,1.26)
        Z('shadow',0.,0.,-8.,8.,7.,17)
        Z('marineGlass',0.,0.,-13.,2.52,5.68,16)
        Y('greenGlow',6.,13.,4.,1.87,1.37,12)
    # Optical inspection window between the grille and the rollers. The
    # structure and protective mesh stay in place, including in close-up.
    c.view((95.,-32.,196.),(163.,-77.,143.),75.,c.code+'-drum')
    c.view((124.,-34.,188.),(197.,-76.,177.),53.,c.code+'-head')

def shift():
    materials()
    with cell(11,'VI-11','세정된 빈 용기의 표면 촬영','재생 용기 외관',(-10953,-7562,0),0.) as c:
        barrel(c)
