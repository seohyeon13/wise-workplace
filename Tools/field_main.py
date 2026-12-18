"""A continuous five-factory production campus built around the original press floor."""
from field_arch import *
from field_plan import draw_chart

def existing():
    world.d['disable']=['Campus_'+t for t in ['WestFence','EastFence','NorthFence','OuterDistrict','Foothills','Directories','Directions','A1Wayfinding']]
    # Keep the baked collision, moving leaves and built-in green exit lights.
    # Older cooked halls have one overhead sign in each of two separate meshes.
    from campus_facade import press_envelope
    world.d['replaceSkin']=['Campus_A1East','Campus_A1West']
    for side in (-1,1):
        with surface('A1 / personnel façade '+str(side)):
            press_envelope(side)
    with surface('A1 / floor directions',4600,casts=False,ao=False):
        for side in (-1,1):
            for x in (648.,886.):
                arrow(side*x,1100.,0. if side>0 else 180.,.48,'chalk',1.36)
    world.d['entryNames']=[{k:v[k] for k in ['index','at','yaw','caption']} for v in S['access'].values()]
    for code,r in S['buildings'].items():
        x0,y0,x1,y1=r;u=(x0+x1)/2;v=(y0+y1)/2
        name={'B2':'금형','P1':'주차','R1':'휴게','D2':'물류','E1':'공무','D1':'출하','G1':'정문','C1':'사무','B1':'조립'}.get(code,code)
        tone='cobalt' if code=='A1' else 'teal' if code=='G1' else 'dark'
        chart('hall',u,v,x1-x0,y1-y0,0,name,tone)
        pin(name,u,v,tone,1)
    world.d['paths'].extend(S['paths'])
    # The original ten directories were baked into a single static mesh.
    # Reuse the original geometry, print UV and pin calculation per board.
    # Matching collision boxes replace that mesh in both pathing and play.
    from campus_entry import sign_board
    for board in S['boards']:
        if board['name'] not in {'G1 주차장 방향','A1 남측 광장','D1 물류동'}:continue
        x,y,yaw,scale=map(board.get,('x','y','yaw','scale'))
        if board['name']=='G1 주차장 방향':
            x,y,yaw=-1206.,4933.,90.
        with surface('Wayfinding / '+board['name'],11400):
            sign_board(x,y,yaw,scale,board['name'])
            height=54.+196.*scale
            hit(x,y,height*.5,24.,245.*scale*1.072+12.,height,yaw,trace=3)
    # The other combined mesh contains 15 three-panel directional boards and
    # 8 small pedestrian-priority signs. Preserve every crossing and its post,
    # and put route boards only at the gate and freight approach intersections.
    from campus_mesh import stand as crossing
    from campus_entry import way
    with surface('Wayfinding / crossings',7300):
        for side in (-1,1):
            for x,y,yaw in ((1874.,1563.,90.),(1893.,-1962.,90.),(2931.,904.,-90.),(2984.,-2345.,-90.)):
                crossing('Cross',x*side,y,165.,80.,41.,yaw,'rail',1)
                hit(x*side,y,82.5,14.,14.,165.,yaw,trace=3)
    for x,y,signs in [(1014.,3927.,[('A1','Front'),('D2','Right'),('R1','Right')]),
                      (-1956.,-1854.,[('B1','Left'),('B2','Left'),('E1','Front')])]:
        with surface(f'Wayfinding / split {x:.0f}',7100):
            way(x,y,90.,signs)
            hit(x,y,142.5,14.,14.,285.,90.,trace=3)
    from field_landscape import terrain
    terrain(False)
    from field_coast import industrial_neighbours
    industrial_neighbours(False)
    address('Gate',-738,6837,1,-90,'G1   정문 · 방문자 통로')
    address('Depart',-706,4560,1,1,'G1   출장 차량 승차장')
    address('A1',-1683,1103,.6,0,'A1   자동차 부품 · 프레스동 서문')
    address('Office',3276,1100,0,0,'C1   본관 로비')
    address('Depot',4000,-2353,0,-90,'D2   물류센터 출하실')
    address('Robots',-3293,1101,0,179,'B1   자동 조립동')
    entry('A1',[-941,1100,0],[-1090,-1885,1090,1720],'프레스동 동문이나 서문에서 E로 문을 여세요.',0)
    world.d['legend']=[['A1','자동차 부품 · 표면처리'],['B2','산업기계 · 수출 포장'],['F1','자원 재활용'],['F2','곡물 가공 · 부속 축사'],['F3','화학소재'],['G1','정문 · 출장 승차장']]
    world.d['tour']=['Gate','A1','B2','F1','F2','F3','Robots','Depot']
    viewpoint('Campus',(-17377,25470,13548),(0,-3360,565),69)
    viewpoint('West',(-11915,7347,3308),(-12900,-2985,499),68)
    viewpoint('East',(14245,6654,3700),(11150,-4707,422),68)
    viewpoint('A1Gate',(-2393,1546,254),(-1190,1049,151),62)
    viewpoint('Plaza',(-772,7120,214),(-500,4109,323),79)
    viewpoint('G1Shuttle',(-1765,4044,235),(-1208,4610,109),61)
    viewpoint('G1Map',(-1339,5292,168),(-1208,4914,113),72)
    viewpoint('G1Bay',(-1083,4649,1530),(-1173,4610,0),62)
    with surface('G1 · partner transport',4500):
        post_sign('협력사 셔틀\n해진조선  /  출장 승차장',-954,4526,217,88,33,'cobalt',181)
        marking('출장 차량',-729,4588,1.8,155,56,-90,'navy')
        # The vehicle sits in its own bay on the paved island, clear of the pedestrian strip.
        vehicle('CarMarine',-1208,4594,-90,1.075,1.)
        rim(-1208,4594,292,565,'chalk',.87,7.)
        person('협력사 셔틀 담당',-935,4350,0,69,'Clerk',0,1)
        chart('round',-738,4560,261,261,0,'','teal')
def additions():
    # Height-matched slabs meet the pre-existing main road rather than covering its lines.
    with surface('G · west, east and rear aprons',casts=False,ao=False):
        for x,y,w,d in [(-13625,-522,9250,15494),(13625,-522,9250,15494),(0,-11064,36500,5650)]:
            B('concreteDeck',x,y,-13.35,w,d,26,0,1508)
            hit(x,y,-11.,w,d,21.3)
        for sign in [-1,1]:
            tarmac((sign*8140,3460),(sign*17440,3460),721,.14)
            tarmac((sign*17305,3425),(sign*17305,-13060),676,.1)
            tarmac((sign*9040,-4026),(sign*17296,-4026),644,.12)
            zebra(sign*12770,3460,90)
            zebra(sign*12666,-4026,90,634)
            strip((sign*8250,2649),(sign*16633,2649),177,.532)
            strip((sign*8240,-3470),(sign*16644,-3470),163,.536)
            strip((sign*9260,2780),(sign*9260,-12970),140,.496)
            stripe=sign*12770
            strip((stripe,2686),(stripe,1810),159,.731)
            strip((sign*12660,-4380),(sign*12660,-5332),167,.58)
            strip((sign*16614,2703),(sign*16614,-12471),154,.557)
            zebra(sign*9256,-4026,90,663)
            for yy in [1392,-1920,-5801,-7536,-11304]:
                arrow(sign*9260,yy,-90,.85,'chalk',.94)
        tarmac((-17360,-13034),(17360,-13034),650,.12)
        strip((-16595,-12488),(16571,-12488),144,.63)
        tarmac((-9160,-8720),(9190,-8720),635,.09)
        strip((-9364,-9200),(9364,-9200),133,.58)
        for xx in [-7624,-1470,1684,7470]:
            zebra(xx,-8714,90,610)
        for xx in [-4628,0,4630]:
            arrow(xx,-8738,0,.98,'chalk',.97)
        for yy in [3040,-3692,-4412,-12688]:
            x0,x1=(-16770,16770) if yy<-9400 else (9440,16523)
            for s in ([-1,1] if x0>0 else [1]):
                surface_xy('street',s*(x0+x1)*.5,yy,.425,x1-x0,6.)
        # The slab seam just behind the original buildings is fully traversable.
        hit(0,-8225,-19.,18225,200,35.)
    with surface('G · perimeter and transit'):
        fence((-18200,7240),(-18200,-13900))
        fence((18200,7240),(18200,-13900))
        fence((-18200,-13900),(18200,-13900))
        for s in [-1,1]:
            fence((9030*s,7240),(18200*s,7240))
            for yy in [2474,-3391,-6492,-9883]:
                streetlight(s*16920,yy,0 if s<0 else 180)
            for yy in [2596,-4294,-8720]:
                streetlight(s*9660,yy,-27 if s<0 else 140)
        for xx in range(-16700,17000,3420):streetlight(xx,-13466,90)
        for s in [-1,1]:
            green(17886*s,-3184,373,17750,23,61+s)
            green(13047*s,6775,7564,669,13,s+67)
            green(14228*s,4136,4188,292,7,s+808)
            green(6686*s,-13581,12548,305,15,3*s+4)
            green(7904*s,-10040,1698,344,4,15+s)
    with surface('G · visitor logistics',8900):
        for s in [-1,1]:
            post_sign(('B2   산업기계    ↑\nF1   재활용  ·  도장동' if s<0 else 'F3   화학소재    ↑\nF2   곡물 가공  ·  부속 농장'),s*9868,2960,394,124,90,'navy',263)
            for j,truck in enumerate(['TruckLine','TruckWing','SupplyVan']):
                x=s*(9935+662*j)
                vehicle(truck,x,5469,-90.,.99)
                rim(x,5469,571,1415,'chalk',.46,9)
                chart('machine',x,5469,382,1090,0)
            for j,k in enumerate(['CarMarine','CarCloud','CarGraphite','CarSilver','CarGarnet','CarQuartz','CarCloud','CarSilver','CarGraphite']):
                x=s*(12470+j*444)
                vehicle(k,x,5628,83 if j%2 else -90.,.984+(.05 if j%3 else 0.))
                rim(x,5628,356,616,'chalk',.48,6.)
                B('dark',x,5927,6,154,18,12)
        for s in [-1,1]:
            vehicle('SupplyVan',s*7025,-11040,-7 if s>0 else 173,.98)
            for t in range(2):rack(s*7277,-11623+t*303,0,4,2,251,131,133,0,'rail',True)
    with surface('G · far estate',casts=False,ao=False):
        # A service road separates these factories from the neighbouring
        # fixed sheds. Nothing outside the fence becomes a quest destination.
        flat('slab',-27320,-23008,27320,16480,-21.)
        for s in (-1,1):
            B('roadDeck',s*19677.,-3907.,-17.,964.,24358.,5.)
            B('slab',s*18995.,-3907.,-11.,371.,24267.,7.)
            for d in np.arange(-14922.,8171.,671.):
                B('light',s*19677.,d,-13.,10.,263.,2.)
            for y in np.arange(-13082.,6418.,2864.):
                placed('CampusLight',s*18811.,y,-19.,180. if s<0 else 0.,1.,16540)
            for i in [-6,-5,-4,-3,-2,1,2,3,4]:
                placed(('CarMarine','CarCloud','CarQuartz','CarSilver')[i%4],s*20791.,i*2195.,-11.,-90,1.,14126)
            for y in np.arange(-12634.,6791.,733.):
                placed('TreeElm',s*18523.,y,-15.,44.+y*.033,.71+(y%7)*.027,10624)
        B('roadDeck',0.,-15668.,-18.,38113.,885.,4.)
        for x in np.arange(-18900.,18900.,714.):B('light',x,-15668.,-15.,238.,12.,1.7)
        for x in np.arange(-18311.,18321.,2029.):
            placed('CampusLight',x,-14906.,-17.,-90.,1.,17676)
            placed('TreePlane',x+413.,-14515.,-16.,x*.031,.997,9726)
            placed('TreeLime',x-351.,-14472.,-14.,x*.17,.84,10171)
def press():
    # Existing CP-02, three fully independent original Blueprint display states.
    # MT-02 is the original skinned maintenance worker. No duplicated NPC.
    q=station(1,-393,-431,0,-90,'A1   프레스 CP-02 금형 정비',speaker='강민호  정비 담당',meet=(-155,-87,0),boss=(169,31,0),standby=(-104,154,0))
    world.d['crew']=[p for p in world.d['crew'] if p['name']!=q['speaker']]
    # The press line already includes another animated worker at the opposite side.
    q['talk']=[-330,-289,0];q['report']=[-253,-592,0]
    viewpoint('CP-02',(-217,-175,173),(-518,-380,125),68.)
    with surface('A1 · maintenance bay',2300):
        rim(-466,-382,264,361,'stripe',.64,4)
    with surface('A1 · scrap',2200,True,family(1,256)):
        for q in [-1,1]:
            with local((-574,-390+q*12,123),33*q):
                B('sheet',0,0,0,28,8,2)

def main(short=False):
    from field_auto import auto_plant
    world.begin('Main',[-18200,-13900,18200,7240],[-738,6837,0])
    existing()
    from field_flora import original_gardens,remap
    original_gardens()
    additions()
    press()
    auto_plant()
    from field_machine import metalshop
    metalshop()
    from field_recover import recovery
    recovery()
    from field_food import harvest
    harvest()
    if not short:
        from field_chemical import process
        process()
    from field_arrival import set_arrivals
    set_arrivals(world.d)
    from field_targets import assign_targets
    assign_targets(world.d)
    from field_actions import layout
    import work_core as production
    production.start()
    layout(world.d)
    from field_phone import bake as visitor_dispatch
    visitor_dispatch(world.d)
    import work_auto
    work_auto.shift()
    import work_metal
    work_metal.shift()
    import work_recycling
    work_recycling.shift()
    import work_harvest
    work_harvest.shift()
    import work_energy
    work_energy.shift()
    production.end()
    from field_pod import companion
    companion(world.d)
    from field_badge import on_site
    on_site(world.d)
    remap()
    world.end()
    draw_chart(world.d)
if __name__=='__main__':main('--sample' in sys.argv)
