"""A civil general-cargo hull and a geared coal carrier at a fit-out berth.
Vessel axes are stern to bow along +x, centreline y=0. All deck coordinates in cm."""
from field_cargo import *
def bottle_room():
    with local((2916,224,DECK)):
        with surface('S24 · suppression room'):
            # External operation station faces the quay. The door is on the far end of the gallery.
            solid('pvcWhite',0,-527,204,1216,27,408)
            for s in [-1,1]:solid('ice',s*602,0,204,29,1081,408)
            B('pvcWhite',0,0,416,1290,1151,37)
            B('slat',0,0,445,1310,1186,19)
            for yy in [-410,-186,81]:
                B('rail',0,yy,369,1192,41,31)
                B('day',0,yy,347,467,31,21)
            # A framed glazed demonstration window. The live contact points are entirely outside.
            for x,w in [(-547,107),(78,109),(532,147)]:
                solid('pvcWhite',x,527,204,w,26,411)
            solid('chalk',-236,527,34,528,24,69)
            solid('pvcWhite',-236,527,347,529,24,123)
            B('rail',-238,527,66,534,43,13)
            B('rail',-238,527,288,534,39,12)
            B('clear_',-238,526,179,5.6+520,4,213)
            hit(-237,526,181,516,16,217,trace=2)
            for xx in [-492,-253,11]:B('rail',xx,529,178,13,32,221)
            B('slat',294,526,357,329,32,112)
            # Inner opening 165 cm and a real sliding personnel door.
            for s in [-1,1]:solid('ice',295+124*s,527,147,82,26,294)
            solid('pvcWhite',295,527,278,170,25,64)
            door(None,'CO₂실 · 담당자 출입문',295,561,90)
            poster('CO₂  ROOM',287,559,331,167,38,90,'red')
            poster('고정식 이산화탄소 소화설비',-231,553,354,317,45,90,'navy')
            poster('밀폐공간\n관계자 외 출입 금지',101,558,174,155,107,90,'red')
            B('rail',-547,571,141,86,61,215)
            inspect_box(-546,607,179,79,104,'slat',90,'CO₂')
            B('pvcWhite',-548,607,92,77,19,61)
            for xx in [-563,-531]:
                Y('red',xx,619,91,13,9,13)
            for x in [-407,407]:Z('alu',x,-277,525,143,62,16)
            chart('machine',0,0,1208,1041)
        with surface('S24 · bottle rows',3550):
            for row,y in enumerate([312,-322,312]):
                # Split the front bank at the inspection aisle so a visitor
                # at the observation window can see the person at the back.
                for j in range((5,15,5)[row]):
                    x=(-488, -504, -44)[row]+j*(52 if row!=1 else 67)
                    Z('iron',x,y,11,22,23,26)
                    Z('stemRed' if j%4 else 'red',x,y,98,161,20.5,32)
                    Z('oxide',x,y,182,10,20.5,32,r2=17)
                    Z('oxide',x,y,190,6,17,32,r2=12)
                    Z('oxide',x,y,196,6,12,32,r2=7.1)
                    Z('brass',x,y,209,24,7,9)
                    Z('chalk',x,y,159,12,21.,32,cap=False)
                    X('nickel',x+6,y,212,24,5,8)
                    cord('wire',[(x+13,y,213),(x+23,y-5,246),(x-17,y-21,240),(x-12,y-25,257)],2.8,7,7)
                    B('paper',x,y+20,112,21,3,28)
                    B('iron',x,y+22,116,14,2,5)
                length=267 if row!=1 else 1065
                middle=[-385,-12,60][row]
                X('stemRed',middle,y-25,259,length,13,12)
                for zz in [53,131]:B('rail',middle,y+29,zz,length,7,9)
                for e in [-1,1]:
                    B('iron',middle+e*length*.5,y+28,122,9,10,244)
                hit(middle,y,122,length+19,102,247,trace=2)
            for z in [288,318]:
                duct(521,0,z,1,956,13,'stemRed')
                X('stemRed',250,285,z,526,13,12)
            Z('red',509,284,195,297,15,13)
            wheel_valve(489,328,184,23)
            inspect_box(-556,12,153,129,177,'pvcWhite',0,'MANIFOLD')
            for x in [-391,74,362]:
                bezel(x,-269,266,9.4,90,62,'supply',78.)
                Y('red',x,-322,264,48.,4.74,14)
                Y('zinc',x,-289,266,6.,4.2,6)
            poster('CO₂   /   01 – 05',-385,350,56,222,31,90,'red')
            poster('CO₂   /   06 – 10',60,350,56,222,31,90,'red')
            for x in [-108,122]:lantern(x,-489,290,'orangeGlow')
            rim(217,-23,414,438,'stripe',1.3,9.)
        with surface('S24 · local hold',3970,True,family(24,256)):
            # The game never makes entry a solution. Even completed checks do not confer a permit.
            delim(294,599,0,327,116,'정비 중    출입 금지','red')
            hit(292,548,148,202,72,295,trace=2)
            cone(511,611,23,77)
        with surface('S24 · pressure pin',3160,True,family(24,4096)):
            # Mark the individual inspection points visible beyond the
            # glazing. The console never opens or awards an entry permit.
            for row,y in enumerate([312,-322,312]):
                for j in range((5,15,5)[row]):
                    x=(-488,-504,-44)[row]+j*(52 if row!=1 else 67)
                    B('lemon',x+9.,y+4.,212.,21.,9.,6.)
                    ring('nickel',(x+17,y+6,212.),3.8,5.,2.2,1,9)
        with surface('S24 · station pin',3160,True,family(24,4096,256)):
            from field_items import build as make_item
            with local((-567.,632.,104.)):make_item('pin')
        with surface('S24 · specialist lock',3160,True,family(24,1)):
            # The actual tag stays attached to the external switch in S24.
            poster('기동 금지',-551,633,226,93,31,90,'red')
        blower(24,2,479,736,0,0,(-94,-223,154))
        with surface('S24 · guard record',3140,True,family(24,4)):
            B('lemon',-433,656,132,31,22,53,2)
            poster('평가 기록',-433,673,132,31,21,90,'info',t=.6)
            poster('감시인 확인',-551,625,63,81,19,90,'kelp')
        station(24,-183,753,0,zone='해진조선   /   석탄 운반선 CO₂ 용기실 외부',standby=(-791,182,0))
        viewpoint('CO2',(-687,1358,231),(-151,411,138),69.)
        viewpoint('BottleRoom',(422,132,176),(-198,272,143),78.)
        viewpoint('CO2Panel',(-729,844,180),(-537,399,154),66.)
def gangway():
    # Continuous collision ramp. Rise uses Z of the same endpoints as both handrails.
    x,y=-693.,-7801.
    to=(1272.,-9377.)
    dx=to[0]-x;dy=to[1]-y
    d=math.hypot(dx,dy);yaw=math.degrees(math.atan2(dy,dx));pitch=math.degrees(math.atan2(DECK,d))
    length=math.hypot(d,DECK)
    with surface('Y · accommodation ladder'):
        with local((x,y,0),yaw):
            with local((0.,0.,0.),-pitch,1):
                B('alu',length/2,0,-13.,length+13,189,27)
                for i in range(50):
                    xx=(i+.5)*length/50.
                    B('slat',xx,0,1.,length/50.-2.3,177,4.)
                    B('stripe',xx-23,0,3.1,4.,167,2.)
                for s in [-1,1]:
                    B('stripe',length/2,s*93,-5,length+19,11.,55.)
                    B('darkSteel',length/2,s*99,0,length,4,26.)
                    for j in range(11):
                        u=j*length/10.
                        B('pvcWhite',u,s*91.5,60,6,6,120)
                    for h in [70,117]:B('pvcWhite',length/2,s*91.5,h,length,6,6)
            hit(d/2,0,DECK/2-14.,length+29,187,31.,pitch=pitch)
            for s in [-1,1]:hit(d/2,94*s,DECK/2+60.,length,11,140,pitch=pitch,trace=3)
            for s in [-1,1]:
                B('saffron',-108,131*s,74,14,14,148)
                for z in [30,95]:B('shadow',-108,131*s,z,15,15,22)
                hit(-108,131*s,77,12,12,154,trace=3)
            poster('승선 통로\nHJ 268',-101,-178,196,183,101,180,'teal')
            B('rail',-98,-174,93,7,7,187)
            chart('road',d/2,0,d,204,0,'','teal')
            strip((-319,0),(0,0),144,1.21)
            world.d['paths'].append([(x,y),to,174])
            with local((d+128,0,DECK+1)):
                solid('alu',0,0,-11.,351,183,22)
                for s in [-1,1]:
                    rail((-16,95*s),(133,95*s),109,'pvcWhite',0)
                for px in [-57,0,57,114]:surface_xy('stripe',px,0,.7,11,160)
        for s in [-1,1]:
            B('ice',1521+76*s,-9569,598,38,54,127)
        # Two short filler rails protect the gap between vessel and the actual ladder.
        rail((956,-9474),(1056,-9339),119,'pvcWhite',DECK)
        rail((1508,-9402),(1604,-9402),119,'pvcWhite',DECK)
        poster('방문자 확인    /    의장 1안벽',-1633,-8079,227,292,61,90,'cobalt',t=11)
        for j in [-1,1]:B('rail',-1633+111*j,-8086,112,10,10,224)
    address('Ladder',-992,-7559,1.,yaw,'의장 안벽   /   석탄 운반선 승선구')
    address('Vessel',1823,-9824,DECK,4.,'석탄 운반선  /  갑판')
    route(24,(886,11901,0),(886,6026,0),(878,-3481,0),(216,-6982,0),(-782,-7717,0),(416,-8704,325),(1631,-9664,DECK))
    viewpoint('Gangway',(-1329,-7138,227),(1406,-9571,668),71.)
    viewpoint('OnDeck',(1719,-9511,845),(5587,-9633,887),80.)
    viewpoint('Carrier',(19628,-1078,5201),(6844,-10834,829),71.)
    viewpoint('Forecastle',(19019,-10513,1791),(12304,-10855,1035),66.)
def ship():
    with local((0,BOAT,0)):
        with surface('Horizon · hull'):hull()
        with surface('Horizon · superstructure'):deckhouses()
        with surface('Horizon · coamings'):holds()
        bottle_room()
    gangway()
