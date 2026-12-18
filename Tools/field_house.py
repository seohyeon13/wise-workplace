"""Berth-facing architecture, navigation deck and rescue boat."""
from field_berth import *
def sill(x,y,z,w,h,yaw,mat='bridgeBlue',small=False):
    with local((x,y,z),yaw):
        B('rail',0.,0.,0.,12.,w+12.,h+9.)
        B('dark',5.,0.,0.,7.,w+6.,h+3.)
        B(mat,9.,0.,0.,3.9,w,h)
        B('cladding',8.,0.,h*.5+8.,21.,w+29.,6.)
        if not small:
            B('slat',11.,0.,-h*.5-6.4,18.,w+14.,6.)
            B('steel',12.,w*.28,-h*.39,6.,15.,6.)
def access(x,y,z,yaw):
    with local((x,y,z),yaw):
        B('rail',0.,0.,104.,14.,93.,208.)
        B('shipIvory',8.,0.,107.,9.,84.,193.,4.)
        X('iron',13.,0.,151.,8.,26.,15)
        X('marineGlass',18.,0.,151.,5.,20.,16)
        for h in (43.,147.,185.):
            B('steel',17.,39.,h,10.,7.,20.)
            B('iron',18.,-32.,h-8.,9.,18.,6.)
        X('iron',16.,-25.,94.,15.,5.,6)
        Y('darkSteel',23.,-16.,95.,26.,3.,6)
        B('rail',18.,0.,219.,51.,125.,9.)
        B('pvcWhite',24.,0.,211.,11.,62.,12.)
def external_stair(a,b,y,z,h,n=15):
    # One end bears on the landing of the next deck.
    dx=b-a;w=92.
    for i in range(n):
        t=(i+.5)/n
        B('slat',a+t*dx,y,z+h*(i+1)/n,abs(dx)/n+4.,w,4.)
    for sign in (-1,1):
        v=y+sign*w*.5
        tube_leg((a,v,z),(b,v,z+h),13.,'rail')
        for t in (0.,.5,1.):Z('shipIvory',a+t*dx,v,z+57.+t*h,112.,3.,6)
        for add in (59.,112.):
            tube('shipIvory',(a,v,z+add),(b,v,z+add+h),3.,7)
def accommodation():
    # Deckhouse core with continuous wing galleries and stair wells.
    levels=[(797.,2262.,887.),(812.,2236.,832.),(1082.,2236.,740.),
            (1253.,2236.,708.),(1371.,2236.,674.),(1437.,2236.,592.)]
    tone='shipIvory'
    zstep=269.
    y0=-160.
    for k,(a,b,d) in enumerate(levels):
        x=(a+b)*.5;z=k*zstep;length=b-a
        B(tone,x,y0,z+133.,length,2.*d,272.,12.,419.)
        B('cladding',x,y0,z+zstep-8.,length+95.,2*d+236.,22.)
        B('darkSteel',x,y0,z+zstep-17.,length+103.,2*d+243.,10.)
        for s in (-1.,1.):
            y=y0+s*d
            B('slat',x,y,z+13.,length+8.,16.,28.)
            B(tone,x,y+s*122.,z+zstep,length+108.,10.,35.)
            B('deckGreen',x,y+s*51.,z+zstep+3.,length+74.,131.,7.)
            # Legible row of cabins broken by a service door and ventilation.
            recess=a+105.
            access(recess,y,z+8.,s*90.)
            for j,u in enumerate(np.linspace(a+292.,b-88.,min(6,round(length/182.)))):
                kind='nightGlass' if (j+k)%3==1 else 'marineGlass' if j%2 else 'blueGlass'
                if j==1 and k==0:
                    B('dark',u,y,z+121.,131.,13.,122.)
                    for h in range(72,186,14):B('cladding',u,y+7.*s,z+h,125.,12.,5.)
                else:sill(u,y,z+159.,83.,78.,s*90.,kind,k>0)
            if k<5:
                ship_rail((a+306.,y+115.*s),(b+39.,y+115.*s),z+zstep+11.,101.)
                ship_rail((a-42.,y+115.*s),(a+21.,y+115.*s),z+zstep+11.,101.)
            if k==0:
                for pos in (a-12.,a+509.,a+972.,b+11.):
                    Z(tone,pos,y+107.*s,z+129.,258.,5.,6)
                X('slat',x,y+36.*s,z+217.,length,9.,9)
                X('darkSteel',x,y+36.*s,z+201.,length,4.,7)
            # Window drip caps, pipe downcomers and brackets.
            for u in [a+222.,b-211.]:
                Z('pvcWhite',u,y+s*22.,z+130.,268.,6.,8)
                for h in [70.,185.]:B('steel',u,y+s*14.,z+h,16.,34.,6.)
            for u in np.linspace(a,b,6):
                tube_leg((u,y,z+182.),(u,y+s*107.,z+251.),9.,'cladding')
            for front in [False,True]:
                xx=b if front else a
                for j,v in enumerate(np.linspace(.2*d,.819*d,3)):
                    sill(xx,y0+s*v,z+154.,87.,76.,0. if front else 180.,
                        'marineGlass' if j%2 else 'nightGlass',True)
        if k<5:
            a2,b2,d2=levels[k+1]
            for s in (-1.,1.):
                y=y0+(d+61.)*s
                left=a+13.
                far=left+289.
                external_stair(far,left,y,z+5.,zstep)
                # Partial landing ties stair and raised visor into the structure.
                B('deckGreen',a-31.,y,z+zstep+2.,119.,115.,8.)
                tube_leg((a+6.,y0+s*d,z+135.),(a-63.,y,z+zstep-11.),9.,'slat')
            ship_rail((b+41.,y0-d-119.),(b+41.,y0+d+119.),z+zstep+7.,101.)
            ship_rail((a-41.,y0-d-112.),(a-41.,y0+d+112.),z+zstep+7.,101.)
        if k==0:
            # A painted low coaming, wall-mounted hoses and passage lights.
            B('deckGreen',x,y0,26.,length+8.,2.*d+17.,52.)
            for u in (1306.,1947.):
                Y('stemRed',u,y0+d+29.,124.,48.,36.,20)
                ring('red',(u,y0+d+56.,124.),25.,41.,8.,1,16)
                ring('canvas',(u,y0+d+62.,124.),7.,28.,17.,1,18)
                B('oxide',u,y0+d+12.,94.,72.,29.,14.)
                Z('stemRed',u+35.,y0+d+26.,67.,124.,5.,8)
                B('slat',u,y0+d+41.,243.,125.,58.,11.)
                B('day',u,y0+d+42.,233.,114.,23.,11.)
            poster('선원 전용',1072.,y0+d+17.,99.,99.,31.,90.,'navy',t=1.7)
    hit(1529.,y0,807.,1469.,1794.,1614.,trace=2)
    # The funnel rises from an engine casing on the second deck.
    with local((1075.,y0-48.,536.)):
        B('cladding',0.,0.,392.,561.,746.,794.,19.)
        B('shipIvory',-47.,0.,774.,535.,752.,908.,17.)
        B('darkSteel',-53.,0.,854.,541.,764.,336.,21.)
        B('skyblue',-55.,0.,931.,552.,772.,457.,29.)
        B('pvcWhite',-55.,0.,951.,556.,778.,91.,16.)
        B('keelSteel',-57.,0.,1220.,564.,784.,156.,18.)
        B('shadow',-65.,0.,1298.,583.,805.,25.,8.)
        for s in (-1,1):
            poster('HJ',-53.,s*391.,949.,189.,106.,90.*s,'navy',t=5.)
            for i in range(13):B('rail',-186.,s*378.,121.+i*24.,177.,34.,12.)
            Z('rail',-111.,s*129.,1347.,135.,82.,16)
            ring('rubberBoat',(-111.,s*129.,1421.),72.,88.,43.,2,18)
            Z('wire',-111.,s*129.,1403.,41.,71.,16)
        for x in (-200.,-47.,84.):
            Z('keelSteel',x,289.,1351.,141.,38.,12)
        for j in range(21):Y('pvcWhite',-358.,0.,967.+j*16.,81.,3.1,6)
        for s in [-1,1]:Z('cladding',-358.,s*37.,1126.,368.,4.,6)
    return len(levels)*zstep
def bridge(top):
    with local((1888.,-77.,top)):
        B('slat',0.,0.,3.,942.,2749.,61.,13.)
        B('deckGreen',0.,0.,39.,939.,2737.,13.)
        B('shipIvory',0.,0.,97.,849.,1586.,159.,10.)
        B('keelSteel',0.,0.,241.,831.,1574.,191.)
        for s in (-1.,1.):
            B('shipIvory',-143.,s*1026.,9.,642.,583.,74.)
            B('shipIvory',436.,s*1083.,105.,49.,601.,146.)
            B('shipIvory',-17.,s*1358.,109.,877.,28.,147.)
            ship_rail((-461.,s*1350.),(-461.,s*805.),45.,109.)
            for y in (866.,1091.,1312.):
                tube_leg((351.,s*678.,-257.),(351.,s*y,-22.),31.,'shipIvory')
                tube_leg((-293.,s*660.,-252.),(-293.,s*y,-26.),23.,'shipIvory')
            B('slat',231.,s*1198.,107.,131.,129.,133.,8.)
            B('pvcWhite',231.,s*1198.,189.,141.,129.,43.,7.)
            B('darkSteel',397.,s*1324.,218.,138.,117.,88.)
            Z('greenGlow' if s>0 else 'tail',451.,s*1354.,235.,37.,27.,13)
            # A continuous ribbon of sloped bridge glazing, with thin
            # mullions and separate vertical wipers on the front panes.
            for j in range(7):
                with local((-366.+j*122.,s*798.,245.),-s*10.,0):
                    B('marineGlass' if j%3 else 'bridgeBlue',0.,0.,0.,124.,16.,169.)
                    B('shipIvory',-59.,s*5.,0.,9.,22.,183.)
            for j in range(12):
                with local((s*434.,-737.+j*134.,245.),s*11.,1):
                    B('marineGlass' if j%4 else 'bridgeBlue',0.,0.,0.,14.,137.,173.)
                    B('shipIvory',s*8.,-62.,0.,19.,10.,182.)
                    if s>0 and 0<j<11:
                        tube_leg((16.,-41.,-85.),(15.,29.,47.),4.,'wire')
                        B('darkSteel',17.,29.,31.,6.,7.,89.)
            for x in (-407.,420.):
                B('shipIvory',x,s*789.,246.,57.,38.,196.)
        B('pvcWhite',-3.,0.,348.,963.,1721.,37.,9.)
        B('ice',-5.,0.,368.,977.,1748.,12.)
        for y in [-1.,1.]:ship_rail((-419.,y*815.),(413.,y*815.),373.,103.)
        for x in [-1.,1.]:ship_rail((x*421.,-828.),(x*421.,829.),373.,103.)
        poster('HAEJIN   HORIZON',427.,0.,95.,697.,65.,0.,'navy',t=6.)
        nav_mast(370.)
def nav_mast(h):
    Z('shipIvory',-78.,0.,h+464.,953.,29.,16,r2=9.)
    for s in (-1.,1.):
        tube('shipIvory',(-274.,s*131.,h),(-78.,0.,h+586.),17.,8,r2=10.)
        for z in (145.,298.,439.):
            tube('cladding',(-207.+z*.182,s*(130.-z*.21),h+z),(-78.,0.,h+z+67.),8.,6)
        tube('wire',(-345.,s*777.,h+12.),(-78.,0.,h+871.),2.7,6)
        Z('ice',204.,s*564.,h+117.,234.,16.,8)
        Z('rail',204.,s*564.,h+198.,52.,55.,20,r2=84.)
        for i,(low,hi,r,up) in enumerate([(219,299,89.,94.),(299,347,94.,76.),(347,381,76.,37.),(381,387,37.,9.)]):
            Z('shipIvory',204.,s*564.,h+.5*(low+hi),hi-low,r,18,r2=up,cap=i in [0,3])
        Z('wire',-268.,s*456.,h+311.,630.,6.,8,r2=2.)
        Z('pvcWhite',26.,s*695.,h+105.,209.,11.,8)
        B('rail',26.,s*695.,h+212.,84.,66.,57.,6.)
        B('pvcWhite',65.,s*695.,h+212.,14.,58.,43.)
    for i,(z,w,l) in enumerate([(203.,834.,513.),(621.,477.,348.)]):
        Y('shipIvory',-66.,0.,h+z,w,13.,8)
        B('cladding',44.,0.,h+z,316.,143.,22.)
        tube_leg((-69.,0.,h+z-106.),(159.,0.,h+z-12.),15.,'slat')
        for t in (-1,1):
            Z('shipIvory',-67.,t*.46*w,h+z+81.,163.,5.,7)
            Z('ice',-67.,t*.46*w,h+z+141.,32.,14.,9)
        Z('rail',142.,0.,h+z+41.,81.,27.,10)
        at=(142.,0.,h+z+92.)
        with surface('Horizon · radar '+str(i),0,True,None,spin(2,87+31*i,at,73*i)):
            B('shipIvory',*at,49.,l,49.,8.)
            B('slat',142.,0.,at[2]-23.,76.,99.,41.)
    Z('rail',-78.,0.,h+954.,42.,16.,12)
    Z('ice',-78.,0.,h+1008.,78.,11.,9,r2=6.)
def lifeboat():
    # Enclosed free-fall boat, bow pointing over the stern. Twin skids
    # and a short davit frame bear on the after end of the house.
    with local((321.,-85.,703.),-31.,1):
        co=[(-473.,5.,23.),(-401.,79.,9.),(-315.,123.,0.),(-141.,145.,0.),(158.,147.,0.),(321.,129.,0.),(381.,94.,0.)]
        for s in (-1.,1.):
            pts=[]
            for x,b,r in co:
                pts.append([(x,0.,-107.+r),(x,s*.78*b,-69.+r),(x,s*b,15.+r),
                            (x,b*s,59.+r),(x,.75*b*s,99.+r),(x,0.,109.+r)])
            skin('rescue',pts[::int(s)],True)
            hose('wire',[(x,s*b,26.+r) for x,b,r in co],6.,8)
            hose('stripe',[(x,s*b*.87,75.+r) for x,b,r in co],7.,7)
            for i in range(5):
                B('chalk',-265.+109.*i,s*137.,39.,36.,8.,9.)
            B('rail',-13.,s*75.,-102.,801.,21.,21.)
        skin('rescue',[np.asarray(pts[-1]),np.asarray(pts[-1])*np.array([1.,-1.,1.])])
        B('rescue',96.,0.,112.,407.,213.,105.,29.)
        B('marineGlass',149.,0.,154.,209.,216.,45.)
        B('apricot',142.,0.,191.,268.,227.,44.,13.)
        for x in (54.,123.,195.,251.):B('rescue',x,0.,153.,11.,231.,58.)
    for s in [-1.,1.]:
        tube_leg((166.,s*164.-85.,12.),(576.,s*164.-85.,1093.),39.,'shipIvory')
        tube_leg((721.,s*164.-85.,144.),(618.,s*164.-85.,1093.),39.,'shipIvory')
        tube_leg((626.,s*162.-85.,1054.),(211.,s*162.-85.,1008.),27.,'cladding')
        tube('wire',(211.,s*162.-85.,1004.),(211.,s*125.-85.,724.),5.,6)
        tube_leg((-74.,s*81.-85.,332.),(689.,s*81.-85.,789.),24.,'shipIvory')
    Y('shipIvory',600.,-85.,1093.,382.,23.,8)
    hit(352.,-85.,526.,866.,387.,1054.,trace=2)
def deckhouses():
    with local((0.,0.,DECK)):
        height=accommodation()
        bridge(height)
        lifeboat()
