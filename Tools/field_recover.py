"""F1 construction recovery line, plastics wash/crush bay and a segregated drum reconditioning booth."""
from field_units import *
def overband():
    """Transverse magnetic discharge above CV-02. Return run is in the housing."""
    with local((-285.,0.,0.)):
        with surface('S02 · overband structure',4580):
            for s in [-1,1]:
                for r in [-1,1]:
                    x=154*s
                    y=168*r
                    B('enzyme',x,y,190.,17.,21.,380.)
                    B('darkSteel',x,y,6.,42.,41.,12.)
                    B('stripe',x,y,61.,18.,22.,84.)
                    hit(x,y,190.,21.,23.,380.,trace=2)
                    B('slat',x,y,217,15.,20.,39.)
                    tube_leg((x,y,290.),(x,y*.63,373.),12.,'enzyme')
                    for v in [-1,1]:
                        Z('nickel',x+v*14.,y,12.4,4.,2.,6)
                B('enzyme',0.,168*s,379.,322.,26.,26.)
                B('enzyme',154*s,-111,379,21.,604.,23.)
                B('iron',157*s,-97.,296.,11.,561.,105.)
                B('teal',164*s,-97.,279.,6.,561.,22.)
                for j in range(13):X('zinc',170*s,-350.+j*41,281.,9.,4.71,6)
                tube_leg((154*s,-173,244),(154*s,-408,365),16.,'teal')
                B('iron',s*127,-367.,178.,11.,128.,172.)
                B('iron',s*127,-367.,176.,17.,137.,13.)
            B('teal',0.,-18.,319.,263.,269.,79.,5.)
            B('dark',0.,-104.,286.,263.,466.,77.,13.)
            for z in [249.,328.]:B('wire',0.,-105.,z,273.,452.,14.)
            B('enzyme',0.,172.,316.,318.,24.,122.,2.)
            B('rail',-68.,186.,326.,114.,14.,47.,1.)
            for z in range(6):B('dark',-68.,193.,310.+z*6.,98.,4.,3.6)
            poster('자력 선별기',73.,186.,322.,133.,28.,90,'ice',t=2.1)
            for u in range(3):
                B('stripe',-112+u*49,187.,275.,34.,7.,8.)
            B('darkSteel',.0,-420.,163.,255.,16.,172.)
            B('wire',0.,-337.,135.,242.,9.,116.)
            B('iron',0.,-370.,93.,279.,112.,14.)
            poster('철재 회수',2.,-327.,133.,202.,39.,90,'navy')
            B('saffron',181.,-251.,304.,32.,171.,121.,3.)
            for i in range(6):B('rail',198.,-305.+22*i,305.,1.94,11.,82.)
            hit(0.,-379.,157.,268.,124.,310.,trace=2)
            hit(0.,-105.,301.,326.,578.,139.,trace=3)
            hose('wire',[(146.,-312.,287.),(227.,-241.,315.),(211.,-56.,329.),(156,81.,347.)],4.,10)
        for s in [0,1]:
            y=122.-s*452.
            with surface('S02 · magnetic drum '+str(s),4360,True,motion=motor(2,spin(0,-137.,(0.,y,288.)),1,0,1.49)):
                X('rubber',0.,y,288,267.,43.,23)
                for q in [-1,1]:
                    X('tool',149.*q,y,288.,34.,26.4,19)
                    X('teal',169.*q,y,288.,11.,16.,16)
                    for a in [0,120,240]:
                        with local((175.*q,y,288.),a,0):X('steel',0.,0.,11.,5.,3.,6)
        for j in range(5):
            # A short divider on each flight carries the ferrous fraction
            # out sideways. Both edges pass behind dark covers at the seam.
            with surface('S02 · cross flight '+str(j),3640,True,motion=motor(2,travel([0.,-438.,0.],4.19,j/5.,3),1,0,1.49)):
                B('rubber',0.,124.,239.,238.,11.,14.)
                if j%2==1:
                    for k in range(2):
                        with local(((1-2*k)*(21.+j*7),137.,234.),28.*j+43*k):
                            B('slat',0,0,0,52.,22.,11.,1.5)
                            B('darkSteel',0.,0.,-4.,19.,26.,8.)
        viewpoint('MG-02',(-744.,806.,254.),(-32.,-89.,212.),62.)
        viewpoint('MG-02-side',(480.,-304.,138.),(13.,-46.,237.),55.)

def screen_drive():
    # The screen box floats above the fixed platform. Only the vibrating
    # frame and the eccentric shafts move. Stairs and guarding stay fixed.
    with surface('S04 · moving screen box',5240,True,
                 motion=motor(4,travel([1.51,0.,2.37],.312),128,0,1.21)):
        with local((0,-258,412),-6,1):
            solid('apricot',0,0,0,977,428,239,11)
            B('tool',0,0,122,872,363,13)
            for xx in np.arange(-418,451,59):B('alu',xx,0,133,13,374,16)
            for j in [-1,1]:
                B('cargo',0,j*213,118,1028,25,94)
                B('darkSteel',0,j*237,32,1026,25,47)
                for x in [-388,-152.,135.,362.]:
                    B('cargo',x,j*219.,-18.,14.,23.,191.)
                    B('rail',x,j*227.,-6.,5.,13.,165.)
            for j in range(8):Y('zinc',-424+j*123,222,15,86,8,9)
            B('darkSteel',9.,-111.,143.,756.,31.,14.)
            for k in range(31):
                with local((391.-(53*k)%773,-147.+(61*k)%289,149.+(k%3)*6),k*63):
                    B(['ash','iron','stone'][k%3],0.,0.,0.,42.,31.,22.,4.)
    for k,x in enumerate([-286.,179.]):
        z=405.+x*.105
        with surface('S04 · drive support '+str(k),4930):
            Y('iron',x,-23.,z,43.,94.,29)
            Y('saffron',x,-1.,z,11.,83.,34)
            Y('dark',x,5.,z,13.,71.,29)
            ring('steel',(x,18.,z),66.,79.,13.,1,29)
            for a in range(0,360,45):
                with local((x,24.,z),a,1):Y('iron',72.,0.,0.,6.,3.67,6)
        with surface('S04 · exciter '+str(k),4460,True,motion=motor(4,spin(1,(-1)**k*247.,(x,1.,z)),128,0,1.21)):
            Y('tool',x,15.,z,11.,59.,24)
            ring('rail',(x,26.,z),21.,56.,12.,1,22,137.,16.)
            for a in range(0,360,60):
                with local((x,23.,z),a,1):Y('steel',31.,0.,0.,7.,5.94,6)
            Y('darkSteel',x,24.,z,16.,16.,12)
            B('stripe',x+34,33.,z,25.,2.,9.)
        with surface('S04 · fixed face '+str(k),4610):
            ring('saffron',(x,31.,z),69.,75.,41.,1,25)
            for a in range(0,180,30):
                with local((x,52.,z),a,1):B('saffron',0.,0.,0.,3.3,3.,144.)
            for r in [21,44,61]:ring('saffron',(x,52.,z),r,r+2.,3.5,1,21)
    viewpoint('SC-04-drive',(-941.,986.,439.),(-7.,-91.,313.),62.)

def flotation():
    """PP sink/float trough. Four geared paddles feed the skimmer. Each
    rotating shaft extends through its fixed bearing at the tank wall."""
    import field_regrind as pp
    rotors=(-569.,-345.,-126.,99.)
    with surface('S12 · wash frame',4540):
        B('ocean',-816.,-669.,119.,269.,13.,76.)
        B('steel',-816.,-640.,157.,253.,74.,4.,.94)
        B('darkSteel',-816.,-605.,153.,225.,3.,7.,.65)
        for x in (-921.,-711.):
            B('tool',x,-633.,159.66,11.,44.,1.8,.54)
            for y in (-649.,-616.):Z('zinc',x,y,161.,2.23,2.06,6)
        for q in [-1,1]:
            B('skyblue',-816.+q*129.,-196.,133.,17.,968.,39.)
            B('alu',-816.+q*128.,-196.,154.,17.,968.,6.)
            for j in range(7):
                y=-608.+139*j
                B('ocean',-816.+q*132.,y,74.,13.,17.,147.)
                B('iron',-816.+q*132.,y,4.,19.,31.,7.)
                X('slat',-816.+q*141.,y,139.,9.,4.6,6)
        # A free 37 cm spillway joins the waterline to the collecting
        # grid. The name plate bridges the run on two uprights.
        B('ocean',-816.,267.,105.,269.,14.,60.)
        B('steel',-816.,275.,92.,249.,151.,13.)
        B('wire',-816.,267.,165.,247.,10.,29.,1.)
        B('nickel',-816.,267.,179.74,250.,10.8,1.42,.45)
        for s in (-1.,1.):
            x=-816.+s*121.2
            B('skyblue',x,267.,150.,11.,13.,54.,1.22)
            for z in (153.,171.):Y('zinc',x,274.4,z,3.8,2.14,6)
        poster('PP    세척 · 비중 선별',-816.,274.,165.,214.,26.,90,'navy',t=3.)
        with local((-816.,259.,139.38),-8.21,0):
            B('slat',0.,18.69,-1.6,231.,37.38,1.86,.74)
            for n in range(46):
                x=-112.5+5.*n
                B('nickel',x,18.69,-.45,4.11,37.38,.9,.27)
                for y in (10.,26.):
                    B('darkSteel',x,y,.021,1.14,11.28,.097)
            for s in (-1.,1.):B('steel',115.22*s,18.69,2.7,3.,37.38,9.,.58)
        for j in range(38):
            B('iron',-925.+j*5.8,322.,99.,1.4,55.,3.)
        for j in [-1,1]:
            B('iron',-816.+j*121.,329.,60.,12.,12.,112.)
            B('zinc',-816.+j*121.,314.,115.,9.,84.,38.)
        for j in (-1,1):
            B('zinc',-816.+j*105.,348.,88.,9.,6.,34.,.88)
            Y('steel',-816.+j*105.,352.,86.,4.5,2.6,6)
        B('iron',-816.,349.,94.,221.,5.,13.,.68)
        B('zinc',-816.,349.8,101.1,223.,6.,2.32,.47)
        # A fine screen rests on the wider support bars. Its clear
        # aperture is 4.4 mm, smaller than the fragments held on it.
        with surface('S12 · screen',2560,True,ao=False):
            B('darkSteel',-816.,321.5,100.53,222.,53.,.06)
            for n in range(371):
                B('zinc',-927.+n*.6,321.5,100.635,.16,53.,.15)
            for n in range(89):
                B('nickel',-816.,295.+n*.6,100.731,222.,.16,.118)
            for s in (-1.,1.):
                B('steel',-816.+s*111.,321.5,100.7,3.6,53.7,1.18,.35)
                for y in (299.,343.):Z('zinc',-816.+s*111.,y,101.75,1.06,1.28,6)
        with surface('S12 · rinsed PP',2810):
            with local((0.,0.,-1.51)):
                pp.regrind(8,-816.,318.55,101.43,23.11,10.26,wet=True)
        with surface('S12 · ripple',3550,False,ao=False):
            pp.wash_surface(rotors)
        hit(-816.,316.,59.,278.,96.,118.,trace=2)
    for j,y in enumerate(rotors):
        with surface('S12 · gearbox '+str(j),4250):
            for s in [-1,1]:
                B('rail',-816.+s*125.,y,165.,24.,48.,21.,2.)
                X('ocean',-816.+s*126.,y,181.,27.,21.,16)
                X('tool',-816.+s*131.,y,181.,24.,12.,14)
                for u in (-1,1):Z('nickel',-816.+s*125.,y+u*19,177.,6.,3.4,6)
            B('ocean',-976.,y,181.,58.,66.,62.,4.)
            Y('skyblue',-979.,y-61.,181.,86.,25.,18)
            Y('rail',-979.,y-104.,181.,18.,27.,16)
            for a in range(0,345,30):
                with local((-979.,y-61.,181.),a,1):B('teal',0.,0.,25.,4.,68.,6.)
            B('iron',-983.,y-22.,215.,27.,26.,17.,1.2)
            hose('wire',[(-977.,y-31.,222.),(-1022.,y-28.,207.),(-1015.,y+13.,38.),(-955.,y+23.,25.)],2.33)
            hit(-981.,y-37.,156.,72.,142.,153.,trace=3)
        with surface('S12 · paddle '+str(j),4580,True,
                     motion=motor(12,spin(0,74.8,(-816.,y,181.),21.*j),4096,0,1.88)):
            with local((-816.,y,181.)):
                X('nickel',0.,0.,0.,266.,9.,16)
                X('zinc',0,0,0,211.,16.,24)
                for x in [-95.,0.,95.]:
                    X('steel',x,0.,0.,5.3,56.,21)
                    for s in [-1,1]:X('rail',x+s*4.,0.,0.,4.,17.,14)
                for a in range(0,360,72):
                    with local((0.,0.,0.),a,0):
                        B('alu',0.,0.,33.,194.,5.,47.)
                        B('tool',0.,0.,55.,196.,6.,7.)
                        for x in [-46.,46.]:B('darkSteel',x,0.,57.,14.,7.,5.)
    pp.skim()
    viewpoint('FL-12-tank',(-1354.,842.,463.),(-816.,-169.,118.),57.)
    viewpoint('FL-12-paddle',(-1097.,542.,329.),(-820.,45.,147.),48.)

def belt():
    with local((-14477,-7116,0)):
        overband()
        with surface('S02 · inclined belt',4770):
            work_cells(2,-167,-223,2393,1066)
            # A belt with two visible runs and guarded return rollers, and a receiving hopper.
            for xx in [-738,-244,264,724]:
                for yy in [-108,109]:
                    B('rail',xx,yy,71,18,18,142)
                    B('slat',xx,yy,6,36,36,12)
                B('rail',xx,0,81,23,254,28)
            for yy in [-116,116]:
                B('skyblue',0,yy,123,1639,16,37)
                B('skyblue',-142,yy,185,1292,14,26)
                for xx in np.arange(-781,571,231):
                    B('skyblue',xx,yy,157,12,13,88)
            B('wire',0,0,166,1591,217,7)
            B('rubber',0,0,93,1591,215,6)
            for x in range(-577,725,174):
                Y('steel',x,0,147,253,16,11)
                Y('nickel',x,0,150,269,5,9)
            for x in [-803,802]:
                Y('rubber',x,0,129,212,39,20)
                Y('nickel',x,0,129,229,24,14)
                Y('iron',x,0,129,287,11,12)
            hit(-3,0,93,1678,296,186,trace=2)
            for s in [-1,1]:
                with local((-693+s*171,0,319),s*22,1):B('apricot',0,0,0,13,337,312)
                with local((-696,122*s,320),-s*18,0):B('cargo',0,0,0,434,12,301)
                B('rail',-685,s*139,201,224,15,24)
            B('auburn',-692,0,411,427,286,29)
            for u in [-777,-647,-558]:B('slat',u,34,431,92,96,36)
            hit(-690,0,270,445,302,381,trace=2)
            solid('ash',112,177,88,164,67,176,2.)
            inspect_box(155,217,104,69,116,'ice',90,'CV 02')
            line_loto(2,73,221,117,90,2,2,0,'CV')
            led(2,161,158,177,2)
            power(-826,181,132,90,'mint',1.44)
            for j in [-1,1]:
                crash((-1104,-543*j-95),(-1104,-293*j-95))
            # A fixed collection hopper beyond the head pulley.
            B('wire',982,0,10,283,276,20)
            for s in (-1,1):
                B('crate',982,s*131,64,284,12,117,2.)
                B('crate',982+s*134,0,64,12,262,117,1.25)
                B('iron',982,s*131,122,291,16,8,1.2)
                B('iron',982+s*134,0,122,17,264,8,1.2)
            for i in range(15):
                with local((894+i%3*71,-101+(i//3)*51,46+13*math.cos(i)),(i*37)%75):
                    B(['ash','steel','tool','alu'][i%4],0,0,0,69.,42,31.+i%4*9,4.)
            poster('금속 선별품',976,138,70,159,41,90,'kelp')
            hit(981,0,56,293,278,112,trace=2)
            for x in [-437,38,462]:
                solid('ash',x,-556,119,367,203,238,1.6)
                poster('선별품   '+str(abs(x)%7+1),x,-450,147,188,46,90,'navy')
        # One continuous belt. Distribute the pieces across the full loop,
        # rather than jumping the complete load backwards every few seconds.
        for j in range(17):
            flow=motor(2,[6,0,13.4,j/17,1634.,1522.,118.],seconds=1.49)
            with surface('S02 · material %02d'%j,3620,True,motion=flow):
                for h in range(1+j%2):
                    with local((-685+6*h,(-1)**(j+h)*(43-j%6*3),179+j%4),33*j+13*h):
                        B(['alu','stone','tool','ash'][(j+h)%4],0,0,2,48+j%5*3,37,20+j%4*2,2.)
                        B('iron' if j%2 else 'rail',-7,3,13,17,16,3,1.35)
        # A marked drive pulley and exposed shaft ends convey the belt speed.
        with surface('S02 · pulley',3450,True,motion=motor(2,spin(1,179.1,(802,0,129)),seconds=1.49)):
            Y('rail',802,140,129,14,32,23)
            for a in [0,60,120]:
                with local((802,149,129),a,1):
                    B('slat',0,0,0,58,6,8)
                    Y('nickel',22,4,0,4,3,6)
            B('stripe',802,153,155,15,3,6)
        with surface('S02 · exposed',3140,True,family(2,0,128)):
            tube('auburn',(745,9,178),(867,162,92),6,10)
            for j in range(5):
                Y('rust',826,74+j*15,116,5,10,8)
            poster('이물질 확인',574,135,115,145,31,90,'red')
        info_window(2,1,141,218,151,'운전 중','정지 확인',90,89,22)
        station(2,407,402,zone='F1   폐기물 선별 벨트')
        viewpoint('Belt',(1131,1066,371),(225,-36,177),73.)
def deck():
    with local((-14512,-10226,0)):
        with surface('S04 · screen',5240):
            work_cells(4,-2,-217,2378,1842)
            # Screening machine on a welded frame. Actual deck 210 cm above grade.
            for x in [-491,-234,124,468]:
                for y in [-420,33,241]:
                    B('rail',x,y,104,20,20,208)
                    B('stripe',x,y,48,22,22,88)
                    hit(x,y,102,20,20,204,trace=2)
                B('rail',x,-83,184,19,699,24)
            solid('slat',0,-210,201,1086,451,18.)
            for s in [-1,1]:B('darkSteel',0,-201+s*180,72,991,24,32)
            for xx in [-303,303]:
                for yy in [-432,-65]:
                    B('zinc',xx,yy,247,70,76,77)
                    for z in np.arange(226,284,12):Z('tool',xx,yy,z,5,45,10,cap=False)
            screen_drive()
            power(-91,8,428,0,'ocean',2.)
            # The broken end is unavailable before recovery. Access to the live plant is not required.
            solid('iron',-182,148,201,719,277,18,trace=8)
            import screen_hatch
            screen_hatch.fixed()
            for y in [39,266]:B('stripe',0,y,181,1091,17,22)
            rail((-542,-436),(542,-436),111,'saffron',210)
            rail((544,-442),(544,55),111,'saffron',210)
            rail((-544,-434),(-544,74),111,'saffron',210)
            rail((-535,278),(175,278),111,'saffron',210)
            steps(-1033,171,0,493,210,174,0)
            for j in [-1,1]:tube_leg((-502,33,20),(-237,221,182),12,'iron')
            inspect_box(-398,299,117,99,155,'slat',90,'SC-04')
            B('darkSteel',-399,287,54,33,36,104)
            hit(-404,284,92,105,41,184)
            poster('작업 높이   2.1 m',-95,296,174,137,26,90,'navy')
            # Carrier and processing guards.
            for yy in [-580,-956]:
                solid('rail',60,yy,145,1562,167,291)
                B('wire',60,yy,297,1552,147,11)
                for uu in [-597,-151,227,677]:B('saffron',uu,yy,315,46,202,22)
        with surface('S04 · lifted panel',4000,True,family(4,0,1)):
            poster('단부 접근 금지',287,302,167,181,38,90,'red')
            hit(264,150,279,305,278,164,trace=3)
        with surface('S04 · lifeline',4370,True,family(4,128)):
            delim(39,154,210,229,98,'단부 통제','red',90)
            for xx in [-489,490]:B('zinc',xx,78,381,12,12,363)
            X('wire',0,78,549,996,3.4,9)
            for xx in [31,228]:
                arc('saffron',(xx,78,548),12,3.,0,12,6)
                Z('rail',xx,78,530,19.,5.2,14)
            poster('안전대 부착 위치',-398,306,78,127,22,90,'kelp')
        station(4,111,651,zone='F1   분쇄 선별기 점검 데크')
        viewpoint('Screener',(1024,1403,364),(-26,-80,278),68.)
def wash():
    with local((-11046,-10289,0)):
        with surface('S12 · wet recovery',4880):
            work_cells(12,22,-162,2199,1256)
            divider(669,2337,-1031,527,'ice','teal',90)
            B('darkSteel',-164,0,30,573,374,51)
            solid('teal',-152,0,167,525,333,276,6.)
            B('saffron',-154,0,319,538,376,46,2.)
            for s in [-1,1]:
                with local((-142+s*278,0,417),s*19,1):B('ocean',0,0,0,17,416,224)
                B('skyblue',-142,194*s,411,653,17,196)
            import field_regrind as pp
            pp.stock()
            B('void',-158,169,142,348,4,82)
            B('teal',-157.,193.,182.,354.,56.,10.,1.16)
            for x in range(-320,6,9):
                B('steel',x,214.,159.,1.1,1.4,44.,.41)
            for z in range(138,182,11):B('iron',-157.,215.,z,350.,2.1,1.13,.38)
            B('rail',-157.,215.,135.,349.,4.,5.8,.57)
            pp.tray()
            power(-502,-60,151,0,'bay',2.1)
            # Rinsing trough and an actual wet floor immediately below the cable.
            solid('steel',-816,-196,67,268,951,134,4.)
            flotation()
            for t in [-635,-515,-441,-321]:duct(-533,t,166,0,341,15)
            for i in range(4):
                X('teal',-65,-601,222+i*37,1569,15,10)
            for px in [-826,577]:
                B('rail',px,-601,155,12,41,310)
            for yy in [102,378]:
                grille(423,yy,-.12,353,49,6)
            from field_pool import pool
            pool(404.,237.,.41,93.,48.,phase=1.71,rot=-5.1)
            pool(332.,171.,.41,34.,15.,phase=3.21,rot=-11.7)
            solid('pvcWhite',385,-62,166,197,139,332,3.)
            B('slate',384,9,167,185,9,305,2.)
            inspect_box(400,32,243,124,112,'ice',90,'PP  12')
            # The supply disconnect is installed upstream on the dry side.
            X('slat',452,-64,256,139,6.41,14)
            Y('slat',505,159,256,452,6.43,14)
            Z('slat',505,379,176,166,6.4,14)
            B('iron',505,366,68,12.,13.,136)
            B('rail',505,366,6,96.,43.,12)
            B('pvcWhite',524,372,127,111.,18.,91,2.71)
            hit(522,368,88.,115.,43.,176,trace=2)
            line_loto(12,505,391,124,90,1,1)
            for v in (-1,1):
                for j in (0,1,2):
                    with surface('S12 · crusher %d %d'%(v,j),3640,True,
                           motion=motor(12,spin(0,v*184.,(-162,195,146.+v*18.)),4096,seconds=1.88)):
                        with local((-162+j*114-114,195,146+v*18.)):
                            X('alu',0,0,0,109,15.8,14)
                            for k in range(4):
                                with local((0,0,0),k*90+j*30.,0):
                                    B('iron',0,0,13.3,108,8,6.2,.6)
                                    B('nickel',29,0,16.,16.,7.,3.)
            info_window(12,4096,410,36,198,'가동 중','정지',90,96,21)
            crash((-750,394),(-78,394))
            crash((162,391),(602,391))
            led(12,452,-36,332,4096)
        with surface('S12 · split lead',4010,True,family(12,0,2)):
            pp.damage()
        with surface('S12 · replaced cable',3430,True,family(12,2)):
            pp.refit()
        with surface('S12 · protective earth',3665,True,family(12,4)):
            pp.earth()
        station(12,203,601,zone='F1   PP보드 습식 재생 구역')
        viewpoint('Plastic',(838,1237,367),(-166,-23,159),66.)
        # Manual inspection from the sampling station: cut to the live
        # discharge and then to the exposed channels in the material.
        viewpoint('FL-12-chips',(-187.,412.,151.),(-217.,237.,122.),53.)
        viewpoint('FL-12-board',(-84.,367.,137.),(-76.,282.,107.),47.)
def drums():
    with local((-11069,-7217,0)):
        with surface('S11 · reconditioning',4853):
            work_cells(11,-114,-122,2061,1316)
            divider(-1075,987,-733,631,'ash','rail')
            divider(-1081,163,-723,526,'ash','rail',90)
            for j in range(3):
                for k in range(5):
                    drum(-732+76*j,-528+86*k,0,['ram','crate','teal','slat'][(j+k)%4])
            hit(-666,-364,46,267,455,92)
            storage(604,-471,0,146,328,'pvcWhite','세정수','W')
            for c in [-1,1]:
                Y('alu',552+c*65,-194,79,519,14,11)
                Z('steel',552+c*65,74,151,173,16,10)
            solid('ash',551,148,151,254,157,302,6)
            poster('회수 용기 세척기',553,236,233,203,42,90,'kelp')
            info_window(11,2,551,238,81,'세정 대기','세정 기록 확인',90,171,28)
            info_window(11,4096,-205,111,194,'용접기  ON','용접기  OFF',90,60,14)
            B('marineGlass',550,228,127,214,11,113,1.6)
            workbench(-53,44,0,434,172,95,'iron','zinc')
            from field_package import closed_drum
            closed_drum()
            for i in [-1,1]:Y('steel',-54+i*55,23,111,130,12,13)
            B('slat',-218,61,104,85,108,18)
            B('red',-206,58,167,64,97,107,2.)
            grille(-207,64,221,66,73,7)
            cord('wire',[(-252,42,155),(-385,69,17),(-256,184,19),(-223,92,102)],3,9)
            B('iron',97,47,111,91,16,16,1.2)
            Z('brass',58,47,123,32,8,12)
            poster('용단 전 이력 확인',-174,-692,309,242,46,90,'gold')
            crash((-887,100),(-887,438))
            crash((-883,444),(-418,444))
            locker(-930,-470,0,102,'red','보호구')
            for u in [-292,-118,74,283]:
                B('rail',u,-611,159,13,16,318)
            duct(-111,-616,333,0,910,29)
            for xx in [-414,-29,228]:
                duct(xx,-427,328,1,441,29)
                Z('zinc',xx,-209,294,75,77,14,r2=29)
        with surface('S11 · hot work',3690,True,family(11,1)):
            delim(-531,17,0,317,106,'화기 통제','red',90)
            poster('정지',-231,111,168,13,10,90,'red',t=.43)
        with surface('S11 · record',3480,True,family(11,2)):
            poster('이력 확인\n세정 기록',-52,85,168,76,55,90,'teal')
            B('teal',137,60,148,6,21,106)
            poster('전문팀 세정 확인',119,99,185,148,35,90,'ice')
        with surface('S11 · detector',3410,True,family(11,4)):
            B('saffron',42,82,124,33,43,58,3)
            poster('측정 기록',42,105,124,32,25,90,'info',t=.81)
            cord('wire',[(42,74,149),(61,67,233),(-48,45,278),(-51,24,184)],1.8,8)
            poster('감시 계획 확인',-55,78,213,123,21,90,'teal')
        info_window(11,1,-254,118,157,'정지 요청','통제 중',90,32,15)
        station(11,-76,627,zone='F1   금속용기 재생 구역')
        viewpoint('Container',(-594,1083,291),(45,12,147),64.)
def recovery():
    shed('F1','자원 재활용',-12900,-8440,6580,6860,1094,'enzyme','kelp',
         front=[(-1988,165,246,'선별동 출입'),(242,746,486,'F1   중앙 보행로'),(1827,165,246,'용기 재생동')],
         back=[(0,726,479,'원료 반입')],left=[(-1182,672,429,'분쇄동')],right=[(1622,165,246,'PP 재생동')],light='ice',ridge=131)
    address('F1',-12660,-4606,0,-90,'F1   자원 재활용 · 선별동')
    entry('F1',[-12660,-5461,0],[-16056,-6031,-9702,-5155],'선별동 남쪽 중앙 통로로 들어가세요.',-90)
    with surface('F1 · marked lanes',9810):
        strip((-12660,-4942),(-12660,-11448),207,.741)
        strip((-15988,-5659),(-9849,-5659),193,.827)
        strip((-15935,-8984),(-9847,-8984),147,.834)
        for v in [-11101,-7897,-6228]:arrow(-12660,v,-90,1.2,'chalk',.99)
        for xx in [-14712,-10910]:
            marking('분쇄 선별기' if xx< -13000 else '수지 재생동',xx,-8982,1.01,389,78,0,'kelp')
        for u in [-15605,-11086]:
            rack(u,-11440,0,3,2,264,135,149,0,'rail',True)
        for i in range(3):
            tote(-15834,-8048+i*288,0,209,196,187,True,'teal')
            hit(-15834,-8048+i*288,88,202,199,174)
        # Leave room for the tablet, both forearms and an approach from
        # either end of the sampling table. Keep off the central aisle.
        person('원료 검사 담당',-10558,-8194,0,-90,'Tablet',0,1)
        with local((-10560,-8297,0)):
            from field_regrind import samples
            samples()
        for c in [-11203,-10504]:
            lane_stop(c,-5454,0,384)
    belt()
    deck()
    wash()
    drums()
    for n,x,y in [(2,-14070,-5659),(4,-14401,-8988),(12,-10843,-8988),(11,-11145,-5659)]:
        route(n,(-12660,-5454,0),(-12660,y,0),(x,y,0))
    viewpoint('F1',(-15155,-3850,555),(-13023,-5992,509),77.)
    viewpoint('Recovery',(-12634,-5572,375),(-13691,-8950,221),89.)
