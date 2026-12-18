"""Five folding hatch covers and four paired deck cranes. X points towards bow."""
from field_house import *
import math
def cylinder(x,y,z,yaw):
    with local((x,y,z),yaw):
        tube('deckOchre',(0.,0.,0.),(71.,0.,111.),13.,11)
        tube('nickel',(69.,0.,108.),(113.,0.,179.),8.,10)
        for xx,zz in ((0.,0.),(113.,179.)):
            Y('darkSteel',xx,0.,zz,51.,17.,13)
            Y('slat',xx,0.,zz,63.,9.,11)
            B('merlot',xx,0.,zz-17.,41.,37.,41.)
def hatch(x,index):
    with local((x,0.,0.)):
        B('washDeck',0.,0.,97.,1576.,1876.,194.)
        B('merlot',0.,0.,18.,1596.,1894.,34.)
        B('oxide',0.,0.,194.,1611.,1929.,19.)
        B('wire',0.,0.,211.,1619.,1934.,17.)
        B('oxide',0.,0.,225.,1645.,1975.,22.)
        for j in range(4):
            xx=(j-1.5)*411.
            B('washDeck',xx,0.,250.,406.,1974.,37.,6.)
            B(tint('oxide',.85+.057*((index+j)%4)),xx,0.,270.,403.,1967.,13.)
            for side in (-1,1):
                B('auburn',xx+side*191.,0.,278.,9.,1947.,5.)
                B('merlot',xx,side*971.,279.,397.,17.,7.)
                for v in np.linspace(-145.,145.,5):
                    B('oxide',xx+v,side*987.,243.,9.,9.,34.)
        for t in (-1.,1.):
            y=t*937.
            B('slat',0.,t*983.,204.,1641.,42.,10.)
            # Alternating horizontal cleats, triangular gussets and wear pads.
            for j,u in enumerate(np.linspace(-714.,714.,9)):
                yy=t*954.
                for d in (-8.,8.):
                    side=u+d
                    pts=[(side,y,12.),(side,yy+t*44.,12.),(side,yy+t*13.,192.),(side,y,192.)]
                    face('oxide',pts[::(1 if t*d>0 else -1)])
                B('merlot',u,yy+t*24.,88.,24.,24.,155.)
                tube_leg((u,yy+t*48.,17.),(u,yy+t*11.,191.),10.,'oxide')
                B('darkSteel',u,yy+t*45.,212.,32.,34.,76.)
                Y('iron',u,yy+t*59.,211.,36.,14.,11)
                Y('slat',u,yy+t*78.,211.,8.,8.,9)
                X('rail',u+3.,yy+t*74.,226.,54.,4.5,7)
            for side in (-1.,1.):
                cylinder(705.*side,993.*t,63.,0. if side>0 else 180.)
                for v in (-779.,-615.,615.,779.):
                    Y('merlot',407.*side,v,277.,135.,13.,8)
                    Y('darkSteel',407.*side,v,277.,162.,8.,8)
                for u in (352.,695.):
                    Y('keelSteel',u*side,992.*t,226.,37.,19.,10)
                    Y('iron',u*side,1014.*t,226.,13.,12.,9)
            # Deck stencilling follows the conventional bow-to-stern order.
            poster('NO. '+str(index),-269.,t*948.,118.,127.,57.,90.*t,'ice',t=1.5)
            for y0 in (1093.,1245.):
                surface_xy('chalk',0.,t*y0,1.06,2097.,6.)
            surface_xy('deckGreen',0.,1168.*t,.88,2097.,142.)
            # Drain line runs into its sump, not through the access lane.
            X('darkSteel',0.,t*1001.,35.,1575.,7.,8)
        marking('%02d'%index,-191.,3.,278.,241.,193.,90.,('#92382c','#f6ecd8','#f4dfaf'))
        hit(0.,0.,135.,1638.,1998.,271.,trace=2)
        chart('machine',0.,0.,1641.,1890.)
def crane_pedestal():
    Z('shipIvory',0.,0.,393.,786.,173.,23,r2=127.)
    Z('slat',0.,0.,29.,58.,191.,21,r2=184.)
    B('darkSteel',0.,0.,12.,379.,389.,23.)
    for i in range(10):
        with local((0.,0.,0.),36.*i):tube_leg((179.,0.,23.),(163.,0.,166.),19.,'cladding')
    for level,r in [(266.,158.),(497.,146.),(694.,133.)]:
        Z('cladding',0.,0.,level,12.,r+5.,22,cap=False)
    # Service ladder with a safety hoop and deck transfer platform.
    for xx in (-32.,32.):
        tube('cladding',(xx,-186.,23.),(xx,-156.,785.),3.1,7)
        for z in [168.,339.,483.,659.]:B('rail',xx,-154.+z*.034,z,7.,73.,8.)
    for z in range(45,781,31):X('shipIvory',0.,-186.+.0394*z,z,69.,2.9,6)
    for z in [259.,396.,528.,681.]:arc('shipIvory',(0.,-191.+.0394*z,z),51.,3.,2,11,5,177.,364.)
    for dx in [-37.,0.,37.]:tube('shipIvory',(dx,-225.+abs(dx)*.27,259.),(dx,-209.+abs(dx)*.27,715.),2.,5)
    Z('rail',0.,0.,758.,51.,189.,22)
    Z('iron',0.,0.,794.,32.,163.,22)
    Z('deckOchre',0.,0.,822.,37.,169.,22)
    Z('darkSteel',0.,0.,842.,17.,152.,22)
    B('slat',-33.,0.,716.,428.,612.,11.)
    for s in (-1.,1.):ship_rail((-244.,s*308.),(181.,s*308.),719.,96.)
    ship_rail((-245.,-309.),(-245.,308.),719.,96.)
    hit(0.,0.,394.,381.,437.,788.,trace=2)
def boom_bar(a,b,s):
    # The flanges taper independently of the web. Four side plates
    # and their cap strips are joined by short diaphragms at intervals.
    def p(u,side,top):
        x,y,z=a*(1.-u)+b*u
        return (x,y+side*(33.-15.*u),z+top*(66.-34.*u))
    for q in (-1,1):
        face('shipIvory',[p(0,-1,q),p(1,-1,q),p(1,1,q),p(0,1,q)][::q])
        face('shipIvory',[p(0,q,-1),p(0,q,1),p(1,q,1),p(1,q,-1)][::q])
        for t in (-1,1):tube_leg(p(0,q,t),p(1,q,t),9.,'cladding')
    for u in [0.,.231,.487,.738,1.]:
        tube_leg(p(u,-1,-1),p(u,-1,1),12.,'cladding')
        tube_leg(p(u,1,-1),p(u,1,1),12.,'cladding')
    tube('deckOchre',p(.14,s,1.),p(.887,s,1.),3.4,7)
def gear(x,index):
    # The paired booms cross the same hold on separate port and starboard
    # tracks. Each head is restrained at the adjacent pedestal.
    yaw=12.4 if not index%2 else 192.4
    with local((x,0.,0.),yaw):
        crane_pedestal()
        B('shipIvory',-52.,0.,1001.,423.,367.,302.,22.)
        with local((-115.,0.,1378.),-6.,1):
            B('shipIvory',0.,0.,0.,354.,356.,788.,24.)
            B('cladding',0.,0.,307.,371.,374.,71.)
        B('shipIvory',-157.,0.,1742.,315.,387.,102.,15.)
        Y('rail',-142.,0.,1743.,469.,57.,15)
        for s in (-1.,1.):
            B('slat',-166.,s*181.,1337.,196.,17.,279.,8.)
            for j in range(12):B('darkSteel',-172.,s*194.,1227.+j*21.,173.,7.,11.)
            B('cladding',-37.,s*206.,933.,628.,82.,19.)
            X('darkSteel',-28.,s*222.,1164.,433.,9.,9)
            for h in [1249.,1677.]:B('slat',-175.,s*181.,h,328.,26.,17.)
            poster('HJ  •  30T',-182.,s*206.,1593.,239.,61.,s*90.,'navy',t=2.4)
            Y('rail',143.,s*153.,942.,119.,66.,14)
            Y('slat',143.,s*209.,942.,28.,53.,12)
            for j in (-1.,1.):
                y=s*111.+j*23.
                Y('iron',-142.,y,1743.,17.,69.,13)
                Y('slat',-142.,y+10.*j,1743.,8.,64.,13,cap=False)
            a=np.array([148.,s*146.,945.]);b=np.array([2121.,s*73.,1452.])
            boom_bar(a,b,s)
            for j in (0.,1.):
                tube('wire',(-142.+j*37.,s*(115.+j*42.),1791.-j*14.),(2121.-j*41.,s*(61.+j*34.),1492.-j*18.),4.,6)
        for u in (0.,.233,.482,.74,.984):
            p=(a*(1.-u)+b*u)
            B('shipIvory',p[0],0.,p[2],68.,2.*abs(p[1]),64.)
        # Glazed cabin attached to its mounting bracket.
        with local((93.,-248.,1260.)):
            B('cladding',0.,42.,-123.,259.,211.,31.)
            B('shipIvory',0.,0.,-63.,232.,179.,126.,8.)
            B('bridgeBlue',11.,0.,70.,245.,176.,152.,6.)
            B('shipIvory',12.,0.,158.,278.,229.,29.,7.)
            for dx in (-111.,-23.,128.):
                for q in (-1,1):B('shipIvory',dx,89.*q,76.,11.,11.,163.)
            for dy in (-48.,32.):B('cladding',133.,dy,68.,10.,5.,159.)
            tube_leg((61.,-79.,-121.),(-127.,117.,-342.),23.,'rail')
        for k in (-95.,0.,95.):
            Y('darkSteel',2121.,k,1452.,53.,59.,15)
            Y('deckOchre',2121.,k+26.,1452.,9.,48.,14)
        # Double fall at the luffing head. A closed transport strop lands
        # on the padeye rather than passing through a cover.
        for side in (-1.,1.):
            tube('wire',(2161.,side*49.,1466.),(2074.,side*28.,773.),4.6,7)
        Y('iron',2074.,0.,793.,78.,46.,12)
        for s in (-1.,1.):B('deckOchre',2074.,39.*s,772.,79.,16.,121.,7.)
        Z('darkSteel',2074.,0.,697.,79.,23.,10)
        arc('darkSteel',(2074.,0.,632.),49.,12.,1,13,7,0.,296.)
        ring('rail',(2074.,0.,565.),20.,36.,15.,0,13)
        tube('wire',(2074.,0.,566.),(2074.,0.,113.),5.,7)
        B('deckOchre',2074.,0.,69.,73.,82.,137.,8.)
def holds():
    with local((0.,0.,DECK)):
        for i,x in enumerate([4670.,6770.,8870.,10970.,13070.]):
            with surface('Horizon · hatch no. '+str(5-i)):
                hatch(x,5-i)
        for i in range(4):
            with surface('Horizon · cargo gear '+str(4-i)):
                gear(5720.+2100.*i,i)
        for x in (5491.,7982.,10289.,11991.,13808.):
            for y in (-1168.,1168.):arrow(x,y,0.,.84,'chalk',1.39)
        for s in (-1,1):
            y=s*1037.
            m='oxide' if s<0 else 'shipIvory'
            # Leave a working bay between the bottle room and the first
            # saddle on the quay side. Neither rail crosses the fan pickup.
            start=3970. if s>0 else 3595.
            end=14067.
            mid=(start+end)*.5
            X(m,mid,y,51.,end-start,11.,16)
            X('slat',mid,y,23.,end-start,7.,14)
            hit(mid,y,33.5,end-start+23.,43.,67.,trace=3)
            for a,sign in ((start,1.),(end,-1.)):
                # Blanked ends and raised flanges at the pipe supports.
                X('darkSteel',a,y,51.,7.2,15.9,20)
                X('zinc',a-4.5*sign,y,51.,2.4,13.,16)
                X('zinc',a,y,23.,8.,9.,16)
                for j in range(8):
                    t=j*math.pi/4.
                    X('iron',a-4.1*sign,y+13.7*math.cos(t),51.+13.7*math.sin(t),3.26,1.39,6)
            for x in range(int(start)+20,14061,370):
                X('darkSteel',x,y,51.,12.,16.,10)
                B('iron',x,y,23.,11.,43.,47.)
            for x in [4091.,8157.,12472.]:
                Z('stemRed',x,y,93.,121.,12.,11)
                Y('stemRed',x,y+s*27.,107.,53.,10.,9)
                Y('brass',x,y+s*49.,107.,11.,13.,9)
                wheel_valve(x,y,165.,16.,90.*s,'red')
                hit(x,y+s*17.,91.,38.,76.,182.,trace=3)
