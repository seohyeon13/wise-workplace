"""AC-02. The service worker operates the inlet, then the player secures it.
The rim, hand contact and position indicator share one shaft curve. Local
dimensions and angles are specific to the fictional valve in this game.
"""
from field_tasks import *
from film_pose import Human,ang,apply,serialize,frames,ry,rz,V,T,bell,ease,mix,sin,cos

HUB=(3544.,-10230.,125.)
FLAG=(3585.,-10259.,143.)
RIM=20.5
ANGLE=144.
DELAY=4.1

def enclosure(q):
    with q.base('inlet gearbox'):
        # The body runs along the existing pipe. Two bolted covers, the
        # worm shaft, a travel pointer and matching locking ears face the aisle.
        with local((3579.,-10568.,0.),0.):
            B('foundry',-13.,310.,124.,66.,34.,31.,3.7)
            B('rail',-13.,310.,138.,67.5,35.,4.6,1.1)
            B('iron',-13.,310.,106.,64.,32.,4.,.84)
            Y('iron',-35.,331.,125.,11.,6.5,15)
            Y('nickel',-35.,334.,125.,13.,3.2,17)
            for x in [-40.,-19.,15.]:
                for y in [297.,323.]:
                    Z('iron',x,y,140.6,.84,2.33,14)
                    Z('zinc',x,y,141.7,1.88,1.74,6)
                Y('zinc',x,327.3,113.,1.7,1.33,6)
            Z('iron',6.,309.,141.33,2.,11.82,24)
            for a in range(0,91,9):
                with local((6.,309.,142.4),-a):
                    B('paper',0.,10.,0.,.39,2.3 if a%45==0 else 1.2,.27)
            Z('greenGlow',6.,322.7,141.21,.73,1.46,12)
            Z('amber',19.6,309.,141.21,.73,1.46,12)
            B('rail',-6.88,327.,133.,13.27,2.7,9.33,.58)
            # A U-shaped mounting bracket stands off the surface.
            B('steel',3.15,332.6,124.7,5.,12.44,1.7,.21)
            B('nickel',3.15,328.6,128.,5.21,2.62,7.94,.43)
            Y('zinc',3.15,330.2,129.3,1.26,1.25,7)
            ring('nickel',(3.15,341.,124.7),1.13,2.58,1.63,2,19)
            B('dark',3.15,337.,124.7,4.8,4.5,1.46,.12)
            from field_instruments import legend
            for xx in [-17.,14.]:
                B('steel',xx,324.,99.,4.,4.15,19.,.48)
            B('rail',-1.5,326.4,90.,56.5,3.1,14.88,.66)
            legend('AC-02   /   유입 밸브',-1.5,328.,90.,54.,13.,90,'blue','HV - 23    /    INLET')
            for xx in [-27.,24.]:
                Y('zinc',xx,328.4,90.,.91,.78,10)
    for state in [0,1]:
        cond=family(23,state,1-state)
        name='inlet wheel '+str(state)
        with q.base(name,HUB,cond):
            with local(HUB,ANGLE*state,1):
                arc('signal',(0.,0.,0.),RIM,1.81,1,46,9)
                Y('rail',0.,0.,0.,6.,4.6,16)
                Y('zinc',0.,3.3,0.,2.14,2.6,6)
                Y('iron',0.,4.5,0.,.36,1.05,14)
                for a in range(0,360,90):
                    with local((0.,0.,0.),a,1):
                        B('stemRed',0.,.08,11.,2.7,2.,16.,.63)
                        B('signal',0.,.52,10.,1.48,1.7,16.,.35)
                        B('signal',0.,.0,18.91,3.8,2.61,2.19,.44)
                        if a==0:
                            for h in (12.3,14.32):B('lemon',0.,1.47,h,2.39,.34,1.07,.125)
        with q.base('inlet position '+str(state),FLAG,cond):
            with local(FLAG,-90.*state):
                Z('signal',0.,0.,.51,1.66,7.1,17)
                B('lemon',0.,4.7,1.73,1.89,8.9,.68,.14)
                for x in (-3.5,3.5):Z('zinc',x,0.,1.78,1.25,1.15,7)
        with q.base('position lamp '+str(state),FLAG,cond):
            with local((3579.,-10568.,0.),0.):
                poster('닫힘' if state else '열림',-6.88,328.66,133.,12.33,8.36,90,
                       'kelp' if state else 'gold',t=.41)

def cover(eye,aim,fov):
    return dict(fromPt=eye,to=aim,fov=fov)

def link(q,key):
    enclosure(q)
    op=q.items[key]
    lead=DELAY
    duration=lead+94/30.
    op.update(leadIn=lead,switchAt=(lead+op['switchAt']*94./30.)/duration,
              watch=list(HUB))
    q.stage(key,duration,
       (0.,'담당자가 유입 밸브의 위치를 확인합니다.',
        cover([3433.,-10087.,209.],[3550.,-10207.,123.],62.)),
       (.75,'담당자가 유입 밸브를 닫습니다.',
        cover([3550.,-10167.,175.],[3544.,-10230.,125.],54.)),
       (2.77,'표시기가 닫힘 위치로 이동합니다.',
        cover([3614.,-10196.,192.],[3574.,-10250.,141.],49.)),
       (3.99,'닫힘 표시를 확인하고 자물쇠를 준비합니다.',
        cover([3563.,-10175.,153.],[3586.,-10224.,120.],61.)))
    first=ease(.87,1.72)
    second=ease(2.89,3.74)
    shift=.5*(first+second)
    through=op['switchAt']*duration
    for name,at,rot in [('inlet wheel 0',HUB,ry(ANGLE*shift)),
                        ('inlet position 0',FLAG,rz(-90.*shift))]:
        q.drive(key,q.code+' : '+name,serialize(frames(at),rot,1.),0.,through)
    close=3.74
    housing=serialize(frames(FLAG),ang(),1.)
    q.drive(key,q.code+' : position lamp 0',housing,0.,close)
    q.drive(key,q.code+' : position lamp 1',housing,close)
    effort=bell(.13,.73,1.87,2.32)+bell(2.38,2.79,3.84,4.43)
    reach=bell(.15,.79,3.84,4.46)
    body=Human(specialist(q.n),(3520.,-10172.,0.),-72.,lean=4.5+10.*reach,
               twist=-4.61*reach+5.1*(first+second-ease(1.9,2.66)-ease(4.,4.86)),
               gaze=mix(frames(HUB),frames(op['at']),ease(3.84,4.47)))
    alpha=ANGLE*.5*(first+second-ease(1.84,2.76)-.5)-0.15
    for sign in [-1,1]:
        grip=frames(HUB)+apply(ry(alpha),[sign*RIM,0.,0.])
        # Both hands come clear of the wheel before regripping the rim.
        clear=V(0.,12.+9.*bell(1.94,2.21,2.42,2.62),0.)
        active=bell(.14,.79,3.83,4.53)
        goal=grip+clear*(1.-effort)[:,None]
        pin=body.hand(sign,goal,active,'driver',arc=4.)
        pulling=((T>=.86)&(T<=1.73))|((T>=2.88)&(T<=3.75))
        assert np.linalg.norm((grip-pin)[pulling],axis=1).max()<.25
    body.finish()
    q.advisor(key,body)
