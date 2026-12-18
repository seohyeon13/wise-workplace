"""AC-01 through AC-03. The survey origin is the axis of the middle tower.
Hand scales, process display and replay use a common set of simulated values.
"""
from field_kit import *
from field_hardware import (stud,hold_down,joint,bend,socket_end,bearing,operator,
    enclosure,airflow,induction,access_rungs,legend,data_plate,stem,gauge,handlewheel)
from field_instruments import needle,sweep
from field_mesh import *

ORIGIN=(3579.,-10568.,0.)
# Position of the print, outside radius, units and readings in percent of span.
METERS=[(-152.,311.1,169.7,10.25,'pressure',26.,0.,'PI  23-1'),
        (-101.,311.4,169.7,10.78,'temp',80.,20.,'TI  23-1')]
def vessel(x):
    k=2+x//712
    code='AC-%02d'%k
    with local((x,0.,0.)):
        with surface(code+' · adsorption chamber'):
            for dx in [-135.,135.]:
                for y in [-128.,128.]:
                    f=hold_down(dx,y,.32,49.,48.,3.84,'rail',2.31,True)
                    i_beam((dx,y,f),(dx,y,393.),24.,24.,'rail')
                    B('steel',dx,y,364.,34.,33.,4.)
                    for a in [-1.,1.]:B('rail',dx+11.*a,y,f+14.,2.76,27.,28.)
                    # Welded saddles carry the shell on the steel columns.
                    bridge=np.array([dx,y])*.88
                    B('rail',*bridge,371.,32.,28.,51.,1.24)
            for a in [-1.,1.]:
                for s in [-1.,1.]:
                    i_beam((132.*a,111.*s,51.),(132.*a,-111.*s,251.),7.,8.,'slat')
                i_beam((127.*a,-128.,42.),(-127.*a,-128.,249.),8.,8.,'slat')
                i_beam((135.*a,-128.,254.),(135.*a,128.,254.),10.,14.,'steel')
                i_beam((135.*a,-128.,331.),(135.*a,128.,331.),13.,18.,'iron')
            Z('steel',0.,0.,134.,25.,30.,32)
            Z('slat',0.,0.,208.,138.,29.,56,r2=176.6)
            Z('rail',0.,0.,139.,5.,36.8,32)
            Z('iron',0.,0.,145.,3.91,38.,32)
            Z('pvcWhite',0.,0.,539.,526.,177.,60)
            # Upper and lower rolled flanges and the horizontal assembly joints.
            for z in (278.,388.,591.,786.):
                for j in (-1.,1.):
                    Z('steel',0.,0.,z+j*2.3,3.55,182.8,60)
                    Z('slat',0.,0.,z+j*4.7,1.58,179.25,60,cap=False)
                Z('wire',0.,0.,z,1.5,181.,60,cap=False)
            Z('slat',0.,0.,820.,42.,177.,60,r2=60.)
            Z('rail',0.,0.,840.,4.9,67.,32)
            Z('alu',0.,0.,923.,169.,59.,36)
            for a in (854.,938.):Z('iron',0.,0.,a,3.79,61.89,36,cap=False)
            # Manway neck is buried in the shell. The face is removable by
            # the two vertical handles. A separate hinge supports its weight.
            Y('rail',0.,176.,470.,27.,54.,36)
            Y('zinc',0.,190.,470.,4.,62.,40)
            Y('wire',0.,193.,470.,2.1,60.6,40,cap=False)
            Y('slat',0.,195.6,470.,4.43,61.6,40)
            Y('alu',0.,198.3,470.,1.6,49.36,40)
            for a in (-1.,1.):
                bend('nickel',[(a*25.,199.,452.),(a*25.,211.,452.),(a*25.,211.,489.),(a*25.,199.,489.)],1.81,5.,10,4)
                B('rail',-62.,189.,470.+a*26.,21.,8.,7.)
                Z('steel',-70.,189.,470.+a*26.,16.,4.61,13)
                B('rail',-69.,171.,470.+a*26.,9.,37.,6.84)
            for a in np.arange(0.,360.,20.):
                t=math.radians(a)
                stud(56.7*math.cos(t),197.66,470.+56.7*math.sin(t),2.426,1)
            legend('흡착탑',0.,199.26,470.,39.,12.,90,'metal',code)
            for dx in (-67.,67.):Y('steel',dx,174.,665.,25.,4.,12)
            poster(code+'   /   활성탄 흡착탑',0.,188.,664.,163.,38.,90,'kelp',t=2.3)
            if x:
                # The sister towers discharge to the same return header.
                bend('teal',[(0.,0.,135.),(0.,0.,85.),(0.,-291.,85.),(0.,-291.,36.)],13.,36.,18)
                joint(0.,-79.,85.,13.,1,'iron',6)
                joint(0.,-219.,85.,13.,1,'iron',6)
                B('bay',0.,-150.,85.,43.,51.,42.,3.7)
                handlewheel(27.,-150.,85.,16.,0.,'signal',33.)
            hit(0,0,444.,362.,353.,878.,trace=2)
            chart('round',0.,0.,400.,400.,0.,'','tank')
        with surface(code+' · chamber fixings',5590):
            for z in (278.,388.,591.,786.):
                for a in np.arange(0.,360.,11.25):
                    t=math.radians(a)
                    stud(180.37*math.cos(t),180.37*math.sin(t),z+4.04,1.764)
            for a in np.arange(0.,360.,45.):
                with local((0.,0.,0.),a):
                    B('slat',177.,0.,535.,1.63,3.7,519.)
                    tube('iron',(29.,0.,139.),(177.,0.,277.),1.32,7,cap=False)
                    tube('zinc',(176.,0.,799.),(60.,0.,840.),1.07,7,cap=False)
                    # Top safety rail stands on angle brackets, not on the cone.
                    B('rail',169.,0.,796.,26.,6.69,9.44)
                    Z('saffron',176.,0.,852.,112.,2.234,9)
                    Z('iron',176.,0.,801.,12.,3.24,10)
                    if a%90.==0.:
                        ring('zinc',(146.,0.,822.),5.6,10.3,4.71,1,17)
                        B('zinc',146.,0.,815.,22.,6.,12.)
            for z in (848.,904.):arc('saffron',(0.,0.,z),176.,2.3,2,52,7)
            ring('slat',(0.,0.,800.),157.,184.,3.49,2,46)
            # Sensor conduit alongside each course, offset to clear the
            # access hatch. Compression clips straddle the retaining bands.
            with local((0.,0.,0.),52.):
                Z('zinc',190.,0.,506.,543.,2.72,14)
                for z in (257.,327.,456.,575.,685.,765.):
                    B('iron',181.,0.,z,12.,12.,4.)
                    Z('rail',190.,0.,z,5.,4.36,14)
                bend('iron',[(190.,0.,775.),(190.,0.,789.),(166.,0.,789.)],2.71,9.,12)
                B('slat',190.,0.,235.,17.,20.,26.,2.)
                legend('LS - '+str(k),198.79,0.,235.,14.6,6.,0,'metal')
            with local((0.,0.,0.),156.):
                access_rungs(176.,0.,47.,851.,0.)
            with local((0.,0.,0.),126.):
                B('zinc',179.,0.,333.,7.,41.,22.,.88)
                data_plate(code,'활성탄 흡착탑',[('설비','흡착식 배기 처리'),('공정','도장  /  배기'),('모듈',code+'  •  SF-23'),('관리','환경설비팀')],183.,0.,333.,37.,0.)
def main_headers():
    with surface('C23 · upper duct bridge'):
        airflow(0.,0.,1002.,0,1782.,86.,'alu',251.)
        for side in [-1.,1.]:
            X('iron',side*889.,0.,1002.,4.48,91.,32)
            X('slat',side*893.,0.,1002.,3.48,88.,32)
            z=519.+side*109.
            airflow(0.,-472.,z,0,2211.,62.,'slat',319.)
            for x in (-712.,0.,712.):
                airflow(x,-319.,z,1,317.,49.,'steel',224.)
                Y('iron',x,-170.,z,15.,54.,24)
            for y in (-472.,-264.,73.):
                B('rail',side*349.,y,345.,18.,19.,690.)
                hold_down(side*349.,y,.22,31.,33.,2.38,'rail')
            Y('slat',side*349.,-201.,686.,627.,18.,13)
            for h in (336.,556.):
                B('steel',side*349.,-461.,h,37.,193.,19.)
                i_beam((side*349.,-476.,h-132.),(side*349.,-383.,h),14.,15.)
        X('teal',0.,-291.,36.,1667.,13.,21)
        for x in (-827.,-614.,-306.,306.,614.,827.):
            X('iron',x,-291.,36.,7.,19.,19)
            hold_down(x,-291.,.32,32.,63.,3.,'iron')
            B('rail',x,-291.,13.,21.,26.,25.)
        X('foundry',0.,-472.,695.,1949.,22.,16)
        # The chimney base has a service hatch, bolted pedestal, a tapered
        # transition from rectangular duct to stack and steel stiffeners.
        B('cement',1290.,-630.,34.,326.,340.,68.,4.41)
        B('baydark',1290.,-630.,436.,275.,292.,742.,6.7)
        for z in (72.,246.,441.,655.,790.):
            B('rail',1290.,-630.,z,290.,309.,12.,1.45)
        Z('iron',1290.,-630.,856.,144.,129.,44,r2=91.)
        Z('alu',1290.,-630.,1137.,436.,90.,44)
        for j in range(4):Z('ivory' if j%2 else 'stemRed',1290.,-630.,1570.-j*87.,87.,90.,40)
        for h in (940.,1124.,1300.,1615.):Z('iron',1290.,-630.,h,7.,95.,38)
        B('rail',1290.,-482.,344.,168.,11.,146.,2.)
        B('slat',1290.,-476.,344.,153.,5.,134.,2.)
        for p in [-1,1]:
            B('nickel',1290.+p*57.,-467.,344.,6.,16.,37.,1.77)
            for h in (290.,398.):stud(1290.+p*65.,-471.,h,2.8,1)
        legend('배기  ST-01',1290.,-473.,344.,89.,29.,90,'black','EXHAUST')
        bend('alu',[(818.,0.,1002.),(1290.,0.,1002.),(1290.,-630.,1002.)],85.,181.,35,10)
        for y in (-519.,-304.):Y('iron',1290.,y,1002.,9.,89.,34,cap=False)
        for z in (410.,628.):
            X('slat',1130.,-476.,z,179.,55.,22)
            X('steel',1151.,-476.,z,8.,61.,21)
            bend('slat',[(-1068.,-472.,z),(-1383.,-472.,z),(-1383.,-1278.,z)],62.,142.,26)
            for y in (-743.,-1128.):Y('iron',-1383.,y,z,8.,66.,28)
        for x,y,w,d,h in [(1290.,-630.,291.,306.,841.),(-1383.,-799.,133.,1043.,725.)]:
            hit(x,y,h*.5,w,d,h,trace=2)
        B('darkSteel',-1383.,-1156.,313.,52.,118.,626.)
        B('steel',-1383.,-1156.,16.,125.,161.,32.)

def recovery_skid():
    # West of the working bay. Suction and return pipes actually join the
    # receiver above the blue skid and the same connection as the gauges.
    with surface('C23 · condensate skid',4300):
        x=-506.
        B('cement',x,23.,5.6,231.,157.,11.2,2.1)
        B('foundry',x,23.,15.7,222.,145.,9.,1.54)
        B('bay',x,23.,21.7,217.,141.,4.,1.)
        for s in [-1.,1.]:
            for j in (-1.,1.):
                i_beam((x+91.*s,j*52.+23.,21.),(x+91.*s,j*52.+23.,109.),12.,13.,'bay')
                stud(x+103.*s,j*61.+23.,23.7,2.72)
            B('bay',x,23.+52.*s,107.,216.,14.,13.,1.)
            B('rail',x+62.*s,23.,115.,13.,121.,7.)
        X('alu',x,24.,154.,196.,43.,34)
        for s in [-1.,1.]:
            tube('steel',(x+97.*s,24.,154.),(x+106.*s,24.,154.),43.,32,r2=37.)
            tube('alu',(x+106.*s,24.,154.),(x+112.*s,24.,154.),37.,32,r2=23.)
            X('iron',x+72.*s,24.,154.,5.,43.7,32,cap=False)
            X('zinc',x+72.*s,24.,154.,3.7,44.,32,cap=False)
            Z('steel',x+44.*s,24.,199.,18.,8.,15)
            joint(x+44.*s,24.,207.,8.,2,'iron',6)
        bend('slat',[(x-44.,24.,210.),(x-44.,24.,242.),(x-44.,-291.,242.),(x-44.,-291.,36.)],8.,27.,19)
        bend('iron',[(x+44.,24.,211.),(x+44.,24.,233.),(x+78.,24.,233.),(x+78.,24.,221.)],7.,16.,15)
        Z('zinc',x+78.,24.,221.,4.,9.,17)
        data_plate('CR-02','응축수 회수 장치',[('형식','밀폐식 회수'),('계통','AC  01 / 02 / 03'),('제조번호','SF  14802'),('소속','배기처리장')],x,67.7,154.,39.)
        for s in (-1.,1.):
            y=22.+s*34.
            B('steel',x-36.,y,27.,91.,52.,6.4,.79)
            induction(x-36.,y,50.6,0.,'bay',.769)
            X('stripe',x+12.,y,51.,22.,11.26,18)
            X('darkSteel',x+30.,y,51.,28.,13.8,21)
            X('iron',x+51.,y,51.,26.,21.3,22)
            X('steel',x+64.,y,51.,8.,18.,18,r2=8.6)
            B('iron',x+51.,y,31.9,31.,33.,16.,1.47)
            Z('darkSteel',x+51.,y,84.,66.,6.58,14)
            joint(x+51.,y,83.,6.5,2,'steel',4)
            X('teal',x+96.,y,51.,61.,8.4,18)
            joint(x+91.,y,51.,8.4,0,'iron',6)
        Y('slat',x+126.,22.,51.,74.,9.,19)
        bend('teal',[(x+126.,56.,51.),(x+126.,168.,51.),(-304.,168.,51.),(-304.,308.,51.),(-304.,308.,122.),(-222.,308.,122.)],13.97,37.,23)
        joint(-304.,206.,51.,14.,1,'iron',8)
        joint(-304.,308.,86.,14.,2,'iron',8)
        # Mount the riser with a clamped foot and small longitudinal brace.
        hold_down(-304.,281.,.62,59.,56.,4.,'rail',2.47,False,True)
        B('rail',-304.,273.,23.4,22.,18.,42.)
        hit(x,28.,109.,237.,161.,217.,trace=2)
def warning():
    from field_graphics import thermal_warning
    from field_instruments import stock,plate_patch
    rect=stock(('hazard','hot'),thermal_warning)
    with local((0.,185.,329.),90.):
        for i in (-1.,1.):
            X('rail',-11.4,i*46.,0.,21.8,2.5,11)
            B('slat',-16.,i*46.,0.,5.2,9.,29.)
        B('iron',-.42,0.,0.,1.42,127.6,39.32,.57)
        plate_patch(rect,.35,126.,38.2)
        for i in (-1.,1.):
            for j in (-1.,1.):stud(.48,i*60.,j*15.9,.853,0)
def controller():
    from field_graphics import return_panel
    from field_instruments import stock,plate_patch
    x,y,z=180.,302.,142.
    with surface('C23 · control column',3760):
        enclosure(x,y,z,88.,119.,'ash',90.,'AC-02',display=False,tag=False)
        legend('AC-02   /   응축수 회수',x,y+.33,z+47.,51.,11.78,90,'metal','PROCESS CONTROL')
        for p in (-1.,1.):
            vx=x+31.*p
            hold_down(vx,283.,.25,26.,39.,2.79,'steel',1.78)
            B('rail',vx,283.,43.,9.6,9.57,82.)
            i_beam((vx,283.,44.),(vx,344.,64.),5.8,6.45,'slat')
            B('slat',vx,328.,64.,6.,87.,4.36)
        for j in range(3):
            bend('rubber',[(x+24.-20*j,292.,81.),(x+24.-20*j,292.,34.-6*j),
                           (x+24.-20*j,246.,34.-6*j),(x+24.-20*j,246.,1.)],1.71,11.,11)
        B('rail',181.,346.,67.,77.,57.,5.,1.)
        B('slat',181.,366.,68.,70.,51.,4.,1.)
        B('iron',181.,389.,68.8,71.,2.,4.,.38)
        B('steel',181.,336.,71.,72.,3.,6.,.33)
    for ready in [0,1]:
        with surface('C23 · return display '+str(ready),3760,False,family(23,ready*2,(1-ready)*2)):
            with local((x,y+2.54,z+16.54),90.):
                rect=stock(('readback','AC-02',ready),lambda:return_panel(ready))
                plate_patch(rect,0.,61.,34.4)
    with surface('C23 · signed',3330,True,family(23,4)):
        legend('작업허가서 작성',x,y+.41,z-56.,45.,5.98,90,'green')
def station_face():
    with surface('C23 · service face',4550):
        # The cup on the bottom of the cone meets a smooth elbow and a pipe
        # disappearing into the gearbox. Preserve the original mechanic's
        # wrench pivot (17, 283, 133) on the second bolted joint.
        bend('steel',[(0.,0.,161.),(0.,0.,122.),(0.,305.,122.)],13.,28.,25)
        for y in (70.,193.):
            joint(0.,y,122.,13.,1,'iron',8)
        joint(0.,272.35,122.,13.,1,'steel',8,True,24.3/13.,math.atan2(17.,11.),0)
        Y('iron',17.,276.61,133.,11.9,2.62,12)
        # The bolt is visible for the whole task; the replay rotates its head.
        Y('nickel',17.,282.17,133.,3.24,3.21,6)
        Y('tool',17.,284.3,133.,1.61,1.74,13)
        X('teal',-134.,308.,122.,231.,14.,36)
        for x in (-226.,-68.):
            joint(x,308.,122.,14.,0,'iron',8,True)
        for x in (-260.,-81.):
            hold_down(x,308.,.38,32.,47.,3.8,'rail',2.58)
            i_beam((x,308.,4.),(x,308.,105.),13.5,17.,'iron')
            B('steel',x,308.,106.1,24.,43.,6.,1.1)
            for j in (-1.,1.):
                Z('steel',x,308.+j*16.,115.,25.,1.63,12)
                stud(x,308.+j*16.,104.,2.01,2,-1)
            arc('nickel',(x,308.,122.),16.,1.75,0,19,8,0.,180.)
        for x,y,z,r,kind,a,b,tag in METERS:
            stem(x,308.,135.88,z,r,'nickel',6)
            gauge(x,y,z,r,90.,0.,kind,dynamic=True)
            # ID tags sit on a narrow stainless band below the tapped boss.
            Z('steel',x,308.,145.,1.41,2.68,15)
            B('nickel',x,311.9,145.,3.79,5.82,2.39,.36)
            legend(tag,x,314.81,145.,17.13,4.55,90,'metal')
        # Flow direction band and a readable line identifier for the operator.
        for x in (-276.,-48.):
            X('stripe',x,308.,122.,3.58,14.29,29,cap=False)
        for x in (-150.,-111.):Y('nickel',x,321.,122.,4.3,1.77,11)
        legend('응축수   ◀',-130.5,323.,122.,48.7,11.7,90,'green','CD - 23   /  RETURN')
        warning()
        for x in [-380,380]:crash((x,210),(x,452))
        # Flush grating with twin edge angles below pipework.
        B('iron',-217.,356.,1.,249.,138.,1.38)
        for x in np.arange(-339.,-94.,4.69):
            B('slat',x,356.,2.29,1.21,138.,2.49)
        for y in np.arange(289.,424.,23.):
            B('steel',-217.,y,2.29,249.,1.09,2.81)
        for x in (-342.,-93.):B('steel',x,356.,2.21,3.,142.,3.2)
        rim(-3,51,2066,886,'stripe',.58,7)
        hit(12,278,102,532,129,204,trace=2)
    for i,(x,y,z,r,kind,a,b,tag) in enumerate(METERS):
        for flag,value in enumerate((a,b)):
            with surface('C23 · needle %d %d'%(i,flag),3900,False,family(23,flag*2,(1-flag)*2),pivot=(x,y,z)):
                with local((x,y,z),90.):
                    with local((0.,0.,0.),sweep(kind,value),0):
                        needle(r)
    with surface('C23 · lockout',3300,True,family(23,1)):
        from field_items import latched_lock
        latched_lock(1.,341.,121.)
def courtyard():
    with local(ORIGIN):
        for x in (-712,0,712):vessel(x)
        main_headers()
        recovery_skid()
        controller()
        station_face()
        station(23,-43,632,zone='A1   도장 배기처리장')
        viewpoint('Carbon',(864,1820,442),(-144,-28,398),67.)
        viewpoint('Return',(-124.,431.,188.),(-126.,310.,161.),51.)
        viewpoint('Readout',(191.,466.,170.),(180.,298.,154.),43.)
        viewpoint('Skid',(-601.,441.,149.),(-483.,42.,118.),53.)
