"""Automotive stamping input, die shop, finishing and paint-abatement annex."""
from field_arch import *
import field_strip as stripline
def coil(x,y,z=0,r=94,b=155,axle=1,tilt=0):
    with local((x,y,z),tilt,1):
        stripline.wound(r,b,axle)
def coil_lot():
    with local((-4022,-10220,0)):
        with surface('C18 · supply line',5100):
            stripline.floor_track()
        with surface('C18 · carrier',5100):
            stripline.shuttle()
        with surface('C18 · feeder',5100):
            stripline.reel_drive()
            rim(0,-137,719,846,'stripe',.61,8)
            for j in [-1,1]:
                crash((j*394,-548),(j*394,242))
            from field_hardware import enclosure
            enclosure(249,-184,125,78,115,'ice',90,'COIL 02',display=False)
            B('iron',249,-196,36,16,19,73)
            stripline.hold_down(249,-196,0.,58,39,4.82,'iron',2.1,False,True)
            for dx in (-21.3,5.73,21.45):
                stripline.bend('rubber',[(249-dx,-194,63.),(249-dx,-194,47.),(249.-dx*.24,-207,39.),(249.-dx*.24,-204.,4.)],1.51,9.,8,5)
            hit(249,-195,92,79,28,184,trace=3)
        with surface('C18 · sag',5280,True,family(18,0,1)):
            coil(18.,0,184,92,176,1,7.)
            for s in (-1,1):
                with local((s*81,0,87 if s>0 else 108),15 if s>0 else -31,1):
                    stripline.saddle()
        for bad in (False,True):
            with surface('C18 · display '+('warn' if bad else 'clear'),2400,True,family(18,0 if bad else 1,1 if bad else 0)):
                stripline.legend('받침 기울어짐' if bad else '지지 확인',249.,-181.58,141.,53.52,30.68,90,'red' if bad else 'black','UR-02     /     COIL CAR',.045)
        hit(0,0,168,247,198,203,trace=2)
        chart('machine',0,-46,689,794)
        with surface('C18 · slitting stock',4680):
            for j in range(3):
                with local((-1103,-1208+j*379,0)):
                    for s in [-1,1]:B('wood',s*73,0,15,85,255,30)
                    B('stripe',0,0,4,299,294,8)
                    with local((0,0,131)):
                        stripline.wound(105.,218.,1,False)
                    for yy in (-96.,96.):
                        for sign in (-1,1):
                            with local((sign*67,yy,33.),sign*24.,1):B('wood2',0.,0.,0.,38.,45.,31.,1.3)
                    stripline.legend('GA-440    /    1.2t',-4.,109.55,196.,45.,15.5,90,'paper','SF    원자재    |    LOT 23-4',.08)
                    hit(0,0,117,269,249,234)
        station(18,0,421,boss=(596.,92.,0.),zone='A1   원소재동 코일카')
        viewpoint('Reel',(-546,913,342),(0,-45,154),64.)
def folding():
    # The two job carts are side-by-side. The viewing aisle is south of
    # them. All props below share their positions with film_auto.repair.
    with local((-1180,-10374,0)):
        from field_fixtures import leaf,stile_details,welding_cart
        with surface('C07 · door service',5190):
            # Green folded sheet cladding surrounds the actual black door opening.
            for x,w in [(-827,378),(496,856)]:
                B('foundry',x,-322,255,w,13,510)
                hit(x,-322,250,w,14,500,trace=2)
                for u in np.arange(x-w*.5+7,x+w*.5,13.6):
                    B('rail',u,-314,250,3.4,5,501)
            B('foundry',-287,-320,407,710,14,206)
            B('rail',-286,-303,310,751,44,17)
            for u in np.arange(-627,67,13.6):B('rail',u,-311,413,3.,5,193)
            for x in [-636,57]:
                B('dark',x,-297,149,15,57,303)
                B('alu',x,-266,148,3,4,284)
            for h in [1.8,296.]:
                B('shadow',-289,-284,h,687,21,6)
                for y in [-7.,6.]:B('nickel',-289,-284+y,h,684,1.6,7)
            for col in range(9):
                x=-586+col*75.6
                # Alternating hinge axes meet at the vertical sight line.
                with local((x,-284,0),-6*(-1)**col):
                    leaf(col)
            stile_details()
            hit(-286,-285,150,695,29,301,trace=2)
            for xx in [-591,604]:
                Z('rail',xx,71,3.5,7,17)
                Z('saffron',xx,71,48,88,6.5)
                Z('dark',xx,71,69,15,6.64)
                hit(xx,71,45,17,17,90,trace=3)
            # Mobile steel fixture table, clamp slots and perforated apron.
            B('iron',12,-111,90,166,97,8,1.1)
            B('nickel',12,-111,94.4,166.7,97.5,1.5,.45)
            for dx in np.arange(-60,89,10):
                for dy in np.arange(-150,-62,10):
                    Z('dark',dx,dy,95.19,.12,1.23,8)
                Y('wire',dx,-62.51,90,.29,1.,8)
            for x in [-55,79]:
                for y in [-147,-75]:
                    e=math.copysign(1,x)
                    tube_leg((x,y,85),(x+10*e,y,5),6.1,'stemRed')
                    B('dark',x+10*e,y,3.,13,13,6,1.)
                    Y('zinc',x,y+3.2,81,1.8,1.81,6)
                B('rail',x+e*5,-111,34,4,75,4)
            B('rail',12,-110,34,151,4,4)
            hit(12,-111,49,162,94,98,trace=2)
            # The arc moves along the near edge of this angle bracket, not in air.
            for x in [-42,8]:
                B('iron',x,-92,97.,34,38,3.7,.43)
                B('steel',x,-89,105.8,33,3,14,.51)
                for dx in [-13,13]:Y('wire',x+dx,-87.43,107,.28,2.,9)
            for x in [-37,24]:
                Z('tool',x,-120,103.,20,2.1,12)
                B('skyblue',x,-111,110.5,5,21,4,1.)
                Z('nickel',x,-104,108,18,1.6,10)
                Z('iron',x,-104,100,2.,3.25,10)
                X('chrome',x,-104,117,17,1.,9)
            # Portable wire feed and earth return, on a separate wheeled shelf.
            welding_cart()
            # The hinged flammable-liquid store is fitted by the interactions pass.
            rim(-59,-62,1811,659,'stripe',.63,7)
            chart('machine',-26,-77,1800,525)
        with surface('C07 · wiping cart',3570):
            for x in [-254.,-180.]:
                for y in [-105.,-57.]:
                    Y('rubber',x,y,5.6,3.5,5.6,12)
                    Y('zinc',x,y,5.6,4.1,2.6,10)
                    B('iron',x,y,11,3,6,7)
                    Z('steel',x,y,50,75,1.78,10)
            for z in (15.,49.,86.):
                B('steel',-217,-81,z,84,58,3.5,.81)
                for dx in [-40.9,40.9]:B('alu',-217+dx,-81,z+1.67,1.9,56,3.71,.32)
                for y in [-109,-53]:B('alu',-217,y,z+1.79,82,1.8,3.69,.41)
            hit(-217,-81,45,84,57,90,trace=2)
            for x in [-241,-204]:
                B('skyblue',x,-78,58,33,43,14,1.4)
                B('baydark',x,-78,65,27,37,1.)
                B('paper',x,-56.3,58,22,.51,7)
            poster('보수용 자재',-217,-51,78,52,12,90,'ice',t=1.)
        # Individually movable solvent cans and cloth are placed on these shelves.
        with surface('C07 · work separation',3650,True,family(7,1)):
            delim(-408,96,0,266,103,'세척 구역  ·  작업 중지','orange')
            poster('격리 보관',-805,-69,90,74,18,90,'navy')
        # The retractable partition and endpoint collision live in actions_auto.py.
        station(7,-18,402,zone='A1   조립동 폴딩도어 보수')
        viewpoint('Repair',(215,606,260),(-175,-153,134),65.)
def carbon():
    from field_carbon import courtyard
    courtyard()

def paintline():
    from field_finishline import line
    line()
    with surface('A1a · paint store',5590):
        for x in [-5286,-250,1233]:streetlight(x,-9584,61)
        rack(-161,-11731,0,4,3,252,131,129,0,'bay',True)
        rack(-167,-11440,0,4,2,252,131,129,0,'rail',True)
        for xx in [-5340,800]:crash((xx,-11720),(xx,-10948))
def auto_plant():
    # One shared finishing annex north of A1. Three real work areas share the gallery.
    shed('A1A','소재 · 조립 보수',-2313,-10675,6555,3050,843,'skyblue','cobalt',
         front=[(-1709,665,421,'코일 공급'),(827,165,246,'조립 보수')],right=[(0,563,368,'배기처리')],ridge=99)
    with surface('A1A · walkways',8720):
        strip((-5410,-9448),(5258,-9448),158,.77)
        strip((-4024,-9448),(-4024,-8992),144,.78)
        strip((-1487,-9452),(-1487,-9025),148,.81)
        for x in [-4012,-1464,3557]:arrow(x,-9412,-90,.71,'chalk',1.09)
        chart('ground',3315,-10664,4162,3018,0,'','pad')
        pin('배기처리',3541,-11371,'teal',0)
        post_sign('A1   도장 배기처리',4762,-9549,236,45,90,'kelp',205)
        crash((1802,-12113),(5039,-12113))
        crash((5251,-12090),(5251,-9774))
        crash((1603,-12083),(1603,-9816))
        B('concreteDeck',3360,-10721,-2.,3991,2680,4.2)
    coil_lot()
    folding()
    carbon()
    paintline()
    for i,x in [(18,-4021),(7,-1486),(23,3520)]:
        route(i,(-1570,1100,0),(-1661,-3782,0),(-3042,-4677,0),(-3062,-8476,0),(x,-8856,0),(x,-9294,0))
    viewpoint('Finishing',(-6073,-7053,954),(-995,-10590,376),66.)
