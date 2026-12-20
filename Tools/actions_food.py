"""Bulk handling, powered mill, steam kitchen and the roof work platform."""
from field_tasks import *
from actions_auto import screen
from actions_reclaim import service_tools,primary
from film_pose import V,Human,T,serialize,ang,ry,ease,apply as spin_vector,mix,bell,frames,sin

def handle_grain(q):
    from field_food import sack
    def xyz(x,y,z):return (x+11168.,y-7973.,z)
    def frame(a,b,f=55):return screen(xyz(*a),xyz(*b),f)
    # The hoist travels on two longitudinal rails. It extends the existing
    # storage system, with one pallet prepared beside the live stack.
    with q.base('twin rail'):
        with local(xyz(0,0,0)):
            for x in (-309,699):
                Y('ocean',x,89,765,873,13,8)
                for y in (-301,480):
                    Z('rail',x,y,848,173,11,10)
                    B('iron',x,y,761,44,35,15)
            for i in range(2):
                Z('slat',212+i*131,400,74,148,4.,12)
                B('rail',212+i*131,400,4,38,33,8)
            B('darkSteel',337,406,120,57.,32.,45.,3.)
            B('lemon',337,423,120,53,4.,39.)
            for i in (-1,1):
                Y('shadow',337+i*12.,426,122,6.,6.5,15)
                Y('red' if i<0 else 'emerald',337+i*12.,429,122,4.,5.4,16)
            B('teal',208,402,149,92,5.,29.,.8)
            poster('신호 위치',208,406,149,86,23,90,'ice',t=.9)
            hit(337,405,74,60,36,148,trace=2)
    job=q.act(1,xyz(211,414,131),'적재 반경 밖 신호 위치','장비 담당자에게 상단 하역 요청','signal',
              side=15.,dist=49.,switch=1.11,
              expert='장비 운전원 입회',view=frame((492,711,240),(282,463,137),49),
              result='팔레트 분산 적재 및 적재 상태 확인')
    # Confirm the hand signal and leave the operator behind the demarcation
    # while the qualified driver runs the hoist. Four discrete transfers.
    # F2's front wall is at local y=1183. Keep the lenses inside the
    # cladding and frame the whole lift above the action caption.
    q.stage(job,12.94,
            (1.57,'장비 운전원이 신호를 확인했습니다.   /   하역 과정은 빠르게 재생됩니다.',frame((405,1087,522),(261,94,271),72)),
            (4.69,'상단부터 한 포대씩 내려 옆 팔레트에 놓습니다.',frame((-169,1061,580),(236,88,262),64)),
            (7.42,'각 포대가 옆 포대와 겹치지 않게 놓습니다.',frame((1105,1090,475),(262,85,183),67)),
            (10.2,'마지막 포대와 받침 위치를 확인합니다.',frame((490,1076,693),(259,109,204),70)))
    w=Human(specialist(q.n),xyz(366,479,0),-114.,4.+2.*sin(T*2.),
            twist=-8.+13.*ease(.75,1.23),gaze=mix(V(*xyz(197,481,143)),V(*xyz(144,104,389)),ease(.7,1.56)))
    w.hand(1,V(*xyz(325,433,122))+V(0,-2.4*bell(.93,1.24,11.89,12.2),0.),.98,'buttons')
    w.hand(-1,V(*xyz(349,430,124)),.98,'steady')
    w.finish();q.advisor(job,w)
    src=[(128,151,379,18.,'ivory'),(97,121,260,11.,'chalk'),(71,104,143,13.,'chalk'),(-74,24,144,5.,'sand')]
    dest=[xyz(556-(i%2)*138,43+(i//2)*137,17.) for i in range(4)]
    loads=[];lifts=[]
    for i,(u,v,h,theta,c) in enumerate(src):
        origin=xyz(u,v,h)
        name='sling bag '+str(i)
        with q.base(name,at=origin,state=family(10,128,1)):
            with local(origin):sack(0.,0.,0.,theta,c)
        # Sling slack is taken up before a bag leaves its base. Straighten
        # while lifting, move horizontally only above the stack and railing.
        start=1.47+2.814*i
        up=ease(start+.047,start+.533)
        cross=ease(start+.447,start+1.357)
        lower=ease(start+1.31,start+1.968)
        h1=max(331.,h+73.)
        a=theta*(1.-up)
        L=mix(V(*origin),V(*dest[i]),cross)
        L[:,2]=h+(h1-h)*up-(h1-17.)*lower
        q.drive(job,q.code+' : '+name,serialize(L,ry(a-theta),1.))
        # The upper attachment follows the four loops even on a tilted bag.
        loads.append(L+spin_vector(ry(a),[0.,0.,132.]))
        lifts.append((start,a))
    park=V(*xyz(607,206,497))
    head=mix(park,loads[0]+V(0,0,71.*(1.-ease(1.12,1.47))),ease(.32,1.25))
    tilt=lifts[0][1]*ease(1.02,1.45)
    for i,(start,a) in enumerate(lifts):
        j=i+1
        # Empty return: release, lift the spreader, traverse, then descend.
        dest0=loads[j] if j<len(loads) else park
        lock=ease(start+2.0,start+2.297)
        travel=ease(start+2.15,start+2.692)
        settle=ease(start+2.589,start+2.808)
        ready=loads[i].copy()
        ready[:,2]+=((548.-ready[:,2])*lock)
        L=mix(ready,dest0,travel)
        L[:,2]=ready[:,2]+(dest0[:,2]-548.)*settle
        head=np.where((T>=start)[:,None],L,head)
        tilt=np.where(T>=start,a+(lifts[j][1] if j<len(lifts) else 0.)*settle,tilt)
    rail=V(11168+195,head[:,1],741.)
    trolley=V(head[:,0],head[:,1],699)
    hook=head+V(0,0,43.)
    top=xyz(0.,0.,0.)
    def device(name,at,p,r=None,k=1.):
        q.drive(job,q.code+' : '+name,serialize(p,ang() if r is None else r,k))
    for name,p,r,k in [
            ('beam',rail,None,1.),('crab',trolley,None,1.),
            ('chain',trolley,None,V(1.,1.,(trolley[:,2]-hook[:,2])/159.)),
            ('spreader',head,ry(tilt),1.)]:
        at=p[0]
        with q.base(name,at=at):
            with local(at):
                if name=='beam':
                    for dy in (-40,40):
                        B('saffron',0,dy,0,1055,21,44,1.3)
                        B('iron',0,dy,24,1055,27,6)
                    for x in (-504,504):B('rail',x,0,8,49,145,35)
                elif name=='crab':
                    B('rail',0,0,12,161,142,38,3.)
                    Y('teal',-38,0,-7,66,24.,14)
                    X('zinc',22,0,2,61,14.,18)
                    poster('원료 이송',0,73,17,128,27.,90,'gold',t=1.)
                elif name=='chain':
                    for s in (-1,1):Z('wire',s*6,0,-79.5,159,1.52,9)
                else:
                    B('rail',0,0,41,33.,29.,18.,1.4)
                    for dx in (-39,39):
                        B('saffron',dx,0,2,8.,88,6.,1.)
                        for dy in (-39,39):
                            cord('darkSteel',[(dx,dy,0),(dx*.14,dy*.13,43)],1.46,8)
                            arc('red',(dx,dy,-5),6,1.91,1,11,7)
                    X('saffron',0,0,2,83.,3.6,11)
        device(name,at,p,r,k)

def rolls(q):
    q.pad('mill tools',10833,-10075,h=87,w=154,d=67,base='teal',top='zinc',role='caddy')
    a=q.pick(2,'lock',10795,-10053,87.,'압연기 정비 카트 왼쪽')
    guard=q.pick(4,'guard',10860,-10067,87.,'압연기 교체망',dist=63.)
    on=screen([11268,-10229,165],[11389,-10324,120],55)
    q.act(1,[11384,-10343,116.],'압연기 주동력 스위치','운전 정지와 주동력 차단','lever',
          yaw=-137.,stand=[11418,-10286,0],view=on,expert='압연 설비 담당 입회',switch=.331,
          focus=screen([10940,-10099,284],[11170,-10482,215],56),cut=.407,result='상하 롤러 회전 정지')
    q.put(a,[11385,-10341,108.],'압연기 잠금 고리','잠금 후 관성 운동 정지 확인','lock',
          yaw=-137.,stand=[11418,-10286,0],view=on,orient=0.,result='잠금과 예기치 않은 재가동 방지 확인')
    q.put(guard,[11174,-10357,199.],'상하 롤러 앞 방호망','점검망과 물림점 방호덮개 고정','guard',
          dist=56.,floor=54.,keep=True,expert='압연 정비 담당자와 확인',
          focus=screen([10982,-9937,242],[11188,-10418,194],47),result='물림점 접근 차단')

def washer(q):
    a,b,c,d=service_tools(q,15247,-9912,base='iron',where='세척기 정비 카트')
    primary(q,a,b,15135,-10330,145,'W-22',screen([15029,-9975,197],[14743,-10377,95],48.))
    with q.base('hose reel'):
        Y('iron',14807,-10302,84,23,13,16)
        Y('nickel',14807,-10288,84,9,9,15)
        B('slat',15212,-10327,94,54,8,63,1.5)
        B('rail',15212,-10321,97,52,5,41)
        for i in (-12.,12.):Z('iron',15212+i,-10318,94,42.,2.4,12)
    q.put(c,[14807,-10280,84.],'세척기 케이블 인입부','전선 교체와 절연 복구 확인','cable',
          expert='전기 담당자 시공',dist=61.,transfer=.518,
          focus=screen([14896,-9921,198],[14906,-10314,104],54),result='세척기 결함 수리와 절연 점검 확인')
    q.device(2,'S22 · damaged insulation','remove',t0=.46)
    q.device(2,'S22 · flex','grow',axis=0,base=[14807,-10280,62],t0=.47,t1=.78)
    q.put(d,[15208,-10303,94.],'세척기 회로 보호 장치','접지 및 감전 방지 장치 확인','fit',
          expert='전기 담당자 시공',dist=60.,transfer=.537,switch=.537,result='외함 접지와 누전차단기 확인')

def roof(q):
    q.pad('material landing',14181,-4866,h=69,w=169,d=61,base='slat',top='alu')
    a=q.pick(1,'roof',14157,-4866,458,'작업발판 자재 인계대',dist=60.)
    b=q.pick(2,'line',14237,-4854,458,'안전대 걸이',dist=61.)
    with q.base('receiving rails'):
        for x in [14405,14834]:
            B('slat',x,-4907,452.,7.,7.,126.)
            B('iron',x,-4908,396.,26.,31.,14.,1.)
            if x==14405:
                B('slat',x,-4907,492.,46.,17.,31.,1.26)
                Y('iron',x,-4894,504.,13.,4.,11)
                for k in (-1,1):studs(x+18*k,-4897,492,2.14)
        ring('saffron',(14405,-4888,498.),4.5,7.4,5.,1,15)
        B('zinc',14834,-4892,474.,129.,39.,6.,1.21)
        for k in range(6):X('rail',14834,-4894+k*4.,479.,122.,2.,9)
    q.put(a,[14866,-4881,497.],'작업발판 자재 받침','보호된 발판에서 모듈 맞추고 고정','deck',
          dist=56.,expert='지붕 공사 담당 공동 작업',keep=True,
          result='통로 발판·채광창 덮개와 단부 난간 확인',
          focus=screen([15564,-4154,1121],[14934,-5282,499],61.))
    q.put(b,[14405,-4883.2,483.47],'작업발판 안전대 부착설비','안전대 연결과 부착설비 고정 확인','harness',dist=53.,side=8.,keep=True,
          result='안전대 연결 확인',focus=screen([14085,-4183,881],[14770,-5324,562],60))

FOOD={10:handle_grain,15:rolls,22:washer,16:roof}
