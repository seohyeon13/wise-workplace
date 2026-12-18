"""24 by 15 metre shipping bay. Coordinates are centimetres from M.BASE."""
import math
from dock_parts import *
import dock_motion as M
from dock_lift import DOOR,SPACE,pallet
RAIL=504.
WIDTH=1200.
BACK=-740.
FRONT=760.
LIGHTS=[(x,y,491.) for x in (-687.,0.,687.) for y in (-330.,338.)]


def column(x,y,h=580.):
    B('pillar',x,y,h/2,5.,24.,h)
    for s in (-1,1):
        B('gun',x,y+s*12.,26.+h/2,26.,3.,h+52.,.62)
    B('frame',x,y,8.,45.,42.,16.,.55)
    B('slate',x,y,25.,29.,30.,40.,.65)
    for s in (-1,1):
        for u in (-1,1):Z('steel',x+17.1*s,y+15.1*u,18.,5.2,2.6,6)


def structure():
    # Gabled sheeting, posts, bracing, electrical rails and suspended lamps.
    for s in (-1,1):
        x=s*1191.
        B('oyster',x,1.,304.,17.9,1482.,608.,.22,130.)
        B('slate',x-s*10.,1.,77.,4.1,1482.,154.,.26,90.)
        B('gun',x-s*13.,1.,151.,5.,1482.,6.)
        B('frame',x-s*13.,1.,16.,6.,1482.,32.)
        for j in range(75):
            B('cold',x-s*9.,-723.+j*19.6,377.,4.3,3.33,451.)
        for k in range(3):
            B('gun',s*1180.,2.,208.+164.*k,9.,1483.,7.)
        for z in (168.,182.,562.):
            Y('steel',s*1135.,0.,z,1461.,2.21,9)
        # Clerestory with four panes and a ledge at either end.
        for y in (-487.,-21.,478.):
            B('stripe',s*1175.,y,377.,9.,284.,177.,.79)
            for j in range(4):
                B('cold',s*1169.6,y+(j-1.5)*68.38,377.,2.3,64.3,166.,.48,57.)
                B('ice',s*1168.,y+(j-1.5)*68.38,378.,1.1,62.,162.)
            B('stripe',s*1166.,y,367.,5.,285.,4.)
            B('gun',s*1161.,y,287.,28.,295.,9.,.91)
        # Continue the existing roof slope and steel-truss rhythm.
        with local([s*600.,4.,731.],s*11.768,1):
            B('sage',0.,0.,0.,1242.,1490.,19.,.71,194.)
        for x in (185.,560.,913.):
            B('slate',s*x,4.,823.-x*.21,14.,1485.,24.)
    for y in (-709.,-260.,226.,697.):
        for s in (-1,1):
            column(s*1149.,y)
            with local([s*570.,y,702.],s*11.768,1):
                B('gun',0.,0.,0.,1172.,16.,16.,.33,170.)
            for k in range(5):
                x=228.*k
                for j in (0.,228.):
                    tube('steel',((x+j)*s,y,571.),((x+114.)*s,y,831.-(x+114.)*.21),4.38,6)
        B('pillar',0.,y,569.,2314.,23.,18.,.46,120.)
        B('gun',0.,y,557.,2314.,31.,5.)
    for x in (-700.,-162.,165.,700.):
        B('frame',x,1.,538.,11.,1460.,9.)
        Y('steel',x+9.,0.,538.,1460.,2.88,9)
    for x,y,z in LIGHTS:
        Z('wire',x,y,587.,166.,1.8,8)
        Z('abs',x,y,565.,16.,10.,9)
        Z('pillar',x,y,548.,23.,39.,22,r2=10.)
        Z('gun',x,y,535.6,4.,39.8,24)
        Z('lamp',x,y,533.65,2.16,34.,24)
        Z('cold',x,y,532.57,1.07,8.8,16)
    B('oyster',0.,BACK+8.,428.,2381.,16.,855.,.43,115.)
    B('slate',0.,-720.,92.,2361.,10.,184.,.5,130.)
    B('frame',0.,-713.,18.,2352.,7.,36.)
    B('cold',0.,-718.,181.,2356.,12.,5.,.2)
    for i in range(-58,59):
        B('cold',i*20.,-723.,395.,3.57,6.,426.)
    for z in (212.,462.,573.):
        B('pillar',0.,-720.,z,2333.,13.,11.)
    for s in (-1,1):
        column(s*294.,-697.)
        column(s*748.,-695.)
        for z in (223.,234.,509.):X('steel',s*620.,-672.,z,981.,2.,9)
    # The main vehicle shutter at the far elevation is separate from
    # the pallet transfer hatches on the north and south ends.
    B('stripe',0.,-701.,231.,483.,18.,462.,1.02,68.)
    for i in range(27):
        B('sage' if i<7 else 'cast',0.,-689.,10.+i*15.33,425.,9.9,15.11,.64,92.)
    for s in (-1,1):
        B('gun',s*223.,-683.,223.,19.,28.,446.,1.21)
        B('lightBlue',s*224.,-667.,218.,12.,4.1,426.,.41)
        B('marker',s*222.,-664.,57.,16.,3.86,102.,.56)
        for i in range(4):
            B('stripe',s*222.,-661.,21.+i*24.1,16.,3.,9.)
        for j in (.5,1.5):
            B('gun',s*91.*j,-683.,190.,79.,7.,40.,2.2)
            B('glass',s*91.*j,-679.,190.,70.,2.,32.,.82)
            B('cold',s*91.*j,-677.8,202.,64.,.54,2.)
        post(s*265.,-620.,114.)
    B('frame',0.,-678.,6.,454.,20.,12.,1.06)
    B('pillar',0.,-674.,455.,517.,57.,66.,3.)
    B('gun',0.,-646.,401.,451.,9.,12.)
    placard(2,0.,-637.,454.,395.,63.,90.,'stripe',5.74)
    placard(3,0.,-679.,312.,213.,55.,90.,'frame',4.1)
    B('gun',254.,-659.,195.,26.,29.,53.,1.6)
    for i,c in enumerate(('dot','rubrail','red')):
        Y(c,254.,-644.,179.+i*16.,3.2,6.4,14)


def post(x,y,h=108.):
    B('frame',x,y,1.45,24.,24.,2.9,.48)
    Z('gun',x,y,5.,7.,9.72,12)
    for s in (-1,1):
        for k in (-1,1):
            Z('steel',x+9.04*s,y+9.04*k,3.,2.2,1.21,6)
    Z('marker',x,y,h/2.,h,7.25,14)
    for z in (.59*h,.83*h):Z('stripe',x,y,z,10.31,7.48,14)
    Z('rubber',x,y,h,3.8,7.47,14)


def racks():
    for s in (-1,1):
        for i in range(3):
            x=s*(454.+i*258.)
            for z in (15.,148.,281.):
                B('tool',x,-632.,z,254.,121.,6.21,.45,50.)
                for y in (-691.,-571.):
                    B('heat',x,y,z-3.1,254.,6.77,12.14,.51)
                B('marker',x,-567.,z-3.1,71.,1.38,10.6)
                sign(24+int((z-15.)/133.),x,-566.16,z-3.2,62.,8.97)
            for h in (0,1,2):
                for k in (-1,1):
                    if (s,i,h,k) in {(-1,2,2,1),(1,1,1,-1),(-1,0,0,-1),(1,0,2,1)}:continue
                    xx=x+k*60.
                    z=18.18+h*133.
                    with local([xx,-633.,z],90.):
                        if (i+h+k+s)%3==0:
                            for j in (-1,1):
                                B('stock',0.,j*42.,4.,111.,10.,8.)
                            B('stock2',0.,0.,9.4,111.,110.,3.)
                            B('cobalt' if i%2 else 'dock',0.,0.,47.,104.,107.,72.,2.)
                            for zz in (16.,72.,82.):B('slate',0.,0.,zz,109.,109.,5.,.44)
                            for y in [-48.,-38.,35.,47.]:B('pillar',53.,y,43.,4.,5.,51.)
                            sign(15,52.21,0.,48.,46.,28.,0.)
                        else:simple_stack((i+h+int(k>0))%2)
        for i in range(4):
            x=s*(325.+i*258.)
            for y in (-695.,-568.):
                B('pillar',x,y,201.,9.,10.,401.,.67)
                B('gun',x,y+5.4,201.,4.,1.35,396.)
                B('steel',x,y,2.3,20.,20.,4.6)
            for j in range(4):
                k=1-2*(j%2)
                tube('gun',(x,-632.+k*62.,j*98.+16.),(x,-632.-k*62.,(j+1)*98.+14.),2.6,6)
            B('marker',x,-559.,36.,15.,12.,71.,1.56)
            for z in (24.,43.):B('stripe',x,-552.,z,15.14,2.34,8.34)
            if i<3:placard(30+i+(0 if s<0 else 3),x+s*128.,-558.,400.,111.,28.,90.,'gun',5.)
            shadow(x,-572.,.61,57.,48.)
        for z in (19.,47.):
            B('marker',s*713.,-535.,z,802.,8.,8.,1.61)
        for i in range(5):post(s*(317.+i*197.),-535.,65.)


def simple_stack(variant):
    for i in (-1,0,1):B('wood2',0.,i*45.,5.,107.,9.,10.)
    B('stock',0.,0.,11.42,110.,110.,3.)
    for i in range(2):
        for j in (-1,1):
            z=29.+i*32.12
            B('cartonB' if (i+variant+int(j>0))%2 else 'cartonA',0.,j*26.,z,103.,51.6,32.,.35)
            sign(12+variant,51.64,j*26.,z,26.,14.61,0.)
            B('kraft',0.,j*26.,z+16.02,5.,51.6,.23)
    for y in (-46.,0.,46.):
        B('foil',0.,y,77.41,104.,2.35,.38)
        B('foil',51.81,y,44.,.51,2.35,68.11)

def staging():
    # Separate from the moving cargo and rollers. Door tunnels are blind,
    # so a second pallet can be dispatched off stage without a visible reset.
    for i,(station,hidden,s,length,phase,opening) in enumerate(M.belts()):
        a=station+s*62.5
        b=-s*(DOOR+48.)
        loc=(a+b)*.5
        size=abs(a-b)
        cy=M.BED
        for u in (-1,1):
            y=cy+u*61.
            B('pillar',loc,y,6.78,size,4.,10.5,.62,60.)
            B('ocean',loc,y+u*2.1,3.04,size,1.6,4.03)
            B('sun',loc,y+u*2.01,12.1,size,2.,2.41)
            for x in np.arange(min(a,b)+11.,max(a,b),52.):
                B('rubber',x,y,1.38,12.,8.,2.65,.4)
                Y('zinc',x,y+u*2.4,6.,1.43,1.2,6)
        radius=length/(np.pi*2*(12 if i else 16))
        for j,d in enumerate(np.arange(-4,32)):
            x=station-s*d*SPACE
            if abs(x)>DOOR+3.1:break
            if j%2!=0:
                Y('steel',x,cy,M.DECK-radius,118.,radius,16)
                for u in (-1,1):
                    Y('gun',x,cy+56.4*u,M.DECK-radius,3.17,radius+.03,16)
                    Y('darkRim',x,cy+63.07*u,M.DECK-radius,1.17,2.16,6)
        for z,color in [(4.,'gun'),(10.,'pillar')]:B(color,a-s*1.3,cy,z,3.,122.,6.)
        for u in (-1,1):
            # A pair of flush, short end marks leaves both fork pockets clear.
            x=station+u*57.
            B('marker',x,cy+63.,8.,6.,2.,10.)
            B('lightBlue',x,cy+65.,22.,6.,6.6,39.,.81)
            B('lamp',x,cy+65.,43.,5.,5.,3.)
        placard(20+i,station,cy+69.6,27.,114.,31.2,90.,'pillar',5.8)
        B('frame',station,cy+68.,8.,106.,5.,13.)
        x=-1031.*s
        B('frame',x,cy,271.,300.,170.,16.,1.77,81.)
        B('ocean',-1170.*s,cy,137.,14.,167.,265.,1.)
        for u in (-1,1):
            y=cy+u*76.
            B('ocean',x,y,132.,305.,12.,263.,1.,95.)
            B('pillar',x,y+7.1*u,39.,304.,3.,78.,.56)
            for j in range(3):
                xc=x+(j-1)*97.
                B('ice',xc,y+u*6.7,156.,94.72,7.,154.,1.42,56.)
                for b0 in (-1,1):
                    Y('tool',xc+b0*39.,y+u*10.5,223.,1.11,1.18,6)
                B('stripe',xc+27.,y+u*11.,145.,5.,2.66,27.,.53)
                for k in range(5):B('pillar',xc,y+u*10.65,92.+k*4.18,68.,1.84,2.3)
            B('marker',x,y+u*7.7,243.,303.,2.,9.1)
            B('gun',x,y+u*8.4,15.,297.,6.1,9.)
            B('slate',-s*DOOR,y,142.,18.,20.,284.,1.57)
            B('marker',-s*DOOR,y,65.,20.,22.,127.,1.94)
            for z in (26.,57.,88.,119.):
                B('stripe',-s*DOOR,y,z,20.4,22.5,13.1,1.35)
            B('rubber',-s*DOOR,y,6.,27.6,29.,11.,1.31)
        B('pillar',-s*DOOR,cy,209.,28.,141.,137.,1.26)
        B('gun',-s*855.,cy,245.,18.,143.,17.,1.3)
        B('lamp',-s*847.,cy,241.,5.6,118.,4.1,.7)
        placard(22+i,-s*853.,cy,190.,123.,38.,0. if s>0 else 180.,'stripe',7.)
        placard(20+i,x,cy+90.,171.,257.,60.,90.,'pillar',6.55)
        placard(29,-s*1103.,cy+89.,39.,91.,22.)
        B('frame',-s*910.,cy+91.,47.,32.,17.,42.,1.6)
        for j,c in enumerate(('dot','stoplight','gun')):
            Y(c,-s*(902.+j*8.),cy+100.,51.,2.4,2.96,12)
        Z('gun',-s*900.,cy+47.,291.,31.,3.22)
        for j,c in enumerate(('dot','orange','red')):
            Z(c,-s*900.,cy+47.,311.+j*9.8,8.8,5.8)
        Z('stripe',-s*900.,cy+47.,337.,4.61,5.8)
        for u in (-1,1):post(-s*830.,cy+u*94.,79.)
        shadow(loc,cy,.45,size*.88,121.)
        shadow(x,cy,.46,238.,145.)


def handrails():
    y=RAIL
    for i,x in enumerate(np.linspace(-1160.,1160.,15)):
        post(x,y,112.)
        if i==14:break
        pitch=2320./14.
        for z in (54.,106.):
            X('marker',x+pitch/2.,y,z,pitch,3.42,10)
            for d in (12.,24.,pitch-12.,pitch-24.):X('stripe',x+d,y,z,5.6,3.52,10)
        B('stripe',x+pitch*.5,y,9.,pitch,7.,18.,.66)
        B('marker',x+pitch*.5,y+3.8,15.,pitch,.53,3.)
        if i in (1,4,7,10,13):
            placard(19,x+pitch*.5,y+3.36,78.,96.,27.,90.,'frame',2.9)
            for s in (-1,1):Z('gun',x+pitch*.5+34.*s,y,80.,54.,1.56,8)
    # Overhead directions. The old shutter winds up over the open doorway.
    placard(0,300.,815.,338.,302.,59.,90.,'stripe',6.)
    placard(4,300.,692.,338.,282.,57.,-90.,'stripe',6.)
    for y in (815.,692.):
        for s in (-1,1):
            Z('gun',300.+s*110.,y,402.,106.,2.26,8)
            B('gun',300.+s*110.,753.,452.,5.,136.,5.)
    x,y=-285.,M.BASE[1]*-1.-1144.
    placard(1,x,y,293.,219.,45.,90.,'stripe',5.)
    for s in (-1,1):Z('pillar',x+s*77.,y,413.,215.,1.86,8)
    B('pillar',x,y,520.,177.,12.,7.)
    for s in (-1,1):
        placard(3,765.*s,730.,220.,258.,62.,-90.,'pillar',7.)
        B('pillar',s*765.,734.,183.,275.,8.,6.)
        B('slate',s*765.,733.,177.,253.,7.,5.)
    for s in (-1,1):
        x=300.+s*194.
        B('pillar',x,744.,213.,20.,22.,425.,1.64)
        B('marker',x,744.,75.,23.,25.,148.,1.7)
        for z in (29.,64.,99.,134.):B('stripe',x,744.,z,23.6,25.43,15.,.81)
    B('pillar',300.,742.,432.,416.,25.,20.,1.1)
    B('lamp',300.,728.,429.,388.,3.,6.3,.73)
    for x in (-953.,-117.,630.,1033.):
        B('stripe',x,729.,122.,32.,33.,39.,1.08)
        B('red',x,711.,124.,29.,6.,35.,1.56)
        Y('lamp',x,707.,127.,2.74,5.8)
        Z('steel',x,731.,267.,269.,2.62,10)


def main(rig):
    with rig.body():
        structure()
        racks()
        staging()
        handrails()
