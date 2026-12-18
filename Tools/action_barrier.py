"""Wheeled accordion barrier, survey coordinates in centimetres.

A link keeps its manufactured length over the entire pull. The two levels of
pins are the shared intersections of successive X pairs. The stowed prop, the
expanding assembly and the installed fence come from these same components.
"""
from field_units import *
from action_stage import rig, held, grasp, deliver, actor, relative

from film_pose import sin,V,ang,frames,serialize,T,Human,ease,bell,ry,apply,mix,travel_curve

NUM=24
PITCH=3.74
# The wood shop has a short span. Keep the same folded footprint, handles
# and wheel track, with half as many X pairs as a vehicle lane.
def layout(short):
    return (NUM//2,2*PITCH) if short else (NUM,PITCH)
BAR=93.6
PIN=63.5
LINE=-19.
HEAD=-17.
SILL=93.
WHEEL=5.1
def crossbar(piece,side):
    # The two strips pass either side of each central shoulder bolt.
    u=1.07*side
    hue='saffron' if side==1 else 'darkSteel'
    B(hue,0.,u,0.,3.06,1.61,BAR+1.4,.57)
    for sg in (-1,1):
        if piece%3!=1:
            B('ivory' if side>0 else 'lemon',0.,u+.886,sg*27.,2.34,.19,8.26,.081)
        if piece==0 or sg==side:
            Y('nickel',0.,0.,sg*BAR*.5,4.8,1.19,9)
            Y('iron',0.,2.53,sg*BAR*.5,1.,.81,6)
    if side>0:
        Y('nickel',0.,0.,0.,4.9,1.26,10)
        Y('iron',0.,2.47,0.,1.41,.94,7)
def trolley(k,main,short=False):
    # Braked castors on the end trucks, plus three small intermediate bogies.
    count,_=layout(short)
    edge=k in (0,count)
    h=110. if edge else 65.
    B('dark',0.,0.,11.2,6.69,39.7,4.87,.65)
    B('saffron' if edge else 'rail',0.,-4.3,11.+(h-11.)*.5,4.32,4.01,h-11.,.51)
    for d in (-1.,1.):
        Y('iron',0.,d*16.,5.73,4.78,1.63,9)
        B('zinc',0.,d*14.4,9.57,3.69,1.35,6.9,.43)
        if edge:
            B('signal',-3.,d*16.9,11.7,6.2,2.11,.85,.23)
    Y('nickel',0.,0.,PIN,9.62,1.86,12)
    if edge:
        B('dark',0.,-4.3,h,4.82,4.48,2.9,.32)
        for z in [21.6,43.5,84.2]:B('shadow',0.,-4.3,z,4.6,4.39,8.)
        B('wire',0.,-1.8,64.,2.1,.791,89.)
        for z in [19.1,107.1]:Y('zinc',0.,.2,z,6.,1.81,8)
        if k==0:
            for z in (72.,102.):Y('rail',0.,8.,z,22.,1.88,12)
            X('rail',17.,19.,102.,38.,2.21,10)
            X('rail',17.,19.,72.,38.,2.21,10)
            for x in [0.,34.]:
                Z('nickel',x,19.,87.,32.,1.39,10)
                Z('rubber',x,19.,SILL,15.,1.78,12)
                for z in [84.7,100.5]:Z('stripe',x,19.,z,1.04,1.82,10)
            B('iron',17.,19.,79.,28.,5.,8.,.7)
            B('lemon',17.,21.68,79.,20.,1.33,4.,.47)
        else:
            for z in [77.,101.]:Y('iron',0.,6.2,z,23.79,1.67,9)
            Z('nickel',0.,17.,89.,26.,1.6,10)
            Z('rubber',0.,17.,89.,17.73,1.91,10)
    if k==count//2:
        B('rail',0.,5.,57.,5.,4.,42.)
        B('iron',0.,9.,58.,57.,3.7,23.,1.24)
        caption='화기 사용 금지' if short else '보행자 통로' if main else '통행 금지'
        poster(caption,0.,11.11,58.,54.,19.,90,'navy' if main else 'red',t=.62)
    if k in (count//4,3*count//4):
        B('lemon',0.,6.,PIN,4.,2.,5.6,.35)

def tires():
    for y in (-17.,17.):
        Y('rubber',0.,y,0.,3.12,WHEEL,14)
        Y('rail',0.,y,0.,3.45,WHEEL*.628,14)
        Y('nickel',0.,y,0.,3.95,WHEEL*.29,8)
        B('paper',0.,y+1.81,2.27,1.27,.38,1.42)
def pin_index(k,count):
    # The wheels at intermediate stations are attached to X pivots, not
    # the moving top and bottom pins at the boundary of each crossing.
    return k if k in (0,count) else k+.5
def cam_lock():
    # A mechanical wheel brake with a short red lever and a keeper pin.
    Y('iron',0.,-3.6,0.,10.,3.55,14)
    Y('zinc',0.,1.6,0.,1.82,2.61,8)
    X('nickel',6.,0.,0.,12.,1.32,10)
    X('stemRed',13.8,0.,0.,10.2,2.25,12)
    X('ivory',17.81,0.,0.,1.1,2.33,10)

def brake_mount(k):
    if k==0:return [5.,26.,84.]
    return [0.,23.,85.]

def folded(main,brakes=True,*,short=False):
    count,pitch=layout(short)
    for i in range(count):
        for side in (-1,1):
            with local((HEAD+(i+.5)*pitch,LINE,PIN),side*math.degrees(math.asin(pitch/BAR)),1):
                crossbar(i,side)
    for k in range(0,count+1,count//4):
        with local((HEAD+pin_index(k,count)*pitch,LINE,0.)):
            trolley(k,main,short)
            with local((0.,0.,WHEEL)):tires()
            if brakes and k in (0,count):
                with local(brake_mount(k)):cam_lock()
def build_span(q,token,anchor,last,t0,t1,contact):
    main=q.n==3
    short=q.n==20
    count,closed=layout(short)
    x=anchor[0]+HEAD
    y=anchor[1]+LINE
    accel=.075 if main else .126
    v=travel_curve(t0,t1,accel)
    pitch=(last-x)/count
    assert closed<pitch<BAR
    d=closed+(pitch-closed)*v
    span=(last-x)-closed*count
    end=family(q.n,2)
    def track(name,p,r):
        q.drive(token,q.code+' : '+name,serialize(p,r,1.),contact)
    for i in range(count):
        current=V(x+(i+.5)*d,y,PIN)
        for side in (-1,1):
            label='fold %02d %s'%(i,'out' if side>0 else 'in')
            angle=side*np.degrees(np.arcsin(d/BAR))
            final=current[-1]
            with q.base(label,final,end):
                with local(final,angle[-1],1):crossbar(i,side)
            track(label,current,ry(angle-angle[-1]))
    for k in range(0,count+1,count//4):
        loc=V(x+pin_index(k,count)*d,y,0.)
        label='stanchion '+str(k)
        with q.base(label,loc[-1],end):
            with local(loc[-1],0.):trolley(k,main,short)
            if not k:hit((x+last)*.5,y,56.,last-x+11.,17.,112.,trace=3)
        track(label,loc,ang())
        wheel=loc+V(0.,0.,WHEEL)
        theta=np.degrees(pin_index(k,count)*(d-closed)/WHEEL)
        with q.base(label+' rollers',wheel[-1],end):
            with local(wheel[-1],theta[-1],1):tires()
        track(label+' rollers',wheel,ry(theta-theta[-1]))
    # Both brake handles keep their true size and ride on their own posts.
    if q.n in (3,17,20):
        for k in [0,count]:
            seq=ease(t0-.89,t0-.24) if not k else ease(t1+.14,t1+.83)
            center=V(x+k*d,y,0.)+brake_mount(k)
            with rig(q,token,'brake '+str(k),center,ry(72.*(seq-1.)),start=contact):
                with local((0.,0.,0.),72.,1):cam_lock()
    # The lead hand moves at the wheel's ground speed. The assistant is
    # always on the pedestrian side of the barrier.
    at=x+count*closed
    distance=span
    crouch=bell(t1-.45,t1+.22,t1+.94,t1+1.54) if q.n!=18 else T*0.
    worker=Human('Packing',(at-(27. if q.n==18 else 2.),y+61.,0.),0.,lean=7.+4.*bell(t0-.4,t0,t1,t1+.4)+11.*crouch,low=16.*crouch,
                 twist=-14.5*bell(t0-.46,t0+.13,t1,t1+.47)-19.*crouch,
                 walking=(t0,t1,distance,5 if short else 24 if main else 17,accel),
                 gaze=mix(V(at+distance*v+151.,y+41.,126.),V(at+distance*v+13.,y+17.,92.),
                          1.-bell(t0-.12,t0+1.22,t1-1.01,t1+.19)))
    grip=V(at+distance*v,y+17.,89.)
    if q.n in (3,17,20):
        turn=ease(t1+.14,t1+.83)
        push=ease(t1-.39,t1+.075)
        pin=V(at+distance*v,y,0.)+brake_mount(count)+apply(ry(72.*turn),[13.8,0.,0.])
        joint=grasp(worker,-1,mix(grip,pin,push)+V(0.,6.4*sin(np.pi*push),0.),
                    bell(t0-.67,t0-.14,t1+.89,t1+1.42),'driver',arc=2.5)
    else:
        joint=grasp(worker,-1,grip,bell(t0-.51,t0-.029,t1+.045,t1+.43),'driver',arc=2.5)
    worker.finish()
    active=(T>=t0)&(T<t1)
    assert np.max(np.linalg.norm((grip-joint)[active&(T<t1-.39)],axis=1))<1.1
    q.advisor(token,worker)

def expand(q,source,*,require=()):
    main=q.n==3
    short=q.n==20
    count,closed=layout(short)
    start=2.6 if main else 2.79
    stop=5.35 if short else 11.71 if main else 9.64
    end=min(13.,round((stop+1.6)*30.)/30.)
    seated=1.31
    if short:
        # Keep the fixed post clear of the can's pickup and aiming point.
        x,y,last=-10846.,-1984.,-10635.
        verb='난로 앞 울타리 펼치고 양쪽 고정하기'
        mark='난로 앞 울타리 고정점'
        result='화기 사용 금지 구역 차단 · 대체 난방 검토'
        side='시설 담당자와 고정'
    elif main:
        x,y,last=-11606.,510.,-10235.
        verb='접이식 펜스 전개와 끝단 고정'
        mark='차량 통로 옆 난간'
        result='차량과 보행자 통로 물리적 분리'
        side='출하 담당자와 고정'
    else:
        x,y,last=6118.,575.,7005.
        verb='인양물 아래 통행 차단 펜스 설치'
        mark='인양 통로 펜스 고정점'
        result='인양 통로 양쪽 차단 확인'
        side='신호 담당자와 고정'
    distance=last-x
    def cam(dx,dy,z,tx,tz,fov=56):
        return dict(fromPt=[x+dx,y+dy,z],to=[x+tx,y-11,tz],fov=fov)
    k=q.put(source,[x,y,SILL],mark,verb,'barrier',dist=54.,side=0.,transfer=seated/end,
            switch=(stop+.87)/end,result=result,expert=side,limit=78.,require=require,
            view=cam(-133.,141.,149.,14.,96.,58.))
    build_span(q,k,[x,y],last,start,stop,seated)
    middle=distance*.5
    rider=next(i for i,m in enumerate(world.d['meshes']) if m['key']==q.code+' : stanchion '+str(count))
    def follow(dx,dy,z,tx,tz,f):
        return dict(fromPt=[dx,dy,z],to=[tx,10,tz],fov=f,follow=rider)
    # The scissors operate in front of the original posts, outside traffic.
    if short:
        q.stage(k,end,
           (0.,'난로 앞 고정점에 접이식 울타리를 맞춥니다.',
            cam(-113.,128.,158.,15.,86.,55.)),
           (1.35,'손잡이를 내려 이쪽 바퀴를 고정합니다.',
            cam(-62.,64.,92.,-3.,85.,51.)),
           (2.63,'첫 기둥을 잡고 시설 담당자와 함께 안전콘 쪽으로 펼칩니다.',
            cam(90.,246.,167.,104.,82.,76.)),
           (stop-.30,'반대편 바퀴도 고정합니다.',
            follow(92.,57.,113.,10.,79.,50.)),
           (stop+.88,'난로 앞에 울타리가 고정됐습니다.',
            cam(277.,374.,186.,111.,87.,59.)))
    else:
        q.stage(k,end,
           (0.,'양손으로 시작 기둥을 잡고 설치 위치에 맞춥니다.',
            cam(-107.,102.,174.,14.,95.,53.)),
           (1.33,'빨간 손잡이를 내려 첫 바퀴를 고정합니다.',
            dict(fromPt=[x-54.,y+28.,71.],to=[x-2.,y+6.,81.],fov=52.)),
           (2.62,'한쪽을 잡아 주는 동안 동료가 반대쪽을 당깁니다.',
            cam(54.,-266.,144.,111.,78.,65.)),
           (start+.91,'연결된 지지대가 이동하면서 접힌 펜스가 펼쳐집니다.',
            follow(97.,-262.,159.,-63.,92.,66.)),
           (start+(stop-start)*.43,'중간 바퀴와 연결부가 같이 움직입니다.',
            follow(-111.,196.,124.,-82.,67.,59.)),
           (start+(stop-start)*.62,'담당자가 보행자 쪽에서 끝 기둥을 옮깁니다.',
            cam(distance*.76,distance*.44,266.,distance*.73,82.,69.)),
           (stop-.51,'끝 기둥 바퀴의 브레이크를 내립니다.',
            follow(98.,51.,107.,10.,74.,49.)),
           (stop+.9,'차량 통로와 보행 통로가 분리됐습니다.' if main else '인양 경로에 출입 통제선이 설치됐습니다.',
            cam(middle+73.,distance*.93,376.,middle,74.,65.)))
    op=q.items[k]
    # Keep the anchor hand on the bar through the entire pull. Match the
    # handoff exactly to the last frame of the folded, portable assembly.
    approach=ease(.0,1.25)
    shift=V(x,y+14.*(1.-approach),0.)
    follow_point=V(x+HEAD+closed*count+(last-x-HEAD-closed*count)*travel_curve(start,stop,.075 if main else .126),y,109.)
    operator=actor(op,lean=11.+20.*bell(.5,1.54,2.62,3.53)+6.*approach,
                   twist=12.*bell(2.41,4.09,stop,stop+1.53),low=3.1+11.*bell(.6,1.42,2.59,3.48),
                   gaze=mix(shift+V(0,0,84.),follow_point,ease(2.36,3.41)))
    release=1.-ease(stop+.72,end)
    grasp(operator,-1,shift+V(HEAD,0.,SILL),release,'driver',arc=3.4)
    lever=shift+V(HEAD,LINE,0.)+brake_mount(0)+apply(ry(72.*ease(start-.89,start-.24)),[13.8,0,0])
    u=ease(1.27,1.84)
    ret=ease(2.58,3.38)
    to=mix(shift+V(-HEAD,0.,SILL),lever,u*(1.-ret))+V(0.,5.*sin(np.pi*(u+ret))**2,0.)
    grasp(operator,1,to,release,'driver',arc=3.4)
    deliver(q,k,operator,held(shift),q.experts[k])
    if q.n==17:
        q.device(2,'S2 · path closed','reveal',t0=(stop+.87)/end)
    return k
