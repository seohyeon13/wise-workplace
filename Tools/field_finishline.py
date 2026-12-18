"""Pretreatment, paint and dry-off booth, with an enclosed overhead chain.
+Y faces the marked aisle. Panel centres are 1038 cm apart.
"""
from field_kit import *
from field_hardware import stud,hold_down,airflow,bend,induction,operator,legend,data_plate,cutoff
from field_instruments import head

def glazing(x,y,z,w,h,back=False):
    # A thin reflective pane. The interior and suspended parts are 3-D.
    s=-1 if back else 1
    pts=[(x-s*w*.5,y,z-h*.5),(x-s*w*.5,y,z+h*.5),(x+s*w*.5,y,z+h*.5),(x+s*w*.5,y,z-h*.5)]
    patch('faceLens',pts,[(0.,1.),(0.,0.),(1.,0.),(1.,1.)])

def carrier(x,m):
    # Enclosed monorail trolley, a jig and a pair of stamped hinge panels.
    with local((x,-11469,0)):
        B('iron',0.,0.,313.,23.,12.,19.,.65)
        for s in (-1.,1.):
            Y('tool',s*8.,0.,319.,18.,4.8,11)
        Z('steel',0.,0.,292.,29.,1.53,9)
        B('darkSteel',0.,0.,278.,91.,5.4,4.6)
        for s in (-1.,1.):
            dx=s*31.5
            Z('iron',dx,0.,259.,37.,1.42,9)
            B(m,dx,0.,220.,32.,4.2,46.,1.52)
            B(m,dx,0.,177.,21.,4.2,49.,.93)
            for j in (-1.,1.):
                B(m,dx+j*15.,3.82,220.,2.,7.35,46.)
                B(m,dx+j*9.38,3.36,177.,2.,6.7,48.)
            for z in (164.,230.):
                Y('tool',dx,2.2,z,.411,4.48,13)
                ring(m,(dx,2.71,z),4.57,5.87,2.61,1,13)
            B(m,dx,2.6,197.,7.79,5.,41.,1.33)

def service_leaf():
    B('rail',419.,316.,176.,131.,19.,278.,2.)
    B('rubber',419.,321.,176.,119.,12.,266.,2.)
    B('pvcWhite',419.,329.,177.,114.,11.,259.,1.5)
    B('darkSteel',419.,335.,220.,67.,4.,107.,1.18)
    B('steel',419.,337.,220.,62.,4.,102.)
    B('glass',419.,340.,220.,58.,3.,98.)
    for h in (91.,167.,275.):
        Z('tool',477.7,330.,h,24.,2.67,11)
        for z in (-8.4,8.4):
            Y('zinc',470.,335.,h+z,5.,5.,12)
            stud(470.,337.5,h+z,1.65,1)
        Z('zinc',477.7,330.,h,8.3,2.81,11)
    Z('iron',378.,345.,149.,37.,2.76,14)
    for z in (133.,165.):Y('darkSteel',378.,339.,z,14.,3.1,14)
    B('wire',379.,336.,104.,12.,3.5,17.,1.)
    Y('zinc',379.,339.,104.,4.,4.32,13)
    B('wire',379.,341.,104.,1.3,.56,4.1)
    legend('점검문',419.,335.,69.,50.,12.,90,'metal')
    B('steel',419.,331.,40.,139.,25.,8.37,1.)

def line_section(stage):
    trim=('ocean','skyblue','foundry')[stage]
    coat=('pvcWhite','ice','slat')[stage]
    # The high and low front panels frame real openings into the chamber.
    B('darkSteel',0.,0.,25.,1031.,606.,49.,4.)
    B('steel',0.,0.,51.7,1028,607.,7.17,1.)
    B('rail',0.,-296.,253.,1027,17.,458.)
    B('cladding',0.,-285.,214.,1009.,8.,329.)
    B(coat,0.,0.,411.,1021.,611.,157.,3.11)
    B('steel',0.,0.,489.,1025.,619.,11.,2.64)
    for s in (-1,1):
        for x in (-489.,-292.,-105.,84.,274.,484.):
            B(trim,x,309*s,411.,8.,12.,157.)
        B(trim,0,309*s,485.,1025.,11.,17.)
        B(trim,0,312*s,337.,1020.,12.,9.)
    B(coat,-71.,292.,84.,868.,31.,73.,1.54)
    B('steel',-71.,312.,114.,873.,21.,9.,1.13)
    B('darkSteel',-71.,316.,106.,876.,15.,2.25)
    for x in range(-402,304,104):
        B('rail',x,311,78.,93.,10.,39.,1.)
        B('dark',x,317,78.,88.,4.,33.)
        for j in range(5):
            with local((x,319.,65.69+j*6.23),-24.,0):
                B('ash',0,0,0,88.,8.,3.08)
    for s in (-1,1):
        x=507*s
        for y,d in ((-136.,317.),(263.,86.)):
            B(coat,x,y,198.,14.2,d,301.)
            B(trim,x+s*8.4,y,193.,3.4,d-3.,286.)
        for y in (289.,-295.):
            B(trim,x,y,246.,25.,38.,497.,2.51)
            hold_down(x,y,.42,36.,58.,6.5,'iron',2.7)
    # Four stainless mullions, a kick plate and compression seals.
    for x in (-483.,-279.,-75.,129.,333.):
        B(trim,x,299.,228.,21.,28.,217.)
        B('steel',x,313.,228.,16.,5.1,217.,.93)
        for z in (134.,222.,324.):stud(x,315.72,z,1.32,1)
    for x in (-381.,-177.,27.,231.):
        for s in [-1,1]:
            B('rubber',x+s*88.,292.,225.,8.,19.,213.)
            B('iron',x,302.,226.+s*102.,193.,18.,9.,1.)
        # Internal tube lamps illuminate white baffles. They are visible
        # from both sides of the moving line.
        B('darkSteel',x,203.,329.,177.,34.,7.,1.)
        for j in [-1,1]:X('day',x,203.+j*7.,324.,161.,3.71,10)
        B('steel',x,-19.,187.,174.,11.,264.,2.)
        B('cladding',x,-11.,189.,171.,11.,251.,.85)
        if stage<2:
            for sx in [-41.,41.]:
                Z('steel',x+sx,8.,198.,282.,6.49,16)
                for z in range(93,309,37):
                    Y('iron',x+sx,19.,z,14.,4.41,6)
                    Y('brass',x+sx,28.,z,9.,5.3,11,r2=3.19)
        else:
            for t in range(94,289,18):
                B('tool',x,-4.,t,141.,5.8,10.9)
                B('iron',x,.1,t+2.,139.,4.2,7.14)
            for q in [-1,1]:Z('copper',x+67.*q,1.,192.,231.,5.,11)
    service_leaf()
    B('steel',0.,0.,497.,664.,284.,16.,3.)
    B('alu',0.,43.,529.,329.,221.,64.,6.)
    Z('zinc',0.,43.,576.,31.,99.,26,r2=63.)
    Z('iron',0.,43.,593.,7.,66.7,24)
    airflow(0.,43.,618.,2,57.,61.,'alu',66.)
    # Individual access panels and drives at lintel height.
    B('steel',398.,318.,411.,149.,16.,106.,2.31)
    B('iron',398.,327.,411.,135.,7.,92.,1.17)
    B('zinc',398.,331.,411.,127.,3.,84.,.86)
    for k in (-1,1):
        for u in (-1,1):stud(398.+k*57.,332.3,411.+u*37.,1.65,1)
    data_plate(('WA-01','PB-02','DR-03')[stage],('표면 세정','도장 부스','건조실')[stage],
               [('AREA','A1 / FINISH'),('TYPE',('WASH','SPRAY','OVEN')[stage]),('TRACK','CH-10'),('POWER','3 PH')],398.,332.6,411.,107.)
    B(trim,0.,310.,62.,1030.,19.,11.6)
    B('slat',-70.,310.,401.,454.,6.,77.9,1.5)
    poster(('01  표면 세정','02  도장 부스','03  건조실')[stage],-70.,316.,401.,441.,69.,90.,'navy',t=5.)
    # Twin chain guides, enclosed on three sides, running through the line.
    for y in (88.,116.):B('skyblue',0.,y,320.,1039.,7.,26.)
    B('ocean',0.,102.,333.,1039.,34.,6.7)
    for y in (94.,110.):B('zinc',0.,y,311.,1038.,9.,4.)
    hit(0.,0.,243.,1038.,663.,487.,trace=2)

def line():
    with surface('A1a · finishing chambers',6290.):
        for stage,x in enumerate((-3450.,-2412.,-1374.)):
            with local((x,-11571,0)):
                line_section(stage)
        for x in (-4036.,-791.):
            B('rail',x,-11465.,185.,169.,276.,314.,4.)
            B('ocean',x,-11465.,185.,179.,267.,304.,4.)
            B('steel',x,-11465.,342.,179.,276.,15.,1.94)
            hit(x,-11465.,177.,172.,280.,355.,trace=2)
    with surface('A1a · glazed openings',5050.,False,ao=False):
        for center in (-3450.,-2412.,-1374.):
            for x in (-381.,-177.,27.,231.):glazing(x+center,-11279.7,226.,179.,201.)
    # Exactly one carrier pitch per loop. End transfers are hidden by the last
    # jamb of each chamber. The independent chain does not stop when a single condensate branch is isolated.
    with surface('A1a · conveyor dog and jig',3750.,True,motion=travel((173.,0.,0.),5.81,.0,3)):
        for stage,x in enumerate((-3450.,-2412.,-1374.)):
            for j in range(6):carrier(x-606.+j*173.,('zinc','steel','bay')[stage])
    roof_link()

def roof_link():
    # Seam-welded exhaust main and insulated return. They pass through
    # wall collars at the east gable and meet the yard rack on both levels.
    with surface('A1a · roof manifold',9270.):
        airflow(-1143.,-11528.,672.,0,4728.,57.,'alu',391.)
        X('zinc',-3507,-11528.,672.,16.,59.,34)
        bend('alu',[(1209.,-11528.,672.),(1484.,-11528.,672.),(1484.,-11957.,628.),
                    (2196.,-11957.,628.),(2196.,-11841.,628.)],57.,86.,32,9)
        for x in (-3257.,-2699.,-2096.,-1501.,-857.,-63.,562.):
            B('rail',x,-11528.,608.,13.,184.,14.,1.)
            for y in (-11609.,-11447.):Z('steel',x,y,717.,216.,2.3,10)
            arc('iron',(x,-11528.,672.),59.8,2.9,0,33,9,-170.,-10.)
            for y in (-11587.,-11469.):Z('iron',x,y,643.,69.,3.84,10)
        B('steel',971.,-11528.,672.,72.,169.,165.,2.)
        X('iron',972.,-11528.,672.,96.,67.,32)
        for sx in (914.,1031.):X('zinc',sx,-11528.,672.,22.,61.,32)
        airflow(398.,-11957.,410.,0,1446.,48.,'steel',281.)
        X('darkSteel',971.,-11957.,410.,83.,64.,32)
        X('steel',972.,-11957.,410.,104.,58.,32)
        bend('slat',[(1417.,-11957.,410.),(2196.,-11957.,410.),(2196.,-11832.,410.)],55.,92.,31,7)
        for xx in (1556.,1839.,2061.):
            for z,r in ((628.,61.),(410.,58.)):
                X('iron',xx,-11957.,z,7.,r,31)
                X('zinc',xx-3.,-11957.,z,3.,r+.68,32)
        # Return plenum and fan. A guard protects the inlet on the service side.
        B('iron',-463.,-11957.,398.,283.,188.,159.,8.)
        B('cladding',-469.,-11957.,398.,257.,197.,132.,6.)
        B('bay',-468.,-11957.,488.,303.,218.,44.,3.)
        B('cladding',-468.,-11957.,549.,272.,198.,79.,5.)
        B('slat',-468.,-11957.,587.,286.,213.,18.,2.)
        for q in (-1.,1.):
            B('rail',-463.+q*153.,-11961.,162.,18.,22.,324.)
            hold_down(-463.+q*153.,-11961.,.26,46.,56.,6.,'iron')
        B('rail',-463.,-11957.,318.,339.,198.,19.)
        X('iron',-715.,-11957.,404.,241.,55.,25)
        B('steel',-856.,-11957.,404.,61.,168.,170.,2.3)
        X('alu',-918.,-11957.,404.,163.,62.,26)
        X('zinc',-324.,-11957.,410.,21.,53.,25)
        for x in (-574.,-426.,-367.):
            B('baydark',x,-11857.,552.,41.,9.,59.)
            for z in range(527,581,7):B('zinc',x,-11851.,z,38.,4.,2.6)
        # Outdoor supply unit bolted on its own housekeeping pad.
        x,y=1272.,-11957.
        B('cement',x,y,24.,431.,285.,48.,6.)
        B('baydark',x,y,88.,383.,242.,76.,2.)
        B('slat',x,y,290.,315.,199.,406.,6.)
        for sx in (-1,1):
            for sy in (-1,1):
                B('ocean',x+sx*159.,y+sy*103.,307.,23.,23.,396.)
        for h in (104.,275.,508.):B('ocean',x,y,h,354.,247.,18.,1.73)
        hit(x,y,255.,421.,264.,510.,trace=2)
        B('rail',x,y+109.,411.,251.,18.,114.,2.)
        for j in range(11):B('alu',x,y+121.,362.+j*9.9,239.,12.,4.82)
        induction(x,y+156.,149.,0.,'bay',1.3,False)
        B('iron',x,y+135.,104.,208.,123.,24.,1.)
        for xx in (x-67.,x+67.):
            Z('iron',xx,y+142.,52.,91.,11.74,15)
            hold_down(xx,y+141.,0.,51.,51.,4.51)
        B('iron',x,y+113.,225.,160.,25.,61.,2.)
        legend('급기   /   SA-02',x,y+126.,223.,145.,39.,90,'blue','AIR HANDLING')

        # The older courtyard posts now carry the two yard mains and
        # a short instrument tray, including the front cross-member.
        for xx in [1770.,5029.]:
            for yy in [-9904.,-12108.]:
                hold_down(xx,yy,.16,61.,63.,5.16,'rail',2.76)
                B('darkSteel',xx,yy,384.,28.,28.,767.)
                hit(xx,yy,384.,35.,35.,770.,trace=2)
            i_beam((xx,-12108.,754.),(xx,-9904.,754.),32.,46.,'rail')
            for z in (345.,558.):
                if xx>2000.:continue
                B('rail',xx,-11987.,z,31.,269.,23.,1.12)
                i_beam((xx,-12106.,z-121.),(xx,-11912.,z),19.,22.,'rail')
                hold_down(xx,-11957.,z+11.6,44.,99.,4.5,'rail')
                for y in (-12021.,-11893.):Z('steel',xx,y,z+42.,88.,3.31,9)
        for y in (-12108.,-9904.):
            if y<-10500.:i_beam((1770.,y,754.),(5029.,y,754.),26.,40.,'rail')
            else:
                for x in (1770.,5029.):
                    B('rail',x,y,769.,49.,46.,5.,1.)
                    B('iron',x,y+16.,718.,87.,18.,42.,2.)
                    B('day',x,y+26.,717.,79.,4.,34.,1.)
                    i_beam((x,y-13,569.),(x,y-253.,744.),18.,19.)
