"""UR-02. The roll faces the aisle. Roll, two shoes, capture arms, front
keeper, pins and fence are separate rigid bodies with individual pivots.
The keeper enters the actual stopped car along its axle, from the service face.
"""
from field_tasks import *
from action_stage import *
from field_hardware import stud
import field_strip as mill
CAR=np.array([-4022.,-10220.,0.])
FRONT=CAR+[0.,109.,94.]
def brace():
    # A removable front keeper. Both guide legs extend rearward. The black
    # grips are dimensioned for two pairs of gloves, with room for the pins.
    B('saffron',0.,1.,6.,142.,11.,12.,1.16)
    B('steel',0.,-.2,1.25,143.,15.,2.5,.53)
    B('slat',0.,1.,11.2,135.,11.,1.73,.37)
    for s in (-1.,1.):
        B('iron',s*63.,-8.6,4.,12.,26.,5.26,.76)
        B('steel',s*63.,-20.,4.,10.,7.,3.13,.32)
        # Rubber-lined shoe and rib with a diagonal bearing edge.
        with local((s*56.,-5.,26.),s*40.,1):
            B('saffron',0,0,0,9.5,18.,43.,.86)
            B('rubber',-s*4.86,0,0,3.81,19.,43.35,.64)
            B('steel',s*4.52,0,0,1.89,14.,43.64,.42)
            B('rubber',0.,-9.6,.32,9.,1.84,43.8,.69)
            for i in (-15.,0.,15.):stud(.4,4.01,i,1.16,1,1)
        tube_leg((s*65.,0,5.),(s*68.,0,38.),4.1,'cargo')
        B('amber',s*68.,0.,13.,3.,10.,10.,.24)
        for dx in (-16.,16.):
            x=s*34.+dx
            B('rail',x,4.92,12.,4.1,6.,14.,.46)
            Y('nickel',x,12.,18.,16.,1.55,12)
            Y('wire',x,20.,18.,9.2,1.79,12)
            for dy in (15.,25.):Y('stripe',x,dy,18.,1.32,1.82,10)
            stud(x,8.,9.,1.16,1,1)
        X('nickel',s*34.,20.,18.,32.,1.45,12)
        X('wire',s*34.,20.,18.,18.,1.69,12)
        B('iron',s*62.,7.,8.,12.,3.,8.,.61)
        Y('zinc',s*62.,10.,8.,4.,3.56,16)
        Y('shadow',s*62.,12.,8.,.31,2.3,12)
        for i in range(4):
            with local((s*(19.+i*8.2),6.63,5.5),23.,1):
                B('darkSteel',0.,0.,0.,4.,.34,8.,.11)
    poster('UR   02',0,6.59,6.,26.,7.7,90,'navy',t=.43,offset=.04)

def capture(q,k):
    # During the first shot the station's powered side keeps take the load.
    # Both shoes and the roll then settle before either person reaches in.
    # The cut to the two workers occurs at a stationary, retained machine.
    dormant(q,k,'C18 · sag')
    lift=ease(.81,2.32)
    drop=ease(2.39,2.69)
    u=1.-lift
    with rig(q,k,'loaded reel',CAR+V(18.*u,0,190.-6*u-6*drop),ry(7.*u)):
        mill.wound(92.,176.,1)
    for s in (-1,1):
        a=u if s>0 else T*0.
        with rig(q,k,'bed '+str(s),CAR+V(s*81.,0.,108.-21.*a),ry(-16.*a)):
            with local((0,0,0),31*s,1):mill.saddle()
        with q.base('lateral socket '+str(s)):
            with local(CAR):
                B('ocean',s*124.,0.,123.,21.,97.,65.,1.83)
                B('slat',s*124.,0.,148.,22.,98.,12.,1.21)
                for y in (-39.,39.):
                    B('rail',s*124.,y,99.,24.,18.,13.,.84)
                    X('nickel',s*125.,y,130.,23.,6.,16)
                    X('iron',s*135.,y,130.,5.,3.,6)
                B('steel',s*63.,94.,95.,19.,30.,5.,.7)
                for z in (91.4,104.):
                    B('rail',s*63.,101.,z,17.,16.,3.1,.57)
                B('saffron',s*63.,94.,102.,5.,4.,12.)
        # Account for the transverse offset before the taller ram moves up.
        v=ease(.11,.83)
        at=CAR+V(18.*u+s*(94.+21.*(1.-v)-3.*drop),0.,125.+61.*v-2.*drop)
        with rig(q,k,'capture ram '+str(s),at):
            B('stripe',s*6.,0,0,11.82,113.,38.,1.18)
            B('rubber',s*.26,0,0,3.38,116.,38.,.92)
            for y in (-38.,0.,38.):
                Z('nickel',s*10.,y,-41.,72.,4.2,14)
                B('shadow',s*11.,y,0.,2.14,17.,37.)
                Y('tool',s*5.6,y+15.,0.,8.,4.11,10)
            for i in range(4):
                with local((s*6.,56.66,-12.6+i*8.4),-21.,1):
                    B('wire',0.,0,0,11.38,.71,4.1,.34)

def install(q,k,grab):
    op=q.items[k]
    origin=np.array(op['base'])
    shot=relative(origin)
    if grab:
        q.stage(k,3.26,
            (0.,'한쪽씩 손잡이를 잡습니다.',shot((147.,58.,126.),(11.,23.,34.),61.)),
            (1.28,'받침대를 수평으로 들어 올립니다.',shot((-142.,-76.,124.),(0.,44.,49.),55.)))
        up=ease(1.02,2.14)
        approach=ease(1.61,2.94)
        base=origin+V(0.,23.*approach,24.*up+2.6*sin(math.pi*approach))
        grasped=ease(.12,.94)
        focus=bell(.0,.63,1.33,2.79)
        arm=0.*T
        turn_on=0.*T
    else:
        capture(q,k)
        length=8.3
        q.stage(k,length,
          (0.,'코일카가 멈춘 상태에서 설비팀이 코일을 먼저 고정합니다.',shot((-216.,303.,145.),(0.,-67.,72.),53.)),
          (2.72,'양쪽 손잡이를 든 채 앞쪽 홈에 맞춥니다.',shot((180.,138.,125.),(5.,29.,25.),64.)),
          (4.01,'두 사람이 함께 멈춤턱까지 밀어 넣습니다.',shot((139.,87.,52.),(45.,6.,16.),46.)),
          (5.42,'양쪽의 고정 손잡이를 끝까지 돌립니다.',shot((96.,78.,33.),(62.,14.,11.),48.)),
          (6.97,'양쪽 받침과 고정 손잡이를 다시 확인합니다.',shot((-180.,206.,132.),(2.,-6.,42.),57.)))
        op['switchAt']=6.55/length
        lift=ease(2.78,3.59)
        down=ease(3.49,3.934)
        slide=travel_curve(3.73,5.19,.212)
        base=origin+V(0.,27.*(1.-slide),-14.+19.*lift-5.*down)
        focus=bell(3.36,5.,6.73,7.91)
        grasped=1.-ease(6.68,7.55)
        arm=ease(5.22,5.88)
        turn_on=ease(5.98,6.58)
    actors=[]
    for direction in (1,-1):
        if direction==1:pos=op['stand']
        else:pos=np.array(op['stand'])+[-68.,0.,0.]
        see=base+V(direction*37.,4.,14.)
        if not grab:
            see=mix(CAR+V(0.,58.,174.),see,ease(2.07,2.94))
            see=mix(see,base+V(62.*direction,15.,12.),arm)
        h=Human('Operator' if direction==1 else 'Assembly',pos,-90.,
              lean=(9. if not grab else 3.)+(16. if not grab else 19.)*focus,
              low=(4. if not grab else 9.)*focus,twist=direction*(4.*focus+4.*arm),
              gaze=see,phase=direction*1.83,width=13.7,toe=direction*4.)
        for s in (-1,1):
            point=base+V(direction*34.+s*16.,20.,18.)
            if not grab and s==direction:
                # A captive quarter-turn handle on each end. The operating
                # hand arcs around the spindle while the inner hand braces.
                center=base+V(direction*62.,18.,8.)
                theta=direction*turn_on*91.
                handle=center+apply(ry(theta),[0.,0.,12.])
                point=mix(point,handle,arm)+V(0.,8.*sin(arm*math.pi),6.*sin(arm*math.pi))
                with rig(q,k,'keeper pin '+str(s),center,ry(theta-direction*91.)):
                    with local((0.,0.,0.),direction*91.,1):
                        Y('alu',0.,-4.,0.,13.,2.21,13)
                        Y('darkSteel',0.,0.,0.,6.,3.04,12)
                        Z('iron',0.,0.,6.,11.,1.73,10)
                        Z('stemRed',0.,0.,12.,10.,2.11,10)
                        Z('ivory',0.,0.,16.78,1.3,2.17,10)
            grasp(h,s,point,grasped,'driver',arc=5.7)
        actors.append(h)
    deliver(q,k,actors[0],held(base),actors[1])

def gate(q,source):
    from action_barrier import folded,build_span,HEAD,LINE,PIN,NUM,PITCH
    from film_pose import ry
    # This is an existing folded barrier at one jamb of the approach.
    # No new item is required and the keeper remains accessible from the side.
    left=-4304.;rightend=-3842.;y=-9923.
    anchor=(left-HEAD,y-LINE,0.)
    stop=(rightend+30.,y,0.)
    spot=(stop[0]+5.,y+21.,90.)
    shot=relative(stop)
    length=9.1
    k=q.put(source,spot,'반입로 펜스 걸쇠','작업자와 펜스를 펴고 걸쇠 잠금 · 표지 고정','barricade',
        keep=True,dist=49.,side=6.,expert='반입 담당자와 공동 설치',
        switch=7.54/length,result='코일카 진입 구간 통제')
    op=q.items[k]
    with q.base('gate parked',at=anchor,state=family(18,0,2)):
        with local(anchor):folded(False,False)
        Y('zinc',left+NUM*PITCH,y+8.,108.,19.,1.74,13)
        X('darkSteel',left+NUM*PITCH+5.,y+14.,108.,14.,2.34,12)
        X('nickel',left+NUM*PITCH+11.7,y+14.,108.,2.47,3.5,13)
        hit(left+47.,y,54.,99.,23.,108.,trace=3)
    dormant(q,k,'S18 : gate parked')
    with q.base('gate keeper'):
        with local(stop):
            B('iron',0,0,5.,48.,33.,10.,1.)
            Z('saffron',0,0,60.,118.,4.54,14)
            for z in (24.,49.,96.):Z('wire',0,0,z,10.,4.8,15)
            Z('wire',0,0,120.,2.1,5.18,13)
            B('slat',5.,13.,80.,41.,7.,30.,.63)
            B('alu',5.,17.,80.,38.,4.3,26.,.31)
            B('iron',5.,19.,68.3,38.,11.,3.,.21)
            for x in (-13.,23.):
                B('darkSteel',x,19.,79.,2.8,6.,20.,.24)
            B('rail',-3.,6.,111.,15.,13.,17.,1.)
            Y('zinc',-5.,13.,111.,14.,4.32,13)
            hit(0,0,61.,43.,30.,122.,trace=3)
        B('rail',left,y-12.,61.,9.,12.,122.,.8)
        B('steel',left,y-11.,4.,26.,34.,8.,.55)
        for x in [left,stop[0]]:cone(x+(-49 if x==left else 47),y-9.)
    # Right-hand latch folds down through 90 degrees around a visible axle.
    def catch():
        B('saffron',-15.,0.,0.,37.,4.,5.,.74)
        Y('steel',0.,0.,0.,8.2,3.8,14)
        Y('darkSteel',0.,4.,0.,2.8,2.27,6)
        B('wire',-15.,0.,-4.,5.2,5.,9.,.58)
        Y('stemRed',-15.,6.8,0.,13.,1.85,12)
        Y('wire',-15.,13.,0.,2.,2.11,10)
    axle=np.array(stop)+[-5.,14.,111.]
    begin,end=.93,4.92
    with q.base('gate handle ready',at=axle,state=family(18,0,2)):
        with local(axle,90.,1):catch()
    dormant(q,k,'S18 : gate handle ready')
    spin=ry(90.*(1.-ease(5.18,6.07)))
    with rig(q,k,'gate latched',axle,spin):catch()
    build_span(q,k,anchor,rightend,begin,end,0.)
    partner=q.experts[k]
    with rig(q,k,'latch tongue',V(left+NUM*PITCH+(rightend-left-NUM*PITCH)*travel_curve(begin,end),y+8.,108.)):
        Y('zinc',0.,0.,0.,19.,1.74,13)
        X('darkSteel',5.,6.,0.,14.,2.34,12)
        X('nickel',11.7,6.,0.,2.47,3.5,13)
    # Keep the stowed end anchored. The other worker rolls up to the
    # keeper. The inspector lowers the real latch and then slots the sign.
    p=np.array(op['stand'])
    aim=frames(axle)+apply(spin,[-15.,8.,0.])
    board=np.array(op['base'])
    v=ease(5.95,7.15)
    slide=ease(7.18,7.68)
    at=frames(board)+V(13.*(1.-v),28.*(1.-v),9.*v-9.*slide+4.2*sin(v*math.pi))
    hold=at+V(7.,1.,18.)
    follow=V(left+NUM*PITCH+(rightend-left-NUM*PITCH)*travel_curve(begin,end),y+19.,106.)
    reaching=bell(4.1,4.87,6.03,6.67)
    looking=mix(follow,aim,ease(3.75,4.22))
    looking=mix(looking,at+V(0,0,10.),ease(6.02,6.54))
    w=actor(op,lean=6.+13.*bell(4.18,4.93,7.63,8.69),twist=-17.*reaching,gaze=looking)
    grasp(w,1,hold,1.-ease(7.89,8.58),aim=(.11,-.67,-.73))
    other=mix(aim,at+V(-11.,1.,14.),ease(6.19,6.94))+V(0.,8.*sin(ease(6.19,6.94)*math.pi),0.)
    grasp(w,-1,other,bell(4.17,4.99,7.86,8.61),'driver',arc=5.8)
    q.stage(k,length,
        (0.,'반입 담당자가 접이식 펜스의 손잡이를 잡습니다.',shot((-366.,216.,156.),(-370.,16.,93.),58.)),
        (1.43,'바퀴를 굴려 반대편 기둥까지 펜스를 펼칩니다.',shot((-179.,472.,198.),(-214.,-8.,82.),67.)),
        (4.27,'끝 기둥을 받은 뒤 걸쇠를 내려 고정합니다.',shot((-77.,-54.,175.),(-17.,14.,111.),51.)),
        (6.38,'표지를 고정 홈에 끼워 넣습니다.',shot((76.,83.,116.),(2.,21.,85.),43.)),
        (8.34,'코일카 반입로 통제가 끝났습니다.',shot((-268.,507.,198.),(-202.,-55.,104.),62.)))
    deliver(q,k,w,held(at),partner)

def locate(q):
    q.pad('cradle tools',-4591,-10064,h=73.,w=176.,d=71.,top='steel')
    q.pad('entry marker',-3607,-9700,h=73.,w=85.,d=38.,role='trestle')
    c=q.pick(1,'trestle',-4591.,-10064.,73.,'코일카 정비 받침대',dist=59.,limit=77.)
    b=q.pick(2,'danger',-3607,-9691,73.,'반입로 표지 거치대')
    install(q,c,True)
    k=q.put(c,FRONT+[34.,20.,18.],'코일카 앞쪽 고정 홈','설비팀과 코일 받침대 끼우고 고정','cradle',
            dist=57.,side=0.,limit=67.,keep=True,expert='설비팀과 공동 설치',
            result='코일 받침과 전도 방지장치 확인')
    # A normal (unassigned) car has the same keeper but no inventory actor.
    with q.base('secured idle car',at=FRONT,state=family(18,1,256)):
        with local(FRONT):brace()
    install(q,k,False)
    gate(q,b)
