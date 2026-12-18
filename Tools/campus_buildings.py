"""The assembly hall, die shop and distribution centre in the same floor frame as L_Press."""
from campus_facade import *
from campus_ground import green

def service(x=0.,y=0.,cap='Control',col='bay'):
    with local([x,y,0]):
        B('rail',6.,0.,115.,22.,122.,230.)
        B(col,19.,0.,111.,5.,107.,220.)
        B('alu',22.,0.,22.,3.,99.,29.)
        B('dark',23.,0.,168.,5.,68.,57.)
        B('coolGlass',26.,0.,168.,4.,61.,51.)
        Z('alu',30.,40.,111.,31.,2.,8)
        for k in (94.,125.):X('alu',27.,40.,k,10.,2.,8)
        if cap:badge(cap,17.,0.,256.,119.,39.,0.,col,6.)
def trim(w,H,m='bay',upper='cladding'):
    flash(w,H-78,9.,m,23,115.)
    flash(w,H-16,13.,'rail',25,15.)
    flash(w,361.,8.,m,13.,25.)
    flash(w,344.,6.,'alu',16.,6.)
def span(a,b,h=687.,accent='bay',z0=0.,material='cladding',step=112.):
    with local([0.,(a+b)*.5,0.]):
        sheet(b-a,z0,h,1.,18.,material,step)
        if z0<26.:
            sheet(b-a,z0,87.,8.,9.,'ash',0)
            flash(b-a,93.,8.,accent,12,12)
def gable_wall(w,h,rise,m):
    for s in (-1.,1.):
        face('cladding',[(0.,a*s,b) for a,b in ((0.,h-1.),(w*.5,h-1.),(w*.5,h+1.),(0.,h+rise+1.))][::int(s)])
        l=math.hypot(w*.5,rise)
        with local([1.,s*w*.25,h+rise*.5],-s*math.degrees(math.atan2(rise,w*.5)),0):
            B(m,0,0,0,22,l+21.,32.)
    B('slat',-13.,0.,h+rise*.25,22.,w*.46,rise*.5)
def ribbed(w,h,rise,spacing,accent='bay'):
    span(-w*.5,w*.5,h,accent)
    trim(w,h,accent)
    if rise:gable_wall(w,h,rise,accent)
    n=round(w/spacing)
    for i in range(n):
        y=(i+.5-n*.5)*w/n
        if i%3!=1:glass(y,476.,w/n*.74,138.,5,x=7.,m='blueGlass')
        else:flue(y,482.,w/n*.54,114.,13.,True)
        if i%2==0:flue(y,197.,146.,98.,8.)
    for j in range(0,n+1,2):downpipe((j/n-.5)*(w-66.),h+11.,33.)
def track(w,H,z,yaw=0.):
    with local([0.,0.,z],yaw):
        for j in range(-1,2):
            B('rail',0,j*w*.279,H+13.,w*.15,29.,21.)
def mfg_roof(x,y,lenX,lenY,h,rise,accent,rotated=False):
    sx,sy=(lenY*.5,lenX*.5) if rotated else (lenX*.5,lenY*.5)
    with local([x,y,0],90. if rotated else 0.):
        gable(sx,sy,h+5.,rise,17.,accent,'ash',154.)
        n=int(sx/312.)
        for j in range(n):
            u=(2.*j+1.-n)*sx/n
            for s in (-1,1):
                roofvent(u,s*174.,h+rise-10.,149.,92.)
                if n>3:
                    with local([u,s*.54*sy,h+rise*.46+20.],-s*math.degrees(math.atan2(rise,sy)),0):
                        B('dark',0,0,0,444.,sy*.50,11.)
                        for a in range(6):B('coolGlass',(a-2.5)*72.,0,7.,69.,sy*.5-14.,7.)
                        for t in (-1.,1.):B('alu',0,t*sy*.097,11.,446.,5.,6.)
        B('rail',0.,0.,h+rise+18.,sx*1.47,172.,33.)
        B('cladding',0.,0.,h+rise+49.,sx*1.43,161.,57.)
        B('baydark',0.,0.,h+rise+81.,sx*1.48,183.,16.)
        for s in (-1,1):
            B('shadow',0.,s*83.,h+rise+51.,sx*1.413,4.,46.)
            for j in range(3):B('alu',0.,s*86.,h+rise+37.+13*j,sx*1.44,5.,5.)
def assembly():
    # A wide through aisle faces the two doors. A clear-span floor separates
    # the visitors' path, material racks and the live transfer system.
    with layer('B1Hall','solid',True,'B1'):
        with local([-3730.,0,0]):
            for a,b in [(-2850.,-2258.),(-2062.,994.),(1206.,2350.)]:
                span(a,b,760.,'cargo')
            for j,width in ((1100.,212.),(-2160.,196.)):
                with local([0.,j,0.]):
                    span(-width*.5,width*.5,760.,'cargo',262.)
                    opening(width,19.,True,'Entry' if j>0 else 'Line3','cargo',371.,267.)
                    badge('B1chip',11.,183.,171.,123.,110.,0.,'dark',7.)
                    badge('Safety',11.,-192.,149.,127.,54.,0.,'dark',6.)
                    badge('B1',32.,0.,472.,439.,128.,0.,'dark',11.)
            with local([0.,-250.,0.]):
                trim(5200,760.,'cargo')
                for i in (-4,-2,-1,0,1,2,4):
                    if i not in (-4,):glass(i*552.,507.,425.,127.,4,x=7.)
                for i in (-2520.,-1440.,-426.,657.,1911.,2530.):downpipe(i,756.,31.)
                for i in (-1425.,-418.,665.,1914.):
                    beam(i+42.,0.,25.,737.)
                for i in (-4,-2,-1,0,1,4):flue(i*554.,221.,144.,81.,8.,i==0)
                for i in (-1.,1.):
                    with local([0.,i*839.,0.]):glass(0.,214.,316.,135.,3,2,x=6.,m='marineGlass')
                badge('Logo',24.,0.,705.,482.,93.,0.,'dark',10.)
        with local([-7370.,-250.,0.],180.):
            ribbed(5200.,760.,0.,522.,'cargo')
            service(5.,-331.,'Service','rail')
        with local([-5550.,2350.,0.],90.):
            ribbed(3640.,760.,211.,531.,'cargo')
            badge('B1',33.,0.,703.,680.,167.,0.,'dark',17.)
            badge('Home',31.,-1277.,622.,346.,93.,0.,'dark',8.)
            for yy in (-765.,753.):
                with local([26.,yy,0.]):
                    loading(384.,357.,'R14' if yy<0 else 'R15','cargo')
                    shade(577.,171.,438.,'cargo',43.)
            service(11.,-127.,'Control','baydark')
        with local([-5550.,-2850.,0.],-90.):
            ribbed(3640.,760.,211.,531.,'cargo')
            badge('B1',26.,0.,697.,603.,147.,0.,'dark',11.)
            service(5.,-131.,'Service','baydark')
    with layer('B1Roof','solid',True,'B1'):
        mfg_roof(-5550.,-250.,3640.,5200.,760.,211.,'cargo',True)
    with layer('B1Trusses','solid',True,'B1',dist=7000.):
        for j in range(9):
            # Keep the two jambs clear of the east column of each frame.
            y_frame={1:-1948.,6:914.}.get(j,-2755.+j*624.)
            with local([-5550.,y_frame,0.]):
                for s in (-1.,1.):
                    B('rail',s*1775.,0,348.,28.,31.,696.)
                    for k in (-1,1):B('ash',s*1775.+k*17.,0,350.,6.,55.,700.)
                    B('street',s*1775.,0.,66.,51.,60.,132.)
                    for z in (36.,102.):B('dark',s*1775.,0.,z,52.,61.,24.)
                    with local([896.*s,0,843.],s*6.61,1):
                        B('rail',0.,0.,0.,1814.,17.,44.)
                        for u in (-1.,1.):B('slat',0.,0.,21.*u,1815.,38.,5.)
                B('ash',0.,0.,668.,3566.,17.,18.)
                for i in range(16):
                    a=(i-8)*221.;b=a+221.
                    u=a if i%2 else b
                    tube('rail',(a if i%2==0 else b,0.,672.),(u,0.,938.-abs(u)*.11),8.,6)
                if j<8:
                    for u in [-1225.,-550.,100.,710.,1310.]:
                        B('rail',u,311.,648.,15.,625.,14.)
                        B('frost',u,311.,634.,37.,393.,16.)
                        B('day',u,311.,625.,33.,379.,4.)
        for u in (-6510.,-4145.):
            for k in (-1.,1.):Y('rust' if k>0 else 'alu',u+k*16.,-250.,595.,5136.,8.,9)
        for i in range(9):
            with local([-7352.,-2489.+554.*i,0.]):
                glass(0.,422.,342.,227.,4,2,x=11.,m='coolGlass')
                sheet(491.,25.,139.,7.,7.,'bay',71.)
        for k in [-2058.,-238.,1735.]:
            badge('Cell' if k==-238 else 'Rack',-7327.,k,259.,345.,86.,0.,'dark',12.)
        for y in (-2817.,2318.):
            for k in range(5):
                with local([-5513.+(k-2)*596.,y,0.],90 if y<0 else -90):
                    glass(0.,398.,511.,247.,5,2,m='coolGlass')
                    flash(591,106.,6.,'mint',11.,69.)
        for x in (-4112.,-5660.,-7070.):
            for y in (-1459.,-275.,826.):
                with local([x,y,0.],90):
                    for t in (-1,1):Z('steel',0.,t*152.,528.,272.,1.52,6)
                    key={-4112.:'Check',-5660.:'Cell',-7070.:'Rack'}[x]
                    if x==-5660.:key={-1459.:'Line3',-275.:'Line1',826.:'Line2'}[y]
                    for s in (-1,1):badge(key,s*5.,0.,393.,331.,77.,0 if s>0 else 180,'dark',9.8)
    with layer('B1Markings','none',False,'B1',False,dist=5970.):
        for a in (-2130.,1100.):
            green((-3720.,a),(-6980.,a),148,z=.73)
        for a in (-4084.,-6935.):green((a,-2205.),(a,1172.),146,z=.89)
        for a in (-4350.,-6630.):
            line('street',(a,-1842.),(a,792.),9.)
            for j in range(0,12):
                line('street',(a-21.,-1826.+j*223),(a+21.,-1784.+j*223),8.)
        for a in (-1850.,792.):line('street',(-4355.,a),(-6629.,a),9.)
        for x in (-4830.,-5680.,-6592.):
            arrow(x,1100.,180,.55,'chalk',1.42)
            arrow(x,-2130.,0,.55,'chalk',1.42)
        for a in (-4084.,-6935.):arrow(a,-324.,90 if a>-5500 else -90,.6,'chalk',1.38)
        for a in (-5815.,-4515.,-7040.):
            for b in (1280.,2028.):line('chalk',(a,b),(a+762.,b),8.)
            for x in (a,a+762.):line('chalk',(x,1280.),(x,2028.),8.)
    db['doors'].update(Assembly=[-3730.,1100.,106.],AssemblyNorth=[-3730.,-2160.,98.])
    db['paths']+=paths_extra()
def paths_extra():
    from campus_ground import paths
    return paths[len(db['paths']):]

def tooling():
    with layer('B2Shop','solid',True,'B2'):
        with local([-5725.,-4860.,0.],90):
            span(-1975.,1975.,832.,'bay')
            trim(3950.,832.,'bay')
            for i in range(-3,4):
                glass(i*539.,521.,437.,149.,4,2,x=12.,m='coolGlass')
            for u in (-1840.,-978.,168.,1090.,1890.):downpipe(u,827.,34.)
            for u,key in [(1393.,'T21'),(595.,'T22'),(-1073.,'T23')]:
                with local([0.,u,0.]):
                    loading(446.,407.,key,'bay',False)
                    shade(583.,218.,489.,'bay',41.)
            service(9.,-239.,'Team','baydark')
            flue(-1712.,199.,172.,112.)
            flue(-629.,205.,141.,96.)
            badge('B2',31.,-223.,726.,637.,161.,0.,'dark',15.)
            badge('Truck',33.,1193.,732.,443.,86.,0.,'dark',13.)
        for x,theta in [(-3750.,0.),(-7700.,180.)]:
            with local([x,-5950.,0.],theta):
                ribbed(2180.,832.,166.,483.,'bay')
                badge('B2',27.,0.,738.,493.,135.,0.,'dark',12.)
                service(5.,251.,'Control','bay')
        with local([-5725.,-7040.,0.],-90):
            ribbed(3950.,832.,0.,573.,'bay')
        for i in [-7068.,-6332.,-4620.]:
            for s in [-1,1]:
                line('street',(i+s*247.,-4830.),(i+s*247.,-4054.),7.)
            pavement_text('Waiting',i,-4150.,.62,295.,101.)
    with layer('B2Roof','none',True,'B2'):
        mfg_roof(-5725.,-5950.,3950.,2180.,832.,166.,'bay',False)

def warehouse():
    # D2 is set back at the loading faces. A marked public aisle to the left
    # enters the dispatch room, with a separate protected view of the docks.
    with layer('D2Distribution','solid',True,'D2'):
        with local([4116.,-2820.,0.],90):
            for a,b in [(-486.,34.),(228.,486.)]:span(a,b,1086.,'mint')
            with local([0.,131.,0.]):
                span(-97.,97.,1086.,'mint',258.)
                opening(194.,22.,True,'Driver','mint',365.,260.)
            trim(972.,1086.,'mint')
            badge('D2',26.,0.,543.,461.,132.,0.,'dark',14.)
            badge('D2chip',18.,287.,175.,87.,81.,0.,'dark',7.)
            glass(-234.,173.,329.,153.,3,2,x=9.,m='marineGlass')
            glass(0.,796.,769.,189.,7,2,x=9.)
            downpipe(-456.,1050.,34.)
        with local([3630.,-4870.,0.],180.):
            ribbed(4100.,1086.,0.,543.,'mint')
            for i in (-1242.,0.,1242.):
                glass(i,797.,887.,139.,8,1,x=8.)
            badge('D2',23.,-1123.,999.,518.,156.,0.,'dark',14.)
            service(6.,-1121.,'Service','mint')
        with local([7860.,-4870.,0.]):
            ribbed(4100.,1086.,0.,511.,'mint')
        with local([5745.,-6920.,0.],-90):
            ribbed(4230.,1086.,0.,592.,'mint')
        # First 17 metres are sheltered. The floor loading lanes are open. 
        with local([6231.,-2820.,0.],90.):
            span(-1629.,1629.,1086.,'mint',567.)
            flash(3260.,1025.,15.,'mint',24.,109.)
            flash(3260.,572.,19.,'dark',29.,34.)
            for i in (-1090.,-545.,0.,545.,1090.):
                glass(i,761.,467.,157.,5,1,x=7.,m='marineGlass')
            badge('D2',46.,177.,995.,722.,185.,0.,'dark',23.)
            badge('TruckTeal',39.,-1114.,993.,569.,126.,0.,'rail',16.)
            for i,k in enumerate(('D11','D12','D13','D14')):
                u=1191.-i*794.
                with local([-1673.,u,0.]):
                    loading(343.,394.,k,'mint')
                badge(k,47.,u,605.,198.,74.,0.,'rail',7.)
                for a in (-207.,207.):
                    line('street',(-1550.,u+a),(84.,u+a),9.)
                    B('rail',-1388.,u+a,9.,318.,14.,16.)
                    B('saffron',-1388.,u+a,18.,321.,16.,4.)
                if i in (1,3):
                    for j in range(6):line('street',(-422.+j*75.,u+291.),(-365.+j*75.,u+382.),12.)
                    pavement_text('Load',-165.,u,.8,283.,92.,-90)
                for t in (0.,1.):B('day',-595.-574.*t,u,550.,371.,25.,5.)
            for u in (-1600.,-794.,0.,794.,1600.):
                B('rail',-70.,u,279.,34.,42.,558.)
                for a in (-1.,1.):B('ash',-70.+a*21.,u,279.,7.,51.,558.)
                B('saffron',-71.,u,75.,62.,61.,151.)
                for z in (37.,96.):B('dark',-71.,u,z,63.,62.,32.)
                bollard(12.,u,104.,8.)
                B('dark',-897.,u,524.,1665.,22.,48.)
        transform_box('slat',4580.,-4530.,7860.,-2826.,552.,574.)
        transform_box('slat',4590.,-4545.,7860.,-4501.,0.,570.)
        transform_box('cladding',4561.,-4550.,4601.,-2826.,0.,580.)
        transform_box('ash',3630.,-5166.,4599.,-5125.,0.,1082.)
        transform_box('slat',3630.,-5165.,4601.,-2826.,466.,483.)
        for y in range(-4825,-3110,424):
            with local([3652.,y,0.]):
                glass(0.,215.,368.,245.,4,2,x=5.,m='coolGlass')
                flash(415.,89.,4.,'mint',12.,37.)
            B('day',4000.,y,463.,24.,268.,5.)
        for y in (-3253.,-3877.,-4721.):
            with local([4556.,y,0.],180.):
                badge('Rack' if y<-3920 else 'Dispatch',4.,0.,319.,296.,81.,0.,'baydark',7.)
        badge('TruckTeal',4018.,-5111.,254.,479.,129.,90.,'dark',9.)
        with local([4150.,-5090.,0.],90.):service(0.,-251.,'Control','rail')
    with layer('D2Roof','none',True,'D2'):
        transform_box('ash',3624.,-6926.,7866.,-2814.,1070.,1095.)
        for x in (3636.,7854.):B('baydark',x,-4870.,1105.,24.,4120.,50.)
        for y in (-6908.,-2832.):B('baydark',5745.,y,1105.,4232.,24.,50.)
        for x in (3892.,7516.):
            for y in range(-6350,-3000,693):roofvent(x,y,1093.,203.,126.)
        for j in range(5):
            y=-6330.+j*715.
            for x in (4980.,6398.):
                for v in (-556.,556.):
                    B('rail',x+v,y,1161.,11.,332.,134.)
                with local([x,y,1226.],-15.,0):
                    B('alu',0,0,0,1233.,552.,11.)
                    for c in range(11):
                        for r in range(3):
                            B('blueGlass',(c-5)*111.,(r-1)*181.,8.,108.,176.,7.)
    with layer('D2Receiving','solid',True,'D2',dist=6880.):
        for j in range(3):
            with local([4392.,-3335.-j*576.,0.]):
                shelf(2,3,203.,'mint',j)
        for j in range(4):bollard(4660.+j*58.,-2453.,79.,6.)
        postrail((3723.,-2650.),(3723.,-2462.))
        postrail((4220.,-2650.),(4220.,-2462.))
        for k in (-1,1):
            postrail((3975.+k*202.,-2910.),(3975.+k*202.,-3055.))
        stand('Pickup',7830.,-2401.,176.,161.,54.,90.)
    with layer('D2Aisle','none',False,'D2',False,dist=6620.):
        green((3985.,-2160.),(3985.,-4770.),145.,z=.86)
        for v in (-2491.,-3366.,-4369.):arrow(3985.,v,-90.,.6,'chalk',1.38)
        line('street',(4218.,-3180.),(4218.,-4863.),8.)
        line('street',(4214.,-3150.),(4558.,-3150.),8.)
        for a in (4870.,6661.):pavement_text('Freight',a,-2523.,.91,263.,111.)
    db['doors']['Distribution']=[3985.,-2820.,97.]
    db['paths']+=paths_extra()
def freight(x,y,z,sx,sy,sz,typ=0,id_=0):
    # The small end of a pallet points down the X axis. Boxes centred on the pallet.
    with local([x,y,z]):
        for u in (-1,0,1):B('wood2',0,u*(sy*.5-8.),6.,sx,11.,11.)
        for u in range(5):B('wood',(u-2)*(sx-14.)*.25,0.,13.,14.,sy,4.)
        if typ:
            m=['crate','bay','rail','mint'][typ%4]
            B(m,0.,0.,15.+sz*.5,sx-6.,sy-6.,sz)
            for h in (20.,sz+12.):B(tint(m,1.18),0.,0.,h,sx-1.,sy-1.,7.)
            for k in range(-2,3):B(tint(m,1.13),0.,k*sy*.17,15.+sz*.5,sx-3.,2.7,sz-7.)
            for s in (-1,1):
                B('shadow',s*(sx*.5-1.),0.,sz+3.,2.,sy*.36,8.)
                badge('ReturnBin',s*(sx*.5),0.,sz*.56+8.,36.,15.,0 if s>0 else 180,'rail',2.)
        else:
            for k in (-1,1):
                half=sy*.5-4.
                v=k*sy*.25
                m='stock' if k>0 else 'stock2'
                B(m,0.,v,15.+sz*.5,sx-4.,half,sz)
                B('tape',0.,v,15.+sz*.5,sx-3.,6.,sz+1.2)
                for s in (-1.,1.):
                    badge('Dry' if id_%2 else 'Crate',s*(sx*.5-1.),v,17.+sz*.39,31.,13.,0 if s>0 else 180,'stock',.5)
def shelf(count=3,high=3,pitch=161.,col='rail',seed=0):
    w=pitch*count;H=103.*high
    for i in range(count+1):
        yy=pitch*i-w*.5
        for s in (-1.,1.):
            B(col,s*71.,yy,.5*H,8.,7.,H)
            B('street',s*71.,yy,13.,14.,14.,26.)
        for j in range(high):
            tube('zinc',(-68.,yy,j*103.+17.),(68.,yy,j*103.+96.),2.1,6)
    for j in range(high):
        B('ash',0.,0.,j*103.+12.,144.,w,4.)
        for s in (-1.,1.):B('cargo',s*71.,0.,j*103.+9.,8.,w,11.)
        for i in range(count):
            n=seed+i*13+j*7
            if n%8==5:continue
            freight(0.,pitch*(i+.5)-w*.5,j*103.+14.,119.,min(pitch-24.,143.),50.+(n%4)*5.,(n%5) if n%4>1 else 0,n)
def structures():
    assembly();tooling();warehouse()
