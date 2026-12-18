"""B2 hand dispenser. The pressure roller, tape web, hub, front wheels and
line all use the same travel in centimetres as the attendant's planted steps.
"""
from field_units import *
from film_pose import Human, T, V, ease, bell, mix, ang, ry, frames, serialize, travel_curve

# +X is travel. The width and datum match both neighbouring aisle stripes.
X0=-11602.
X1=-10219.
Y0=755.
FLOOR=.92
PRESS=5.88
RADIUS=7.5
WIDTH=7.
HUB=(-7.,0.,31.)
BEGIN=1.94
END=12.37
GRIP=1.57
SPEED_UP=.072

def roll():
    ring('chalk',(0.,0.,0.),4.,RADIUS,WIDTH,1,29)
    ring('sand',(0.,0.,0.),3.57,4.09,WIDTH+.18,1,29)
    for side in (-1,1):
        B('skyblue',0.,side*(WIDTH*.5+.05),5.71,.97,.16,2.54)
        B('ocean',0.,side*(WIDTH*.5+.06),-5.6,1.12,.17,2.19)

def body():
    # The rear pressure wheel sits on the new mark. Two front bearings
    # straddle the mark and a nose tab indicates the centre line.
    for s in (-1,1):
        y=8.41*s
        B('red',10.,y,7.1,26.1,1.18,4.,.36)
        hose('signal',[(1.,y,6.42),(-3.,y,18.),(-31.,y,96.8)],1.33,10)
        B('oxide',-7.31,y,29.34,8.2,1.29,4.47,.57)
        Y('zinc',-7.,y,31.,2.3,1.93,13)
        Y('darkSteel',-7.,y+s*1.1,31.,1.9,1.51,6)
        Y('chrome',0.,y,6.8,3.31,1.65,12)
        Y('rubber',-31.,s*15.3,96.8,13.3,2.06,18)
        for j in range(6):Y('wire',-31.,s*(10.6+j*1.83),96.8,.51,2.18,13)
    Y('signal',-31.,0.,96.8,43.,1.51,12)
    Y('red',-13.,0.,46.3,18.,1.61,10)
    Y('nickel',20.,0.,6.2,25.,1.08,10)
    B('red',22.3,0.,7.,2.92,17.13,4.,.21)
    B('lemon',24.05,0.,7.,.59,3.87,4.)
    B('chalk',-17.,0.,57.,1.68,16.,8.,.34)
    B('signal',-16.,0.,56.8,.83,10.,3.52,.75)

def front():
    for s in (-1,1):
        y=11.17*s
        Y('rubber',0.,y,0.,3.91,5.29,19)
        Y('rail',0.,y+s*.31,0.,4.02,3.57,17)
        Y('nickel',0.,y+s*1.12,0.,3.71,1.61,6)
        for i in range(6):
            a=i*math.pi/3.
            Y('wire',2.6*math.sin(a),y+s*2.27,2.6*math.cos(a),.27,.54,9)
        B('chalk',0.,y+s*2.01,4.39,.94,.24,1.23)

def press():
    Y('rubber',0.,0.,0.,14.24,PRESS,26)
    for s in (-1,1):
        Y('slat',0.,6.97*s,0.,1.,4.39,19)
        Y('nickel',0.,7.36*s,0.,1.24,1.65,11)
        B('paper',0.,s*7.19,5.,1.63,.23,1.41)
        Y('lemon',0.,s*5.14,0.,.77,PRESS+.04,27)

def assemble(q,token):
    length=X1-X0
    x=X0+length*travel_curve(BEGIN,END,SPEED_UP)
    d=x-X0
    on=family(q.n,1)
    waiting=family(q.n,0,1)
    def animated(label,at,cad,rot=None,start=0.,hasEmpty=True,scale=1.):
        k='applicator '+label
        anchor=at[-1]
        if hasEmpty:
            with q.base(k+' parked',at[0],waiting):
                with local(at[0]):cad()
            q.drive(token,q.code+' : '+k+' parked',serialize(frames(at[0]),ang(),1.),0.,0.)
        # Bake the last position so reloading never leaves the applicator
        # between the ends of the lane. The hub is already loaded by then.
        with q.base(k,anchor,on):
            with local(anchor):cad()
        r=ang() if rot is None else ry(rot-rot[-1])
        q.drive(token,q.code+' : '+k,serialize(at,r,scale),start)
    animated('frame',V(x,Y0,0.),body)
    animated('wheels',V(x+20.,Y0,6.2),front,np.degrees(d/5.29))
    animated('press',V(x,Y0,FLOOR+PRESS),press,np.degrees(d/PRESS))
    # Area paid out at the moving contact determines the new roll radius.
    # Angular velocity increases with decreasing effective radius.
    thick=.018
    radius=np.sqrt(RADIUS**2-d*thick/math.pi)
    angle=np.degrees(2.*math.pi*(RADIUS-radius)/thick)
    def last_roll():
        ring('chalk',(0.,0.,0.),4.,radius[-1],WIDTH,1,29)
        ring('sand',(0.,0.,0.),3.57,4.09,WIDTH+.18,1,29)
        for s in (-1,1):
            with local((0.,s*(WIDTH*.5+.05),0.),angle[-1],1):
                B('skyblue',0.,0.,5.56,.97,.16,2.41)
                B('ocean',0.,0.,-5.53,1.12,.17,2.18)
        Y('iron',0.,0.,0.,18.,1.77,12)
        for s in [-1,1]:
            Y('wire',0.,s*4.1,0.,1.,3.85,17)
            Y('zinc',0.,s*4.81,0.,1.41,2.2,6)
    hub=V(x+HUB[0],Y0,HUB[2])
    animated('hub',hub,last_roll,angle,GRIP,False,V(radius/radius[-1],1.,radius/radius[-1]))
    # Tape spans the common external tangent down to the rubber pressure
    # roller. It turns under the wheel and continues to the contact patch.
    a=math.atan2(PRESS+FLOOR-HUB[2],-HUB[0])
    beta=a+np.arccos((radius-PRESS)/math.hypot(HUB[0],HUB[2]-PRESS-FLOOR))
    outward=V(np.cos(beta),0.,np.sin(beta))
    top=hub+outward*radius[:,None]
    bottom=V(x,Y0,PRESS+FLOOR)+outward*PRESS
    delta=bottom-top
    span=np.linalg.norm(delta,axis=1)
    orient=np.degrees(np.arctan2(-delta[:,2],delta[:,0]))
    def web():
        with local((0.,0.,0.),orient[-1],1):
            B('chalk',span[-1]*.5,0.,0.,span[-1]+.13,WIDTH,.14)
    def wrap():ring('chalk',(0.,0.,0.),PRESS,PRESS+.121,WIDTH,1,15,106.,74.)
    animated('tension',top,web,orient,GRIP,False)
    animated('wrap',V(x,Y0,PRESS+FLOOR),wrap,None,GRIP,False)
    pivot=(X0,Y0,FLOOR)
    with q.base('aisle tape',pivot,on):
        with local(pivot):B('chalk',length*.5,0.,0.,length+.14,WIDTH,.16)
    q.drive(token,q.code+' : aisle tape',serialize(frames(pivot),ang(),V(np.maximum(.0001,d/length),1.,1.)),BEGIN)
    # The assistant grips the high bar while the player seats the roll.
    body0=Human('Packing',(X0-77.,Y0,0.),0.,lean=10.3+3.21*bell(1.3,1.88,12.31,12.9),width=12.34,
               walking=(BEGIN,END,length,24,SPEED_UP),
               gaze=mix(V(x-8.,Y0,31.),V(x+166.,Y0,66.),bell(1.26,2.89,11.01,12.36)))
    working=(T>=BEGIN)&(T<END)
    for s in [-1,1]:
        grip=V(x-31.,Y0+15.4*s,96.8)
        held=body0.hand(s,grip,bell(.19,.89,12.4,12.97),'driver',arc=1.91)
        assert np.max(np.linalg.norm((grip-held)[working],axis=1))<.92
    body0.finish()
    q.advisor(token,body0)

def install(q,source):
    def frame(dx,dy,z,tx,tz,f=54.):
        return dict(fromPt=[X0+dx,Y0+dy,z],to=[X0+tx,Y0,tz],fov=f)
    k=q.put(source,[X0+HUB[0],Y0+1.1,31.],'보행로 경계선 기점','라인 테이프 장착과 보행로 복구','line',
            dist=55.,side=7.,transfer=GRIP/13.,switch=12.46/13.,
            view=frame(88.,88.,88.,-15.,53.,59.),result='보행 통로 연결과 진행 방향 확인',
            expert='출하 담당자와 라인 부착')
    assemble(q,k)
    frame_id=next(i for i,m in enumerate(world.d['meshes']) if m['key']==q.code+' : applicator frame')
    def follow(x,y,z,aim,h,fov):
        return dict(fromPt=[x,y,z],to=[aim,0.,h],fov=fov,follow=frame_id)
    q.stage(k,13.,
        (.06,'출하 담당자가 손잡이를 잡고 부착기를 고정합니다.',{}),
        (.87,'라인 테이프를 부착기 축에 끼웁니다.',frame(46.,31.,54.,-8.,27.,54.)),
        (1.86,'테이프가 압착 롤러 아래로 이어집니다.',follow(56.,62.,36.,-1.,18.,54.)),
        (3.18,'바퀴가 구르면서 보행로의 경계선이 이어집니다.',follow(164.,218.,126.,-41.,85.,66.)),
        (5.82,'출하 담당자가 기존 경계선에 맞춰 이동합니다.',frame(722.,486.,351.,689.,40.,73.)),
        (8.33,'압착 롤러 뒤로 흰색 구획선이 이어집니다.',follow(-61.,124.,44.,-9.,17.,47.)),
        (9.82,'마지막 구간의 테이프를 눌러 붙입니다.',follow(216.,147.,119.,-52.,88.,71.)),
        (11.74,'기존 선과 이어지는 지점을 확인합니다.',frame(1436.,59.,65.,1372.,20.,59.)),
        (12.5,'보행로 경계선이 연결됐습니다.',frame(738.,384.,1051.,693.,19.,73.)))
    return k
