"""C1. An accessible visitor lobby wraps the south-west corner of engineering."""
from campus_buildings import *

def planter(x,y,size=1.):
    with local([x,y,0.]):
        h=size*56.
        Z('plaster',0.,0.,h*.51,h,19.*size,12,r2=25.*size)
        Z('ash',0.,0.,h*.955,h*.078,26.*size,12)
        Z('soil',0.,0.,h,.07*h,23.*size,12)
        for i in range(11):
            a=radians(i*137.5)
            with local([cos(a)*9*size,sin(a)*9*size,h],math.degrees(a)):
                u=size*(39.+18.*sin(i*4.))
                v=size*(62.+22.*cos(i*5.))
                m=('lime','ivy','beech')[i%3]
                verts=[(0.,0.,0.),(u*.23,0.,v*.66),(u*.65,0.,v),(u,0.,v*.81)]
                for side in (-1,1):
                    circs=[0.,.6,1.,.03]
                    inner=[(x,0.,z+3.1*size*c) for (x,_,z),c in zip(verts,circs)]
                    outer=[(x,size*8.7*c*side,z) for (x,_,z),c in zip(verts,circs)]
                    skin(m,[inner,outer][::side])
                    skin('ivy',[inner,outer][::-side])
def sofa(x,y,yaw=0,w=175.,m='bay'):
    with local([x,y,0.],yaw):
        for s in (-1.,1.):
            for t in (-1.,1.):Z('rail',s*28.,t*(.5*w-8.),8.,16.,2.6,7)
            B(m,1.,s*(w/2-7.),39.,75.,14.,46.,4.)
        B('dark',0.,0.,22.,75.,w,19.,4.)
        B(m,-31.,0.,51.,19.,w,76.,5.)
        n=round(w/57.)
        for i in range(n):
            v=(i+.5-.5*n)*(w-29.)/n
            B(tint(m,1.23),9.,v,38.,57.,(w-29.)/n-1.,18.,5.)
            with local([-21.,v,63.],-9.,1):
                B(tint(m,1.15),0.,0.,0.,15.,(w-29.)/n-1.,49.,4.)
def table(x,y,z=43.,w=72.,l=136.):
    for s in (-1,1):
        y1=y+s*(l*.5-12.)
        for side in (-1,1):
            B('dark',x+side*(w*.5-9.),y1,z*.5,4.,4.,z)
        B('rail',x,y1,2.,w-15.,4.,4.)
    B('wood',x,y,z,w,l,5.,1.4)
    with local([x,y+16.,z+2.8],-9.):
        B('paper',0.,0.,.85,22.,31.,1.7)
        pavement_text('Home',0.,0.,1.77,21.,15.)
        B('paper',0.,-22.,.34,22.,29.,.75)
    Z('tap',-16.+x,y-36.,z+9.,13.,5.1,12,r2=6.)
    Z('dark',-16.+x,y-36.,z+15.,2.2,6.3,12)
def counter_pc(x,y,z,yaw=0.):
    with local([x,y,z],yaw):
        B('dark',0.,0.,1.,22.,33.,2.,.6)
        B('rail',-4.,0.,13.,4.,7.,22.)
        B('dark',1.,0.,31.,7.,55.,33.,1.2)
        badge('Status',4.8,0.,31.,51.,29.,0.,thick=0)
        B('rubber',22.,2.,1.4,14.,42.,2.4,.5)
        for i in range(5):B('rail',17.+i*2.56,2.,2.76,1.83,39.,.77)
        B('dark',22.,29.,2.,9.,5.,4.,1.7)
def staffchair(x,y,yaw=180):
    with local([x,y,0.],yaw):
        Z('rail',0.,0.,27.,46.,4.,8)
        for i in range(5):
            with local([0.,0.,0.],i*72.):
                tube('dark',(0.,0.,14.),(28.,0.,6.),2.4,7)
                Y('rubber',28.,0.,3.,6.,3.,7)
        B('baydark',0.,0.,49.,48.,48.,11.,4.)
        B('rail',-22.,0.,66.,4.,7.,43.)
        B('dark',-23.,0.,83.,8.,49.,44.,3.)
def lobby():
    B('wood2',4802.,1053.,47.,103.,428.,93.,3.)
    for t in (-1.,1.):
        B('plaster',4802.,1053.+t*155.,98.,109.,121.,11.,2.)
    B('sand',4802.,1053.,95.,108.,428.,5.,2.)
    for y in range(864,1264,18):
        B('wood',4749.,y,48.,5.,11.7,81.)
    B('dark',4747.,1053.,12.,8.,418.,12.)
    B('yellowGlow',4745.,1053.,19.,6.,420.,2.4)
    badge('Lobby',4742.,1053.,58.,181.,57.,180,'dark',5.)
    for y in (911.,1192.):
        counter_pc(4793.,y,104.)
        staffchair(4893.,y,167.)
    B('label',4767.,1053.,98.,27.,42.,2.)
    badge('Welcome',4762.,1052.,118.,54.,31.,180,'dark',2.)
    badge('Mark',4765.,1260.,125.,31.,24.,180,'dark',3.)
    # Vertical oak battens, company name and backlit detail at reception.
    B('wood2',5092.,1031.,204.,38.,727.,405.)
    for i in range(-28,29):
        B(tint('wood',.88+.12*cos(i*2.2)),5068.,1031.+12.72*i,205.,15.,7.,397.)
    B('yellowGlow',5057.,1031.,346.,6.,651.,3.)
    badge('Home',5055.,1031.,233.,489.,124.,180,'dark',10.)
    for y in (663.,1434.):planter(5040.,y,1.34)
    planter(3816.,803.,.99)
    planter(3822.,2434.,1.26)
    # Display console for a stamped component, under a large status board.
    with local([4399.,391.,0.],90.):
        B('baydark',45.,0.,43.,91.,352.,85.,4.)
        B('frost',45.,0.,88.,96.,362.,9.,2.)
        for i in range(3):
            u=(i-1)*107.
            Z('dark',49.,u,98.,12.,39.,16)
            Z('slat',49.,u,108.,8.,31.,16)
            ring('chrome2',(49.,u,124.),19.,24.,26.,2,24)
            for k in range(4):
                a=pi*k*.5+.79
                Z('dark',49.+25*cos(a),u+25*sin(a),113.,4.,3.,9)
            badge('Barcode',92.,u,66.,43.,16.,0.,'rail',3.)
        badge('Quality',18.,0.,297.,358.,89.,0.,'baydark',9.)
        badge('Tech',13.,0.,194.,308.,94.,0.,'rail',7.)
    B('baydark',3846.,1840.,1.5,188.,469.,2.)
    sofa(3853.,1840.,0.,287.,'mint')
    table(3992.,1841.,44.,79.,174.)
    for y in (1761.,1929.):sofa(4124.,y,180.,105.,'slate')
    with local([5108.,1985.,0.],180.):
        badge('Club',15.,0.,273.,336.,81.,0.,'baydark',9.)
        B('ash',54.,0.,47.,90.,367.,94.,2.)
        B('plaster',54.,0.,96.,96.,381.,7.,1.5)
        for y in (-142.,-51.,51.,142.):
            B('frost',103.,y,52.,4.,83.,77.,.87)
            B('rail',106.,y,77.,3.,41.,3.)
            B('wood',26.,y,189.,49.,81.,64.)
        B('dark',54.,89.,128.,60.,94.,63.,4.)
        B('ash',85.,89.,141.,4.,81.,27.,2.)
        B('shadow',89.,89.,115.,7.,81.,26.)
        for y in (74.,104.):
            Z('tap',96.,y,110.,17.,6.,9)
            X('greenGlow',90.,y,145.,5.,3.,9)
        for y in range(-135,-29,17):
            Z('paper',67.,y,113.,29.,5.,9,r2=6.5)
    table(4796.,2117.,79.,88.,216.)
    for s in (-1.,1.):
        for t in (-1.,1.):staffchair(4796.+s*66.,2117.+t*57.,180 if s==1 else 0)
    for x in (3917.,4704.):
        for y in (764.,1440.,2250.):
            for t in (-1,1):Z('rail',x,y+t*98.,387.,48.,.95,6)
            B('dark',x,y,362.,14.,247.,7.)
            B('day',x,y,357.,12.,243.,3.)
    for y in (603.,1266.,1877.,2374.):
        for x in (4067.,4451.,4893.):
            B('frost',x,y,409.,193.,61.,8.)
            B('day',x,y,404.,181.,52.,3.)
def curtain(a,b,levels=3,accent='baydark',z0=0,openings=(),inward=False):
    with local([0.,(a+b)*.5,0.]):
        w=b-a
        for i in range(levels):
            h=420.*i+z0
            if i==0 and openings:
                last=a
                for l,r,key in openings:
                    with local([0.,(l+r-a-b)*.5,0.]):
                        opening(r-l,23.,True,key,'baydark',0.,276.,False)
                        sheet(r-l,275.,420.,0.,17.,'baydark',0.)
                        glass(0.,373.,r-l-9.,71.,3,1,8.,'coolGlass',False)
                    if l>last+12.:
                        with local([0.,(last+l-a-b)*.5,0.]):pane(l-last,h,inward)
                    last=r
                if last<b-5.:
                    with local([0.,(last-a)*.5,0.]):pane(b-last,h,inward)
            else:pane(w,h,inward)
            if i>0 or not openings:flash(w+6.,h+11.,11.,accent,33.,21.)
            flash(w+3.,h+410.,13.,'cladding',28.,17.)
            if i>0:
                flash(w+17.,h+331.,30.,'slat',81.,9.)
                flash(w+13.,h+329.,69.,accent,13.,19.)
        flash(w+15.,levels*420.+17.,5.,accent,51.,68.)
def pane(w,z,inside=False):
    n=max(1,round(w/151.))
    B('baydark',-10.,0.,z+210.,20.,w,420.)
    glass(0.,z+209.,w-7.,362.,n,2,4.,'blueGlass' if z>=400 else 'marineGlass',False)
    for k in range(n+1):
        B('alu',17.,(k/n-.5)*w,z+205.,21.,6.,413.)
    if inside and z<400:
        with local([-21.,0.,z],180.):
            glass(0.,209.,w-7.,363.,n,2,4.,'coolGlass',False)
            flash(w,41.,6.,'wood',15.,69.)
def office():
    with layer('C1Lobby','solid',True,'C1'):
        with local([3730.,2580.,0.],180.):
            curtain(0.,2220.,openings=((1366.,1594.,'Welcome'),),inward=True)
            with local([0.,1480.,0.]):
                shade(696.,273.,361.,'bay',16.,True)
                badge('C1',53.,0.,552.,422.,111.,0.,'baydark',12.)
                badge('C1chip',26.,167.,134.,85.,76.,0.,'baydark',8.)
                for i in (-1,1):
                    B('bay',44.,i*343.,676.,89.,56.,1350.)
        with local([7110.,2580.,0.],90.):
            curtain(1890.,3380.,openings=((2559.,2761.,'Entry'),),inward=True)
            with local([0.,2660.,0.]):
                shade(512.,241.,351.,'bay',7.,True)
                badge('C1',38.,0.,557.,411.,102.,0.,'baydark',9.)
        transform_box('plaster',5099.,360.,5156.,2580.,0.,428.)
        transform_box('frost',3730.,360.,5158.,2580.,414.,440.)
        # Latent floor of office on the lobby edge.
        transform_box('cladding',3730.,360.,5157.,384.,0.,423.)
        with local([4304.,385.,0.],90.):
            for u in range(-618,477,107):B('slat',2.,u,208.,6.,2.,415.)
            service(1.,456.,'Team','baydark')
            service(1.,-475.,'Control','baydark')
        with local([5085.,2472.,0.],180.):
            service(1.,0.,'Team','baydark')
        with local([4498.,1490.,0.]):
            for u in range(-725,705,90):B('slat',u,0.,413.,2.,2180.,2.)
            for u in range(-1083,1045,90):B('slat',-80.,u,413.,1368.,2.,2.)
    with layer('C1Exterior','solid',True,'C1'):
        with local([7110.,2580.,0.],90.):
            curtain(0.,1540.,accent='mint')
            for i in range(12):
                B('frost',59.,42.+i*128.,639.,106.,17.,1278.)
            with local([0.,1714.,0.]):
                sheet(352.,0.,1354.,81.,123.,'plaster',86.)
                flash(354.,1344.,71.,'baydark',125.,25.)
                badge('C1chip',99.,0.,1053.,221.,185.,0.,'dark',13.)
                badge('Team',99.,0.,813.,306.,85.,0.,'dark',10.)
                flue(0.,185.,207.,182.,88.)
            badge('Home',142.,771.,1068.,742.,205.,0.,'rail',24.)
        with local([7110.,360.,0.]):
            curtain(0.,2220.)
            service(22.,431.,'Control','baydark')
        with local([3730.,360.,0.],-90.):
            curtain(0.,3380.)
            for i in range(10):B('frost',30.,487.+i*302.,625.,66.,19.,1250.)
            service(23.,2638.,'Service','mint')
            badge('C1',56.,683.,1019.,514.,146.,0.,'rail',14.)
        transform_box('slat',3730.,360.,7110.,2580.,1248.,1266.)
        transform_box('cladding',5745.,679.,6658.,1590.,1266.,1551.)
        transform_box('baydark',5726.,660.,6677.,1609.,1544.,1573.)
        for i in range(3):
            roofvent(4444.+395.*i,839.,1265.,259.,139.)
            roofvent(4444.+395.*i,1264.,1265.,259.,139.)
            with local([5982.+i*226.,1590.,1265.],90.):
                flue(0.,171.,159.,126.,13.,True)
        Z('alu',6329.,871.,1738.,395.,6.3,10)
        Z('tail',6329.,871.,1938.,13.,8.,10)
        for i in range(3):B('slat',6329.,871.,1798.+i*28.,7.,123.-i*28.,6.)
        for i in range(4):
            with local([4211.+i*722.,2059.,1351.],-11.,0):
                B('dark',0,0,0,617.,546.,12.)
                for k in range(6):B('blueGlass',(k-2.5)*101.,0.,8.,97.,536.,6.)
    with layer('C1Furnishing','solid',True,'C1',dist=4110.):lobby()
    with layer('C1Aisle','none',False,'C1',False,dist=6030.):
        green((3236.,2897.),(4450.,2897.),148.,z=.65)
        green((4450.,2972.),(4450.,2583.),148.,z=.88)
        for y in range(455,2555,119):
            line(tint('walk',.48),(3753.,y),(5097.,y),1.3,.39,.1)
        for x in range(3762,5097,119):
            line(tint('walk',.48),(x,395.),(x,2557.),1.3,.4,.11)
        flat('baydark',3775.,983.,4014.,1217.,1.8)
        flat('baydark',4347.,2337.,4553.,2556.,1.8)
        pavement_text('Logo',3894.,1100.,2.,141.,53.,90)
        pavement_text('Logo',4450.,2440.,2.,148.,53.)
    db['doors'].update(Office=[3730.,1100.,114.],OfficeSouth=[4450.,2580.,101.])
    db['paths']+=paths_extra()
