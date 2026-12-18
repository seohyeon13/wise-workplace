"""Manual controls. One sample drives both the palm and the actual switch.
The motor brake or indicator latches on the matching physical detent frame."""
from field_tasks import *
from action_stage import *
from scipy.spatial.transform import Rotation

def present(q):
    for op in q.items:
        if op['take'] or op['token'] in q.fitted:continue
        mode=op['style']
        if mode in ('lever','isolate'):selector(q,op)
        if mode=='press':mushroom(q,op)
        if mode=='turn':handwheel(q,op)

def base_cam(op):
    center=np.array(op['at'])
    fw=face_unit(op['yaw'])
    side=right(op['yaw'])
    def near(away,across,height,view=51.,adjust=(0.,0.,0.)):
        return cam(center-fw*away+side*across+[0.,0.,height],center+adjust,view)
    return near

def rotate_angles(axis,degrees):
    return Rotation.from_rotvec(col(np.radians(degrees))*axis).as_matrix()

def selector(q,op):
    k=op['token']
    name='S01 · CP02 rotary grip' if q.n==1 else q.code+' · rotary disconnect'
    part=next(m for m in world.d['meshes'] if m['key']==name)
    axis=unit(np.array(part['motion'][4:7]))
    hub=frames(part['at'])
    length=3.48 if q.n!=1 else 3.22
    detent=1.72
    sweep=ease(.93,detent)
    moving=rotate_angles(axis,90.*(1.-sweep))
    joins(q,k,name,hub,moving)
    grip=hub+axis*(8.56 if q.n==1 else 4.14)+apply(moving,[0.,0.,2.4 if q.n==1 else 4.81])
    camera=base_cam(op)
    offset=1. if q.n!=15 else -1.
    op['switchAt']=detent/length
    if op.get('outcome'):
        op['cutAt']=2.16/length
    q.stage(k,length,
       (.0,'개폐기 위치와 표시등을 봅니다.',op.get('view',camera(105,127.*offset,49.,56.))),
       (.69,'손잡이를 차단 위치까지 돌립니다.',
        camera(43.,offset*35.,16.,50.,(0.,0.,1.5))),
       (1.88,'차단 위치와 표시등의 변화를 확인합니다.',
        camera(61.,offset*48.,23.,48.,(0.,0.,6.4))) if not op.get('outcome') else (1.9,'운전 표시가 바뀌고 구동부가 멈춥니다.',{}))
    # A cut may follow a close-up, but can never obscure the grip itself.
    if 'outcome' in op:op['cuts'].append(dict(begin=2.43,caption='설비가 멈췄는지 확인합니다.',**op['outcome']))
    h=grip[0,2]-op['stand'][2]
    low=max(0.,122.-h)
    dist=np.linalg.norm((np.array(op['stand'])-hub[0])[:2])
    focus=bell(.06,.79,2.04,2.98)
    lean=4.+(8.+.47*low+max(0.,dist-65.)*.98)*focus
    w=actor(op,lean=lean,low=focus*max(0.,105.-h)*.60,twist=-4.*focus,
            gaze=mix(hub+V(0.,0.,16.),grip,bell(.09,.72,1.89,2.51)))
    frame=rotate_angles(axis,-90.*sweep)@rz(op['yaw']+38.)
    grasp(w,1,grip,bell(.11,.82,2.,2.84),'rotary',aim=frame[:,:,0],normal=frame[:,:,1],
          grasp=(0.,-5.95,-8.20),arc=5.2)
    deliver(q,k,w)

def mushroom(q,op):
    k=op['token']
    n=q.n
    x,y,z=op['at']
    location=np.array([x,y if n==2 else y-1.,z])
    def cap():
        Y('signal',0,-3.,0.,4.,5.2,20)
        Y('red',0,-1.,0.,2.,5.2,20,r2=4.)
        Y('stemRed',0,.13,0.,.23,3.92,20)
        ring('ivory',(0.,.29,0.),2.6,2.91,.14,1,21)
    key='stop cap'
    channel=op.get('operates',op['bit'])
    with q.base(key,location,family(n,0,channel)):
        with local(location):cap()
    down=ease(.85,1.18)
    t=1.18
    tip=frames(location)+V(0,-1.98*down,0.)
    joins(q,k,q.code+' : '+key,tip,end=t)
    with rig(q,k,'stop seated',tip,start=t,state=family(n,channel)):cap()
    lens=base_cam(op)
    length=2.98
    op['switchAt']=t/length
    q.stage(k,length,
      (.0,'정지 버튼에 손을 뻗습니다.',lens(108,113,39.,59.)),
      (.54,'정지 버튼을 끝까지 누릅니다.',lens(32.,-38.,13.,50.)),
      (1.76,'정지 표시와 설비 상태를 확인합니다.',op.get('outcome',lens(64.,53.,14.,52.,(0.,0.,9.)))))
    level=op['at'][2]-op['stand'][2]
    reach=bell(.05,.78,1.54,2.49)
    w=actor(op,lean=3.2+max(5.,(133.-level)*.56)*reach,
       low=max(0.,102.-level)*.44*reach,gaze=tip)
    grasp(w,1,tip+V(0.,.36,0.),bell(.03,.81,1.55,2.23),'buttons',aim=(0.,-1.,.06),arc=5.)
    deliver(q,k,w)

def handwheel(q,op):
    k=op['token']
    spec=next(x for x in q.j['machinery'] if x.get('token')==k and x['mode']=='rotate')
    q.j['machinery'].remove(spec)
    item=next(x for x in world.d['meshes'] if x['key']==spec['key'])
    axis=frames(item['at'])
    angle=spec['degrees']
    radius={8:12.,9:14.,13:13.}[q.n]
    a=ease(.87,1.77);b=ease(2.47,3.38)
    detent=3.48
    length=4.69
    op['switchAt']=detent/length
    joins(q,k,spec['key'],axis,ry(.5*angle*(a+b)),end=detent)
    center=base_cam(op)
    q.stage(k,length,
        (0.,'밸브 양쪽을 잡습니다.',center(123.,143.,55.,58.)),
        (.76,'양손으로 손잡이를 돌립니다.',center(58.,-53.,28.,53.)),
        (1.84,'다시 잡고 닫힘 위치까지 돌립니다.',center(35.,45.,36.,55.,(0.,0.,2.))),
        (3.57,'공급 차단 위치를 확인합니다.',center(84.,101.,39.,52.)))
    watch=bell(.0,.79,3.65,4.48)
    h=op['at'][2]-op['stand'][2]
    # Recenter so the far palm has a clear path to the rim.
    op['stand'][0]=op['at'][0]
    w=actor(op,lean=3.+(12.+.41*max(0.,131.-h))*watch,low=3.*watch,
            twist=2.71*(a+b-ease(1.78,2.41)),gaze=axis)
    for s in (-1,1):
        gap=bell(1.78,2.09,2.13,2.46)
        theta=angle*.5*(a+b-ease(1.8,2.44)-.5)
        aim=axis+apply(ry(theta),[s*radius,0.,0.])+V(0.,gap*8.7,0.)
        grasp(w,s,aim,bell(.11,.79,3.56,4.29),'driver',arc=4.7)
    deliver(q,k,w)
