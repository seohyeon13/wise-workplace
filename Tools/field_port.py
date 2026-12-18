"""Haejin shipbuilding site. The player arrives independently at the visitors' gate.
This site includes an outfitting berth, an active assembly dock and yard workshops."""
from field_dock import *
from field_plan import draw_chart
from field_tugs import tug
def horizon():
    placed('Atmosphere',0,0,0,0,1.,0,False)
    from field_bay import sea, capes
    sea()
    capes()
    from field_landscape import terrain
    terrain(True)
    rand=random.Random(22196)
    with surface('Ocean · coastal contours',casts=False,ao=False):
        from field_coast import industrial_neighbours,breakwater
        industrial_neighbours(True)
        breakwater(rand)
        flat('slipway',-24777,-8948,-19665,26953,-13)
        flat('slipway',19629,-8948,24791,26953,-13)
        flat('slipway',-19665,16645,19629,26953,-13)
        tug(10285,-14800,171,.93,'apricot')
        tug(-2397,-15595,16,.87,'red')
    with surface('Ocean · port service',0,True,None,travel((45361,1165,0),193.,.389,3)):
        tug(-22311,-19550,1.5,1.16,'bay',True)
    for j in range(4):
        xx=rand.randrange(-13200,15000)
        yy=rand.choice([-17917,-15487])
        with surface('Ocean · buoy '+str(j),0,True,None,travel((0,0,22),4.8+.3*j,.209*j,2)):
            Z('saffron',xx,yy,WATER+32,101,91,12)
            Z('stripe',xx,yy,WATER+156,151,18,10)
            Z('yellowGlow',xx,yy,WATER+265,57,48,9)
def ground():
    with surface('HJ · civil foundation',casts=False,ao=False):
        for x0,y0,x1,y1 in [(-19814,-9030,-15872,11733),(-9918,-9030,19820,11733),(-19814,11723,19820,16836)]:
            B('deck',(x0+x1)/2,(y0+y1)/2,-286.,x1-x0,y1-y0,572.,0,1233)
            hit((x0+x1)*.5,(y0+y1)*.5,-101,x1-x0,y1-y0,202)
        for x in range(-19317,19516,1366):
            surface_xy('iron',x,3176,.174,2.,23914 if x>=-9814 or x<=-16013 else 1819)
        for y in np.arange(-8300,15127,1466):
            surface_xy('rail',4759,y,.197,28877,2.)
    with surface('HJ · lanes',casts=False,ao=False):
        for y in [5931,-2783,12349]:
            tarmac((-7337,y),(18661,y),763,.29)
        tarmac((-694,-6934),(-694,15209),735,.26)
        tarmac((2530,-6924),(2530,14642),690,.254)
        tarmac((11932,-6937),(11932,14821),772,.294)
        tarmac((-7533,-6974),(-7533,12408),557,.255)
        tarmac((-7448,-6739),(18517,-6739),743,.272)
        tarmac((-18075,13431),(-7114,13431),773,.286)
        tarmac((18556,-6679),(18556,15464),752,.277)
        for u in [-7790,996,1931,12508]:
            if u==996:strip((u,14769),(u,-7711),211,.62)
            elif u!=-7790:strip((u,12383),(u,-7478),176,.63)
        for yy in [11802,5319,-2054,-5888,-7482]:
            strip((-6810,yy),(17969,yy),173,.71)
        for y in [-2783,5931,12349]:
            for xx in [1003,1937,12508]:zebra(xx,y,90)
        for x in [-690,2530,11932]:
            for y in [11801,5321,-2053,-5871]:zebra(x,y)
        for y in [-7348,-6206,-4919,-3413,-747,1425,4047,7169,9312,10657,13084]:
            arrow(995,y,-90,1.06,'chalk',1.07)
        for x in [-4787,-2436,782,4641,8325,11784]:
            marking('의장 1안벽',x,-7545,1.27,382,87,0,'navy')
        for x in [-4605,-2807,4661,8447,14575]:
            arrow(x,11804,180 if x<0 else 0,.89,'chalk',1.226)
        for x,y,g in [(974,8042,'선각 공장'),(995,152,'의장 안벽'),(1012,6251,'대조립'),(986,13842,'현장 출입')]:
            marking(g,x,y,1.261,155,74,0,'navy')
    with surface('HJ · quay wall'):
        # Safe pedestrian passage is maintained behind bollards and crane rails.
        for x0,x1 in [(-9811,516),(1238,19450)]:
            width=x1-x0;mid=(x1+x0)*.5
            B('iron',mid,-9016,-129,width,149,257)
            B('saffron',mid,-8937,13,width,63,24)
            rail((x0,-8928),(x1,-8928),111,'saffron',9)
            for xx in np.arange(x0+73,x1-24,289):
                B('dark',xx,-8937,15,116,63.5,25)
        for x in [-8566,-6477,-3793,-1907,2703,5942,9187,12810,15437,17756]:
            for t in [0,64]:
                Z('saffron',x+t,-8636,58,112,37,13)
                Z('wire',x+t,-8636,121,15,53,13)
            B('darkSteel',x+28,-8636,13,223,154,23)
            hit(x+29,-8636,67,197,121,134,trace=3)
        quay_ropes()
        for xx in range(-9072,18919,837):
            B('wire',xx,-9105,-113,181,63,228)
            B('iron',xx,-9156,-111,144,32,179)
        for x0,x1 in [(-9398,-1896),(2551,18413)]:
            for y0 in [-8471,-7671]:
                B('rail',.5*(x0+x1),y0,4.,x1-x0,38,9.)
                B('alu',.5*(x0+x1),y0,10.,x1-x0,16,6.)
                surface_xy('stripe',.5*(x0+x1),y0+118,1.03,x1-x0,12)
        pin('의장 안벽',-4385,-8480,'cobalt')
        # Left boundary and the caisson foot are kept clear of the main quay.
        rail((-19330,-8862),(-15976,-8862),114,'saffron',0)
        for x in [-17317,-8037,-5818,-1347,4113,8167,12347,17511]:
            streetlight(x,-7218,24.)
        for x in [-18182,-8290,18069]:
            for y in range(-6142,15270,4136):streetlight(x,y,0 if x<0 else 180)
        for x in [-1474,3150,11027]:
            for y in [-5550,-1913,5519,11540,14060]:streetlight(x,y,90)
        for s in [-1,1]:
            fence((s*19330,-8933),(s*19330,16102))
        fence((-19330,16102),(19330,16102))
    harbour_crane('QC 01',-4920,-8074,-46,3340,5011,'skyblue')
    harbour_crane('QC 02',8497,-8074,-84,4130,5040,'teal')
    harbour_crane('QC 03',16841,-8074,-151,3407,4461,'skyblue')
    for x,y in [(-21865,3156),(-22100,-4713),(24111,-6148)]:
        harbour_crane('Y'+str(x),x,y,-144,3880,5055,'slat',False)
def port(short=False):
    world.begin('Port',[-19400,-16500,19400,16100],[992,14816,0])
    world.d['legend']=[['Y1','정문 · 방문지원센터'],['P1','자재창고 · 조명 공사'],['S1','선각 제관 · 용접'],['S2','대조립 · 천장크레인'],['D1','건조 도크 · 골리앗'],['Q1','의장 안벽 · 석탄 운반선']]
    world.d['tour']=['Gate','Warehouse','Steel','Block','DryDock','Ladder','Vessel','PipeBay']
    address('Gate',992,14816,1,-90,'Y1   해진조선 정문')
    address('Depart',997,14101,0,0,'Y1   본단지 복귀 승차장')
    address('Y1',994,13556,0,-90,'Y1   방문 등록 통로')
    address('Warehouse',-1243,9742,0,180,'P1   의장 자재창고')
    address('Steel',-1220,2870,0,180,'S1   선각 제관 공장')
    address('Block',3180,2991,0,0,'S2   대조립장')
    address('DryDock',-9277,8113,0,-107,'D1   건조 도크 관람 통로')
    address('PipeBay',12781,9107,0,0,'P2   배관 제작소')
    entry('Y1',[994,12861,0],[-1305,12237,2764,13159],'해진조선 정문에 있는 방문 등록 통로로 진입하세요.',-90)
    horizon()
    ground()
    build_dock()
    ship()
    viewpoint('Yard',(19290,27066,15397),(-1762,-876,521),74.)
    viewpoint('Marine',(31918,-25353,12939),(-1872,-3181,1290),64.)
    viewpoint('PortView',(-26358,-26614,12920),(-1116,-4983,1976),72.)
    viewpoint('Quay',(1599,-5211,516),(-4656,-8661,1352),76.)
    viewpoint('Aft',(-4142,-4702,1534),(2411,-10582,1488),68.)
    viewpoint('Giant',(-7062,7680,1042),(-14281,1138,2498),75.)
    if not short:
        from field_shops import facilities
        facilities()
    from field_arrival import set_arrivals
    set_arrivals(world.d)
    from field_targets import assign_targets
    assign_targets(world.d)
    from field_actions import layout
    import work_core as production
    production.start()
    layout(world.d)
    if not short:
        from work_yard import shift
        from work_survey import checks
        shift()
        checks()
    production.end()
    from field_pod import companion
    companion(world.d)
    from field_badge import on_site
    on_site(world.d)
    from field_flora import remap
    remap()
    world.end()
    draw_chart(world.d)
if __name__=='__main__':port('--sample' in sys.argv)
