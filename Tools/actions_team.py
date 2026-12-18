"""Named hand-over points for personnel who assist during isolation or fitting.
Hands, the inspection record and the apparatus run on the shot clock.
"""
from field_tasks import *
from film_pose import V,Human,T,serialize,ang,ease,apply,mix,bell,frames,sin
from work_core import checklist
# Surveyed soles next to the working side of the rail, not a generic offset
# through a stairwell or a moving part. Positions refer to the local district.
SPOTS={
    1:{2:(-460,-200),3:(-460,-200),4:(-460,-200)},
    2:{3:(-14500,-6820),4:(-14500,-6820),5:(-13840,-6900)},
    4:{2:(-14540,-10160)},
    5:{2:(10820,-1680)},
    8:{4:(14320,840),5:(14320,840),6:(15040,840),7:(15040,840),8:(14560,820),9:(14920,820)},
    9:{4:(14120,-1760),5:(14120,-1760),6:(14120,-1760),8:(15040,-1760),9:(15120,-1720)},
    11:{6:(-11060,-7020),7:(-11120,-7020)},
    12:{4:(-10640,-9820),5:(-10640,-9820),6:(-10640,-9820)},
    13:{3:(-14920,-1660),4:(-14900,-1660),6:(-13960,-1620)},
    14:{2:(-15220,-100),3:(-15220,-100)},
    15:{2:(11480,-10360),3:(11480,-10360),4:(11080,-10300)},
    16:{2:(14740,-4840)},
    17:{3:(5960,620)},
    18:{2:(-4380,-9880)},
    19:{2:(10720,720),3:(10720,720)},
    21:{3:(-4100,700),4:(-4100,700),5:(-4100,700),6:(-4100,700)},
    22:{4:(15040,-10260),5:(15040,-10260),6:(15040,-10260),7:(14700,-10240),8:(15100,-10260)},
    23:{4:(3300,-10140)},
    24:{4:(2260,-9940),5:(2260,-9940),6:(3300,-9840)},
}
BRACE={(2,5),(4,2),(5,2),(8,8),(15,4),(16,2),(18,2)}
def technician(q,k,xy):
    op=q.items[k]
    assert not op['take'] and k not in q.experts
    if not op['expert']:op['expert']='정비 담당자와 확인'
    actor=np.array([*xy,op['stand'][2]])
    target=np.array(op['at'])
    base=np.array(op['stand'])
    to=target-actor
    heading=float(np.degrees(np.arctan2(to[1],to[0])))
    side=right(op['yaw'])
    approach=rot2(heading)[:,0]
    toward=1 if np.dot(base-actor,side)<0 else -1
    # Follow the operator's contact and glance back at the inspection log.
    p=frames(target)
    waiting=V(*(base+[0.,0.,147.]))
    n=q.n
    if (n,k) in BRACE:
        # The free end is held by the technician, then released after
        # the operator has secured the centre fittings on the rail.
        grasp=target+toward*side*35.
        used=bell(.48,1.12,1.85,2.62)
        z=target[2]-actor[2]
        dip=min(46.,max(0.,(93.-z)*.69))
        lean=max(9.,min((119.-z)*.45+13.,39.))
        g=mix(waiting,frames(grasp),bell(.14,.71,2.11,2.87))
        h=Human('Assembly',actor,heading,lean=4.+used*lean,low=dip*used,
                twist=-6.*toward*used,gaze=g)
        slide=ease(.63,1.41)
        for s in [-1,1]:
            t=frames(grasp)-side*toward*(4. if s==toward else 1.)
            t+=V(0.,0.,(h.h*7.8*s)+2.31*(1.-slide))
            h.hand(s,t,used,'steady',aim=V(*approach)*.86+V(0.,0.,-.22),arc=4.76)
        h.finish()
        q.advisor(k,h)
        return
    # The log is supported by the left hand throughout. The right finger
    # tracks the item and checks the corresponding line only after the action.
    name='witness '+str(k)
    t=ease(1.51,2.19)
    lower=bell(1.62,2.17,2.86,3.44)
    phase=(k*5+n*7)*.34
    yaw=heading+13. if toward<0 else heading-8.
    yawT=ang(yaw)
    at=frames(actor)+apply(yawT,V(36.+4.*lower,-15.+7.*lower,
            112.+.73*sin(T*2.12+phase)+6.*lower))
    face=ang(yaw+89.-3.16*lower)@ang(0.,0.,47.-12.*lower)
    def mark(x,y,z):return at+apply(face,V(x,y,z))
    look=mix(mix(waiting,p,ease(.1,.64)),at,lower)
    h=Human(specialist(q.n),actor,yaw,lean=6.+5.7*lower,twist=2.7*sin(T*1.67+phase),
            sway=1.3*sin(T*1.51),gaze=look)
    h.hand(-1,mark(-9.3,0.,-5.),.997,'driver',arc=1.3)
    if op['style'] in ('lever','turn','pin','isolate','measure','verify','switch'):
        point=frames(actor)+apply(yawT,V(59.,13.,124.))
        point[:,2]+=np.clip(target[2]-actor[2]-124.,-23.,22.)
        goal=mix(point,mark(4.+2.25*sin(T*3.),1.1,1.-6.*t),ease(1.31,2.19))
        h.hand(1,goal,bell(.31,.8,2.81,3.29),'indicate',arc=4.5)
    else:
        h.hand(1,mark(5.,1.21,4.-6.9*t),bell(1.11,2.,2.89,3.37),'screen')
    h.finish()
    q.advisor(k,h)
    with q.base(name,at=at[0],state=family(n,256,256)):
        with local(at[0]):
            checklist(0.,0.,0.,q.code,'공동 점검','현장 조치 확인서',
                      ['대상 설비 번호','작업 중지와 대피','현장 조치 대조','조치 후 상태','인계 사항'],False,19.4)
            for i in [-1,1]:
                B('iron',i*8.,-.93,-9.,4.,.29,3.7,.08)
    q.drive(k,q.code+' : '+name,serialize(at,face,1.))

# Use the station title for this intervention, independent of the source
# job from which a colleague's face, height, workwear and gloves came.
TRADES={
    1:'정비',2:'정비',3:'출하',4:'보수',5:'보수',6:'설치',7:'설치',
    8:'약액',9:'전기',10:'운전',11:'세정',12:'전기',13:'배관',
    14:'정비',15:'정비',16:'시공',17:'인양',18:'반입',19:'정비',
    20:'시설',21:'전기',22:'전기',23:'배관',24:'설비'}
BY_CONTACT={
    (8,4):'충전',(8,5):'충전',(8,8):'정비',(9,8):'시설',(9,9):'시설',
    (11,7):'측정',(13,6):'측정',(17,2):'운전',(17,4):'신호',
    (18,0):'설비',(18,2):'설비',(23,4):'운전',(24,7):'감시'}
def identify(q,k,person):
    from field_badge import badge
    trade=BY_CONTACT.get((q.n,k),TRADES[q.n])
    op=q.items[k]
    key=q.code+' : team patch '+str(k)
    at,r=person.ch['vest']
    # Vertices are authored in the bind panel's coordinates, never projected
    # onto the camera. The patch exists for exactly the same take as the torso.
    with surface(key,3700,False,family(q.n,256,256),ao=False,pivot=at[0]):
        with local(at[0]):badge(person.role,trade,q.n)
    q.drive(k,key,serialize(at,r,1.))
    op['trade']=trade

def bind(q):
    for k,xy in SPOTS.get(q.n,{}).items():
        if k not in q.experts:technician(q,k,xy)
    for k,person in q.experts.items():
        identify(q,k,person)
    for op in q.items:
        assert not op['expert'] or op['token'] in q.experts,(q.n,op['token'],op['expert'])
