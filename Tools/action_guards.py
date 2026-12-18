"""Belt and flaking mill: paired rolling guards on a rack, plus a real
replaceable access panel, with a captive cam fastener on each edge."""
from field_tasks import *
from action_stage import *
from field_hardware import stud

def fit_guards(q):
    for op in q.items:
        if op['item']!='guard':continue
        if op['take']:pick_panel(q,op)
        else:close_guard(q,op)

def pick_panel(q,op):
    k=op['token']
    origin=np.array(op['base'])
    lens=relative(origin)
    q.stage(k,2.89,
            (0.,'방호망 양쪽 손잡이를 잡습니다.',lens((95.,62.,65.),(4.,8.,22.),53.)),
            (1.35,'망을 들어 체결부 쪽으로 가져갑니다.',lens((-91.,57.,87.),(0.,27.,31.),58.)))
    u=ease(1.,2.59)
    destination=np.array(op['stand'])+[0.,-42.5,84.]
    center=mix(frames(origin),frames(destination),u)+V(0.,0.,18.*sin(math.pi*u))
    watch=bell(0.,.81,1.08,2.61)
    w=actor(op,lean=4.+19.*watch,low=3.*watch,gaze=center+V(0.,2.,24.))
    for s in (-1,1):
        grasp(w,s,center+V(s*22.,8.5,25.),ease(.11,.94),'driver',arc=4.9)
    deliver(q,k,w,held(center))

def mesh_frame(color,left,right,bottom,top):
    width=right-left
    height=top-bottom
    x=(left+right)*.5
    z=(bottom+top)*.5
    for s in (-1,1):
        B(color,x+s*(width/2-1.62),0.,z,3.21,6.,height,.54)
        B(color,x,0.,z+s*(height/2-1.61),width,6.,3.18,.49)
    for i in np.linspace(left+4.,right-4.,max(2,int(width/4.2))):
        B('iron',i,0.,z,.77,.84,height-5.)
    for i in np.linspace(bottom+4.,top-4.,max(2,int(height/4.2))):
        B('iron',x,.41,i,width-5.,.82,.69)
    for dx in (left+2.,right-2.):
        for h in (bottom+2.,top-2.):
            Y('nickel',dx,3.2,h,1.1,1.31,6)

def slide_wings(q,op,origin,run,material,mark,half=148.):
    """Opposed doors share one rack. Only the centre window stays open."""
    k=op['token']
    n=q.n
    is_belt=n==2
    channel=op['bit']
    head=91. if is_belt else 107.
    base=-74. if is_belt else -58.
    width=half+run[0]
    with q.base('slide guides',state=family(n,128)):
        with local(origin):
            if is_belt:
                B(material,3.,-169.,head+8.,311.,337.,6.,.85)
                for x in [-149.,-46.,56.,149.]:
                    B('darkSteel',x,-169.,head+4.25,5.,347.,5.,.82)
            for h in (base-6.,head+6.):
                X('iron',0.,-2.,h,width*2.+8.,3.86,13)
                B('slat',0.,-7.,h,width*2.+11.,7.,11.,.62)
                B(material,0.,.45,h,width*2.+12.,6.,4.,.44)
                for x in np.linspace(-width+4.,width-4.,17):
                    Y('steel',x,3.9,h,1.41,1.43,6)
            for s in (-1,1):
                x=s*width
                B('rail',x,-8.,(head+base)/2,9.,14.,head-base+26.,1.)
                B('wire',x,-1.,head-11.,13.,7.,17.,.57)
                for h in (base-6.,head+6.):
                    B('iron',x,-21.,h,7.,46.,7.,.52)
                    Y('zinc',x,3.71,h,2.,2.84,6)
                if is_belt:
                    B('rail',x,-8.,-origin[2]*.5,11,12.,origin[2],.4)
                    B('slat',x,-8.,4.-origin[2],23.,22.,8.,.87)
            Y('wire',0.,-9.,head+4.,9.,9.41,21)
            Y('zinc',0.,2.,head+4.,7.,5.82,19)
            Y('rail',0.,6.,head+4.,2.,3.62,9)
    with rig(q,k,'equalizer',origin+[0.,7.59,head+4.],ry(run*6.2)):
        B('iron',0.,0.,0.,1.81,1.42,8.32,.37)
        Y('nickel',0.,.84,0.,1.,1.42,6)
    # Stowed and closed versions are the same rigid frame and markings.
    for s in (-1,1):
        key='sliding guard '+str(s)
        def leaf():
            with local((0.,0.,0.)):
                center=s*(half+34.)*.5
                with local((center,0.,(head+base)*.5)):
                    mesh_frame(material,-(half-34.)*.5,(half-34.)*.5,(base-head)*.5,(head-base)*.5)
                for a,b in ((base,-26.),(10.,head)):
                    with local((17.*s,0.,(a+b)*.5)):
                        mesh_frame(material,-16.7,16.7,(a-b)*.5,(b-a)*.5)
                for x in [s*22.,s*(half-16.)]:
                    for z in [base-1.,head+1.]:
                        Y('wire',x,0.,z,6.4,5.,18)
                        Y('nickel',x,3.64,z,2.,2.4,11)
                        B('steel',x,4.6,z,4.,2.,9.,.47)
                B(material,s*36.,0.,-7.,5.5,12.,46.,.63)
                # Rectangular top and bottom channels capture the insert.
                for h in [-26.91,10.62]:
                    B('iron',s*17.,-6.,h,33.81,6.5,4.2,.43)
                for x in [s*6.,s*26.]:Y('tool',x,-5.74,-26.,3.,2.3,10)
                B('ocean',s*38.5,4.,-5.81,8.1,8.,9.,1.12)
                Y('zinc',s*38.5,8.,-5.81,3.71,2.72,11)
                guard_color='lemon' if is_belt else 'amber'
                B(guard_color,center,.93,base+11.,half-34.,6.33,15.,.63)
                for xx in range(47,139,11):
                    with local((s*xx,4.31,base+11.),-26.,1):
                        B('iron',0.,0.,0.,5.,.57,13.6)
                x=68.*s
                for z in [-26.,11.]:
                    Y('steel',x,9.,z,17.,1.91,12)
                    Y('wire',x,4.,z,5.,4.31,13)
                    Y('nickel',x,7.,z,2.,2.86,8)
                Z('iron',x,16.,-7.5,39.7,2.23,16)
                for z in [-24.,8.]:Z('stripe',x,16.,z,2.,2.34,13)
                # The notice travels on the actual right-hand leaf.
                if s>0:
                    poster(mark,89.,4.21,head-22.,100.,25.,90,'navy',t=2.2)
                else:
                    poster('점 검 망',-87.,4.21,head-22.,77.,22.,90,'gold',t=2.2)
        p=origin+V(s*run,0.,0.)
        with q.base(key+' open',p[0],family(n,128,channel)):
            with local(p[0]):leaf()
        dormant(q,k,q.code+' : '+key+' open')
        with rig(q,k,key,p):leaf()

def scrap(q,k,origin):
    # A technician at the stopped pulley transfers the bent piece into
    # a fixed parts tray. The cover cannot close through the obstruction.
    start=origin+[82.,-18.,-19.]
    with q.base('collection tray',state=family(q.n,128)):
        # Leave room for the technician's left elbow as the bar is
        # lowered. The tip finishes inside the lowered front lip.
        with local(origin+[133.,22.,-47.]):
            B('slat',0.,0.,-3.,108.,28.,5.,.6)
            B('wire',0.,0.,-.53,103.,26.,1.1)
            for j in [-1,1]:
                B('iron',j*53.,0.,3.,2.,27.,9.)
                B('rail',0.,j*13.,1.12,106.,2.,3.95)
                B('steel',j*39.,0.,-14.,7.,8.,27.)
                B('rail',j*39.,-17.,-26.,7.,49.,8.)
            poster('회수품',0.,15.,-2.,41.,11.,90,'gold',t=.84)
    def bent():
        pts=[(-69.,-5.,0.),(-42.,-4.,0.),(-24.,0.,0.),(11.,0.,0.),(15.,8.,0.)]
        cord('auburn',pts,2.74,13)
        for i in range(15):
            X('rust',9.-i*3.,0. if i<10 else -1.,0.,1.,2.87,10)
    pull=ease(.63,1.71)
    rest=ease(1.5,2.6)
    turn=rz(57.*(1.-pull))
    pos=start+V(16.*pull+55.*rest,39.*pull+1.3*rest,
                 8.*pull-33.*rest+7.8*sin(math.pi*pull))
    with q.base('bent stock',start,family(2,128,4)):
        with local(start,57.):bent()
    dormant(q,k,q.code+' : bent stock')
    with rig(q,k,'recovered stock',pos,turn):bent()
    return pos,turn

def close_guard(q,op):
    k=op['token']
    is_belt=q.n==2
    origin=np.array(op['at'])
    eye=relative(origin)
    t=3.2 if is_belt else .0
    duration=t+7.73
    draw=travel_curve(t+.93,t+2.91,.21)
    run=106.*(1.-draw)
    slide_wings(q,op,origin,run,'saffron','풀리 방호망' if is_belt else '물림점 덮개')
    shots=[]
    if is_belt:
        shots=[(.0,'정비 담당자가 멈춘 풀리에서 이물질을 회수합니다.',
                eye((33.,56.,47.),(81.,-8.,-17.),52.)),
               (1.51,'꺼낸 철근을 회수함에 놓습니다.',eye((195.,103.,55.),(124.,12.,-19.),56.))]
    shots.extend([(t,'정비 담당자가 양쪽 문을 연결한 손잡이를 잡습니다.',
            eye((206.,81.,59.),(143.,6.,1.),58.)),
        (t+1.18,'레일을 따라 방호문을 닫습니다.',eye((-176.,307.,113.),(11.,1.,16.),59.)),
        (t+2.72,'가운데 점검창에 새 방호망을 끼웁니다.',eye((-112.,81.,63.),(-11.,8.,-2.),54.)),
        (t+4.13,'양옆 고정쇠를 잡습니다.',eye((92.,53.,53.),(19.,6.,-1.),55.)),
        (t+5.16,'걸림 위치까지 돌립니다.',eye((68.,40.,23.),(38.,6.,-1.),54.)),
        (t+6.58,'방호망의 고정 상태를 정비 담당자와 확인합니다.',
            eye((-112.,184.,79.),(11.,3.,11.),55.))])
    q.stage(k,duration,*shots)
    op.update(switchAt=(t+6.1)/duration,keep=True)
    op.pop('transfer',None)
    op.pop('cutAt',None)

    # The replacement panel stays in the trainee's hands while the
    # technician closes the linked leaves, then slides into the keyed seat.
    h=origin[2]-op['stand'][2]
    lift=ease(t+2.26,t+3.63)
    slide=ease(t+3.22,t+4.41)
    release=ease(t+6.36,t+7.24)
    grab=ease(t+4.51,t+5.1)
    turn=ease(t+5.21,t+6.11)
    loc=origin+V(0.,23.*(1.-slide),(104.-h)*(1.-lift)+3.13*sin(math.pi*lift))
    lean=bell(t+2.83,t+4.23,t+6.37,t+7.33)
    grip=origin+V(68.+run,16.,-5.)
    gaze=mix(grip,loc,ease(t+1.52,t+2.55))
    gaze=mix(gaze,loc+V(38.,3.,-5.),grab)
    w=actor(op,lean=4.2+10.3*lean,twist=2.91*lean,gaze=gaze)
    for s in (-1,1):
        point=loc+V(s*22.,0.,0.)
        axis=origin+V(38.5*s,12.,-5.81)
        latch=axis+apply(ry(-88.*turn*s),[0.,0.,8.92])
        # The final bars turn inwards and overlap the lips of the insert.
        def dog():
            Y('iron',0.,0.,0.,6.,2.41,13)
            Z('slat',0.,.45,5.56,13.,1.59,13)
            Z('stemRed',0.,.44,10.,6.,2.21,14)
            Z('lemon',0.,.44,12.9,1.06,2.28,14)
            Y('nickel',0.,3.37,0.,1.71,1.84,6)
        # The locks ride on the leaf even while stowed.
        key='cam latch '+str(s)
        offset=axis+V(s*run,0.,0.)
        with q.base(key+' open',offset[0],family(q.n,128,4)):
            with local(offset[0]):dog()
        dormant(q,k,q.code+' : '+key+' open')
        with rig(q,k,key,offset,ry(88.*(1.-turn)*s)):
            with local((0.,0.,0.),-88.*s,1):dog()
        hand=mix(point,latch,grab)+V(0.,10.*sin(math.pi*grab),5.41*sin(math.pi*grab))
        grasp(w,s,hand,1.-release,'driver',arc=4.71)

    # Right edge technician. One hand on the roller door, the other
    # steadies it during the first half of its travel.
    pos=origin+[110.,55.,-h]
    reaching=bell(t+.01,t+.81,t+3.,t+3.7)
    first=bell(.01,.56,.97,1.61)+.84*bell(1.82,2.47,2.72,3.13) if is_belt else T*0.
    if is_belt:
        bar,bar_rot=scrap(q,k,origin)
        watch=mix(bar,grip,ease(2.64,3.39))
    else:watch=grip
    watch=mix(watch,loc,ease(t+2.87,t+3.72))
    fil=bell(1.73,2.51,2.71,3.14) if is_belt else T*0.
    a=Human('Assembly',pos,-90.,lean=6.+21.*first+9.*reaching,
            low=first*8.+fil*8.,twist=4.*reaching+6.*first,gaze=watch,width=14.)
    for side in (-1,1):
        # Switch to the nearer hand as the opening narrows.
        if side>0:action=bell(t+.08,t+.81,t+1.6,t+2.18)
        else:action=bell(t+1.31,t+1.88,t+3.11,t+3.83)
        point=grip+V(0.,0.,side*8.65)
        if is_belt:
            claw=bar+apply(bar_rot,[-3.9 if side<0 else 8.,1.,.47])
            weight=bell(.09,.58,1.51,2.13) if side<0 else bell(.92,1.46,2.69,3.15)
            # Going through a neutral position prevents the raw tool
            # change from leaking into the wrist rotation.
            point=mix(claw,point,ease(2.81,3.29))
            action=action+weight
        grasp(a,side,point,action,'driver',arc=5.4)
    deliver(q,k,w,held(loc-V(0.,8.5,25.)),a)
