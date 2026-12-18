"""Cooling and compressor plant, service galleries and insulated lines."""
from campus_buildings import *
def rack_pipe(a,b,h=656.,pitch=664.,posts=None):
    length=math.dist(a,b)
    with local([a[0],a[1],0.],math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))):
        n=math.ceil(length/183.)
        for s in (-1.,1.):
            for k in (0.,1.):
                B('rail',length*.5,113.*s,h-47.+k*122.,length,13.,16.)
                B('ash',length*.5,113.*s,h-43.+k*122.,length,18.,6.)
            for j in range(n):
                x,y=j*length/n,(j+1)*length/n
                tube('alu',(x,s*113.,h+69. if j%2 else h-44.),(y,s*113.,h-44. if j%2 else h+69.),5.3,6)
            for u in (posts if posts is not None else np.linspace(17.,length-19.,max(2,math.ceil(length/pitch)+1))):
                B('cement',u,s*111.,34.,52.,52.,68.,2.)
                B('rail',u,s*111.,h*.48,17.,25.,h*.97)
                for k in (-1.,1.):B('ash',u+11.*k,s*111.,h*.47,5.,29.,h*.96)
                B('dark',u,s*111.,108.,32.,32.,82.)
                for z in (82.,127.):B('saffron',u,s*111.,z,33.,33.,22.)
        for j in range(n+1):B('rail',j*length/n,0.,h-38.,11.,235.,12.)
        for i,(u,r,m,band) in enumerate([(-75.,21.,'slat','bay'),(-13.,31.,'frost','mint'),(46.,14.,'teal','sea'),(81.,10.,'alu','saffron')]):
            z=h-31.+r
            X(m,length*.5,u,z,length,r,12)
            for j in range(0,n,2):
                X('rail',j*length/n+23.,u,z,8.,r+3.,12)
                X(band,j*length/n+45.,u,z,24.,r+.85,12)
def tower_ladder(x,y,z0,h,yaw=0.):
    with local([x,y,z0],yaw):
        for s in (-1.,1.):Z('zinc',33.,s*32.,h*.5,h,3.2,7)
        for j in range(20,int(h),32):Y('zinc',33.,0.,j,64.,1.9,6)
        for j in range(230,int(h),117):
            ring('rail',(33.,0.,j),41.,44.,5.,2,14,180,-90)
            for s in (-1.,1.):
                X('rail',18.,s*42.,j,36.,3.,6)
        for a in (-1.,0.,1.):
            Z('zinc',33.+42*cos(a),42*sin(a),(230+h)*.5,h-230,2.1,6)
def coolant(x,y,z,id_):
    with local([x,y,z]):
        Z('rail',0.,0.,22.,44.,177.,24)
        Z('cement',0.,0.,41.,46.,162.,24)
        Z('alu',0.,0.,118.,116.,152.,24)
        Z('cladding',0.,0.,428.,595.,152.,32)
        Z('frost',0.,0.,749.,55.,152.,32,r2=128.)
        Z('slat',0.,0.,788.,31.,128.,32,r2=83.)
        Z('rail',0.,0.,812.,22.,61.,16)
        Z('alu',0.,0.,855.,68.,29.,12)
        Z('frost',0.,0.,886.,11.,39.,12)
        for j in (132.,283.,465.,645.,729.):
            Z('alu',0.,0.,j,8.,154.,28)
        for j,m in [(196.,'mint'),(219.,'mint'),(636.,'baydark')]:
            Z(m,0.,0.,j,16.,154.,32)
        badge('Air' if id_ else 'Pumps',0.,155.,521.,164.,55.,90.,'baydark',7.)
        badge('C17' if id_ else 'C18',0.,155.,404.,111.,52.,90.,'baydark',7.)
        Z('alu',0.,0.,286.,2.,155.,16)
        tube('alu',(0.,-114.,664.),(0.,-206.,664.),21.,12)
        Z('zinc',0.,-204.,703.,84.,21.,12)
        Y('mint',0.,188.,131.,94.,17.,12)
        for i in (169.,217.):Y('rail',0.,i,131.,7.1,25.,12)
        X('mint',105.,228.,131.,219.,17.,12)
        Z('rail',193.,228.,62.,115.,17.,10)
        tower_ladder(143.,0.,55.,786.)
def cooling_cab(x,y,z):
    with local([x,y,z]):
        for a in (-1.,1.):
            for b in (-1.,1.):B('rail',a*154.,b*166.,61.,21.,21.,122.)
        B('slat',0.,0.,224.,395.,413.,262.)
        B('cladding',0.,0.,346.,403.,423.,26.)
        for a in range(4):
            with local([0.,0.,0.],a*90.):
                flue(0.,229.,338.,165.,207. if a%2 else 197.,True)
        Z('alu',0.,0.,392.,75.,169.,24,r2=154.)
        Z('rail',0.,0.,428.,11.,161.,24)
        Z('shadow',0.,0.,435.,8.,146.,24)
        ring('ash',(0.,0.,447.),143.,157.,23.,2,24)
        for a in range(12):
            Z('zinc',149.*cos(a*pi/6),149.*sin(a*pi/6),468.,41.,3.,6)
        ring('alu',(0.,0.,484.),146.,154.,9.,2,24)
        for t in (-1.,1.):
            Y('blue' if t<0 else 'mint',t*66.,-146.,69.,434.,27.,12)
            Z('blue' if t<0 else 'mint',t*66.,-344.,39.,95.,27.,12)
def energy():
    with layer('E1Works','solid',True,'E1'):
        with local([-571.,-5840.,0.],90.):
            span(-1649.,1649.,834.,'motor')
            trim(3298.,834.,'motor')
            for j in range(-3,4):
                flue(468.*j,488.,325.,151.,13.,True)
                if j in (-1,2):
                    with local([0.,468.*j,0.]):loading(293.,308.,'Air' if j<0 else 'Pumps','motor',False)
                if j in (-2,0,1,3):glass(466.*j,201.,257.,148.,3,2,x=9.)
            service(9.,-1401.,'Control','mint')
            badge('E1',26.,-11.,741.,537.,137.,0.,'dark',15.)
            for u in (-1580.,-676.,338.,1531.):downpipe(u,832.,38.)
        for x,a in ((-2220.,180.),(1078.,0.)):
            with local([x,-6661.,0.],a):
                ribbed(1642.,834.,0.,502.,'motor')
                badge('E1',22.,-22.,722.,372.,109.,0.,'dark',15.)
        with local([-571.,-7482.,0.],-90.):
            ribbed(3298.,834.,0.,551.,'motor')
        B('ash',-571.,-6661.,828.,3319.,1663.,28.)
        for x in (-2211.,1072.):B('rail',x,-6661.,866.,22.,1660.,77.)
        for y in (-5844.,-7484.):B('rail',-571.,y,866.,3311.,22.,77.)
        for x in (-1720.,-1150.,-580.,-10.,560.):
            cooling_cab(x,-6380.,844.)
        for x in (-2115.,-1547.,-976.):
            roofvent(x,-7130.,842.,194.,135.)
        for i,x in enumerate((31.,511.)):
            with local([x,-7070.,841.]):
                H=1429.+i*305.
                Z('rail',0.,0.,84.,165.,117.,24)
                Z('slat',0.,0.,H*.5,H,91.,24,r2=65.)
                for v in (.58,.72,.86,.98):Z('rust',0.,0.,v*H,99.,92.-v*26.,24)
                Z('shadow',0.,0.,H+46.,4.,61.,24)
                ring('ash',(0.,0.,H-176.),62.,139.,14.,2,24)
                for j in range(16):
                    Z('rail',134.*cos(j*pi/8),134.*sin(j*pi/8),H-132.,94.,3.5,6)
                ring('saffron',(0.,0.,H-83.),130.,137.,7.,2,24)
                Z('tail',0.,134.,H-72.,17.,7.,8)
                tower_ladder(85.,0.,105.,H-272.)
        # Outdoor switchgear on the west yard.
        for i in range(4):
            y=-6448.-i*241.
            B('cement',-2709.,y,26.,411.,236.,52.)
            B('cladding',-2709.,y,169.,319.,224.,246.)
            B('rail',-2709.,y,305.,328.,231.,17.)
            for a in (-1.,1.):
                with local([-2709.+161.*a,y,0.],0. if a>0 else 180.):
                    flue(0.,99.,174.,46.,6.)
                    badge('Warning',13.,0.,198.,71.,66.,0.,'rail',3.)
        for u in (1529.,2040.,2551.):coolant(u,-6527.,0.,u<2500.)
        postrail((1217.,-6041.),(2977.,-6041.))
        postrail((1188.,-6041.),(1188.,-7067.))
        postrail((2960.,-6041.),(2960.,-7201.))
        stand('Control',1698.,-6048.,160.,154.,47.)
        postrail((-2963.,-5968.),(-2331.,-5968.))
        stand('Panel',-2664.,-5968.,160.,173.,61.)
    with layer('Galleries','solid',True,'E1'):
        rack_pipe((-3749.,-5966.),(-2220.,-5966.),678.,posts=(196.,1312.))
        rack_pipe((1074.,-6729.),(3629.,-6729.),714.,posts=(121.,1836.,2330.))
        rack_pipe((-679.,-5838.),(-679.,-3500.),653.,posts=(252.,2090.))
        for t in (-1.,1.):badge('Air',-679.+125.*t,-4773.,679.,232.,66.,0 if t>0 else 180,'rail',7.)
    with layer('E1Stations','solid',True,'E1',dist=7620.):
        for u in [993.,-1239.]:
            for j in range(4):
                x=u+j*99.
                Z('sea' if u>0 else 'bay',x,-7834.,96.,184.,38.,12)
                for z in (5.,52.,137.,184.):Z('rail',x,-7834.,z,5.,39.,12)
                Z('alu',x,-7834.,192.,18.,10.,8)
        for x in (-8230.,8220.):
            with local([x,-5170.,0.],90.):
                B('cement',0.,0.,25.,811.,407.,50.)
                for j in (-1.,1.):
                    B('ash',191.*j,0.,152.,367.,355.,216.)
                    Z('rail',191.*j,0.,393.,318.,93.,18)
                    for k in range(11):
                        Z('alu',191.*j,0.,285.+23.*k,13.,123.,18)
                    B('slat',191.*j,0.,585.,328.,322.,99.)
                    badge('Warning',193.*j,179.,149.,63.,51.,90.,'dark',6.)
                postrail((-463.,263.),(466.,263.))
                postrail((-463.,-263.),(-463.,263.))
                postrail((466.,-263.),(466.,263.))
    db['fanBank']=[[x,-6380.,844.+455.] for x in (-1720.,-1150.,-580.,-10.,560.)]
