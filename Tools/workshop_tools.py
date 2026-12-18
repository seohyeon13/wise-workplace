"""Workshop tools for the three production benches. Local X follows the bench,
+Y is the worker's side, Z is up. All dimensions are in centimetres.
The metal profiles and the moulded elastomer are built as separate surfaces.
"""
import numpy as np,math
from math import pi,sin,cos
from flow_geo import B,X,Y,Z,skin,ring,tube,local,hose,rot,palette,arc
from crew_skin import stack,web,bulb,tint,link,label_patch
palette.update(nylon=(.019,.024,.029,.008,.431),tpv=(.011,.013,.014,.006,.641),
    vulcan=(.033,.038,.042,.016,.555),honey=(.82,.301,.017,.025,.343),
    oxid=(.146,.171,.179,.681,.463),blast=(.356,.384,.392,.736,.284),
    bright=(.588,.612,.621,.873,.239),soft=(.055,.062,.068,.001,.581),
    pad=(.021,.027,.028,.027,.812),hickory=(.541,.336,.146,.001,.551),
    enamel=(.014,.026,.032,.145,.351),blacksteel=(.047,.053,.053,.392,.369))
def spindle(m,profile,n=16,power=1.,cap=True):
    with local((0,0,0),90.,1):
        stack(m,[tuple(data) if len(data)>2 else (*data,data[1]) for data in profile],n,power,cap=cap)
def screw(m,x,y,z,r=.19):
    Y('nylon',x,y,z,.095,r*1.48,12)
    Y(m,x,y+.057,z,.045,r,12)
    with local((x,y+.084,z),-24.,1):
        for a in (0.,90.):
            with local((0.,0.,0.),a,1):B('void',0.,0.,0.,1.55*r,.014,.316*r)
def bit(t):
    # Hardened hex shank, reduced neck and four short flutes of a cross bit.
    X('blacksteel',t+1.021,0.,0.,2.042,.3665,6)
    X('amber',t+.87,0.,0.,.318,.381,6)
    X('tool',t+2.552,0.,0.,1.065,.316,6)
    X('blacksteel',t+3.136,0.,0.,.35,.257,9)
    X('steel',t+3.36,0.,0.,.288,.291,10,r2=.201)
    for a in (0.,90.):
        with local([t+3.704,0.,0.],a,0):B('steel',0.,0.,0.,.582,.116,.366,.041)
def impact():
    # Battery tray and catch. Feet are on the 905 mm bench top.
    stack('nylon',[(0.,5.24,3.426),(.155,5.489,3.677),(.792,5.591,3.77),(3.349,5.591,3.77),
                        (3.556,5.436,3.605),(3.965,5.406,3.594)],16,.396)
    for z in (.346,3.089):B('vulcan',0.,0.,z,10.836,7.516,.153,.054)
    for s in (-1,1):
        with local([0.,0.,0.],0. if s==1 else 180.):
            B('vulcan',-.19,3.737,1.931,7.154,.246,2.282,.117)
            B('wire',-.19,3.86,1.931,6.788,.076,1.982,.025)
            for i in (-1,1):B('tpv',i*4.176,3.31,1.77,1.167,.88,3.,.247)
            for j in range(4):
                B('void',-3.898+j*.316,3.687,3.38,.184,.148,.419)
            B('tpv',2.,3.812,3.449,1.799,.179,.545,.072)
    # Shoulder above the pack. Polymer slider release and rear charge indicator.
    B('vulcan',.29,0.,3.874,9.913,6.055,.731,.21)
    B('poly',5.302,0.,3.863,.353,3.331,1.262,.166)
    B('cherry',5.495,0.,3.93,.416,2.987,1.09,.098)
    for j in range(3):B('red',5.721,0.,3.653+.262*j,.092,2.338,.123)
    B('soft',-5.529,0.,1.859,.218,4.705,1.652,.103)
    B('void',-5.697,.429,1.846,.124,2.967,.862)
    for j in range(4):B('emerald' if j!=3 else 'slate',-5.787,-.589+.663*j,1.842,.063,.442,.611,.024)
    X('nylon',-5.738,-1.575,1.871,.259,.453,12)
    stack('honey',[(4.112,4.983,3.267,.023),(4.353,5.121,3.357,.133),(5.41,4.791,3.038,-.105),
         (5.676,4.63,2.92,-.234),(5.931,3.946,2.532,-.57),(6.323,2.696,2.197,-.887),
         (6.616,2.264,1.955,-1.08),(6.896,2.19,1.924,-1.163)],20,.56)
    B('nylon',.32,0.,4.154,9.524,6.192,.248,.086)
    for j in range(6):B('wire',-.038+.481*j,3.155,4.927,.189,.151,.855,.057)
    # A formed steel clip wraps under the battery shoulder on the opposite side.
    with local((-2.37,-3.195,5.155)):
        B('bright',0.,0.,0.,2.057,.209,1.312,.082)
        B('steel',0.,-1.049,.435,2.066,2.076,.222,.087)
        for s in (-1,1):B('bright',s*.798,-2.089,-1.485,.483,.177,4.013,.069)
        B('bright',0.,-2.078,-3.426,2.073,.247,.641,.067)
        Y('tool',0.,-.191,0.,.317,.407,9)
    # A curved structural handle with recessed finger grooves, side rails and a rubber palm.
    rail=[(5.986,2.919,2.263,-1.007),(6.873,2.183,1.955,-1.202),(7.982,2.078,1.77,-1.131),
        (9.321,2.081,1.706,-1.363),(11.536,2.115,1.755,-1.785),(12.68,2.096,1.781,-1.968),
        (13.421,2.181,1.858,-2.189),(14.146,2.336,1.972,-2.257),(15.591,2.917,2.255,-2.286),
        (17.242,3.118,2.394,-2.524)]
    stack('tpv',rail,20,.835)
    for s in [-1,1]:
        web('honey',[(x-r*.453,s*d*.943,z) for z,r,d,x in rail],.149,6)
        web('vulcan',[(x-r*.303,s*d*.992,z) for z,r,d,x in rail[1:-1]],.089,5)
        for j in range(7):
            z=7.783+j*.779
            x=np.interp(z,[a[0] for a in rail],[a[3] for a in rail])
            d=np.interp(z,[a[0] for a in rail],[a[2] for a in rail])
            web('vulcan',[(x-.389,s*(d+.014),z-.075),(x+.516,s*d,z+.163),(x+1.332,s*d*.817,z+.129),(x+1.858,s*d*.547,z-.114)],.049,5)
    stack('honey',[(13.429,1.252,1.812,-.951),(14.272,2.063,2.045,-.613),(15.806,2.643,2.247,-.861),
                    (16.731,3.112,2.443,-1.019),(17.242,3.536,2.544,-1.291)],18,.655)
    # Spring trigger, direction slider, integrated lamp.
    with local((1.164,0.,14.433),-12.,1):
        B('nylon',0.,0.,0.,1.84,2.34,2.19,.413)
        for j in range(4):B('tpv',.899,0.,-.589+.313*j,.174,2.012,.127,.051)
    B('tpv',.016,.121,15.969,1.93,4.751,.712,.236)
    B('slate',-.218,2.515,15.988,.832,.094,.28,.032)
    B('blacksteel',2.333,0.,15.894,1.151,1.938,1.284,.244)
    X('bright',2.891,0.,15.934,.308,.482,12)
    X('hat',3.021,0.,15.934,.127,.373,14)
    # Short motor nacelle. 12.8 cm overall from the rear bumper to the collar.
    with local((0.,0.,19.137)):
        spindle('honey',[(-6.631,2.304),(-6.166,2.848),(-5.037,3.301),(-3.11,3.348),(-1.22,3.344),
                          (.714,3.258),(1.831,3.16),(2.416,2.988),(2.626,2.855)],24,.937)
        spindle('vulcan',[(-6.997,1.25),(-6.94,2.04),(-6.537,2.676),(-5.923,3.098),(-5.579,3.169)],20)
        for i,z in enumerate([-1.27,-.632,0.,.632,1.27]):
            B('void',-6.948,0.,z,.163,2.79-.36*abs(i-2),.297,.071)
        for a in [28.,86.,151.,208.,269.,331.]:
            with local([-4.891,0.,0.],a,0):
                B('tpv',0.,0.,3.219,2.392,.817,.373,.17)
        for j in range(5):
            with local((-4.916+.499*j,0.,1.173),-17.5,1):
                for k in (-1,1):
                    web('void',[(-.09,k*3.388,.012-1.116),(.01,k*3.336,-.3),(.014,k*3.112,.624),(.059,k*2.857,1.048)],.134,6)
        for j in range(3):
            B('tpv',-4.063+1.016*j,0.,3.287,.396,1.406,.272,.103)
        for s in (-1,1):
            B('tpv',-.477,s*3.198,-.371,4.44,.488,1.825,.213)
            B('nylon',-.51,s*3.419,-.368,4.05,.111,1.498,.044)
            for i in range(3):
                with local([-1.693+.614*i,s*3.49,-.368],-12.,1):
                    B('cast' if i<2 else 'honey',0.,0.,0.,.41,.058,.952,.026)
            for i in range(2):B('soft',.851,s*3.487,-.157-i*.368,1.16,.051,.116)
        for x,y,z in [(-5.336,3.316,-.931),(-3.802,2.79,-1.927),(1.445,2.944,1.149),(.503,2.42,-2.205)]:
            screw('blacksteel',x,y,z,.164)
        # Die cast nose, friction rings, hex chuck, separate bit.
        spindle('nylon',[(1.882,3.198),(2.112,3.271),(2.618,3.221),(2.806,3.107)],22)
        spindle('blast',[(2.716,3.046),(3.12,3.026),(3.633,2.593),(4.309,1.818),(4.469,1.635)],22)
        for a in (27.,119.,211.,301.):
            with local((3.18,0.,0.),a,0):
                X('bright',-.129,0.,2.608,.936,.382,10)
                X('blacksteel',.392,0.,2.608,.183,.255,8)
        for x,l,r,m in [(4.554,.489,1.58,'nylon'),(4.832,.128,1.436,'oxid'),(5.186,.704,1.351,'blacksteel'),
                         (5.57,.133,1.25,'tool'),(5.734,.22,1.135,'nylon'),(5.889,.136,.821,'blast')]:X(m,x,0.,0.,l,r,18)
        for j in range(18):
            with local((5.211,0.,0.),20*j,0):B('oxid',0.,0.,1.334,.533,.11,.105)
        X('void',5.971,0.,0.,.114,.493,6)
        bit(5.973)
    for x,y,z in [(-2.197,2.928,5.038),(-3.24,1.976,14.977),(.021,2.024,14.862)]:screw('blacksteel',x,y,z,.173)
def mallet():
    # One turned handle, an interlocking head and two different replaceable faces.
    spindle('hickory',[(-27.27,.648,1.097),(-27.178,1.007,1.311),(-26.72,1.141,1.393),
        (-25.89,1.125,1.348),(-23.08,1.002,1.257),(-20.94,1.039,1.309),(-16.,1.03,1.182),
        (-10.,.922,1.087),(-6.4,.94,1.082),(-3.962,.974,1.126),(-2.825,.913,1.077)],16)
    for j in range(6):
        v=-.78+j*.289
        a=[(x,v*b+.042*math.sin(x*.409+j*2.1),r*math.sqrt(1.-v*v)) for x,r,b in
           [(-26.747,1.138,1.393),(-25.89,1.123,1.348),(-23.08,1.001,1.257),(-20.94,1.036,1.309),
            (-16.,1.024,1.181),(-10.,.916,1.083),(-6.4,.943,1.083),(-4.605,.966,1.129)]]
        web(tint('hickory',.792+j*.009),a,.018+(j%2)*.007,4)
    spindle('enamel',[(-4.436,.988,1.164),(-4.207,1.061,1.202),(-3.966,1.108,1.247),
        (-2.611,1.242,1.362),(-1.984,1.314,1.459),(-1.051,1.503,1.762),(-.53,1.46,1.887)],18,.71)
    Z('tool',-2.663,0.,1.149,.316,.66,6)
    Z('nylon',-2.663,0.,1.361,.201,.506,10)
    Z('wire',-2.663,0.,1.484,.056,.248,6)
    for s in (-1,1):
        with local((0,0,0),90*s):
            spindle('blacksteel',[(-.167,1.555),(2.12,1.532),(2.354,1.606),(2.434,1.572),(2.487,1.438)],20)
            X('wire',2.55,0.,0.,.38,1.297,16)
            material='orange' if s>0 else 'vulcan'
            spindle(material,[(2.633,1.297),(2.741,1.487),(3.047,1.533),(4.18,1.501),
                (4.3,1.412),(4.385,1.242)],20)
            for c in [2.867,4.04]:X(tint(material,.817),c,0.,0.,.052,1.539,20)
def socket_rail():
    B('blacksteel',0.,0.,.284,44.632,4.652,.567,.17)
    B('blast',0.,0.,.56,42.457,2.558,.327,.104)
    for i in [-1,1]:Z('tool',i*21.571,0.,.585,.322,.427,8)
    for j in range(9):
        x=-19.32+j*4.678
        h=3.227+.208*j
        r=.881+.106*j
        Z('vulcan',x,0.,.883,.735,r*.687,10)
        with local((x,0.,.964)):
            stack('blast',[(0.,r*.907,r*.907),(.078,r,r),(1.144,r,r),(1.235,r*.969,r*.969),
                (1.473,r*.982,r*.982),(h-.363,r,r),(h-.175,r,r),(h,r*.931,r*.931)],14,cap=False)
            Z('tool',0.,0.,1.475,.126,r*1.013,16)
            Z('bright',0.,0.,1.683,.154,r*1.009,16)
            # Broached hollow hexagonal bore, with a dark bottom set 12 mm down.
            u=np.linspace(0.,2*pi,19)
            a=np.stack((np.cos(u),np.sin(u),np.zeros_like(u)),1)
            d=(np.cos((u+pi/6.)%(pi/3.)-pi/6.))[:,None]
            flat=r*(.542+.019*j)
            outer=a*r*.931
            hexag=a*flat/d
            skin('bright',[outer+[0,0,h],hexag+[0,0,h]])
            skin('oxid',[hexag+[0,0,h],hexag+[0,0,h-1.202]])
            Z('void',0.,0.,h-1.257,.185,r*.829,8)
def ratchet():
    # Handle-to-neck transition, selector, drive square and ball detent.
    spindle('nylon',[(-23.514,.713,.711),(-23.121,1.184,1.094),(-22.48,1.354,1.334),(-21.637,1.259,1.258),
        (-18.11,1.172,1.146),(-14.5,1.292,1.286),(-12.048,1.353,1.311),(-11.36,1.225,1.217),(-10.4,1.229,1.182),
        (-10.063,1.081,1.037)],14,.821)
    for j in range(8):
        x=-21.451+j*1.102
        r=1.226+.06*cos(j*.85)
        X('vulcan',x,0.,0.,.294,r,14)
    for s in (-1.,1.):
        web('red',[(-22.44,s*.952,.873),(-18.773,s*.841,.851),(-13.09,s*.999,.958),(-10.323,s*.781,.74)],.126,6)
    for x,r,m,l in [(-10.433,1.26,'red',.524),(-9.965,1.091,'bright',.547),(-9.554,.862,'blacksteel',.296)]:
        X(m,x,0.,0.,l,r,16)
    spindle('bright',[(-9.579,.724,.776),(-8.879,.719,.748),(-7.195,.61,.689),(-3.915,.534,.779),
                        (-2.173,.631,1.126),(-1.348,.772,1.534),(-.247,.89,1.899)],14,.811)
    stack('bright',[(-1.019,1.707,1.843),(-.918,1.884,1.926),(-.433,1.937,1.939),(.776,1.947,1.931),
                      (.914,1.76,1.765)],20)
    Z('blacksteel',0.,0.,1.071,.435,1.637,24)
    for j in range(24):
        with local((0,0,1.091),j*15.):
            B('tool',1.579,0.,0.,.163,.164,.357)
    Z('vulcan',0.,0.,1.31,.15,1.316,18)
    Z('steel',0.,0.,1.453,.208,.838,16)
    Z('bright',0.,0.,1.587,.148,.759,14)
    with local((-.885,.104,1.365),-18.):
        B('nylon',-.522,0.,0.,1.134,.389,.294,.123)
    Z('blacksteel',0.,0.,-1.053,.273,1.039,12)
    B('tool',0.,0.,-1.452,1.26,1.26,.612,.211)
    bulb('bright',(.653,0.,-1.537),(.157,.157,.157),8,4)
def tray():
    # Positive edge with two separate channels. No tool or hand crosses the forming jig.
    B('pad',0.,0.,.464,46.383,22.231,.927,.41)
    for s in [-1,1]:
        B('vulcan',0.,s*10.799,1.132,45.912,.599,1.033,.207)
        B('vulcan',s*22.785,0.,1.113,.602,21.766,1.074,.224)
    B('vulcan',0.,1.618,1.014,45.288,.735,.832,.207)
    for x in [-12.,-4.,4.,14.]:
        B('vulcan',x,-4.93,1.113,1.21,3.4,.838,.288)
        B('vulcan',x,5.885,1.155,1.21,3.899,.817,.349)
    with local([13.919,-4.376,2.562],3.):mallet()
    with local([12.983,6.146,2.706],-3.):ratchet()
    for s in (-1,1):
        Z('oxid',-18.117,5.927*s,1.119,.73,2.566,12)
        ring('bright',[-18.117,5.927*s,2.64],1.461,2.043,2.965,2,12)
        Z('blacksteel',-18.117,5.927*s,1.41,.176,1.78,12)
    for j in range(3):
        Z('blacksteel',19.387,-4.979+4.227*j,1.274,.931,1.574,6)
        Z('tool',19.387,-4.979+4.227*j,1.782,.184,1.104,12)
def open_jaw(unit):
    # Forged, 15 degree offset. The flats face each other with the same
    # across-flats distance as the other end's twelve-point broach.
    side=np.array([[-.544,-.887],[-.693,-.851],[-.836,-.744],[-.989,-.525],
                   [-1.062,-.287],[-1.072,-.081],[-1.044,.224],[-.919,.548],
                   [-.727,.814],[-.582,.954],[-.41,1.214],[0.,1.429]])
    mouth=np.array([[-.508,-.826],[-.503,-.614],[-.501,-.471],[-.501,-.357],
                    [-.501,-.248],[-.501,-.063],[-.501,.105],[-.494,.222],
                    [-.426,.328],[-.253,.424],[-.136,.464],[0.,.482]])
    def curve(a):
        t=np.vstack([a,a[-2::-1]*[-1.,1.]])
        return np.column_stack((t,np.zeros(len(t))))*unit
    a,b=curve(side),curve(mouth)
    ta=.214*unit
    fl=np.array([0.,0.,ta])
    sa=a*.936
    sb=b+np.stack([np.sign(b[:,0])*.042*unit,(b[:,1]>.17)*.046*unit,np.zeros(len(b))],1)
    # Lower face is visible when standing in front of the board.
    skin('blast',[sa-fl,sb-fl]);skin('blast',[sb+fl,sa+fl])
    skin('bright',[a-.77*fl,sa-fl],True)
    skin('bright',[sa+fl,a+.77*fl],True)
    skin('blast',[a+.77*fl,a-.77*fl],True)
    skin('bright',[sb-fl,b-.863*fl])
    skin('bright',[b+.863*fl,sb+fl])
    skin('nickel',[b-.863*fl,b+.863*fl])
    for j in (0,-1):
        edge=np.stack((sa[j]-fl,a[j]-.77*fl,a[j]+.77*fl,sa[j]+fl))
        inner=np.stack((sb[j]-fl,b[j]-.863*fl,b[j]+.863*fl,sb[j]+fl))
        skin('bright',[edge,inner] if not j else [inner,edge])
def broach(unit):
    v=np.linspace(0,2*pi,25)
    u=np.stack((np.cos(v),np.sin(v),np.zeros_like(v)),1)
    r=(.562-.053*np.cos(12.*v))[:,None]*unit
    inner=u*r
    outer=.786*unit*u
    f=np.array([0.,0.,.311*unit])
    skin('bright',[outer*.94+f,inner+f])
    skin('bright',[inner-f,outer*.94-f])
    skin('blast',[outer-.752*f,outer+.752*f],True)
    skin('bright',[outer+.752*f,outer*.94+f],True)
    skin('bright',[outer*.94-f,outer-.752*f],True)
    skin('oxid',[inner+f,inner-f])
def wrench(mm):
    d=mm*.1
    length=9.217+mm*.596
    with local([0.,0.,.1],90.,0):
        with local([0.,0.,0.],-13.7):open_jaw(d)
        with local([0.,length,-.514]):broach(d)
    stack('blast',[(.635*d,.493*d,.194*d), (1.088*d,.477*d,.179*d),
        (1.684*d,.334*d,.164*d),(2.109*d,.314*d,.157*d),
        (length-2.685*d,.305*d,.158*d),(length-2.034*d,.316*d,.159*d,0.,.048),
        (length-1.214*d,.355*d,.174*d,0.,.209),(length-.831*d,.426*d,.222*d,0.,.427),
        (length-.585*d,.541*d,.264*d,0.,.507)],10,.427)
    B('oxid',0.,.161*d,.51*length,.416*d,.098*d,length*.583,.046*d)
    B('zinc',0.,.209*d,.51*length,.339*d,.038*d,length*.557,.017*d)
    for k in [2.89*d,.51*length,length-2.9*d]:
        B('blast',0.,.219*d,k,.409*d,.044*d,.448*d,.016*d)
    # Short peg, upturned tip and a steel retaining plate.
    Y('oxid',0.,-.705,length+.19*d,3.632,.167*d,8)
    Z('steel',0.,1.104,length+.409*d,.627*d,.167*d,8)
    B('frame',0.,-1.977,length+.224*d,2.268,.334,3.495,.156)
def screwdriver(i,hue):
    # Blade seat is captive in a small two-prong fork.
    L=8.879+1.269*(i%3)
    R=1.299+.07*(i%3)
    B('blacksteel',0.,-1.553,0.,4.,4.737,.332,.137)
    B('bright',0.,-3.844,.166,3.894,.312,3.338,.108)
    for x in (-1.415,1.415):Y('tool',x,-3.585,.968,.329,.308,8)
    for s in (-1,1):B('vulcan',s*1.276,.466,.1,1.116,2.434,.507,.163)
    Z('steel',0.,0.,-L*.5+.421,L+.997,.338,10)
    Z('bright',0.,0.,-L*.5,L-.158,.304,10)
    if i%2:
        with local([0.,0.,-L-.458],-13*i,2):B('oxid',0.,0.,0.,.692,.183,1.32,.051)
    else:
        Z('blacksteel',0.,0.,-L-.114,.677,.301,9)
        for a in (0.,90.):
            with local([0.,0.,-L-.665],a,2):B('tool',0.,0.,0.,.47,.136,.698)
    Z(hue,0.,0.,.672,.872,R*.819,12)
    stack('vulcan',[(.857,R*.814,R*.814),(1.337,R*.761,R*.761),(2.07,R*.716,R*.716),
        (2.828,R*.862,R*.862),(4.642,R,R),(7.983,R*.961,R*.961),(9.167,R*.877,R*.877),
        (9.604,R*.75,R*.75)],12,.878)
    for a in range(0,360,60):
        with local([0.,0.,0.],a):
            web(hue,[(0.,.685*R,1.245),(0.,.782*R,2.571),(0.,.958*R,4.845),
                     (0.,.917*R,7.63),(0.,.868*R,8.787)],.146,5)
    Z(hue,0.,0.,9.551,.577,R*.832,14)
    Z('nylon',0.,0.,9.883,.189,R*.667,12)
    for a in [0.,90.][:2-i%2]:
        with local((0,0,0),a):B('pvc',0.,0.,9.991,.873,.159,.064)
def kit():
    with link('root'):
        with local([768.,553.,90.5],90.):
            with local([33.031,-1.193,0.],-6.):impact()
            with local([-46.814,9.357,0.]):tray()
            with local([-46.467,-12.623,0.]):socket_rail()
            for i,x in enumerate([-74.,-59.,-44.,-29.,-14.,4.]):
                with local([x,-28.071,33.024+.664*(i%3)]):
                    screwdriver(i,['honey','blue','red'][i%3])
            for j,mm in enumerate((10,12,13,14,17,19)):
                with local([25.61+9.977*j,-29.722,22.63+1.989*j]):
                    wrench(mm)
            # The spindle seats on the vise body behind the moving jaw.
            Y('blacksteel',55.,30.561,10.512,21.744,2.468,16)
            for s in (-1,1):
                B('blast',55.,24.99+6.856*s,21.994,17.996,.589,4.137,.177)
                for x in [49.27,60.73]:
                    Y('blacksteel',x,24.99+6.48*s,21.727,.271,.718,8)
                    Y('tool',x,24.99+6.35*s,21.727,.188,.497,6)
            for s in (-1,1):
                with local((55.,25.265,10.5),s*90.,2):
                    B('blue',0.,-6.173,-2.948,11.168,3.021,6.974,.627)
                    B('ocean',0.,-6.974,-1.193,9.984,1.867,4.887,.561)
    # The paper label is mapped to a small reserved region of the existing shift atlas.
    with link('root',1):
        with local([768.,553.,90.5],90.):
            with local([33.031,-1.193,0.],-6.):
                for s in [-1,1]:
                    with local((0.,0.,0.),0. if s>0 else 180.):
                        with local((-.19,3.916,1.957),90.):
                            label_patch(38,[0.,0.,0.],6.572,1.827)
def build(ver,make_fixture):
    import copy
    out={}
    row=make_fixture('Kit',kit,ver,'none')
    assert min(row['bounds'][0])>89.99,row['bounds']
    for i,y in enumerate([-362.,99.,553.]):
        a=copy.deepcopy(row)
        a['origin'][1]+=y-553.
        for pt in a['bounds']:pt[1]+=y-553.
        out['Kit'+str(i+1)]=a
    return out

