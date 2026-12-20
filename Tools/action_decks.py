"""Repairs from the guarded side. Every grating has its full size while
parked, in motion and in service. Opposite handles, latches, trolleys and
hinges are driven on the same clock as the two technicians."""
from field_tasks import *
from action_stage import *
from field_hardware import stud

def grating(w,d,h=4.,color='zinc',strips=17,nog=4):
    for s in [-1,1]:
        B('rail',s*(w*.5-1.4),0.,h*.5,2.8,d,h,.37)
        B('rail',0.,s*(d*.5-1.4),h*.5,w-4.,2.8,h,.37)
    for x in np.linspace(-w*.5+5.,w*.5-5.,strips):
        B(color,x,0,h*.56,1.93,d-4.,h*.78,.19)
    for y in np.linspace(-d*.5+5.,d*.5-5.,nog):
        B('steel',0.,y,h*.42,w-4.,1.31,h*.76)
def insert(shape):
    w=118.
    grating(w,29.,6.7,'alu',24,4)
    B('saffron',0.,14.3,4.1,w,1.84,6.8,.36)
    for x in range(-52,56,9):
        with local((x,15.3,4.),-31.,1):B('shadow',0,0,0,4.,.48,6.47)
    for sign in (-1,1):
        B('iron',sign*46.,0.,1.,7.,40.,2.,.23)
        for off in (-15.,15.):
            x=32.*sign+off
            for yy in (0.,13.):Z('nickel',x,yy,11.1,10.,1.6,12)
            Y('wire',x,6.5,16.,16.,1.97,12)
            Z('zinc',x,0.,7.2,1.87,3.23,8)
            for yy in (-1.,14.):Y('lemon',x,yy,16.,1.2,2.,12)
        B('ocean',sign*54.,12.8,10.5,8.4,8.,11.,.91)
        Y('zinc',sign*54.,17.,11.,3.1,2.7,10)
    poster({'roof':'PV · 16','deck':'SC · 04','cover':'P · 05'}[shape],0.,15.54,4.17,19.,5.81,90,'navy',t=.42)

def hinge(axis,opening,state,name,q,k,pivot,draw,times,offset=None):
    # The same manufacturer geometry is used in both states, including
    # the far plates visible in the opening shot.
    t0,t1=times
    step=ease(t0,t1)
    r=[rx,ry,rz][axis](opening*(1.-step))
    p=frames(pivot)
    if offset is not None:p=p+col(1.-step)*np.array(offset)
    with q.base(name+' parked',p[0],family(q.n,128,state)):
        with local(p[0],opening,axis):draw()
    dormant(q,k,q.code+' : '+name+' parked')
    with rig(q,k,name,p,r,state=family(q.n,state)):draw()
    return p,r

def piston(q,k,code,base,eye):
    # Constant die-cast sleeve length and a chrome piston going into it.
    p=frames(base)
    off=eye-p
    axis=unit(off)
    l=norm(off)
    assert l.min()>4.
    phi=swing(np.broadcast_to(axis[-1],axis.shape),axis)
    n=axis[-1]
    with q.base(code+' base'):
        Y('rail',*base,9.3,4.6,14)
    # Periodic collars show the extension without stretching the casing.
    for end,loc,sg,m,radius,width in [('front',p,1.,'ocean',3.28,.88),('rod',eye,-1.,'nickel',2.2,.81)]:
        def body():
            dist=width*l.min()
            tube(m,n*1.91*sg,n*dist*sg,radius,14)
            tube('iron',n*(dist-2.91)*sg,n*(dist+.4)*sg,radius+.56,12)
            Y('tool',0,0,0,11.,3.34,14)
        # Stowed cylinder and linkage silhouette.
        st=code+' '+end
        with q.base(st+' rest',loc[0],family(q.n,128,1)):
            with local(loc[0]):
                g.basis=g.basis@phi[0]
                body()
        dormant(q,k,q.code+' : '+st+' rest')
        with rig(q,k,st,loc,phi):body()

def screener(q,k):
    base=np.array([-14512.,-10226.,0.])
    import screen_hatch as hatch
    # The actual panel the technician moved slides back onto its supports.
    lift=1.-ease(4.04,4.62)
    moved=1.-travel_curve(2.36,4.28,.24)
    pos,r=hatch.travel(lift,moved,1.-ease(2.09,2.83))
    pos+=base
    with q.base('deck floor parked',pos[0],family(q.n,128,1)):
        with local(pos[0]):hatch.grid()
    dormant(q,k,q.code+' : deck floor parked')
    with rig(q,k,'deck floor',pos,r):hatch.grid()
    def front():
        rail((0.,0.),(360.,0.),111,'saffron',0,False)
        for x in (0.,180.,360.):
            X('steel',x,0.,4.,14.3,4.35,14)
            X('dark',x+7.4,0.,4.,1.6,2.37,6)
    def side():
        rail((0.,0.),(0.,-226.),111,'saffron',0,False)
        for y in (0.,-113.,-226.):Y('zinc',0.,y,4.,16.4,4.77,14)
    # Rails are hinged on independent bridge stringers.
    hinge(0,-82.,1,'front safety rail',q,k,base+[179.,287.,210.],front,(3.72,5.52))
    hinge(1,79.,1,'return safety rail',q,k,base+[544.,278.,210.],side,(4.12,5.8))
    with q.base('deck landings'):
        for y in (11.,284.):
            B('iron',-14151.,base[1]+y,178.,380.,16.,31.,1.)
            for x in [-14334.,-14154.,-13973.]:Y('zinc',x,base[1]+y,190.,16.,5.,11)
        hit(-14151.,-10078.,201.,365.,278.,18.,cond=family(4,1),trace=8)
        hit(-14151.,-9939.,265.,365.,9.,111.,cond=family(4,1),trace=3)
        hit(-13968.,-10063.,265.,9.,230.,111.,cond=family(4,1),trace=3)
    return [('보수팀이 열어 둔 그레이팅을 레일을 따라 다시 끼웁니다.',
            relative(base)((672.,733.,462.),(312.,128.,214.),54.)),
            ('난간이 바닥 경첩을 따라 올라옵니다.',
            relative(base)((774.,392.,315.),(408.,235.,273.),57.))]

def pipeway(q,k):
    base=np.array([11078.,-2261.,0.])
    # Two full-width steel leaves, pinned separately. The latches sit
    # on the service side. Keep the opening clear until closure.
    with q.base('cover bearings'):
        for x in (-227.,227.):
            B('iron',base[0]+x,base[1]+220.,293.,12.,346.,22.,1.12)
            for y in [92.,233.,366.]:
                Y('zinc',base[0]+x,base[1]+y,306.,39.,6.22,14)
    for s in (-1,1):
        def wing():
            with local((-s*113.,0.,-3.1)):
                grating(222.,328.,8.5,'zinc',34,20)
                for y in [-151.,0.,151.]:B('slat',0.,y,-5.,227.,8.,14.)
                B('rail',s*107.,0.,-7.,14.,326.,9.)
                B('stripe',-s*107.,0.,5.,9.,325.,3.)
                B('lemon',s*104.,0.,6.6,9.,325.,3.1)
                for y in [-158.,158.]:B('lemon',0.,y,6.6,206.,9.,3.1)
                for y in [-151.,151.]:
                    B('amber',-s*90.,y,5.2,21.,15.,3.)
                    stud(-s*90.,y,7.,1.96)
                for y in (-127.,124.):Y('wire',s*115.,y,4.,38.,5.1,13)
        offset=.27 if s>0 else 0.
        p,r=hinge(1,s*82.,1,'protective grating '+str(s),q,k,base+[227.*s,216.,306.],
                       wing,(2.15+offset,5.21+offset))
        piston(q,k,'balance arm '+str(s),base+[s*238.,378.,154.],p+apply(r,[-s*73.,158.,-8.]))
    def barrier():rail((-229.,0.),(229.,0.),109,'stripe',0,False)
    hinge(0,86.,1,'cover front rail',q,k,base+[0.,390.,309.],barrier,(5.54,6.42))
    return [('양쪽 덮개가 개구부 쪽으로 내려갑니다.',
             relative(base)((559.,966.,926.),(-41.,228.,324.),54.)),
            ('받침에 닿는 위치와 중앙 맞물림을 확인합니다.',
             relative(base)((73.,614.,534.),(4.,221.,318.),60.))]

def roofway(q,k):
    base=np.array([15053.,-5618.,0.])
    with q.base('solar rails',state=family(q.n,128)):
        for x in [-201.,245.]:
            s=1. if x>0. else -1.
            with local(base+[x,296.,483.],-9.9,0):
                for y in [-251.,0.,251.]:
                    B('alu',s*109.,y,27.,441.,7.,7.,.57)
                    for t in [-99.,97.,238.,313.]:
                        B('rail',s*t,y,16.,11.,15.,25.,.64)
                        stud(s*t,y,31.,1.54)
        # Full walkboard supported on standards, with a gap for the new insert.
        with local(base+[-218.,558.,442.],-9.9,0):
            with local((0.,0.,35.)):grating(1323.,148.,8.,'steel',145,15)
        for x in [-1065.,-596.,-293.,9.,484.,847.,1018.]:
            B('rail',base[0]+x,base[1]+605.,438.,11.,17.,54.)
    for s,x in [(-1.,-201.),(1.,245.)]:
        def screen():
            with local((0.,0.,0.),-9.9,0):
                for edge in [-1.,1.]:
                    B('alu',edge*94.,0,5.,5.7,552.,7.5,.53)
                    Y('nickel',edge*94.,0.,9.,557.,2.6,12)
                for xx in np.linspace(-87.,87.,19):Y('steel',xx,0,7.,551.,.83,7)
                for yy in np.arange(-273.,274.,13.):
                    X('zinc',0.,yy,8.12,187.,1.06,7)
                for yy in (-257.,0.,257.):
                    X('stripe',0.,yy,7.,199.,3.6,12)
                    for xx in [-91.,91.]:
                        B('saffron',xx,yy,4.,12.,11.,8.,.56)
                        stud(xx,yy,9.,1.93)
                marking('채광창 덮개',0.,40.,11.,155.,52.,0,'gold')
        delay=.54 if s>0. else 0.
        hinge(2,0.,1,'skylight screen '+str(s),q,k,base+[x,302.,516.],screen,
              (1.91+delay,4.64+delay),offset=[s*213.,0.,0.])
    def rail1():
        rail((-806.,0.),(801.,0.),116.,'saffron',0.,False)
        for x in np.linspace(-806.,801.,10):
            X('zinc',x,0.,6.,15.,5.2,12)
    hinge(0,87.,1,'folding eave',q,k,base+[0.,637.,435.],rail1,(4.81,6.23))
    return [('설치팀이 지붕 레일을 따라 보호망을 양쪽 채광창 위로 옮깁니다.',
             relative(base)((416.,1319.,1067.),(44.,221.,460.),52.)),
            ('통로 가장자리의 접이식 난간을 세웁니다.',
             relative(base)((555.,940.,591.),(47.,584.,487.),63.))]

def landing_state(n,need=0,avoid=0):
    # The receiver and both pin positions belong to the same repair fixture.
    # The fixture is brought out only after work has stopped.
    return family(n,128|need,avoid)

def base_plate(q,k,origin,orient):
    # The crosspiece slides onto guides attached to the fixed landing.
    # The same sockets hold the captive pins before and after the task.
    with q.base('landing receiver',state=landing_state(q.n)):
        with local(origin,orient):
            if q.n==4:
                B('slat',0.,0.,-2.,139.,42.,4.,.75)
                for x in (-51.,51.):
                    B('rail',x,-8.,-34.,7.,8.,64.)
                    B('iron',x,-8.,-64.,23.,27.,6.,.73)
                    tube_leg((x,-7.,-39.),(x,16.,-4.),2.87,'steel')
            for s in (-1,1):
                B('ocean',s*63.,.7,-.9,9.,37.,7.3,.6)
                B('steel',s*63.,-6.,6.,10.,21.,15.,.83)
                Y('rail',s*63.,6.,9.,14.,4.32,14)
                Y('shadow',s*63.,13.,9.,1.,2.6,13)
                B('slat',s*52.,-18.,3.1,28.,3.,10.7,.52)
                B('stripe',s*51.,-15.8,6.6,22.,1.91,3.)
                cord('wire',[(s*62.,-4.,6.),(s*63.,-23.,2.),(s*62.,-36.,-12.),
                             (s*43.,-45.,-24.),(s*22.,-49.,-24.)],1.91,10)
                Z('brass',s*62.,-3.,5.,3.,2.3,12)
                B('iron',s*17.,-49.,-24.,24.,11.,16.,1.)
            B('rail',0.,-46.,-24.,41.,11.,12.,1.)
            for y in (-15.,14.):
                X('nickel',0.,y,-2.1,134.,2.,11)

def bridge(q,k):
    op=q.items[k]
    grab=op['take']
    origin=np.array(op['base'])
    yaw=op['yaw']
    rot=rot2(op['orientation'])
    def shot(eye,focus,fov=56.):
        return cam(origin+rot@eye,origin+rot@focus,fov)
    if grab:
        q.stage(k,3.13,
            (0.,'두 사람이 양쪽 손잡이를 잡습니다.',shot((131.,70.,152.),(8.,4.,17.),57.)),
            (1.18,'발판을 함께 들어 옮깁니다.',shot((-134.,30.,127.),(0.,25.,38.),59.)))
        up=ease(1.02,2.12)
        slide=ease(1.48,2.96)
        dy=22.*slide
        dz=23.*up+3.3*sin(math.pi*slide)
        reach=ease(.1,.92)
        lean=bell(.04,.76,1.12,2.82)
        side=0.*T
        engage=0.*T
    else:
        base_plate(q,k,origin,op['orientation'])
        views={4:screener,5:pipeway,16:roofway}[q.n](q,k)
        length=8.92
        q.stage(k,length,
            (0.,'양쪽 손잡이를 들고 받침 홈에 맞춥니다.',shot((166.,45.,148.),(16.,33.,29.),62.)),
            (.98,'멈춤턱까지 밀어 넣습니다.',shot((119.,48.,68.),(43.,6.,11.),46.)),
            (1.81,'받침을 누르며 양옆 손잡이를 당깁니다.',shot((103.,47.,51.),(55.,12.,12.),54.)),
            (2.7,*views[0]),(4.52,*views[1]),
            (6.28,'마지막까지 돌려 고정 핀을 잠급니다.',shot((103.,38.,45.),(65.,16.,8.),53.)),
            (7.92,'손을 떼고 양쪽 걸림을 다시 확인합니다.',shot((151.,47.,142.),(9.,17.,16.),62.)))
        op['switchAt']=7.43/length
        op.pop('transfer',None)
        op.pop('cutAt',None)
        op['keep']=True
        lift=104.-(op['at'][2]-op['stand'][2])
        down=ease(.18,.91)
        approach=ease(.84,1.72)
        dy=24.*(1.-approach)
        dz=(1.-down)*lift+3.4*sin(math.pi*down)
        reach=1.-ease(7.57,8.39)
        lean=bell(.06,1.55,7.56,8.61)
        side=ease(1.78,2.38)
        engage=32.*ease(2.35,2.98)+58.*ease(6.53,7.45)
    base=origin+col(dy)*rot[:,1]+V(0.,0.,dz)
    def local_pos(a):return base+rot@a
    crew=[]
    for s in (1,-1):
        pos=np.array(op['stand'])+(s-1.)*rot[:,0]*32.
        partner=s<0
        eye=local_pos([s*35.,8.,13.])
        if not grab:
            eye=mix(eye,local_pos([s*62.,10.,18.]),side)
            eye=mix(eye,local_pos([s*41.,-171.,16.]),bell(2.81,3.54,5.53,6.49))
        height=op['at'][2]-op['stand'][2]
        sag=max(0.,112.-height)
        w=Human('Assembly' if partner else 'Operator',pos,yaw,
                lean=4.+(12.+sag*.47)*lean,low=sag*.45*lean,
                twist=s*(5.2*lean+5.*side*reach),gaze=eye,
                phase=s*1.32,width=13.8,toe=s*3.)
        for arm in (-1,1):
            palm=local_pos([s*32.+arm*15.,6.5,16.])
            if not grab and arm==s:
                axis=frames(origin+rot@[s*63.,17.7,9.])
                point=axis+apply(rz(op['orientation'])@ry(s*engage),[0.,0.,10.])
                palm=mix(palm,point,side)+col(sin(math.pi*side))*(rot@[0.,10.,6.])
                # Split rest and locked orientations but never draw both.
                def handle():
                    Y('zinc',0.,-2.1,0.,9.3,2.37,12)
                    Y('rail',0.,1.7,0.,3.1,3.,14)
                    Z('iron',0.,0.,5.,10.,1.43,11)
                    Z('signal',0.,0.,11.,9.,2.13,13)
                    Z('ivory',0.,0.,15.35,1.,2.14,13)
                    Y('nickel',0.,3.3,0.,1.,1.33,6)
                name='landing pin '+str(s)
                with q.base(name+' upright',axis[0],landing_state(q.n,avoid=op['bit'])):
                    with local(axis[0],op['orientation']):handle()
                dormant(q,k,q.code+' : '+name+' upright')
                turn=rz(op['orientation'])@ry(s*(engage-90.))@rz(-op['orientation'])
                with rig(q,k,name,axis,turn,state=landing_state(q.n,need=op['bit'])):
                    with local((0.,0.,0.),op['orientation']):
                        with local((0.,0.,0.),s*90.,1):handle()
            grasp(w,arm,palm,reach,'driver',arc=5.7)
        crew.append(w)
    deliver(q,k,crew[0],held(base,rz(op['orientation'])),crew[1])

def fit_platforms(q):
    for op in q.items:
        if op['item'] in ('cover','roof','deck'):bridge(q,op['token'])
        if op['item']=='line':
            from action_snap import clip
            clip(q,op['token'])
