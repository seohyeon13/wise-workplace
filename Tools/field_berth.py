"""Deck fittings, hull loft and quay for the Haejin Horizon. All lengths in cm."""
from field_units import *
from field_lines import *
palette.update(underbody=(.051,.084,.109,.16,17.447),keelSteel=(.019,.05,.068,.16,.422),
  shipIvory=(.78,.772,.657,.12,.48),canvas=(.295,.276,.226,.024,.81),
  deckGreen=(.037,.164,.127,.16,.52),tealBlack=(.021,.055,.067,.266,.494),
  rescue=(.864,.117,.009,.071,.479),rubberBoat=(.015,.02,.021,.09,.645),
  bridgeBlue=(.018,.067,.078,.466,1.235),deckOchre=(.733,.437,.1,.18,.536),
  washDeck=(.189,.055,.029,.17,.628),hatchGray=(.357,.39,.411,.187,.512))
# The installed accommodation ladder and both sides of its landing have
# no rail or bight of line crossing their approach.
LINES=[(-1907,143,156.),(2703,3634,152.),(12810,13044,131.),(15437,13944,144.),(17756,14644,154.)]
def basis(x,z,s):
    a=outward(x-1.,z,s)
    b=outward(x+1.,z,s)
    return math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))
def shell():
    world.d['shell']=1
    # A full-width transom turns in underneath the poop. The ends, bottom
    # and deck share vertices with the side surface rather than approximate
    # rectangle end plates. No doubled, reversed faces.
    levels=[-1149.94,-1131.,-1080.,-1000.,-891.,-730.,-570.,-470.,-392.,-322.,-246.,-163.,-70.,0.,70.,153.,230.,309.,392.,485.,560.,600.,642.]
    def row(x,s):
        _,_,k=dims(x)
        return [outward(x,z+k*(max(0.,z)/DECK)**3,s) for z in levels]
    sides={}
    for s in (-1,1):
        p=np.asarray([row(x,s) for x in FRAMES[:,0]])
        uv=np.asarray([[cloth(t,z,s) for _,_,z in r] for t,r in zip(LENGTHS,p)])
        skin('underbody',p[::s],True,uv[::s])
        sides[s]=p
        xs,b,_,_=FRAMES[0]
        arc=sides[s][0]
        centre=arc.copy();centre[:,1]=0.
        # On the stern, rise crossed with +Y points towards -X.
        trans=np.array([centre,arc])
        tuv=np.asarray([[cloth(t,z,s) for _,_,z in r] for t,r in zip((0.,b),trans)])
        skin('underbody',trans[::s],True,tuv[::s])
    skin('keelSteel',[sides[1][-1],sides[-1][-1]],False)
    skin('merlot',np.stack([sides[-1][:,0],sides[1][:,0]],axis=1),False)
    skin('greenDeck',np.stack([sides[1][:,-1],sides[-1][:,-1]],axis=1),False)
    # Rolled gunwale and wash strake. The stern is no longer see-through.
    for s in (-1,1):
        hose('keelSteel',[deckline(x,s,-6.,-1.) for x in FRAMES[:,0]],9.1,10)
        hose('darkSteel',[deckline(x,s,-17.,-1.) for x in FRAMES[:,0]],3.4,6)
    Y('keelSteel',-285.,0.,DECK-6.,1514.,9.1,10)
    for i,(a,b) in enumerate(zip(SPANS,SPANS[1:])):
        if a[0]>=15008:continue
        count=math.ceil((b[0]-a[0])/221)
        for j in range(count):
            x=a[0]+(b[0]-a[0])*(j+.5)/count
            hit(x,0.,DECK-65.,(b[0]-a[0])/count+14.,2.*dims(x)[0],130.,trace=0)
    chart('ship',7930,0,16220,2856,0,'','ship')
    pin('석탄 운반선',7360,-853,'teal')
    # Scupper lips project from the flared plating. Their location matches
    # the dark mineral streaks in the developed hull paint.
    for s in (-1,1):
        for x,z in DRAINS:
            with local(outward(x,z,s),basis(x,z,s)):
                Y('keelSteel',0,0,0,29.,29.,18)
                Y('shadow',0,15.*s,0,4.,20.,18)
                ring('rail',(0.,14.*s,0.),17.,24.,10.,1,22)
                ring('darkSteel',(0.,9.*s,0.),24.,33.,6.,1,20)
                for k in range(4):
                    a=k*math.pi*.5+.65
                    Y('steel',28.*sin(a),12.2*s,28.*cos(a),3.,1.6,6)
        # Flush measuring plates near the waterline.
        for x in (2146.,7362.,11031.,13276.):
            for z in (-205.,-124.):
                with local(outward(x,z,s),basis(x,z,s)):
                    B('darkSteel',0.,0.,0.,89.,7.,24.)
                    B('alu',0.,3.*s,0.,63.,13.,16.,2.2)
    # Bulbous stem below the ballast waterline, framed into the keel.
    X('oxide',15879.,0.,-769.,1292.,248.,21,r2=190.)
    X('oxide',16578.,0.,-769.,152.,190.,21,r2=123.)
    X('merlot',16673.,0.,-769.,53.,123.,21,r2=26.)
def ship_rail(a,b,base,h=108.,m='shipIvory',collide=False):
    # Spun steel stanchions and two thinner intermediate rails.
    dx,dy=b[0]-a[0],b[1]-a[1];length=math.hypot(dx,dy)
    if length<11.:return
    with local((a[0],a[1],base),math.degrees(math.atan2(dy,dx))):
        for j,x in enumerate(np.linspace(0.,length,math.ceil(length/184.)+1)):
            B('rail',x,0.,4.,8.7,9.6,8.)
            B(m,x,0.,.5*h,5.,5.9,h)
            if j%4==1:
                tube_leg((x,0.,h*.75),(x+29.,0.,2.),3.3,m)
        for z,r in [(h*.37,1.68),(h*.68,1.89),(h,2.54)]:X(m,length*.5,0.,z,length+3.,r,7,cap=False)
        if collide:hit(length*.5,0.,h*.5,length+5.,9.,h,trace=3)
def bitt(x,y,z,cap=False):
    with local((x,y,z)):
        B('keelSteel',0.,0.,9.,186.,82.,18.,3.)
        for t in (-48.,48.):
            Z('dark',t,0.,49.,73.,22.,15)
            Z('iron',t,0.,18.,11.,27.,14)
            Z('darkSteel',t,0.,87.,9.,30.,15,r2=28.)
            Z('stripe' if cap else 'dark',t,0.,94.,9.,29.,15,r2=25.)
def warping_drum(x,y,z,yaw=0.,m='washDeck',double=True):
    with local((x,y,z),yaw):
        B(m,0.,0.,12.,221.,(462 if double else 269),24.,7.)
        for side in ([-1,1] if double else [0]):
            with local((0.,111.*side,0.)):
                Y('darkSteel',0.,0.,98.,248.,23.,10)
                for s in (-1,1):
                    B('darkSteel',0.,s*91.,58.,92.,19.,99.)
                    Y(m,0.,s*91.,98.,24.,55.,12)
                    Y('iron',0.,s*75.,98.,10.,89.,18)
                    Y(m,0.,s*69.,98.,9.,88.,18)
                Y('sand' if side<1 else 'slat',0.,0.,98.,127.,61.,16)
                for v in range(-59,63,10):Y('canvas',0.,v,98.,3.,63.,14,cap=False)
                Y('darkSteel',0.,-118.,98.,42.,37.,13,r2=28.)
                Y('rail',0.,-141.,98.,11.,45.,14)
                X('stripe',96.,50.,121.,131.,3.,7)
                tube_leg((153.,50.,121.),(93.,50.,35.),6.,'deckOchre')
        B('shipIvory',-65.,34.,103.,74.,117.,102.,5.)
        for v in (-23.,23.):Z('wire',-65.,v+34.,164.,33.,4.,7)
def roller_chock(x,s):
    xx,y,z=deckline(x,s,0.,28.)
    angle=basis(x,DECK,s)
    with local((xx,y,z),angle):
        B('keelSteel',0,0,18.,209.,83.,36.)
        B('iron',0.,0.,37.,200.,91.,8.)
        for q in (-1,1):
            Z('rail',q*69.,0.,75.,89.,19.,16)
            Z('alu',q*69.,0.,77.,64.,20.,14,cap=False)
            Z('darkSteel',q*69.,0.,113.,16.,25.,13)
            Z('saffron',q*69.,0.,123.,8.,17.,11)
        X('darkSteel',0.,0.,48.,115.,10.,11)
        B('iron',0.,0.,125.,182.,19.,9.)
        hit(0,0,57.,189.,84.,119.,trace=3)
def hawser(start,end,sag=48.):
    # A parabolic sag along the exposed span. Multiple strands visibly
    # wrap around the shore post instead of disappearing into the deck.
    a=np.asarray(start);b=np.asarray(end)
    t=np.linspace(0.,1.,31)[:,None]
    p=a*(1.-t)+b*t-4.*t*(1.-t)*np.array([0.,0.,sag])
    hose('sand',p,5.31,10)
    east=g.unit(np.cross([0.,0.,1.],b-a));normal=g.unit(np.cross(b-a,east))
    for k in [0.,math.pi]:
        u=np.linspace(0.,np.linalg.norm(b-a)/8.,125)
        tt=np.linspace(0.,1.,125)[:,None]
        q=a*(1.-tt)+b*tt-4.*tt*(1.-tt)*np.array([0.,0.,sag])
        hose('canvas',q+4.67*(np.cos(u+k)[:,None]*east+np.sin(u+k)[:,None]*normal),1.09,4)
def quay_ropes():
    for bollard,x,recess in LINES:
        a=np.array([bollard+32.,-8636.,77.])
        b=np.array(deckline(x,1,76.,27.))
        b[1]+=BOAT
        lead=g.unit(np.cross([0.,0.,1.],b-a))
        for q in (-1.,1.):
            qa=a+53.*q*lead
            qb=b+16.*q*lead
            hawser(qa,qb,37. if bollard==2703 else 52.)
            # The eye turns behind each post.
            qb2=b+8.*q*lead
            qb2[1]-=recess-42.
            qb2[2]-=14.
            tube('sand',qb,qb2,5.4,8)
        angle=math.atan2(lead[1],lead[0])
        rim=[a+53.*np.array([cos(angle-t),sin(angle-t),0.]) for t in np.linspace(0.,pi,19)]
        hose('sand',rim,6.8,9)
        for j in (-1,1):
            for z in (45.,58.):
                ring('sand',(bollard+32.+j*32.,-8636.,z),37.5,46.,9.,2,14)
def bulwark(xs,s,rise=0.,high=102.,color='keelSteel'):
    for x0,x1 in zip(xs,xs[1:]):
        p=deckline(x0,s,rise,-1.)
        q=deckline(x1,s,rise,-1.)
        upper=deckline(x1,s,rise+high,-1.)
        left=deckline(x0,s,rise+high,-1.)
        face(color,[p,q,upper,left][::-s])
        i,j=deckline(x0,s,rise+high,7.),deckline(x1,s,rise+high,7.)
        u,v=deckline(x0,s,rise,7.),deckline(x1,s,rise,7.)
        face('rail',[u,v,j,i][::s])
        tube_leg(left,upper,16.,'darkSteel')
        tube_leg(u,i,10.,color)
        tube_leg((u[0],u[1]-s*37,u[2]),i,8.,'darkSteel')
def walkrails():
    # Split each side at the roller fairleads. The inboard walkway remains
    # clear at the visitor gangway and along the CO2 room access.
    for s in [-1,1]:
        bulwark([-285.,-277.,-223.,-107.,11.],s)
        cut=[x for _,x,_ in LINES]
        stops=[(x-107.,x+107.) for x in cut]
        if s==1:stops.append((966.,1581.))
        starts=[11.]+[p[1] for p in sorted(stops)]
        ends=[p[0] for p in sorted(stops)]+[14942.]
        for a,b in zip(starts,ends):
            if b<=a:continue
            pts=[a]+[float(x) for x in (486.,945.,1390.,2155.,12716.,13642.,14171.,14726.) if a+18.<x<b-18.]+[b]
            for x,y in zip(pts,pts[1:]):
                ship_rail(deckline(x,s,0.,21.),deckline(y,s,0.,21.),DECK,109.,'shipIvory',True)
        for shore,x,gap in LINES:
            roller_chock(x,s)
            b,_,r=dims(x)
            bitt(x,(b-gap)*s,DECK,True)
            hit(x,(b-gap)*s,DECK+53.,196.,93.,107.,trace=3)
    # Aft bulwark, service lane and mooring winches.
    B('keelSteel',-285.,0.,DECK+51.,17.,1515.,103.)
    hit(-279.,0.,DECK+54.,28.,1517.,113.,trace=3)
    for s in (-1.,1.):
        for k in range(1,5):
            tube_leg((-249.,s*k*177.,DECK),(-276.,s*k*177.,DECK+103.),14.,'rail')
        warping_drum(131.,s*689.,DECK,179.,'deckGreen',False)
        hit(131.,s*689.,DECK+86.,271.,337.,176.,trace=3)
        for i in (0.,1.):surface_xy('stripe',176.,s*(468.+i*415.),DECK+1.1,691.,7.)
def stockless(x,s):
    # The anchor crown projects out of the hawse. The low point is
    # above the anti-fouling stripe, not hanging suspended in mid-air.
    z=349.
    with local(outward(x,z,s),basis(x,z,s)):
        Y('keelSteel',0.,0.,6.,242.,95.,23,r2=94.)
        ring('rail',(0.,s*119.,6.),65.,99.,43.,1,24)
        Y('shadow',0.,s*117.,5.,17.,66.,19)
        tube('darkSteel',(5.,72.*s,31.),(-21.,156.*s,-106.),27.,11)
        B('darkSteel',-23.,159.*s,-111.,241.,77.,61.,14.)
        X('iron',-24.,159.*s,-111.,274.,21.,13)
        for q in (-1,1):
            a=(-23.+119.*q,161.*s,-108.)
            b=(-17.+169.*q,116.*s,16.)
            tube('iron',a,b,38.,8,r2=16.)
            tube('rail',(-18.+131.*q,149.*s,-51.),(-14.+164.*q,116.*s,41.),21.,6,r2=6.)
def forecastle():
    x0=14934.
    xx=np.r_[x0,FRAMES[FRAMES[:,0]>x0,0]]
    # Raised forecastle with continuous plating. The inner bulwark
    # is cut back at the centre to meet the mooring fairlead.
    zoff=229.
    for s in [-1,1]:
        p=np.asarray([[deckline(x,s,0.),deckline(x,s,zoff)] for x in xx])
        uv=np.asarray([[cloth(hull_s(x),z,s) for _,_,z in r] for x,r in zip(xx,p)])
        skin('underbody',p[::s],True,uv[::s])
        hose('keelSteel',[deckline(x,s,zoff-5.,-1.) for x in xx],9.,8)
        bulwark(xx[::2].tolist()+([xx[-1]] if len(xx)%2==0 else []),s,zoff,102.)
        stockless(15976.,s)
        # A pair of windlasses and slightly splayed chain guides.
        with local((15345.,628.*s,DECK+zoff+12.),-19.*s):
            warping_drum(0.,0.,0.,0.,'washDeck')
            B('rail',356.,-62.*s,32.,221.,104.,61.)
            for i in range(19):
                if i%2==0:ring('iron',(94.+18.*i,-61.*s,85.-i*.24),8.,16.,12.,1,9)
                else:ring('shadow',(94.+18.*i,-61.*s,85.-i*.24),8.,15.,13.,2,9)
            Z('keelSteel',445.,-61.*s,46.,98.,52.,15)
            ring('rail',(445.,-61.*s,96.),32.,62.,13.,2,18)
        bitt(15529.,s*893.,DECK+zoff+16.,True)
        bitt(16018.,s*422.,DECK+zoff+45.)
        # Inclined steel companionways on the aft side of the break.
        for j in range(13):
            B('slat',14632.+24.4*j,896.*s,DECK+9.+17.6*j,27.,97.,6.)
        for y in (896.*s-48.,896.*s+48.):
            tube_leg((14618.,y,DECK-8.),(14947.,y,DECK+224.),12.,'rail')
            for u in (0.,.5,1.):
                Z('shipIvory',14623.+u*309.,y,DECK+57.+222.*u,115.,3.,7)
            tube('shipIvory',(14621.,y,DECK+111.),(14938.,y,DECK+339.),3.3,8)
        hit(14781.,896.*s,DECK+109.,336.,117.,244.,trace=2)
    half=dims(x0)[0]
    B('keelSteel',x0,0.,DECK+zoff*.5,13.,2.*half,zoff)
    for y in range(-1120,1121,113):B('rail',x0-8.,y,DECK+114.,19.,10.,228.)
    ship_rail((x0,-816.),(x0,816.),DECK+zoff)
    skin('deckGreen',[[deckline(x,1,zoff),deckline(x,-1,zoff)] for x in xx])
    X('keelSteel',16620.,0.,DECK+324.,19.,19.,9)
    B('keelSteel',16620.,0.,DECK+269.,12.,44.,262.)
    hit(15749.,0.,DECK+192.,1644.,half*2,388.,trace=2)
    with local((15991.,0.,DECK+zoff+37.)):
        # Foremast, guy stays, deck floodlight brackets, centre hatch.
        B('darkSteel',-536.,0.,39.,244.,216.,84.,11.)
        B('rail',-534.,0.,86.,253.,237.,19.,4.)
        for s in (-1.,1.):
            tube('shipIvory',(0.,0.,621.),(-495.,s*465.,4.),3.,6)
            tube('shipIvory',(0.,0.,959.),(227.,s*281.,66.),3.,6)
            Y('shipIvory',0.,s*121.,827.,242.,7.,8)
            B('rail',29.,s*191.,814.,61.,52.,49.,5.)
            B('pvcWhite',+59.,s*191.,814.,4.,42.,39.)
            B('ice',0.,s*212.,872.,56.,7.,94.)
            tube_leg((-49.,14*s,9.),(-22.,12*s,991.),4.8,'shipIvory')
        for k in range(31):
            Y('shipIvory',-49.+k*.88,0.,43.+30.*k,41.,2.2,5)
        Z('shipIvory',0,0,536.,1111.,26.,15,r2=10.)
        Z('keelSteel',0,0,75.,158.,37.,16,r2=31.)
        Z('rail',0,0,1091.,53.,28.,12)
        Z('ice',0,0,1136.,49.,17.,10)
        Z('wire',0,0,1214.,121.,4.,7,r2=2.)
        for z,r in [(493.,85.),(963.,61.)]:
            Z('slat',0.,0.,z,12.,r,14)
            for k in range(7):
                a=k*math.pi*2./7.
                Z('shipIvory',r*cos(a),r*sin(a),z+51.,101.,3.,5)
            ring('shipIvory',(0.,0.,z+99.),r-3.,r+2.,5.,2,14)
def hull():
    shell()
    walkrails()
    forecastle()
