"""F2 indexed rotary tub line. The eight pockets, pot feeder, dosing piston,
foil press, take-off ram, conveyor and checker share a shaft angle. Units cm."""
from work_bench import *
from work_inspect import checker_lamp

def smooth(v):
    q=np.clip(v,0.,1.)
    return q*q*(3.-2.*q)
def step(v,a,b):
    return smooth((v-a)/(b-a))
def peak(v,a,b,d,f):
    return step(v,a,b)-step(v,d,f)
def tub():
    Z('ivory',0.,0.,5.37,10.74,8.52,21,r2=10.32,cap=False)
    Z('ice',0.,0.,.33,.66,8.44,21)
    ring('pvcWhite',(0.,0.,10.81),9.65,10.9,.9,2,21)
    ring('merlot',(0.,0.,7.7),9.44,10.12,2.,2,20)
    ring('stock2',(0.,0.,2.8),8.54,9.16,.95,2,20)
    B('pvcWhite',0.,9.31,5.4,10.1,1.1,6.71,.18)
    poster('팥앙금',0.,9.98,5.65,9.48,4.18,90,'ice',t=0.)
def fill(c):
    X0=121.
    Y0=-111.
    R=58.
    Z0=114.
    # The manual buttons are outside the envelope of the filling table.
    c.set([(0.,'빈 용기 공급','01','번'),(1.78,'앙금 충전','250','g'),(3.42,'덮개 정렬','03','번'),
          (5.11,'윗면 밀봉','04','번'),(6.81,'완성품 이송','05','번'),
          (8.59,'포장 상태 대조','06','번'),(10.21,'로트 기록','07','번'),(11.56,'다음 묶음','08','번')])
    with c.block('위생 충전기',4620):
        solid('zinc',X0,Y0,53.,162.,169.,98.,2.6,trace=2)
        B('tool',X0,Y0,103.,175.,186.,7.,1.3)
        B('steel',X0,Y0,107.,168.,179.,2.)
        B('darkSteel',X0,-26.,54.,155.,3.,89.,.73)
        for s in (-1,1):
            B('pvcWhite',X0+s*38.,-24.,54.,74.,3.,86.,1.)
            B('steel',X0+s*14.,-22.,44.,9.,5.,23.,1.)
            B('wire',X0+s*14.,-19.,44.,4.,3.,13.,.56)
            for v in (-1,1):
                Z('iron',X0+s*65.,Y0+75*v,6.8,13.6,6.,17)
                Z('rail',X0+s*65.,Y0+75*v,3.,5.8,10.,17)
                Z('nickel',X0+s*76.,Y0+85*v,161.,106.,3.8,16)
            B('iron',X0+s*76.,Y0,216.,7.,178.,8.,.54)
            B('slat',X0,Y0+85*s,216.,157.,8.,8.,.54)
            B('zinc',X0,Y0+84*s,136.,156.,5.,3.5)
        B('rail',X0,Y0,215.,91.,82.,8.,.85)
        Z('darkSteel',X0,Y0,137.,56.,16.,25)
        Z('nickel',X0,Y0,169.,18.,19.,26)
        Z('teal',X0,Y0,187.,28.,14.,21)
        for zz in [157.,171.,197.]:Z('iron',X0,Y0,zz,4.,16.,16)
        hit(X0,Y0,153.,168.,173.,104.,trace=2)
        # Individual container magazines at 9 and 6 o'clock.
        for k,(x,y) in enumerate([(X0-R,Y0),(X0,Y0+R)]):
            Z('steel',x,y,185.,5.,23.,25)
            ring('tool',(x,y,157.),11.6,17.,7.,2,18)
            for j in range(4):
                u=math.cos(j*math.pi/2+.41)*15
                v=math.sin(j*math.pi/2+.41)*15
                Z('chrome',x+u,y+v,194.,81.,1.4,9)
                Z('darkSteel',x+u,y+v,233.,4.,1.8,9)
            if not k:
                for i in range(17):
                    Z('pvcWhite',x,y,164.+i*3.51,6.4,10.1,17,r2=10.61)
                    Z('merlot',x,y,167.46+i*3.51,.91,10.94,17)
            else:
                Z('ice',x,y,186.,57.,10.7,20)
                for i in range(14):Z('zinc',x,y,159.+i*4.,.92,11.17,20)
        # Offset product hopper, metering head and spindle.
        Z('tool',X0-43.,Y0-34.,206.,65.,6.7,16)
        Z('zinc',X0-43.,Y0-34.,240.,43.,8.6,21,r2=40.6)
        Z('steel',X0-43.,Y0-34.,283.,45.,40.3,27)
        for z in [261.,305.]:Z('tool',X0-43.,Y0-34.,z,5.,42.,25)
        Z('alu',X0-43.,Y0-34.,311.,9.,42.6,29,r2=9.)
        Z('wire',X0-43.,Y0-34.,317.,5.,8.,11)
        x=X0-R*math.sqrt(.5)
        y=Y0+R*math.sqrt(.5)
        Y('nickel',x,Y0+2.,198.,85.,7.,16)
        Z('tool',x,y,181.,38.,9.,18)
        Z('teal',x,y,204.,16.,12.,19)
        B('alu',x+22.,y,185.,29.,13.,13.)
        hose('skyblue',[(x+7,y,178),(x+26,y+18,172),(x+37,y-5,184),(X0,Y0,191)],1.38,7)
        x=X0+R*math.sqrt(.5)
        for dx in [-13.,13.]:
            Z('steel',x+dx,y,184.,62.,2.,12)
        B('zinc',x,y,171.,37.,28.,12.,.86)
        Z('teal',x,y,199.,37.,9.,20)
        hose('wire',[(x+2,y,202),(x+17,y+21,210),(x+29,y+30,178),(X0+77.,Y0+73.,112.)],1.69,7)
        # A covered automatic packer receives the finished tubs.
        B('wire',306.,Y0,124.65,251.,33.,6.)
        B('iron',310.,Y0,117.,246.,49.,8.)
        for s in [-1,1]:
            B('teal',310.,Y0+19.*s,121.,248.,6.,16.)
            X('steel',310.,Y0+19.*s,132.,246.,1.63,10)
            for x in [254.,382.]:
                B('rail',x,Y0+19.*s,58.,7.,7.,116.)
                B('iron',x,Y0+19.*s,3.,16.,13.,6.)
            B('slat',433.,Y0+s*32.,88.,117.,7.,173.)
        B('wire',437.,Y0,142.,103.,65.,66.)
        B('steel',431.,Y0,172.,129.,78.,13.,1.7)
        B('zinc',431.,Y0,73.,106.,68.,89.,2.)
        for j in range(6):B('iron',422.,Y0+36,77.+j*5,52.,5.,2.84)
        poster('묶음 포장',427.,Y0+37.,145.,88.,21.,90,'kelp',t=1.7)
        hit(297.,Y0,77.,173.,45.,129.,trace=2)
        hit(432.,Y0,89.,123.,71.,178.,trace=2)
        B('rail',-26.,-76.,78.,12.,11.,154.)
        B('iron',-25.,-75.,3.,52.,39.,6.,1.1)
        B('teal',-15.,-53.,112.,91.,32.,31.,1.73)
        B('ice',-15.,-36.,112.,87.,4.,25.,1.)
        for j in range(4):
            u=-41.+j*20.
            Y('dark',u,-33.47,113.,3.23,5.1,19)
            Y('tool',u,-31.76,113.,2.76,4.1,17)
            B('wire',u,-33.21,104.,9.,.63,2.25)
        Y('lemon',-41.,-29.,113.,4.,6.1,18)
        Y('signal',-41.,-25.,113.,7.,4.3,15)
        instruction_hook(-63.,-66.,146.,c.code,c.job,['용기 확인','밀봉 상태','포장 단위','이력 기록'])
        hit(-19.,-53.,86.,82.,27.,167.,trace=3)
        rubber_mat(-7.,1.,113.,72.)
        c.mark_body(z=2.45)
        poster('팥앙금    /    소포장',X0+2.,Y0+88.,223.,151.,25.,90,'teal')
        chart('machine',X0,Y0,177.,186.)
        chart('machine',343.,Y0,291.,56.)
    c.monitor(-11.,-54.,155.,59.,92.,'teal',pole=False)
    yellow_tower(c,X0+74.,Y0-84.,214.,bell(.17,.31,11.91,12.4))

    ticks=T*(8./DURATION)
    cycle=ticks%1.
    advance=np.floor(ticks)+step(cycle,.667,.995)
    with c.part('팔분할 회전판',(X0,Y0,Z0),rz(-45.*advance),cycle=False,freeze=False):
        Z('steel',0.,0.,-2.51,5.,74.,46)
        Z('shadow',0.,0.,-6.,3.,69.,39)
        Z('darkSteel',0.,0.,2.,6.,22.,24)
        for j in range(8):
            with local((0.,0.,0.),j*45.):
                ring('foundry',(R,0.,.4),9.27,12.4,1.75,2,18)
                ring('nickel',(R,0.,1.4),9.3,12.1,.61,2,18)
                fastener(39.,0.,0.,2.2)
                B('darkSteel',72.,0.,-1.31,4.1,7.,2.2)
    head=peak(cycle,.02,.19,.55,.655)
    product=peak(cycle,.165,.212,.464,.514)
    nozzle_x=X0-R*math.sqrt(.5)
    nozzle_y=Y0+R*math.sqrt(.5)
    with c.part('정량 노즐',V(nozzle_x,nozzle_y,146.-17.4*head),cycle=False,freeze=False):
        Z('nickel',0.,0.,21.,36.,5.2,15)
        Z('iron',0.,0.,4.,7.,6.44,17)
        Z('steel',0.,0.,1.27,2.54,2.9,15,r2=5.8)
    amount=step(cycle,.17,.504)
    line=146.-17.4*head
    depth=Z0+1.+8.57*amount
    with c.part('충전 흐름',V(nozzle_x,nozzle_y,.5*(line+depth)),scale=V(product,product,line-depth),cycle=False,freeze=False):
        Z('merlot',0.,0.,0.,1.,2.5,16)
    with c.part('밀봉 금형',V(X0+R*math.sqrt(.5),nozzle_y,151.-24.68*head),cycle=False,freeze=False):
        Z('chrome',0.,0.,24.,39.,5.2,16)
        Z('iron',0.,0.,4.3,8.,12.91,20)
        Z('nickel',0.,0.,1.,2.,13.1,21)
    lift=peak(cycle,.025,.21,.483,.625)
    with c.part('포장 배출 받침',V(X0+R,Y0,112.+13.74*lift),cycle=False,freeze=False):
        Z('tool',0.,0.,.35,3.21,8.46,16)
        Z('slat',0.,0.,-8.,17.,4.23,16)
    # The lid, product and container have the same serialized path on the
    # conveyor. Hidden travel is completely inside the feed and packer.
    for k in range(8):
        age=(ticks-k)%8.
        n=np.floor(age)
        a=np.deg2rad(180.-45.*np.minimum(4.,n+step(cycle,.667,.995)))
        exit0=np.clip((age-4.21)*113.,0.,254.)
        x=X0+R*np.cos(a)+exit0
        y=Y0+R*np.sin(a)
        z=Z0+35.3*(1.-step(age,.021,.53))+13.75*step(age,4.03,4.21)
        # The offstage return occurs while completely inside the housings.
        # Reuse exactly the same pot when leaving the opposite chute.
        pos=mix(V(x,y,z),V(X0-R,Y0,Z0+35.3),step(age,6.93,7.55))
        shown=1.-step(age,6.52,6.75)+step(age,7.74,7.98)
        with c.part('용기 '+str(k),pos,scale=shown,cycle=False,freeze=False):tub()
        full=step(age,1.17,1.504)*(1.-step(age,6.48,6.73))
        with c.part('앙금 '+str(k),pos+V(0.,0.,.51),scale=V(full,full,full),cycle=False,freeze=False):
            Z('merlot',0.,0.,4.49,8.89,7.94,18,r2=9.27)
            Z('merlot',0.,0.,9.13,.74,7.1,17,r2=3.28)
            arc('oxide',(.65,-.2,9.32),4.37,.31,2,17,6,33.,263.)
            Z('merlot',.7,.84,9.58,.57,2.28,15,r2=.619)
        cap=step(age,1.973,2.096)*(1.-step(age,6.52,6.75))
        cover=pos+V(0.,0.,11.62+32.*(1.-step(age,2.108,2.46)))
        with c.part('덮개 '+str(k),cover,scale=cap,cycle=False,freeze=False):
            Z('zinc',0.,0.,0.,.697,11.,24)
            Z('merlot',0.,0.,.4,.34,10.56,23)
            marking('팥앙금',0.,0.,.61,15.,6.,0,'ice')
    up=bell(.79,1.63,3.56,4.51)
    down=bell(6.91,7.81,10.95,11.78)
    go=bell(1.71,1.96,2.24,2.47)
    accept=bell(8.04,8.34,8.53,8.88)
    accept2=bell(10.12,10.37,10.61,10.87)
    w=Human('Assembly',(0.,0.,2.46),-90.,lean=4.+6.1*(up+down),
      twist=-4.82*up+12.34*bell(2.4,4.05,6.55,7.78),low=2.7*(up+down),
      gaze=mix(V(-14.,-46.,147.),V(X0+54.,Y0,127.),bell(2.32,3.41,6.54,7.65)+bell(10.71,11.31,11.59,12.67)))
    w.hand(-1,V(-21.,-21.5-6.81*go,113.+3.1*(1.-go)),up,'buttons',aim=(0.,-1.,-.03))
    w.hand(1,V(19.-20.*ease(8.88,9.97),-19.32-8.94*(accept+accept2),113.+4.1*(1.-accept-accept2)),
           down,'buttons',aim=(0.,-1.,-.033))
    for i,t in enumerate([go,accept2,accept]):
        with c.part('입력 '+str(i),V(-21.+i*20.,-28.3-1.88*t,113.)):
            Y(['emerald','amber','skyblue'][i],0,0,0,3.8,3.6,17)
    c.cast(w,'포장')
    c.view((285.,215.,197.),(108.,-80.,133.),65.)
    c.view((336.,96.,227.),(261.,-111.,132.),65.,c.code+'-out')
    c.view((61.,-14.,158.),(76.,-81.,115.),65.,c.code+'-fill')
    c.view((175.,36.,201.),(116.,-98.,121.),62.,c.code+'-lid')
    c.view((355.,-16.,184.),(314.,-98.,131.),45.,c.code+'-box')
