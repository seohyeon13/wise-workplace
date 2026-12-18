"""Ship blocks on keel supports in an operating graving dock."""
from field_pier import *
palette.update(redPrimer=(.369,.092,.054,.184,.59),primed=(.225,.057,.029,.191,.657),
     redShop=(.211,.056,.04,.252,.587),shipGray=(.369,.419,.432,.199,.487))
OFFSETS=np.array([
    [-1671.,1092.,242.,.751],[-1512.,1307.,389.,.742],[-1288.,1443.,569.,.614],
    [-962.,1576.,734.,.518],[-364.,1681.,946.,.289],[270.,1762.,1167.,.153],
    [927.,1832.,1454.,.134],[2011.,1932.,1641.,.061],[3197.,1989.,1731.,.014],
    [4417.,2019.,1774.,0.],[9191.,2019.,1774.,0.],[11002.,1965.,1710.,.036],
    [12689.,1779.,1421.,.158],[13432.,1551.,1139.,.169],[14086.,1290.,890.,.24],
    [14918.,968.,538.,.31],[15612.,611.,313.,.42],[16193.,297.,104.,.59]],float)
H=1751.
def width(x,z):
    top,floor,cut=(np.interp(x,OFFSETS[:,0],a) for a in OFFSETS[:,1:].T)
    t=np.clip(z/H,0.,1.)
    # Flat bottom, radiused bilge and a relatively upright topside.
    curve=math.sqrt(max(0.,1.-(1.-min(1.,t*4.57))**2))
    low=floor+curve*(top-floor)
    return low*(1.-cut*(1.-t)**1.45)
def slab_x(x,z):
    t=min(1.,z/1019.)
    return x+min(1.,max(0.,(1061.-x)/2732.))**1.53*915.*(1.-t**1.25)
def shipyard_scaffold(x0,x1,s,levels=3,base=329.):
    # Cantilever brackets, plank decks, ladders and outer diagonals.
    length=x1-x0;count=math.ceil(length/248.)
    xs=np.linspace(x0,x1,count+1)
    wh=max(width(x0,1478.),width(x1,1478.))+106.
    with local((x0,s*wh,base)):
        for j in range(levels):
            xyz=225.*j
            B('rail',length*.5,0.,xyz,length+12.,133.,22.)
            for v in (-41.,0.,41.):B('wood2',length*.5,v,xyz+16.,length+11.,39.,11.)
            for h in (26.,72.,129.):
                X('saffron' if h>74. else 'slat',length*.5,66.*s,xyz+h,length+15.,4.,6)
        for i,x0a in enumerate(xs):
            u=x0a-x0;v=width(x0a,base)
            for t in (-58.,58.):
                Z('slat',u,s*t,(levels*225.-74.)*.5,levels*225.-39.,4.6,7)
            tube_leg((u,58.*s,0.),(u,(v-wh-24.)*s,-131.),10.,'rail')
            if i%2==0:
                tube_leg((u,-62.*s,0.),(u,(v-wh-16.)*s,0.),13.,'darkSteel')
                tube_leg((u,-61.*s,225.*(levels-1)),(u,(v-wh-11.)*s,225.*(levels-1)),10.,'darkSteel')
            if i<count:
                for j in range(levels-1):
                    a=[u,s*71.,12.+225.*j];b=[xs[i+1]-x0,s*71.,237.+225.*j]
                    if (i+j)%2:a[2],b[2]=b[2],a[2]
                    tube('alu',a,b,4.,6)
        for q in (-31.,31.):Z('saffron',length-123.+q,78.*s,(levels-1)*111.,(levels-1)*225.+136.,5.,7)
        for j in np.arange(33.,(levels-1)*225.+109.,31.):X('slat',length-123.,78.*s,j,69.,4.,6)
def bulkhead(x,h,closed=False):
    # Distinct side tanks, the lower platform and upper girder leave an
    # actual opening through the centre of each transverse frame.
    b=width(x,h)
    gap=min(986.,b*.61)
    for s in [-1.,1.]:
        lo=width(x,164.)
        pts=np.array([[slab_x(x,201.),gap*s,195.],[slab_x(x,201.),(lo-5.)*s,195.],
            [slab_x(x,h),s*(b-6.),h],[slab_x(x,h),s*gap,h]])
        for flip in (-1,1):
            face('redShop' if flip==1 else 'primed',(pts+[flip*7.,0.,0.])[::flip*int(s)])
        count=max(2,int((b-gap)/94.))
        for j in np.linspace(0.,1.,count):
            u=gap+(lo-gap)*j
            v=gap+(b-gap)*j
            tube_leg((slab_x(x,209.)+11.,s*u,209.),(slab_x(x,h)+11.,s*v,h),18.,'oxide')
        B('redPrimer',x+21.,s*gap,h*.55,41.,24.,.9*h)
        if h>=570.:
            for k in range(3):
                v=s*(gap+(b-gap)*.5)
                Z('darkSteel',x+28.,v,296.+k*89.,29.,11.,10)
                X('wire',x+32.,v,301.+k*89.,11.,43.,13)
                ring('auburn',(x+39.,v,301.+k*89.),44.,51.,21.,0,14)
    if closed:
        B('redShop',x,0.,h*.5,36.,2.*gap,h)
        for v in np.arange(-gap+37.,gap,122.):B('redPrimer',x+27.,v,h*.5,23.,17.,h)
    B('redPrimer',x,0.,126.,48.,gap*2.1,173.)
    if h>621.:
        B('redShop',x,0.,h-92.,65.,gap*2.01,183.)
        for u in np.linspace(-gap+42.,gap-24.,13):B('redPrimer',x+38.,u,h-87.,17.,24.,151.)
        B('oxide',x,0.,h-193.,94.,gap*2.12,24.)
def plate_section(i,x0,x1,h,closed):
    n=math.ceil((x1-x0)/269.)+1
    xs=np.linspace(x0,x1,n)
    grid=[0.,15.,57.,121.,201.,292.,434.,695.,924.,1191.,1417.,1642.]
    levels=[z for z in grid if z<h-29.]+[h]
    tint0=['redPrimer','redShop','primed','oxide']
    for s in (-1,1):
        rows=np.array([[(slab_x(x,z),width(x,z)*s,z) for z in levels] for x in xs])
        inner=rows+np.array([0.,-s*9.,0.])
        for start in range(len(levels)-1):
            c=levels[start]
            if c>=675.:m=tint('redPrimer',.861+.113*((i+start)%3))
            else:m=tint('oxide',.89+.047*((i+start)%3))
            skin(m,rows[::s,start:start+2],True)
            if c in (201.,695.,1191.,1642.):
                hose('primed',rows[:,start,:],4.,6)
        skin('redShop',inner[::-s],True)
        hose('merlot',rows[0,:,:],7.,7)
        hose('redShop',rows[:,-1,:],14.,6)
        for ratio in np.linspace(.075,.925,9):
            j=x0+(x1-x0)*ratio
            # The inner stiffeners follow the turn of the bilge.
            start=0. if h<290. else 164.
            zpts=[z for z in levels if z>start]
            zpts.insert(0,start)
            points=[(slab_x(j,z),s*(width(j,z)-28.),z) for z in zpts]
            if not closed:
                for p,q in zip(points,points[1:]):tube_leg(p,q,37.,'redPrimer')
        if not closed and h>400.:
            for z in [300.,h*.711]:
                tube_leg((slab_x(x0,z),s*(width(x0,z)-37.),z),(slab_x(x1,z),s*(width(x1,z)-37.),z),27.,'redPrimer')
    skin('redShop',[[(slab_x(x,0.),s*width(x,0.),0.) for s in (-1.,1.)] for x in xs])
    if h>279.:
        skin('primed',[[(slab_x(x,173.),s*width(x,173.),173.) for s in (1.,-1.)] for x in xs])
    if not closed:
        for x in np.linspace(x0+79.,x1-47.,8):
            b=width(x,171.)
            if h>301.:
                Y('redPrimer',slab_x(x,171.),0.,181.,2.*b-67.,7.,6)
                for s in (-1,1):
                    tube_leg((slab_x(x,181.),s*b*.72,181.),(slab_x(x,311.),s*b*.874,314.),22.,'redPrimer')
            else:
                B('redPrimer',slab_x(x,93.),0.,91.,15.,b*1.934,174.)
                B('redShop',slab_x(x,164.),0.,176.,43.,b*1.93,12.)
        for s in [-.79,-.52,-.23,0.,.23,.52,.79]:
            if h>281.:lo=203.;sz=68.
            else:lo=89.;sz=161.
            a=(slab_x(x0,lo),s*width(x0,lo),lo)
            b=(slab_x(x1,lo),s*width(x1,lo),lo)
            tube_leg(a,b,32.,'oxide')
            tube_leg((a[0],a[1],lo+sz*.45),(b[0],b[1],lo+sz*.45),15.,'redPrimer')
        if h>461.:bulkhead(x0+28.,h-2.,False)
    else:
        if x0<1000.:
            skin('redShop',[[(x,s*width(x,h),h) for s in (1.,-1.)] for x in xs])
        else:
            for s in (-1.,1.):
                b=np.array([[(x,s*width(x,h),h),(x,s*1067.,h)] for x in xs])
                skin('primed',b[::int(s)])
                B('redPrimer',.5*(x0+x1),1062.*s,h+80.,x1-x0,37.,166.)
                B('oxide',.5*(x0+x1),1058.*s,h+163.,x1-x0,67.,19.)
                for x in np.arange(x0+115.,x1,169.):
                    tube_leg((x,1172.*s,h+11.),(x,1065.*s,h+143.),21.,'oxide')
            bulkhead(x0+45.,h+6.,i==3)
    chart('machine',.5*(x0+x1),0.,x1-x0,2.*width(.5*(x0+x1),h))
def bridge_block():
    # Open windows for a partially fabricated accommodation block.
    with local((244.,0.,H)):
        for level,(base,length,w) in enumerate([(0.,1581.,2042.),(257.,1447.,1962.),(514.,1447.,1881.),(771.,1112.,1624.)]):
            B('shipGray',0.,0.,base+9.,length+138.,w+227.,18.)
            B('primed',0.,0.,base+124.,length-63.,w-69.,224.)
            for s in (-1,1):
                for yaw in (0.,90.):
                    d=w if not yaw else length
                    y0=(length if not yaw else w)*.5*s
                    with local((0.,0.,0.),yaw):
                        for h,z in [(88.,58.),(41.,227.)]:
                            B('cladding' if level<=2 else 'redPrimer',y0,0.,base+z,25.,d,h)
                        for j,v in enumerate(np.linspace(-d*.5+72.,d*.5-72.,8)):
                            B('shipGray' if level<=2 else 'redShop',y0,v,base+151.,24.,d/8.-93.,143.)
                            B('keelSteel',y0-15.*s,v+d/16.,base+147.,14.,94.,103.)
                ship_rail((-length/2.,s*(w/2.+104.)),(length/2.,s*(w/2.+104.)),base+12.,97.,'deckOchre')
            for sign in (-1,1):
                tube_leg((-length*.5-58.,sign*w*.5,base+6.),(-length*.5-58.,sign*w*.5,base+271.),13.,'rail')
        B('redPrimer',0.,0.,1029.,1242.,1754.,43.)
        B('primed',-271.,123.,1169.,475.,604.,261.)
        for i in range(8):B('redPrimer',-258.,-161.+i*91.,1301.,466.,21.,53.)
        # Temporary work lift and column bracing.
        for s in (-1,1):
            for x in (-936.,-775.):Z('deckOchre',x,s*105.,581.,1163.,9.,7)
            for j in range(8):
                tube_leg((-936.,s*104.,j*143.),(-775.,s*104.,(j+1)*143.),8.,'slat')
                tube_leg((-775.,s*104.,j*143.),(-936.,s*104.,(j+1)*143.),8.,'slat')
        B('saffron',-1025.,0.,557.,177.,222.,221.,8.)
        B('nightGlass',-1027.,0.,598.,186.,223.,89.)
def blocks():
    # Aft finish, centre cargo bays, then incomplete bottom blocks forward.
    xs=[-1671.,-690.,785.,1364.,3275.,5237.,7241.,8961.,10339.,11435.,12761.,13936.,15048.,16193.]
    heights=[H,H,H,H,H,H,1538.,1242.,872.,571.,238.,216.,273.]
    for i,h in enumerate(heights):plate_section(i,xs[i],xs[i+1],h,i<6)
    for x,h,sign in ((xs[0],H,-1),(xs[-1],273.,1)):
        zz=np.linspace(0.,h,27)
        skin('primed',[[(slab_x(x,z),s*width(x,z),z) for s in (-1.,1.)] for z in zz[::sign]])
    # Visible engine-room platform, cross decks and cofferdams.
    for x in [1381.,3247.,5241.,7155.]:
        B('redShop',x,0.,H-29.,257.,2227.,62.)
        B('redPrimer',x,0.,H+83.,43.,2110.,165.)
        B('oxide',x,0.,H+154.,91.,2111.,22.)
        for a in (-855.,-591.,-143.,226.,699.):
            B('primed',x+30.,a,H+87.,36.,29.,159.)
    bridge_block()
    # Fabrication datum labels and manhole covers on the quay side.
    for x,num in [(1956.,'15'),(3891.,'14'),(6074.,'13'),(8181.,'12'),(9561.,'11')]:
        b=width(x,931.)
        for a in (-185.,185.):
            B('darkSteel',x+a,b+22.,989.,36.,102.,132.)
            B('slat',x+a,b+81.,1001.,39.,29.,133.)
        poster('D '+num+'    /    02',x,b+92.,1008.,429.,102.,90,'navy',t=9.)
        for j in range(4):B('chalk',x+129.-92.*j,b+95.,937.,31.,7.,13.)
    for x in (2294.,3476.,5662.,8086.):
        b=width(x,534.)
        Y('keelSteel',x,b+3.,516.,51.,82.,15)
        ring('iron',(x,b+24.,516.),78.,94.,35.,1,20)
        for j in range(4):B('redPrimer',x+85.-52.*j,b+51.,507.,13.,13.,153.)
    for s in (-1,1):
        shipyard_scaffold(682.,2712.,s,4,630.)
        shipyard_scaffold(4352.,5893.,s,3,1376.)
        shipyard_scaffold(7323.,8994.,s,3,374.)
        for u in [3472.,5159.,7053.]:
            b=width(u,H)
            # Duct sleeves, clamps and cable drops.
            B('saffron',u,(b+42.)*s,H+67.,91.,173.,131.)
            cord('wire',[(u,(b-281.)*s,H+38.),(u,(b+418.)*s,H+161.),
                         (u-163.,(b+113.)*s,H-467.),(u+157.,(b+72.)*s,439.)],11.,7)
            for t in [47.,86.]:
                cord('darkSteel',[(u+t,(b-91.)*s,H+38.),(u+t,(b+216.)*s,H+177.),
                      (u+t*2.,(b+67.)*s,H-336.),(u+t*2.-41.,(b+63.)*s,461.)],5.,6)
    for x in np.arange(882.,10047.,973.):
        for s in [-1,1]:
            tube_leg((x,s*2353.,-262.),(x,s*(width(x,438.)-31.),443.),36.,'rail')
            B('darkSteel',x,2353.*s,-242.,141.,145.,94.)
