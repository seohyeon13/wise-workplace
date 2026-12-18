"""The same coupling, wet meniscus and droplets in the game and in replay."""
from field_kit import *
from field_pool import pool
RIM=np.array([100.4,74.2,243.1])
MIST=np.array([99.8,73.8,243.65])
DZ=19.58
# Profile pairs are local height and radius. The open end faces up.
HANG=[(-2.19,.028),(-2.13,.34),(-1.94,.628),(-1.72,.739),
      (-1.53,.753),(-1.28,.689),(-.966,.477),(-.683,.317),
      (-.47,.28),(-.19,.385),(-.039,.638),(.029,.91)]
BEAD=[(-1.,.006),(-.909,.389),(-.661,.742),(-.348,.925),
      (0.,1.),(.282,.953),(.565,.798),(.822,.541),(.975,.19),(1.01,.005)]
def bead(anchor=(0.,0.,0.),radius=1.,neck=False,mini=False):
    profile=HANG if neck else BEAD
    a=np.linspace(0.,np.pi*2.,11 if mini else 23)
    lat=np.array(profile)[::2 if mini else 1]
    if mini and lat[-1,0]<profile[-1][0]:lat=np.vstack((lat,profile[-1]))
    h,r=lat.T
    x,y,z=anchor
    def points(a,r,h):
        return np.stack([x+r*np.cos(a)*radius,y+r*np.sin(a)*radius,z+radius*(h+0.*a)],axis=-1)
    grid=points(a,r[:,None],h[:,None])
    g.skin('wetDrip',grid,True)
    # Reflection of the long ceiling strip curves around the bead. Do
    # not use a cylinder down the centre. Leave the centre transparent.
    for start,stop,k,material in [(1.69,1.953,.0,'day'),(.08,.212,.09,'alu')] if not mini else [(1.23,1.61,0.,'day')]:
        lo=1 if mini else 2
        hi=-1 if mini else -2
        glint=h[lo:hi]
        span=r[lo:hi]*1.021
        angle=np.array([start,stop])[None,:]+.188*glint[:,None]+k
        g.skin(material,points(angle,span[:,None],glint[:,None]),True)
    if not mini:
        a=np.linspace(.294,1.48,11)[None,:]
        ringp=profile[1:3]
        t=np.array([.37,.54])[:,None]
        h1,r1=ringp[0]
        h2,r2=ringp[1]
        g.skin('chrome',points(a,(r1+(r2-r1)*t)*1.011,h1+(h2-h1)*t),True)

def dosing_vessel(index,active):
    # Blow-moulded jug with reinforcing rolls, two rounded shoulders and a
    # curved adhesive band. Keep the right jug's collar open for its union.
    white=(.719,.737,.709,.013,.396)
    trim=(.602,.647,.614,.007,.376)
    z,r=np.array([
        (122.46,49.),(122.9,52.5),(124.,54.4),(126.,55.6),
        (128.7,55.6),(131.3,55.),(137.1,55.),(138.4,55.64),
        (139.3,55.81),(141.2,55.8),(142.34,55.47),(143.4,55.),
        (192.,55.),(193.2,55.4),(194.4,55.81),(196.5,55.78),
        (197.2,55.43),(198.18,55.),(207.33,55.),(208.12,55.22),
        (208.71,55.53),(210.1,55.54),(210.94,55.),(214.4,55.),
        (216.1,54.81),(217.16,54.08),(231.61,27.41),(232.61,25.3),
        (232.88,23.),(232.93,17.01)]).T
    a=np.linspace(0.,np.pi*2.,65)[None,:]
    g.skin(white,np.stack([r[:,None]*np.cos(a),r[:,None]*np.sin(a),
                          z[:,None]+0.*a],axis=-1),True)
    for u in (129.,141.4,208.3):Z(trim,0.,0.,u,.287,55.75,64,cap=False)
    Z('teal',0.,0.,237.19,12.,18.22,48)
    Z('rail',0.,0.,242.81,1.93,18.85,48)
    Z('nickel',0.,0.,274.,69.,11.,40)
    if not active:
        Z('rail',0.,0.,255.,23.,19.75,18)
        for u in (245.,264.4):
            Z('steel',0.,0.,u,2.17,20.9,24)
            Z('iron',0.,0.,u-.97,1.02,21.04,32)
        Z('teal',0.,0.,254.5,4.2,20.78,22)
    def face(distance,height,rad):
        a=distance/55.
        return rad*math.sin(a),rad*math.cos(a),height
    def band(x,z,w,h,mat,rad,txt='',style='ice'):
        if txt:u,v,r,b=world.signs.uv(txt,style,w/h)
        n=max(1,round(w/3.2))
        for i in range(n):
            left=x+w*(i/n-.5);right=left+w/n
            corners=[face(a,z+bias*h/2,rad) for a,bias in
                     ((left,-1.),(left,1.),(right,1.),(right,-1.))]
            if txt:
                u0=u+i*(r-u)/n;u1=u0+(r-u)/n
                patch('msg',corners,[(u0,b),(u0,v),(u1,v),(u1,b)])
            else:g.add(mat,np.asarray(corners),np.array([[0,1,2,3]]))
    band(-4.,168.66,53.,33.,'paper',55.14)
    band(-4.,177.,50.6,13.93,'msg',55.29,'TMAH','gold')
    band(-4.,166.04,50.6,7.34,'msg',55.29,'충전  %02d   /   SF-%03d'%(1+index//2,421+index),'ice')
    for i in range(52):
        j=(7*i*i+3*i+7)%11
        if j>2:band(-27.91+.658*i,157.73,.21+.043*j,5.96,'dark',55.32)
    band(15.,157.73,10.6,5.91,'msg',55.31,'P E','kelp')
    # Raised graduations along the mould seam.
    for i in range(19):
        w=[4.14,2.12,2.68,2.12][i%4]
        band(-49.+w*.5,146.1+i*2.37,w,.38,trim,55.26)
    band(-49.,167.62,.27,43.36,trim,55.29)

def fitting():
    # Axial seals, split clamp, captive screws, and a wet bead at the
    # lower edge of the union. Its actual lip is the emission point.
    for z,r,d,m in [(242.,19.,3.,'slat'),(244.7,21.31,1.94,'nickel'),
                    (246.23,21.19,1.28,'rubber'),(248.93,22.67,3.75,'apricot'),
                    (253.4,21.81,4.94,'steel'),(257.1,22.42,2.12,'nickel'),
                    (260.,18.4,4.58,'steel'),(262.7,16.7,1.25,'rubber'),
                    (264.6,16.8,2.17,'nickel')]:
        Z(m,83.,39.,z,d,r,48)
    for a in range(0,360,45):
        with local((83.,39.,255.),a):
            X('rail',21.,0.,0.,5.15,2.69,12)
            X('zinc',24.17,0.,0.,2.21,2.43,6)
            X('iron',25.29,0.,0.,.51,1.12,6)
    with local((83.,39.,250.),-27.):
        Y('steel',0.,27.,0.,15.,4.52,19)
        Y('slat',0.,32.01,0.,3.36,6.12,6)
        Y('rubber',0.,34.6,0.,1.39,4.31,16)
        Y('nickel',0.,36.37,0.,2.28,4.88,21)
        Y('rail',0.,38.33,0.,2.4,4.6,6)
        Y('zinc',0.,39.71,0.,1.29,3.48,26)
    Z('steel',*RIM[:2],246.,5.2,2.83,19)
    Z('rubber',*RIM[:2],243.78,1.2,2.69,20)
    Z('nickel',*RIM[:2],243.21,.55,2.44,20)
    Z('iron',*RIM[:2],242.99,.41,1.84,19)
    bead(RIM+[.87,-.44,-.05],.291,True,True)
    bead(RIM+[-1.33,.11,.014],.19,True,True)
    # Liquid which has already run down the shoulder stops on the spill tray.
    path=np.array([[101.16,77.9,223.5],[102.21,80.22,222.15],[104.1,84.37,219.65],
                [105.63,88.97,216.12],[105.83,89.3,214.02],
                [105.54,89.58,208.4],[106.,89.39,198.6],[107.7,88.56,191.4]])
    hose('wetSkin',path,.428,8)
    for i in (2,4,5,7):bead(path[i],.489 if i%2 else .356,False,True)
    pool(108.,105.,122.64,15.61,8.23,phase=3.,rot=-11.,thickness=.136)
    for i in range(6):pool(97.+3.84*i,116.+np.sin(i*3.62),122.61,.61+i*.063,.51,phase=i,rot=i*39.,thickness=.073)

def live_drops():
    # Only the preventive state uses this loop. The film has its own
    # parcel clock, including when paused or played in slow motion.
    for subtype in (9,10):
        anchor=RIM-[0.,0.,1.71 if subtype==9 else .27]
        with surface('S08 · seepage %d'%subtype,2710,False,family(8,256,64|8192|4|4096),
                motion=travel((3.1,17.6,-(DZ-1.7)),.741,.0,subtype),pivot=anchor,ao=False):
            bead(anchor,.739 if subtype==9 else 1.,subtype==10)
