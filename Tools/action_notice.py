"""Placards on an existing post or hook. Hands follow the physical label,
including the lower corner and its safety loop. Also handles the deck pin."""
from field_tasks import *
from action_stage import *
from action_switch import base_cam

def attach_notices(q):
    for op in q.items:
        if op['take'] or op['token'] in q.fitted:continue
        if op['style']=='tag':hang(q,op)
        if op['style']=='pin' and q.n==24:retainer(q,op)

def keep_item(op):
    op.pop('transfer',None)
    op['keep']=True
    op.pop('cutAt',None)

def hang(q,op):
    k=op['token']
    keep_item(op)
    notice=op['item']=='tag'
    ratio=.595 if q.n==1 else 1.
    orient=op['orientation']
    origin=np.array(op['base'])
    yaw=op['yaw']
    forward=face_unit(yaw)
    away=-forward
    across=right(yaw)
    top=origin+[0.,0.,11.+16.32*ratio]
    if notice:
        # The wire seats around the tip. Place the hook behind the plaque
        # instead of embedding the bottom half of the face in the enclosure.
        with q.base('hook '+str(k)):
            with local(top,orient):
                Y('iron',0.,-5.82,-1.,10.1,1.01*ratio,13)
                Y('nickel',0.,-.75,-1.,5.39,.77*ratio,13)
                Z('zinc',0.,1.74,.27,3.37*ratio,.66*ratio,10)
                B('steel',0.,-9.,-1.,6.,4.3,6.,.53)
    old=op.get('cuts',[])
    hold=1.21 if notice else .99
    place=1.72 if notice else 1.48
    length=op.get('seconds',3.62)
    if q.n!=9:op['switchAt']=place/length
    v=ease(.07,hold)
    lower=ease(hold-.04,place)
    h=op['at'][2]-op['stand'][2]
    d=np.linalg.norm((np.array(op['at'])-op['stand'])[:2])
    pick=frames(op['stand'])+forward*29.+across*25.+[0.,0.,101.-mount(op['item'])[2]]
    position=mix(pick,frames(origin),v)
    position+=V(0.,0.,(5.32 if notice else 3.8)*(v-lower)+7.*sin(math.pi*v))
    rot=rz(orient+13.*(1.-v))@ry(8.*(1.-v))
    t=ease(1.52,2.27)
    f=bell(.07,hold-.08,2.14,3.13)
    right_grip=position+apply(rot,[4.43*ratio,2.05*ratio,11.72 if notice else 17.])
    left_grip=position+apply(rot,V(-4.55*ratio,1.72*ratio,(19.-15.*t) if notice else 16.))
    left_grip+=away*1.14
    gaze=mix(right_grip,frames(top),bell(.14,.81,1.42,2.08))
    w=actor(op,lean=4.+f*(12.+max(0.,d-54.)*.981+.51*max(0.,115.-h)),
            low=f*max(0.,99.-h)*.64,twist=-6.42*f,gaze=gaze)
    grasp(w,1,right_grip,1.-ease(2.09,2.77),'steady',arc=4.1)
    grasp(w,-1,left_grip,bell(.46,1.08,2.26,2.96),'steady',arc=4.71)
    angle=base_cam(op)
    shots=[(0.,'설비와 표지의 부착 위치를 맞춥니다.',op.get('view',angle(110.,121.,44.,58.))),
           (.78,'표지 고리를 걸고 아래로 당겨 확인합니다.' if notice else '표지판을 양손으로 받침 홈에 밀어 넣습니다.',
            angle(41.,-45.,22.,52.,(0.,0.,5.)) if q.n==1 else
            angle(31.,37.,28.,49.,(0.,0.,6. if notice else -2.)))]
    for item in old:
        if item['begin']>1.42:
            shots.append((item['begin'],item['caption'],{k:v for k,v in item.items() if k not in ['caption','begin']}))
    if len(shots)==2:shots.append((2.48,'표지가 빠지거나 가려지지 않는지 확인합니다.',angle(69.,36.,8.,49.)))
    q.stage(k,length,*shots)
    deliver(q,k,w,held(position,rot))

def retainer(q,op):
    keep_item(op)
    k=op['token']
    end=frames(op['base'])
    lens=base_cam(op)
    original=op['cuts']
    op['switchAt']=1.74/op['seconds']
    a=ease(.1,1.08)
    b=ease(1.16,1.74)
    at=end+V(9.*(1.-a),28.*(1.-a),-16.*(1.-a)+11.34*(a-b))
    face=rz(-14.*(1.-a))
    w=actor(op,lean=4.+12.*bell(.02,.84,2.21,2.95),gaze=at+V(0,0,6.))
    grasp(w,1,at+V(0.,.4,11.41),1.-ease(1.89,2.54),'driver')
    grasp(w,-1,end+V(-8.,.7,1.),bell(.46,1.07,1.91,2.37),'steady')
    op['cuts']=[dict(begin=.0,caption='설비 담당자와 기동장치 격리 위치를 확인합니다.',**op['view']),
                dict(begin=.77,caption='외부 고정 핀을 끼우고 안착을 확인합니다.',
                **lens(33.,-43.,21.,46.,(0.,0.,-3.)))]+original
    deliver(q,k,w,held(at,face))
