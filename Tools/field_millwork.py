"""Fabrication bay rolling stands, bored pipe flanges and joinery dust collection."""
from field_units import *
from field_instruments import legend,gauge,data_plate,head,stem
from field_hardware import stud,bend,joint,hold_down,operator,bearing,induction

def bored_flange(r,count=24):
    # The hole is a boundary of the plate itself. Each sector fans out to
    # the neighbouring hole's bisector. There are no black discs on the metal.
    d=pi/count
    inside=r-14.74
    outside=r+30.62
    half=9.12
    theta=np.linspace(-d,d,7)
    arc2=np.stack([np.cos(theta),np.sin(theta)],axis=-1)
    loop=np.vstack([arc2*outside,arc2[-1]*(r+13.),arc2[::-1]*inside,arc2[0]*(r+13.)])
    loop=np.vstack([loop,loop[0]])
    mid=np.array([r+14.,0.])
    # Distribute shoulder vertices evenly round the bore, including its countersink.
    t=np.linspace(-pi*.33,2*pi-pi*.33,len(loop))
    unit=np.stack([np.cos(t),np.sin(t)],axis=1)
    def deck(uv,y):return np.stack([uv[:,0],np.full(len(uv),y),uv[:,1]],axis=1)
    n=6*count
    for i in range(count):
        with local((0,0,0),-360.*i/count,1):
            a=deck(mid+unit*6.42,-half+.84)
            b=deck(mid+unit*6.42,half-.84)
            c=deck(mid+unit*7.31,half)
            e=deck(mid+unit*7.31,-half)
            skin('iron',[a,b],True)
            skin('nickel',[e,a],True)
            skin('nickel',[b,c],True)
            skin('tool',[deck(loop.copy(),-half),e])
            skin('alu',[c,deck(loop.copy(),half)])
    # The axial wall and turned front edge meet the plate tangentially.
    Y('steel',0.,0.,0.,half*2.,outside,n,cap=False)
    ring('steel',(0,0,0),inside-.62,inside+.01,half*2.,1,n)
    for y in [-6.28,6.28]:
        Y('nickel',0.,y,0.,1.,outside+.21,n,cap=False)
    ring('nickel',(0,half+.24,0.),inside+.54,r+4.62,.54,1,n)
    for radius in (inside+2.04,inside+4.84,r-1.36,r+25.7,r+27.53):
        ring('tool',(0,half+(.534 if radius<r else .12),0.),radius-.31,radius,.28,1,n)
    ring('steel',(0,-10.65,0.),r-1.73,r+10.,3.24,1,n//2)
    ring('iron',(0,-12.91,0.),r-.25,r+4.62,1.42,1,n//2)
    arc('tool',(0,-14.34,0),r+.49,1.49,1,n//2,6)

def turning_roll(r,h,drive):
    width=r*1.95
    for y in (-45.,45.):
        i_beam((-width/2,y,22.),(width/2,y,22.),19.,35.,'iron')
        for s in (-1.,1.):
            hold_down(width*s*.437,y,0,54.,32.,5.,'rail',2.21,False,True)
    B('darkSteel',0,0,38.,width,111.,6.,.84)
    B('slate',0.,0.,7.,width,93.,5.,1.)
    for x in np.arange(-width*.45,width*.47,32.):
        B('iron',x,0.,22.,4.,92.,28.)
        for y in [-42.,42.]:
            Z('rubber',x,y,41.,1.,3.72,12)
    for t in [-1.,1.]:
        x=t*(r+23)*.5
        z=h-.866025*(r+23)
        w=r*.254+24
        hold_down(x,0.,41.,w+9.,93.,6.4,'stripe',2.71,False,True)
        for y in [-35.,35.]:
            B('oxide',x,y,(z+32.)*.5,w-3.,9.8,z-48.,1.4)
            B('amber',x,y,(z+39.)*.5,w-14.,10.16,z-43.,1.45)
            Y('amber',x,y,z-12.,10.15,25.,24)
            B('stripe',x-(w*.43-1.3)*t,y,(z+15.)*.5,4.,16.,z-64.,.74)
        for y in [-17.,17.]:
            Y('wire',x,y,z,23.,23.,32)
            Y('rubber',x,y,z,19.,23.77,32)
            Y('amber',x,y,z,24.5,18.3,28)
            Y('tool',x,y,z,25.5,12.7,22)
        Y('nickel',x,0.,z,88.,8.41,18)
        Y('slate',x,43.,z,8.43,15.35,23)
        Y('iron',x,48.,z,4.88,12.31,24,r2=10.99)
        Y('steel',x,52.,z,4.78,9.,20)
        Y('tool',x,54.,z,2.68,5.77,6)
        for j in range(6):
            with local((x,47.3,z),j*60.,1):stud(0,0,12.76,1.48,1)
        if drive and t==1:
            B('ocean',x,-60.,z-21.,46.,36.,66.,3.)
            Y('ocean',x,-60.,z,33.,23.,25)
            induction(x,-112.,z,90,'foundry',.66,False)
            B('steel',x,-94.,z-24.,49.,89.,9.,1.2)
            for v in [-17.,17.]:B('orange',x+v,-82.,(z+9.)*.5,5.,67.,z-53.)
    legend('TR    /    04',0.,55.,21.,65.,14.,90,'metal')
    for k in [-1.,1.]:
        B('amber',k*width*.448,55.,21.,width*.084,2.41,18.,1.)
        for i in [-1,0,1]:
            with local((k*width*.448+i*width*.022,56.29,21.),22.,1):
                B('wire',0.,0.,0.,.0097*width,.647,17.71)

def pipework(index,u,dx,length,r):
    height=r+91.
    with surface('S13 · drive and steady rollers '+str(index),3210):
        for s in [-1,1]:
            with local((u,s*length*.314+dx,0)):
                turning_roll(r,height,s>0)
    # Mill scale, slightly different spools and raised circumferential welds.
    n=[84,72,64][index]
    widths=[.0,.193,.49,.76,1.]
    for j,(a,b) in enumerate(zip(widths,widths[1:])):
        mid=dx+length*((a+b)*.5-.5)
        ring(tint('steel',(.91,1.06,.84,.97)[j]),(u,mid,height),r-14.88,r,length*(b-a),1,n)
        if j:
            y=dx+length*(a-.5)
            Y('tool',u,y,height,11.32,r+.14,n,cap=False)
            Y('darkSteel',u,y,height,5.15,r+.48,n,cap=False)
            arc('nickel',(u,y,height),r-.14,1.923,1,n,7)
            arc('tool',(u,y,height),r-14.63,1.32,1,n,6)
            for k in [-1.,1.]:Y('steel',u,y+2.24*k,height,1.47,r+.56,n,cap=False)
    for s in [-1,1]:
        with local((u,dx+s*length*.5,height),0. if s==1 else 180.):
            bored_flange(r,(24,20,16)[index])
    # A small etched ID sits on its mounting bracket.
    with local((u,dx+.32*length,height),-65.,1):
        B('darkSteel',0.,-71.,r+.46,70.,29.,1.23,.36)
        with local((0.,-71.,r+1.18),-90.,1):
            legend('SF  /  P-0'+str(index+1),0.,0.,0.,32.,10.,0,'metal')
    hit(u,dx,height,r*1.965,length+17,r*2.06,trace=2)
    hit(u,dx,48,r*1.58,length,96,trace=2)

def timber_feeder():
    # The first and last pitches stay inside enclosed hoppers. Consecutive
    # runs use the same spacing, so no plank reverses or vanishes on the bed.
    pitch=188.
    duration=5.38
    for x,col,caption,tro in [(-627.,'teal','목재 공급',1),(309.,'slat','연마품 적재',-1)]:
        B('iron',x,26.,18.,205.,111.,20.,2.)
        B(col,x,26.,77.,205.,111.,106.,2.71)
        B('iron',x,26.,129.,211.,113.,5.,.8)
        B('slat',x,26.,151.,212.,110.,11.,1.1)
        B(col,x-tro*102.,26.,136.,5.,109.,30.,1.)
        for s in (-1,1):
            B(col,x,26.+s*52.,136.,212.,7.,30.,1.)
            for dx in [-84.,84.]:
                hold_down(x+dx,26.+s*42.,0.,36.,36.,9.,'slate',2.)
                B('slate',x+dx,26.+s*51.,183.,7.,14.,76.,.92)
                stud(x+dx,26.+s*58.,158.,2.12,1,s)
        legend(caption,x,82.,94.,105.,23.,90,'black')
        for i in range(4 if tro>0 else 3):
            xj=x+sin(i*26.)*6.07
            B('stock2' if i%2 else 'wood',xj,30.+i%2*2.34,163.+i*13.79,172.,49.,13.79,.47)
            B('stock',xj-66.,55.+i%2*2.34,163.+i*13.79,9.,.99,14.)
        for xj in [-72.,-64.,36.,45.,54.,63.,72.]:
            B('wire',x+xj,82.3,45.,3.31,2.3,15.,.27)
        hit(x,28.,98.,207.,109.,195.,trace=2)
    for x in (-450.,129.):
        B('rail',x,30.,110.,143.,105.,16.,1.)
        for sign in [-1,1]:
            B('steel',x,30.+sign*46.,120.,146.,7.,14.,.57)
            for i in range(6):
                xc=x-60.+i*24.
                Y('darkSteel',xc,30.+48.*sign,120.,8.,6.21,15)
                Y('nickel',xc,30.+52.*sign,120.,5.,4.21,12)
                stud(xc,30.+54.*sign,120.,2.64,1,sign)
            B('iron',x,28.+sign*41.,55.,12.,11.,106.)
            hold_down(x,28.+sign*41.,0.,31.,32.,6.,'darkSteel',1.69)
        for i in range(6):
            xx=x-60.+i*24.
            with surface('S20 · feed roll %g'%xx,2670,True,
                         motion=motor(20,spin(1,math.degrees(pitch/(duration*8.3)),(xx,30.,120.)),128,0,.87)):
                Y('steel',xx,30.,120.,88.,8.3,19)
                Y('tool',xx,30.,120.,92.,6.56,16)
                B('nickel',xx,30.,128.,1.,82.,.71)
        hit(x,31.,62.,140.,103.,124.,trace=2)
    with surface('S20 · timber feed',4600,True,motion=motor(20,travel([pitch,0.,0.],duration,.0,3),128,0,.87)):
        for i in range(5):
            x=-635.+i*pitch
            B('stock2',x,31.,135.26,172.,49.,13.92,.61)
            for j in range(7):
                B('wood' if j%3 else 'wood2',x-71+j*22.,55.56,132.4+(j*7%4),13+j%5,.446,.73)
            for s in (-1.,1.):
                B('wood',x+s*84.,31.,135.26,4.44,49.22,14.11,.62)
                B('tape',x+s*82.,55.78,135.26,2.18,.51,13.8)
            legend('EX   12',x+46.,55.83,135.32,31.,9.,90,'paper')
    for x in [-357.,-317.,-49.,-9.]:
        hold_down(x,50.,0.,44.,31.,5.5,'iron',1.8)
    B('iron',-181.,-40.,9.,412.,199.,17.,1.68)
    for x in [-200.,-84.]:
        B('wire',x,56.,69.,109.,2.67,87.,.48)
        B('teal',x,57.8,69.,107.,2.29,85.,.77)
        bend('nickel',[(x-11,57.8,100.),(x-11,64.,100.),(x+11,64.,100.),(x+11.,57.8,100.)],1.39,3.,9)
        for k in range(6):
            B('darkSteel',x,59.2,38.+k*6.,68.,.8,3.,.39)
            with local((x,59.72,39.+k*6.),-19.,0):
                B('teal',0.,0.,0.,69.,2.85,2.27,.37)
    # Machine guards are attached to the roll bearing brackets. Narrow, clear
    # windows expose the drums and timber without hiding the relative motion.
    B('teal',-166.,62.,235.,345.,59.,18.,1.72)
    for x in [-333.,1.]:
        B('teal',x,77.,189.,12.,25.,101.,2.)
        B('darkSteel',x,76.,140.,15.,29.,7.,.91)
    B('ice',-166.,83.,212.,318.,14.,28.,1.23)
    B('ice',-166.,83.,153.,318.,13.,14.,1.23)
    for z in (163.,195.):
        B('teal',-166.,87.,z,318.,6.,8.,.91)
        B('wire',-166.,84.,z,318.,2.,9.)
    for i in range(5):
        x=-319.+i*77.
        B('wire',x,84.,179.,10.,5.,37.,.61)
        B('teal',x,87.,179.,8.,6.,37.,.61)
        if i<4:B('clear_',x+38.,88.,179.,73.,.47,28.)
    legend('SD-01    /    목재 평면 연마',-177.,90.23,211.,166.,21.,90,'blue')
    for x in [-61.,-46.,-31.]:
        operator(x,90.13,211.,4.04,'signal' if x<-55 else 'emerald' if x>-40 else 'wire','selector' if x==-46. else 'round',front=90)
    for x in [-308.,-288.,-269.]:
        Y('iron',x,91.31,211.,3.2,6.51,16)
        gauge(x,95.,211.,5.95,90,x%92-46.)
    B('red',-166.,90.,154.,314.,5.,5.,1.)
    for x in [-322.,-11.]:
        B('wire',x,90.,154.,5.,8.,9.,1.)
    for x in (-325.,-220.,-112.,-9.):
        stud(x,91.,237.,1.4,1,1,True)

def argon_cart():
    from field_hardware import canister
    cart(-532,499)
    for k,x in enumerate([-563,-504]):
        canister(x,499.,30.,176.,15.2)
        for h in (34.,176.):
            Z('iron',x,499.,h,2.,15.56,24,cap=False)
        Z('brass',x,499.,220.,7.,2.4,6)
        arc('teal',(x,499.,223.),6.1,.951,2,22,7)
        for j in range(0,360,90):
            with local((x,499,223.),j):B('teal',0,2.65,0,1.16,6.,1.16)
        Y('brass',x,515.,213.41,16.,2.45,12)
        Y('brass',x,524.,213.41,9.,6.57,22)
        Y('steel',x,529.,213.41,4.48,6.83,23)
        Y('wire',x,536.,213.41,12.,3.87,19)
        for a in range(12):
            with local((x,536.,213.41),30.*a,1):
                Y('shadow',0,0,3.67,10.,.781,8)
        for t in [-1.,1.]:
            tube('brass',(x,524.,213.41),(x+8*t,524.,225.),1.47,10)
            gauge(x+8*t,527.,228.6,6.84,90,(-78.,34.)[int(t==1)]+k*8.)
        Y('tool',x,501.,31.,48.,2.,10)
        for y in (473.,525.):B('darkSteel',x,y,37.,46.,5.,13.,1.21)
        for h in [78.,143.]:
            ring('steel',(x,499.,h),15.13,16.21,4.3,2,23)
            B('nickel',x,514.,h,11.,3.1,4.62,.36)
            for u in (-3.52,3.52):stud(x+u,515.49,h,.83,1)
            Y('darkSteel',x,475.,h,22.,1.72,9)
        for h in [154.,168.]:Z('light',x,499.,h,1.41,15.38,24,cap=False)
        legend('Ar',x,514.2,161.,14.,9.8,90,'paper')
        bend('hose',[(x,524.,211.),(x+23.,524.,211.),(x+23.,522.,95.),(x+20.,522.,95.)],1.77,8.,9)
    B('rail',-532.,468.,101.,136.,7.,7.,1.)
    for h in (78.,143.):B('iron',-532.,468.,h,136.,8.,5.)
    for x in [-593.,-472.]:B('iron',x,468.,95.,6.,6.,135.)
    X('nickel',-493.,522.,95.,104.,3.,11)
    for x in (-540.,-481.,-447.):
        X('brass',x,522.,95.,8.,5.28,6)
    B('rail',-533.,536.,68.,5.,5.,84.,1.)
    legend('Ar    /    아르곤',-533.,538.,104.,93.,23.,90,'green',raised=1.)
    # Keep the hose outside the flange until it has cleared the bore.
    # The return bend and the coupling sit inside the wall of the pipe.
    points=[(-417,523,91),(-367,519,67),(-311,516,63),(-272,519,84),
            (-210,535,151),(-172,519,229),(-149,494,274),(-145,438,268),
            (-155,393,236),(-165,354,205)]
    bend('hose',points,3.04,45.,11,10)
    tube('nickel',points[0],(-406.,522.,85.7),3.92,11)
    tube('brass',points[-1],(-168.,339.,202.),3.41,11)
    for x in [-588.,-476.]:
        for t in (-1,1):Y('nickel',x,499.+t*37.,11.,11.,5.1,13)

def cyclone():
    # A continuous inlet elbow also crosses the two wall mounting collars.
    B('steel',-153.,-78.,247.,119.,107.,11.,1.67)
    Z('slat',-153.,-78.,262.,22.,54.,33,r2=32.)
    bend('alu',[(-153.,-78.,271.),(-153.,-78.,432.),(-153.,-551.,432.),(527.,-551.,432.),(576.,-537.,432.)],31.,69.,29,12)
    for z in (289.,337.):
        Z('tool',-153.,-78.,z,7.,32.5,27,cap=False)
    for y in [-199.,-321.,-447.]:
        Y('nickel',-153.,y,432.,8.,32.,25,cap=False)
        Y('iron',-153.,y,432.,1.72,32.2,25,cap=False)
    for x in [-24.,139.,302.,465.]:
        X('steel',x,-551.,432.,10.,33.,23,cap=False)
        B('rail',x,-590.,398.,15.,161.,6.,.74)
        B('iron',x,-666.,379.,26.,8.,96.,1.13)
        tube('rail',(x,-661.,336.),(x,-522.,393.),3.29,8)
        for h in (348.,408.):stud(x,-661.,h,2.35,1,1,True)
        arc('rail',(x,-551.,432.),32.54,1.36,0,27,6)
    # Floor-supported dust separator, cone, quick clamp and lower drum.
    with local((630.,-557.,0.)):
        Z('ocean',0.,0.,388.,174.,88.,44)
        Z('ocean',0.,0.,212.,181.,23.,44,r2=88.)
        Z('ocean',0.,0.,482.,17.,89.,44,r2=64.)
        for z in (303.,314.,406.,473.):
            Z('iron',0.,0.,z,6.,89.41,42,cap=False)
            Z('skyblue',0.,0.,z+1.,3.68,90.,42,cap=False)
        for j in range(22):
            with local((0,0,0),360.*j/22):
                B('ocean',88.,0.,309.,14.,8.,2.62,.4)
                stud(92.,0.,310.,1.71)
        Z('steel',0.,0.,125.,14.,24.,25)
        for j in range(7):Z('wire',0.,0.,96.+j*3.5,2.6,24.,22,cap=False)
        Z('rubber',0.,0.,106.,27.,23.46,25)
        Z('steel',0.,0.,48.,89.,36.5,29)
        Z('darkSteel',0.,0.,92.,7.,38.,27)
        for z in (7.,32.,65.,89.):arc('nickel',(0.,0.,z),36.5,1.54,2,29,6)
        legend('회수통',0.,36.36,54.,34.,10.,90,'paper')
        for x in (-79.,79.):
            for y in (-73.,73.):
                z=hold_down(x,y,0,35.,35.,4.71,'foundry',2.38,True)
                B('foundry',x,y,(279.+z)*.5,11.,11.,279.-z)
                B('iron',x,0.,272.,13.,165.,13.,1.)
                tube('ocean',(x,y,249.),(x*.72,y*.72,323.),5.26,7)
            for s in [-1,1]:
                tube('foundry',(x,-69.*s,31.),(x,69.*s,257.),3.54,6)
                B('ocean',0.,s*73.,272.,172.,12.,13.,1.)
        legend('DC-20    /    목분 집진',0.,88.,374.,121.,28.,90,'blue')
        Z('ocean',0.,0.,506.,41.,38.,29)
        B('ocean',5.,0.,533.,123.,83.,49.,6.)
        induction(-10.,0.,577.,180,'slat',.745,False)
        B('ocean',84.,0.,532.,87.,64.,46.,2.11)
        B('ocean',189.,0.,533.,162.,65.,59.,3.1)
        for k in range(4):
            x=131.+k*36.
            Z('darkSteel',x,0.,503.,18.,17.,18)
            Z('ivory',x,0.,368.,254.,16.5,22)
            for z in [243.,355.,488.]:
                arc('steel',(x,0.,z),16.5,1.2,2,26,6)
            for j in range(7):
                with local((x,0.,367.),j*360./7.):
                    Z('paper',15.,0,0.,242.,1.84,7)
        hit(2.,0.,213.,199.,194.,426.,trace=2)
