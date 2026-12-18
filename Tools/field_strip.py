"""Sheet stock, elevating shuttle and uncoiler. Centre of loaded cradle is (0,0,184).
Front of the line is +Y. The drive end and the loading bay use separate frames.
"""
from field_mesh import *
from field_hardware import stud,hold_down,bearing,induction,bend,operator
from field_instruments import legend,data_plate
from field_kit import tube_leg

def wound(r,b,axle,close=True):
    # A continuous zinc outer turn, slit edge at the bore, darker interface.
    i=.263*r
    p=np.zeros(3)
    n=72 if close else 42
    ring('nickel',p,i+.23,r,b,axle,n)
    ring('steel',p,i-.39,i+.38,b+.26,axle,n)
    for s in (-1,1):
        v=np.eye(3)[axle]*s
        edge=v*(b*.5+.04)
        # Angular sub-steps are all in phase, preventing rings from flashing
        # through the circular outline when viewed at grazing angles.
        ring('sheet',edge,i+.37,r-.24,.16,axle,n)
        ring('steel',edge+.06*v,r-.57,r-.047,.23,axle,n)
        ring('zinc',edge+.05*v,i+.25,i+1.38,.27,axle,n)
        for j,ratio in enumerate((.287,.315,.339,.391,.451,.473,.51,.54,.599,.615,.67,.692,.721,.746,.817,.854,.882,.903,.921,.958,.98)):
            if not close and j%3:continue
            m=('steel','zinc','tool','steel','nickel','zinc')[j%6]
            a=ratio*r
            ring(m,edge+(.089+.016*(j%4))*v,a,a+(.18,.35,.29,.15,.82)[j%5],.126,axle,44 if close else 32)
    if axle!=1:return
    # Cut edge and the standing seam of the cover sheet.
    with local((0,0,0),-57.,1):
        for dr,m,dy in [(.12,'tool',0.),(.32,'nickel',-.95)]:
            B(m,dy,0,r+dr,1.26,b,.265)
    # Steel retaining straps travel with the roll, including its bore.
    for j,y in enumerate((-.321*b,.321*b)):
        ring('darkSteel',(0,y,0),r-.06,r+.17,3.21,1,n)
        ring('rail',(0,y,0),r+.12,r+.214,2.976,1,n)
        with local((0,0,0),-46+25*j,1):
            B('tool',0,y,r+.51,5.7,3.48,.687,.22)
            for x in (-1.52,0.,1.52):B('zinc',x,y,r+.86,.45,3.4,.211)

def saddle():
    # Two independent shoes mounted to the top of the scissors.
    B('stripe',0,0,0,58,191,26,1.5)
    for s in (-1,1):
        B('iron',0,s*95.6,-1.,46,2.4,16.5,1.)
        for x in (-17.,17.):stud(x,s*96.85,-.88,1.55,1,s,True)
    B('darkSteel',0,0,13,58.6,194,2.76,.71)
    B('rubber',0,0,15.38,56.2,192.,3.3,.61)
    for y in (-91.,91.):
        for x in range(-21,22,7):B('iron',x,y,16.9,4.7,8,.46)
    for y in (-73.,0.,73.):
        for x in (-28.15,28.15):B('amber',x,y,1.,4.,8.,22.,1.)

def shuttle():
    # The flanged wheels actually run on the top face of the two rails.
    solid('ocean',0,0,38.,267,213,29.,3.6)
    for y in (-99,99):
        B('skyblue',0,y,35,273,16,28,1.9)
        B('rail',0,y,49.69,277,18,3.9,.61)
        for x in (-98,98):
            for dx in (-23,23):stud(x+dx,y+8.1*math.copysign(1,y),31.,1.67,1,int(math.copysign(1,y)))
    for s in (-1,1):
        x=s*103
        for y in (-74.,74.):
            X('tool',x,y,29.52,27,12,18)
            X('iron',x-s*12,y,29.52,4.,15.,18)
            X('nickel',x,y,29.52,76,5.71,14)
            B('darkSteel',s*130,y,32,22,38,25.,2.1)
            bearing(s*141,y,29.52,9.17,0,'rail',16)
            for a in (-14.,14.):stud(s*141,y+a,40.,1.36,0,s)
        # Collapsed steel lifting linkage, pin bosses at every joint.
        for j in (-1,1):
            y=s*(59+10*j)
            tube_leg((-109*j,y,53.),(109*j,y,81.),12.2,'steel' if j==1 else 'iron')
            for xx,z in [(-109*j,53.),(109*j,81.),(0,67.)]:
                Y('tool',xx,y,z,15,7.6,15)
                Y('nickel',xx,y,z,16.6,4.4,14)
                Y('rail',xx,y,z,17.35,3.02,6)
        B('iron',0,s*96,62.,254,8.,19,1.)
        for j in range(24):B('rubber',j*10.19-117.,s*100.8,62.75,8.2,2.5,14.8,.76)
    for y in (-32.,32.):
        X('lemon',-49.,y,64,108,8.4,18)
        X('nickel',54,y,64,102,5.53,16)
        X('darkSteel',2,y,64,7.9,9.45,15)
    B('rail',0,0,82,266,215,17,2.4)
    B('steel',0,0,89.4,271,216,5.,1.)
    B('shadow',0,107.5,81.7,244,2.,13.)
    for u in range(-7,8):
        with local((u*16.,109.26,81.7),-26.,1):
            B('stripe',0,0,0,8.2,1.59,13.2)
    for x in (-98,98):
        B('shadow',x,108.34,35,47,.83,17, .26)
        for z in (31.,39.):B('steel',x,109.,z,41.,1.,2.)
    for x in (-121.,121.):
        for y in (-91.,91.):stud(x,y,92.,1.89,full=True)

def floor_track():
    for sx in (-1,1):
        x=sx*103
        B('shadow',x,-50,.67,37.,624,1.38)
        B('iron',x,-50,3.4,25.,620,6)
        B('tool',x,-50,9.,7.,620,10)
        B('steel',x,-50,14.,17.,620.,6.2)
        B('nickel',x,-50,17.29,12.01,620.,.48)
        for y in range(-332,256,53):
            for dx in (-11.,11.):
                B('rail',x+dx,y,4.23,11.,12.,7.1,.51)
                stud(x+1.16*dx,y,7.72,1.55)
        for y,s in [(-354,1),(253,-1)]:
            B('rail',x,y,28.,26,13,29,1.27)
            Y('rubber',x,y+s*9,30.,7.,8.29,14)
    B('iron',-152,-92,6.,38.,501,10.,1.1)
    for x in (-169.9,-134.1):B('steel',x,-92,12.,2.5,501,9.25)
    for i in range(25):
        y=-321+i*13.
        B('wire',-152,y,16.,23,12,10.,1.16)
        X('darkSteel',-152,y,16.,24.77,3.69,9)
        B('rail',-152,y+3.8,21.,17.,4.,1.9)

def expansion():
    # Four expanding segments and shoes, retracted for the arriving coil.
    Y('tool',0,-179,184,157,12.,36)
    Y('zinc',0,-164.,184.,107.,14.8,40)
    for a in range(0,360,90):
        with local((0,0,184),a+45,1):
            B('tool',0,-163.,15,18.,118.,7.,1.3)
            ring('iron',(0,-168,0),16.9,20.3,141.,1,18,79.,-39.5)
            ring('steel',(0,-166,0),20.21,21.9,137.,1,16,78.2,-39.1)
            for j in range(4):B('nickel',0,-115.-j*34.,21.61,6.,27.,1.26,.49)
            B('tool',0,-97.4,16.53,13.,3.,5.,.7)
            for k in [-4.,4.]:stud(k,-95.95,16.,1.,1,1)
    Y('orange',0,-102,184,14,13.7,27,r2=11.9)
    Y('iron',0,-95,184,2.1,8.7,18)
    Y('steel',0,-93,184,2.1,6.,6)
    Y('tool',0,-91.78,184,.88,3.59,13)
    # A bolted drive flange behind the mandrel and removable guide arms.
    for y,length,r,m in [(-243,30,64,'rail'),(-229,18,55,'steel'),(-221,7,45,'iron'),(-209,21,35,'nickel'),(-206,8,30,'tool')]:
        Y(m,0,y,184,length,r,45)
    for a in range(0,360,30):
        with local((0,0,184),a,1):stud(0,-217.4,39.,1.95,1,1,True)
    for a in range(0,360,90):
        with local((0.,0.,184.),a+44,1):
            B('rail',0.,-215.,81.,29.,14.,80.,2.)
            B('saffron',0.,-204.,83.,21.,9.,84.,1.8)
            B('amber',0.,-204.,125,22.,10.2,7.,1.36)
            B('tool',0.,-198.46,83.4,4.,2.42,62.,.936)
            for k in (59.,98.):
                B('steel',0.,-196.6,k,14.1,4.,9.,1.)
                for x in (-4.,4.):stud(x,-194.52,k,1.48,1,1)

def reel_drive():
    B('darkSteel',0,-321,15.,281,182,24,3.5)
    for x in (-115,115):
        for y in (-392,-247):hold_down(x,y,.1,69.,47.,7.,'darkSteel',3.26)
    solid('pvcWhite',0,-322,135,226,151,227,6)
    for x in (-105.,105.):
        B('steel',x,-321.,142.,23,164,228,1.1)
        B('bay',x,-321.,149.,19,168,219,2.3)
        for z in (46.,171.,238.):stud(x,-237,z,2.4,1,1,True)
    B('ocean',0,-322,253.,229,155,16.,3.2)
    B('slat',0,-242.,183.,179,16.,155,5)
    B('baydark',0,-232.7,79.,161.,19.,105.,3.2)
    for xx in (-58.,58.):
        for z in np.arange(41.7,95,7):
            B('shadow',xx,-222.92,z,28,.6,3.4)
            with local((xx,-221.1,z+1.),-19,0):B('rail',0,0,0,29.4,4.52,1.8)
    expansion()
    # Push-down roller with an articulating arm at the top rear of the drive.
    for x in (-61.,-40.):
        B('skyblue',x,-300.,271.,11.,56.,35.,3.4)
    X('nickel',-50.5,-300.,280.,52.,12.44,23)
    for s in (-1,1):
        X('tool',-50.5+s*26,-300.,280.,4.,8.81,12)
        stud(-50.5+s*28,-300.,280.,5.21,0,s,True)
    tube_leg((-51.,-300.,280.),(-48.,-159.,347.),19.,'lemon')
    tube_leg((-48.,-159.,347.),(-31.,-133.,323.),18.,'saffron')
    Y('steel',-31.,-147.,323.,66.,6.3,16)
    Y('rubber',-31.,-147.,323.,51.,15.3,30)
    bearing(-31.,-119.,323.,9.,1)
    for side in (-1,1):B('lemon',-31.,-147.+side*25.4,330.4,13.,6.9,35.,2.)
    tube('steel',(-53.,-374.,263.),(-48.,-209.,326.),5.41)
    tube('lemon',(-53.,-374.,263.),(-51.,-259.,306.5),8.13)
    # Drive enclosure and flexible hose from the power unit.
    B('iron',-135.,-316.,138.,43.,155.,156.,5.)
    B('ocean',-136.,-316.,143.,45.,152.,151.,3.2)
    for j in range(10):
        B('darkSteel',-159.,-314.,88.+j*6.,2.,99.,3.7)
    data_plate('UR 18-02','코일 공급 장치',[('MODEL','UR-1800'),('LINE','A1 / 02'),('WIDTH','1800 mm'),('FEED','HYD')],-159.,-319.,182.,42.6,180.)
    for x in (-108.,108.):
        B('rail',x,-392.,137.,12.,33.,236.,2.)
        for j in (-1,1):
            Z('steel',x+7*j,-415.,99.,178.,3.,14)
            for z in (58.,147.):B('darkSteel',x,-409.,z,26.,24.,4.,.7)
    for dx in (0,7):bend('rubber',[(-57+dx,-355,265.),(-57+dx,-385.,290.),(-28+dx,-385.,313.),(-28+dx,-295.,313.),(-41+dx,-295.,286.)],2.4,13.9,11,4)
