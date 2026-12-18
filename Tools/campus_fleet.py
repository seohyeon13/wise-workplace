"""Fleet built in centimetres from shaped body sections. Nose is +X. No external models."""
from campus_buildings import *

def wheel(x,y,z,r=32.4,w=21.,truck=False):
    side=1. if y>0 else -1.
    with local([x,y,z]):
        a=np.linspace(0,2*pi,19)[:,None]
        rim=np.hstack([np.sin(a),a*0,np.cos(a)])
        p=[(-.51,.525),(-.51,.855),(-.45,.955),(-.35,1.),(.35,1.),(.45,.955),(.51,.855),(.51,.525)]
        skin('rubber',[rr*r*rim+np.array([0.,q*w,0.]) for q,rr in p],True)
        v=side*w*.511
        Y('rail',0.,0.,0.,w,r*.632,16)
        Y('dark',0.,v,0.,1.,r*.504,16)
        ring('slat',(0.,v,0.),r*.491,r*.602,2.,1,16)
        for k in range(6):
            with local([0.,v,0.],k*60.,1):
                if truck:
                    Y('void',r*.36,side*1.15,0.,1.2,r*.083,7)
                else:B('alu',r*.31,side*1.24,0.,r*.49,2.7,4.3)
        Y('ash' if truck else 'slat',0.,v+side*1.83,0.,4.1,r*(.295 if truck else .199),12)
        Y('dark',0.,v+side*4.,0.,2.8,r*.105,10)
def stamp(m,slices,ex=3.76,steps=24):
    a=np.linspace(0.,2*pi,steps+1)
    c=np.sign(np.cos(a))*abs(np.cos(a))**(2/ex)
    s=np.sign(np.sin(a))*abs(np.sin(a))**(2/ex)
    rings=[]
    for x,w,z0,z1 in slices:
        rings.append(np.column_stack([np.full(steps+1,x),w*c,(z0+z1)*.5+(z1-z0)*.5*s]))
    skin(m,rings,True)
    for u,d in [(0,-1),(-1,1)]:
        v=rings[u][::d];ctr=np.mean(v[:-1],axis=0)
        skin(m,[v,ctr+(v-ctr)*.0001])
def auto(m='frost',tour=False):
    high=1. if tour else 0.
    stamp(m,[(-226.,73.,34.,82.),(-222.,81.,24.,89.),(-204.,88.,21.,96.+4*high),(-166.,89.,19.,99.+5*high),(-126.,90.,18.,98.+4*high),
             (-47.,91.,18.,96.+4*high),(80.,91.,18.,91.+4*high),(124.,90.,19.,89.),(178.,87.,24.,84.),(210.,82.,27.,78.),(222.,72.,33.,68.)],5.55)
    stamp('carGlass',[(-186.-22*high,68.,81.,96.),(-121.-60*high,68.,85.,127.+14*high),
                      (-87.-43*high,65.,86.,139.+16*high),(-48.,64.,87.,143.+14*high),
                      (19.,64.,86.,141.+13*high),(55.,68.,84.,128.+12*high),(119.,75.,82.,90.)],3.6)
    stamp(m,[(-124.-57*high,47.,120.+14*high,130.+14*high),(-93.-37*high,60.,130.+14*high,143.+14*high),
             (-51.,63.,137.+14*high,147.+14*high),(9.,62.,133.+14*high,146.+14*high),(47.,57.,125.+13*high,136.+13*high)],4.6)
    B('dark',-2.,0.,26.,425.,157.,18.,5.)
    for s in (-1.,1.):
        for x in (-143.,134.):
            # Body belt tapers behind the actual wheel arch moulding.
            wheel(x,81.4*s,32.5)
            ring('rubber',(x,90.8*s,32.5),32.1,36.,5.,1,22,179.,-89.)
            ring(m,(x,88.6*s,32.5),35.8,39.1,5.,1,22,179.,-89.)
        p=[(-175.-26*high,s*77.,97.+4*high),(-98.-45*high,s*61.,137.+14*high),
           (-28.,s*62.8,142.+14*high),(33.,s*61.,137.+11*high),(115.,s*77.,91.+4*high)]
        hose(m,p,4.1,7)
        hose('dark',[(x,y*1.02,z-3.) for x,y,z in p],2.4,6)
        # Side glazing, with separate pillars that follow the window taper.
        q=[(-160.-27.*high,s*78.,98.+4*high),(-96.-44.*high,s*65.,134.+13.*high),
           (-32.,s*65.,138.+13.*high),(-28.,s*81.,96.+4*high)]
        face('carGlass',q[::int(s)])
        q=[(-20.,s*81.,96.+4.*high),(-22.,s*65.,138.+13.*high),(30.,s*65.,134.+11*high),(107.,s*79.,91.+4*high)]
        face('carGlass',q[::int(s)])
        tube('dark',(-25.,s*78.5,94.+4.*high),(-27.,s*63.,138.+13.*high),5.,8)
        hose('chrome2',[(-164.-26*high,s*79.,97.+4*high),(-24.,s*81.,94.+4*high),(108.,s*80.,91.+4*high)],1.23,6)
        for x in (-104.,-19.,84.):
            hose('dark',[(x,s*86.,31.),(x,s*91.3,55.),(x-2.,s*86.9,83.),(x-4.,s*80.,93.+high*4)],.59,5)
        for x in (-78.,6.):B('alu',x,s*90.,77.,18.,3.2,3.8,1.1)
        B('dark',-4.,s*89.,27.,191.,5.,9.,2.)
        Y('rail',81.,s*88.,94.,19.,2.4,7)
        B(m,81.,s*101.,98.,12.,21.,11.,3.)
        B('coolGlass',75.,s*101.,98.,2.,17.,7.,.87)
        with local([213.,s*58.,63.],s*14.):
            B('rail',0.,0.,0.,13.,45.,17.,5.)
            B('pale',7.,0.,.8,6.,39.,11.,2.9)
            B('chalk',10.,0.,4.,2.,34.,2.1)
            B('cargo',7.,s*18.,0.,5.,6.,8.,1.)
        with local([-219.,s*60.,72.],-s*14.):
            B('cherry',0.,0.,0.,11.,44.,16.,5.)
            B('signal',-6.,0.,-1.,3.,41.,6.,2.)
        B('dark',196.,s*82.,44.,45.,6.,6.,2.)
        if tour:X('rail',-47.,s*41.,160.,196.,2.1,7)
    B('rail',221.,0.,55.,8.,87.,28.,5.)
    for k in range(4):B('shadow',226.,0.,48.+k*5.,3.,73.,2.35)
    B('dark',219.,0.,32.,14.,106.,8.,3.)
    B('dark',-218.,0.,27.,19.,134.,13.,4.)
    B('shadow',-227.,0.,68.,4.,70.,18.,3.)
    badge('Plate3' if tour else 'Plate2',228.,0.,48.,42.,12.,0.,'dark',3.)
    badge('Plate3' if tour else 'Plate2',-230.,0.,64.,44.,13.,180.,'dark',3.)
    Z('dark',-89.,0.,144.+14*high,13.,2.4,7,r2=1.)
    for s in (-1.,1.):
        tube('dark',(104.,s*37.,95.),(91.,s*37.-42.,106.),1.3,6)
        tube('dark',(106.,s*37.,95.),(99.,s*37.-23.,99.),1.6,6)
def trailer(boxM='frost',teal=False):
    # 10.6m rigid wing-body truck.
    B('dark',-40.,0.,61.,926.,179.,28.)
    B('rail',-126.,0.,101.,787.,249.,36.,5.)
    B(boxM,-126.,0.,248.,787.,246.,271.,5.)
    B('alu',-126.,0.,388.,801.,252.,14.,4.)
    B('baydark',-126.,0.,116.,792.,253.,14.)
    for x in (-518.,260.):
        B('rail',x,0.,248.,18.,256.,301.)
        for s in (-1.,1.):B('slat',x,s*127.,248.,18.,7.,298.)
    for s in (-1.,1.):
        y=s*125.
        B('mint' if teal else 'bay',-126.,y,158.,784.,5.,27.)
        B('saffron',-126.,y,141.,784.,6.,5.)
        B('ash',-126.,y,352.,786.,6.,6.)
        for j in (-464.,-356.,-242.,-103.,9.,119.,201.):
            B('alu',j,y,129.,14.,9.,29.)
            B('dark',j,y+s*3.,132.,9.,5.,8.)
            B('alu',j,y,354.,21.,7.,12.)
        badge('TruckTeal' if teal else 'Truck',-121.,s*129.,255.,483.,117.,90.*s,'ash',2.)
        badge('Crate',-459.,s*129.,195.,63.,28.,90.*s,'rail',1.)
        for j in (-185.,-46.,93.):
            B('rail',j,s*101.,62.,125.,44.,71.,4.)
            B('slat',j,s*125.,61.,115.,8.,59.,2.)
            B('dark',j,s*130.,69.,22.,4.,12.)
        for j in (-453.,-328.,403.):
            wheel(j,s*103.,49.,49.,34.,True)
            B('rubber',j-53.,s*99.,37.,6.,43.,54.)
            ring('dark',(j,s*113.,49.),51.,57.,22.,1,20,176.,-88.)
        B('signal',-528.,s*87.,85.,7.,53.,14.)
        B('slat',-533.,s*63.,240.,17.,121.,272.)
        B(boxM,-544.,s*63.,240.,9.,112.,264.)
        for j in (53.,93.):Z('alu',-552.,s*j,242.,244.,3.9,9)
        for j in (119.,213.,282.,367.):B('rail',-552.,s*108.,j,6.,25.,8.)
        B('street',-547.,s*83.,118.,7.,58.,12.)
    B('slat',-535.,0.,42.,24.,236.,17.)
    badge('Plate1',-554.,0.,84.,55.,16.,180.,'dark',4.)
    badge('Truck',-554.,0.,297.,127.,53.,180.,'rail',3.)
    # Sculpted cab-over shell with rake, roof spoiler, windscreen and wipers.
    m='mint' if teal else 'frost'
    B('dark',382.,0.,122.,221.,223.,83.,13.)
    stamp(m,[(288.,111.,103.,304.),(309.,123.,86.,321.),(465.,123.,95.,328.),(499.,119.,104.,314.),(526.,108.,104.,183.)],7.)
    stamp(m,[(288.,106.,314.,386.),(330.,114.,306.,381.),(465.,104.,310.,340.),(481.,86.,305.,321.)],6.)
    with local([517.,0.,245.],-10.,1):
        B('dark',0.,0.,0.,14.,225.,117.,8.)
        B('carGlass',7.,0.,0.,6.,209.,105.,6.)
        B('shadow',9.,0.,52.,31.,224.,13.,4.)
        for j in range(3):
            y=-75.+60*j
            tube('rubber',(11.,y,-53.),(16.,y+32.,-31.),2.,6)
            tube('shadow',(15.,y-2.,-34.),(15.,y+56.,-29.),1.9,6)
    B('rail',527.,0.,132.,12.,152.,91.,6.)
    B('shadow',534.,0.,136.,5.,143.,77.,2.)
    for j in range(5):B('alu',537.,0.,106.+j*15.,5.,131.,4.)
    B('baydark',519.,0.,65.,38.,237.,64.,8.)
    B('rail',535.,0.,54.,13.,156.,27.,4.)
    badge('Mark',541.,0.,166.,42.,23.,0.,'dark',4.)
    badge('Plate1',543.,0.,68.,51.,15.,0.,'dark',4.)
    for s in (-1.,1.):
        B('rail',484.,s*102.,61.,63.,43.,39.,6.)
        B('alu',536.,s*94.,72.,11.,43.,28.,3.)
        B('pale',543.,s*94.,75.,5.,37.,16.,2.)
        B('cargo',543.,s*94.,63.,5.,39.,4.)
        B('dark',415.,s*123.,235.,148.,7.,116.,8.)
        B('carGlass',417.,s*127.,236.,134.,5.,105.,5.)
        B('rubber',379.,s*131.,237.,6.,4.,104.)
        B('dark',325.,s*122.,187.,51.,13.,181.,3.)
        for j in range(8):B('ash',325.,s*130.,184.+11*j,39.,6.,4.)
        B('dark',382.,s*125.,169.,26.,6.,9.,2.)
        badge('Mark',443.,s*125.,141.,61.,28.,90.*s,'dark',3.)
        y=s*149.
        hose('shadow',[(486.,s*116.,287.),(506.,y,286.),(511.,y,215.),(494.,s*119.,202.)],3.,7)
        B('dark',508.,y,252.,17.,25.,51.,4.)
        B('coolGlass',498.,y,254.,4.,21.,46.,2.)
        for z in (34.,60.,85.):B('alu',487.,s*114.,z,56.,33.,5.)
        B('orangeGlow',483.,s*78.,324.,23.,13.,7.,2.)
        Z('rail',283.,s*96.,221.,228.,6.,10)
        Z('dark',283.,s*96.,317.,61.,9.,10)
    badge('TruckTeal' if teal else 'Truck',498.,0.,322.,175.,31.,0.,'rail',5.)
def container(x,y,z,yaw=0,m='bay'):
    with local([x,y,z],yaw):
        B(m,0.,0.,131.,606.,242.,259.)
        for k in (-1.,1.):
            for u in (-1.,1.):
                B(tint(m,.82),u*297.,k*119.,131.,18.,13.,267.)
                B('dark',u*304.,k*118.,257.,12.,13.,13.)
            for u in range(-14,15):B(tint(m,.84),u*19.,k*122.,132.,12.,7.,237.)
            for h in (9.,254.):B(tint(m,.84),0.,k*121.,h,602.,11.,17.)
            badge('TruckTeal' if m=='mint' else 'Truck',0.,k*127.,159.,243.,76.,90*k,'dark',2.)
            B(tint(m,1.13),306.,k*57.,131.,6.,105.,226.)
            Z('alu',313.,k*33.,132.,226.,3.,7)
            Z('alu',313.,k*79.,132.,226.,3.,7)
            B('zinc',315.,k*63.,107.,5.,73.,6.)
            for h in (44.,121.,197.):B('dark',310.,k*106.,h,8.,25.,7.)
        badge('Barcode',311.,57.,186.,69.,28.,0.,'rail',2.)
        for i in range(-12,13):B(tint(m,1.07),23.*i,0.,262.,13.,227.,5.)

def parking():
    slots=[]
    with layer('P1Parking','floor',False,'P1',False):
        B('road',-5496.,5643.,-3.,5076.,2371.,7.)
        B('road',-5650.,4149.,-3.,1323.,635.,7.)
        for j in range(2):
            for i in range(19):
                x=-3092.-i*264.
                y=4855. if j==0 else 6429.
                if j==0 and i in (8,9,10,11):continue
                line('chalk',(x+132.,y-276.),(x+132.,y+276.),7.,1.06)
                if i==18 or (j==0 and i==7):line('chalk',(x-132.,y-276.),(x-132.,y+276.),7.,1.06)
                line('chalk',(x-132.,y+276.*(j*2-1)),(x+132.,y+276.*(j*2-1)),7.,1.06)
                for s in (-1.,1.):
                    B('shadow',x+s*72.,y+(j*2-1)*193.,6.,51.,13.,11.,1.)
                    B('street',x+s*72.,y+(j*2-1)*193.,12.,24.,14.,4.)

                if i<=2 and j==1:pavement_text('Visitor',x,y-217.,1.4,189.,83.)
                if (i+7*j)%6==0 or (i*j)%7==6 or (j==1 and i in (2,3,8,13)):continue
                rng=np.random.default_rng(j*21+i)
                yaw=rng.choice([1.,1.,-1.,-1.,1.])*(90 if j==0 else -90)
                slots.append(([x+float(rng.uniform(-8.,8.)),y+float(rng.uniform(-22.,22.)),1.],yaw+float(rng.uniform(-1.,1.))))
        for x in (-3678.,-6444.):arrow(x,5664.,0.,1.,'chalk',1.22)
        for a in range(-7628,-3480,272):line('street',(a,5656.),(a+141.,5656.),6.,1.1)
        green((-3229.,4151.),(-3229.,4429.),143.,z=.94)
        green((-2905.,4392.),(-4756.,4392.),138.,z=1.06)
        green((-2802.,4394.),(-2802.,7015.),133.,z=.89)
        green((-2813.,6977.),(-7784.,6977.),141.,z=.82)
        green((-2881.,4392.),(-2794.,4392.),140.,z=1.07)
    db['paths']+=paths_extra()
    with layer('P1Fittings','solid',True,'P1',dist=8270.):
        stand('P1',-3739.,4057.,222.,277.,88.,-90.)
        stand('Parking',-4805.,4237.,178.,166.,70.,-90.)
        stand('Visitor',-2660.,5845.,172.,126.,58.,0.)
        for x in (-3393.,-4508.,-6511.,-7581.):
            Z('alu',x,6819.,218.,437.,6.,8)
            B('rail',x,6780.,441.,21.,119.,11.)
            B('day',x,6767.,435.,18.,71.,3.)
        for u in (-3975.,-7111.):
            B('mint',u,6773.,74.,49.,48.,149.,4.)
            B('frost',u,6773.,167.,58.,57.,92.,4.)
            badge('Solar',u,6743.,173.,43.,27.,-90.,'dark',2.)
            cord('rubber',[(u+27.,6774.,141.),(u+72.,6777.,63.),(u+59.,6774.,55.),(u+23.,6768.,96.)],2.1)
    paints=[('Quartz','frost',False),('Graphite','dark',False),('Marine','baydark',True),
            ('Silver','slat',True),('Garnet','cherry',False),('Cloud','cladding',True)]
    for i,(k,m,t) in enumerate(paints):
        with layer('Car'+k,'solid',True,'P1',at=[0.,0.,0.],dist=9370.):auto(m,t)
    rng=np.random.default_rng(29879)
    ids=list(range(len(paints)))+rng.choice(np.arange(6),size=len(slots)-6,p=[.34,.2,.08,.17,.065,.145]).tolist()
    for i,((coord,yaw),key) in enumerate(zip(slots,ids)):
        model='Car'+paints[key][0]
        s=float(rng.uniform(.956,1.037))
        if i<6:at(model,coord,yaw,s)
        else:instance('P1Parked%02d'%i,model,coord,yaw,s)
    db['parking']={'spaces':34,'parked':len(slots),'accessible':True}
def fleet():
    with layer('TruckWing','solid',True,'D2',at=[0.,0.,0.],dist=11000.):
        trailer()
    with layer('TruckLine','solid',True,'D2',at=[0.,0.,0.],dist=11000.):
        trailer('frost',True)
    at('TruckWing',[5040.,-3875.,0.],90.)
    at('TruckLine',[6628.,-3875.,0.],90.)
    # One parked vehicle, with a clear rear aisle outside receiving.
    instance('SupplyVan','TruckWing',[7033.,-981.,0.],180.,.836)
    with layer('Outbound','solid',True,'D2',dist=10100.):
        for j in range(2):
            for i in range(3):
                top=i!=1
                x=6433.+662.*i
                y=-428.+377.*j
                container(x,y,0.,180.,['mint','rust','bay'][(i+j)%3])
                if top and j==1:container(x,y,263.,180.,'bay' if i else 'mint')
        stand('Dispatch',5862.,-57.,169.,201.,73.,180.)
        postrail((6007.,241.),(8067.,241.),79.,'saffron',234.)
        for x in [6371.,7776.]:
            bollard(x,-1286.)
        for z in range(0,167,80):freight(6057.,-991.,z,136.,137.,54.,1)
        for y in (-1352.,-723.):
            line('street',(5822.,y),(8077.,y),9.)
    with layer('ToolStore','solid',True,'B2',dist=9010.):
        for i in range(3):
            container(-8182.,-6258.+i*770.,0.,90.,('mint','baydark','bay')[i])
            if i==0:container(-8182.,-6258.+i*770.,264.,90.,'rail')
        for y in (-4085.,-3277.,-2446.):container(-8195.,y,0.,90.,'mint')
        for i in (0,1,2):
            for j in range(2):
                with local([-6992.+243.*i,-3272.-j*234.,0.]):
                    B('wood',0.,0.,14.,193.,193.,28.)
                    ring('steel',(0.,0.,103.),41.,85.,142.,2,25)
                    for v in (46.,145.):ring('rail',(0.,0.,v),84.,88.,9.,2,24)
                    badge('Barcode',0.,88.,101.,56.,23.,90.,'dark',2.)
        for i in range(4):
            freight(-4351.,-3403.-176.*i,0.,152.,146.,82.,i,i)
        postrail((-7737.,-2999.),(-6151.,-2999.))
        stand('Stock',-6808.,-3027.,179.,227.,67.)
    parking()
