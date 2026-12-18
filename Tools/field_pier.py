"""Rail-mounted portals and bogies on the outfitting quay."""
from field_house import *
def runway_bogie(side,code,xx,y,paint,close):
    with local((xx,y,0.)):
        # The wheel tread sits on top of the head at Z=13. Flanges
        # straddle the head. The feet remain parallel even if the crane slews.
        for j in [-186.,-63.,63.,186.]:
            Y('iron',j,0.,67.,41.,54.,13)
            Y('darkSteel',j,0.,67.,125.,17.,9)
            for s in (-1,1):
                Y('darkSteel',j,17.*s,67.,7.,61.,13)
                Y('slat',j,66.*s,67.,12.,31.,11)
                Y('darkSteel',j,75.*s,67.,14.,21.,10)
        for s in (-1,1):
            B('rail',0.,51.*s,111.,509.,23.,148.)
            B(paint,0.,58.*s,149.,519.,18.,71.)
            B('deckOchre',0.,60.*s,132.,518.,21.,19.)
            B('slat',0.,64.*s,181.,536.,19.,11.)
        B('keelSteel',0.,0.,193.,536.,157.,24.)
        B(paint,0.,0.,243.,385.,145.,84.)
        B('stripe',0.,0.,292.,402.,165.,21.)
        if close:
            hit(0.,0.,277.,519.,165.,554.,trace=2)
            with surface('Wheel '+code,4911):
                for s in (-1,1):
                    for j in [-186.,-63.,63.,186.]:
                        Y('alu',j,82.*s,67.,6.,13.,8)
                        for k in range(6):
                            a=pi*k/3.
                            Y('steel',j+22.*cos(a),74.*s,67.+22.*sin(a),13.,3.,6)
                    for j in np.arange(-215.,244.,112.):
                        B('rail',j,62.*s,142.,14.,31.,96.)
                    B('rubberBoat',257.*s,0.,117.,36.,133.,69.)
                    B('saffron',267.*s,0.,157.,22.,132.,19.)
                    Z('wire',238.*s,0.,49.,73.,21.,9)
                    for h in (178.,192.):Y('steel',212.*s,0.,h,167.,5.,7)
                for j,m in enumerate(['slat','iron','wire']):
                    hose(m,[(-167.,-59.-7.*j,161.),(-245.,-72.,193.+j*7.),(-236.,-72.,249.+j*7.),(0.,-75.,249.+j*7.)],3.,6)
                poster('주행부   접근 금지',0.,82.*side,242.,179.,48.,90.*side,'gold',t=3.)
def fixed_portal(code,x,y,height,paint,near):
    with local((x,y,0.)):
        with surface('Pier · fixed '+code):
            h=height*.394
            for s in (-1,1):
                v=s*400.+3.
                B(paint,0.,v,382.,1682.,164.,167.)
                B('ice',0.,v,316.,1691.,174.,26.)
                B('slat',0.,v,457.,1714.,182.,23.)
                for k in range(-7,8):
                    B('cladding',104.*k,v,395.,12.,179.,133.)
                for d in (-1,1):
                    runway_bogie(s,code+'-'+str(s)+'-'+str(d),648.*d,v,paint,near)
                    # The A frame bears on the centres of the two wheel sets.
                    a=np.array([648.*d,v,432.]);b=np.array([364.*d,262.*s,h-86.])
                    tube_leg(a,b,174.,paint)
                    for i in (.27,.67):
                        tube_leg(a*(1-i)+b*i,a*(1-i-.041)+b*(i+.041),183.,'slat')
                    B('rail',a[0],v,472.,209.,203.,36.)
                    tube_leg((d*271.,v,466.),(d*577.,v,739.),57.,paint)
                    if near:hit(d*602.,v,638.,217.,184.,431.,trace=2)
                B(paint,s*562.,0.,719.,168.,981.,182.)
                B('cladding',s*562.,0.,621.,179.,986.,18.)
                B('rail',s*562.,0.,817.,181.,1023.,16.)
            B('rail',0.,0.,h-117.,1143.,967.,99.)
            B(paint,0.,0.,h-47.,1148.,955.,93.)
            Z('darkSteel',0.,0.,h+19.,66.,538.,26)
            Z('slat',0.,0.,height*.427,height*.058,506.,24,r2=454.)
            Z('wire',0.,0.,height*.446,41.,489.,26)
            Z('stripe',0.,0.,height*.457,41.,479.,24)
            # A caged ladder rises from the service end of the rail above the vehicle envelope.
            if near:
                for d in (-1.,1.):
                    yy=397.*d
                    ship_rail((-527.,yy*1.245),(527.,yy*1.245),h+1.,118.)
                    ship_rail((582.*d,-471.),(582.*d,481.),h+1.,118.)
                for i in range(16):
                    a=2*pi*i/16
                    tube_leg((511.*cos(a),511.*sin(a),h+26.),(451.*cos(a),451.*sin(a),height*.447),11.,'rail')
                B('darkSteel',-694.,-97.,h-48.,292.,391.,94.)
                B(paint,-694.,-97.,h+6.,301.,399.,31.)
                for v in (-1,1):
                    Z('slat',-851.,-99.+v*42.,h*.5,h,4.,7)
                for z in np.arange(49.,h+1.,36.):Y('slat',-846.,-99.,z,89.,3.4,6)
                for z in np.arange(257.,h+7.,192.):arc('stripe',(-851.,-99.,z),71.,4.,2,12,5,89.,270.)
                for p in np.linspace(.5*pi,1.5*pi,5):
                    Z('stripe',-854.+69.*cos(p),-99.+69.*sin(p),h*.5+137.,h-252.,3.,5)
                B('deckOchre',-831.,-99.,38.,186.,173.,74.)
                hit(-837.,-99.,357.,182.,166.,714.,trace=2)
                # Power cable drum, cover and fairlead.
                with local((24.,-421.,524.)):
                    X('rail',0.,0.,42.,347.,34.,10)
                    X('wire',0.,0.,43.,181.,102.,17)
                    for xx in (-98.,98.):
                        X('deckOchre',xx,0.,42.,23.,115.,17)
                        X('darkSteel',xx*1.16,0.,42.,19.,38.,11)
                    for xx in (-134.,134.):
                        B('rail',xx,0.,-4.,20.,105.,129.)
                        B('slat',xx,0.,-68.,52.,153.,19.)
                    for xx in range(-72,78,16):X('rubberBoat',xx,0.,42.,7.,104.,14,cap=False)
                    cord('wire',[(93.,-37.,93.),(207.,-153.,66.),(377.,-123.,-283.),(465.,-96.,-382.)],7.,7)
def pedestal_details(height,span,style,near):
    # Everything above the turntable shares the boom yaw.
    h=height
    B('rail',-267.,0.,h*.492,1521.,1132.,113.)
    B('slat',-269.,0.,h*.492+64.,1534.,1157.,21.)
    B(style,-653.,0.,h*.546,721.,917.,h*.094)
    for j in range(7):
        B('darkSteel',-1034.,0.,h*.535+j*44.,67.,1027.,37.)
    for s in (-1.,1.):
        B('iron',-687.,s*457.,h*.555,389.,21.,129.)
        for j in range(6):B('cladding',-675.,s*473.,h*.542+j*18.,393.,14.,6.)
        B('slat',-511.,s*352.,h*.623,856.,157.,29.)
        B('slat',-523.,s*364.,h*.746,811.,199.,33.)
        B('ice',-113.,s*181.,h*1.19,217.,187.,95.)
        Y('darkSteel',-184.,s*146.,h*1.193,127.,94.,16)
        Y('stripe',-184.,s*219.,h*1.193,19.,78.,13)
        tube('wire',(-181.,193.*s,h*1.21),(span,87.*s,h+71.),6.,6)
        tube('darkSteel',(-247.,169.*s,h*1.202),(-829.,s*264.,h*.605),6.,6)
        Y('darkSteel',span,s*107.,h,83.,108.,13)
        Y('saffron',span,s*155.,h,36.,89.,14)
        Y('rail',span,s*182.,h,23.,44.,13)
        if near:
            ship_rail((-943.,s*545.),(412.,s*545.),h*.492+78.,112.)
            ship_rail((-874.,s*432.),(-153.,s*432.),h*.746+16.,105.)
            for dx in [-252.,-429.,-644.,-797.]:B('slat',dx,s*315.,h*.684,11.,29.,421.)
            for x in (278.,374.,493.,561.):
                B('ice',x,139.+s*208.,h*.697,12.,19.,259.)
            for y in (44.,174.,265.):B('ice',591.,y,h*.697,11.,14.,265.)
            dz=h*.697-124.
            B('darkSteel',409.,139.,dz,436.,467.,28.)
            B('slat',394.,118.,h*.605,441.,554.,27.)
            tube_leg((325.,229.,h*.505),(486.,228.,h*.617),97.,style)
            tube('wire',(-203.,178.*s,h*1.169),(span-21.,s*47.,h-63.),5.,6)
    if not near:return
    for v in (-1.,1.):
        tube('slat',(-266.,v*45.,h*.716),(-224.,v*45.,h*1.185),4.,7)
    for p in np.arange(.722,1.182,37./h):
        Y('slat',-266.+(p-.716)*89.,0.,p*h,99.,3.5,6)
    for t in (.784,.894,1.004,1.112):
        Y('slat',-217.,0.,h*t,519.,15.,8)
        B('slat',-207.,0.,h*t,283.,633.,21.)
        ship_rail((-307.,-299.),(-307.,299.),h*t+8.,99.)
    B('stripe',-173.,0.,h*1.227,269.,526.,34.)
    Z('tail',-169.,0.,h*1.247,57.,31.,10)
    for j in range(10):
        t=(j+1)/11.
        x=374.+(span-374.)*t;z=h*(.585+.415*t)
        Y('slat',x,0.,z-75.,317.-133.*t,11.,6)
    for sign in (-1.,1.):
        cord('iron',[(394.,sign*167.,h*.585-153.),(span*.444,sign*128.,h*.675),
            (span*.734,sign*87.,h*.846),(span,sign*57.,h-82.)],4.,6)
