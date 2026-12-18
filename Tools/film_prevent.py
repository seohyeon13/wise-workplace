"""Extend a film take with a bounded pre-incident loop and a safe response.
Both use the work site origin, the exact same costume and the same skeleton.
The loop never visits an accident frame. No video player or timer can advance
the victim into the accident while the user is walking over or having a chat.
"""
from film_pose import *
from field_dialogue import TALK,PREP
# Trim in/out, crossfade, playback rate. Continuous mechanics are interpolated
# across the cut as well. The carrier scenes finish their approach once.
WINDOWS={
1:(2.52,8.81,1.32,.89), 2:(5.67,8.74,1.01,.85),
3:(1.85,3.41,.68,.71), 4:(5.92,7.75,.71,.93),
5:(1.98,4.21,.83,.86), 6:(3.97,7.72,1.12,.84),
7:(5.75,8.66,.74,.87), 8:(5.31,8.63,1.15,.83),
9:(2.84,7.24,1.16,.92), 10:(5.54,8.12,1.25,.75),
11:(5.82,8.79,1.03,.95), 12:(.07,7.45,.67,.91),
13:(1.51,4.53,.72,.92), 14:(5.44,8.79,.67,.85),
15:(4.06,8.61,1.11,.88), 16:(3.22,5.11,.64,.91),
17:(2.15,4.62,1.02,.82), 18:(5.62,7.92,1.12,.79),
19:(4.97,8.56,1.05,.89), 20:(5.77,7.62,.92,.65),
21:(5.65,8.74,1.01,.87), 22:(1.78,8.42,1.38,.9),
23:(6.35,8.69,.8,.83), 24:(2.82,6.27,1.17,.89),
}
# Distance from the work station to take one step back on a confirmed stop.
# Do not step off a ladder, staging, grating, roof or elevated deck.
STEP={1:30,2:44,3:23,4:17,5:23,6:0,7:43,8:15,9:30,10:40,11:30,12:40,
      13:0,14:10,15:4,16:23,17:48,18:42,19:9,20:33,21:42,22:42,23:50,24:17}


# After a time cut the arriving worker is filmed on a surveyed clear section
# of the assembly point beside the supervisor. Only the last steps are shown.
# Never interpolate straight through a vessel, a ladder or the roof of a shop.
# Each movement is in actor space, the area exporter places it on the safe deck.
def arrival(p,blocks,s,n,i):
    heading=180. if n in (5,16) else 88. if n!=1 else 4.
    if n==9:heading=80.
    if n==7:heading=95.-i*18.
    if n==24:heading=100.
    length=112. if n not in (1,9,24) else 98.
    t0=.07+.064*i
    t1=1.41-.039*i
    end=np.zeros(3)
    start=end-rz(heading)[0,:,0]*length
    w=Human(p['role'],start,heading,lean=3.+1.83*bell(.07,.31,.91,1.4),
           turn=(18. if n not in (1,5,16) else -17.)*ease(.79,1.75)+5.1*sin(1.52*T)-13.*bell(3.18,3.79,4.15,5.64),
           tilt=4.71+1.55*sin(T*1.42)+6.5*bump(1.77)+6.71*bump(2.23),
           twist=2.38*sin(1.74*T),sway=.562*sin(T*1.52),
           walking=(t0,t1,length,3),width=10.8,toe=2.1)
    w.hand(1,w.ch['vest'][0]+apply(w.rot,V(31.,28.,13.+4.*sin(T*5.6))),
           .94*bell(1.32,1.96,2.73,3.48),'greeting',aim=apply(w.rot,[.851,.12,.45]))
    bones,buf=w.export()
    assert blocks==bones
    p['retire']=s.bytes(buf)
    return w,heading

VIEWS={
    # Shot of today's task, relative to the working employee's shoes
    1:(273,176,203),2:(288,286,221),3:(-365,-257,243),4:(322,296,276),
    5:(285,259,183),6:(215,256,140),7:(365,409,210),8:(-285,271,212),
    9:(237,251,147),10:(-310,342,236),11:(228,209,203),12:(305,329,226),
    13:(-286,235,221),14:(-271,239,217),15:(258,244,186),16:(318,344,197),
    17:(593,506,281),18:(269,369,226),19:(179,217,207),20:(277,247,195),
    21:(238,219,193),22:(288,273,222),23:(351,319,228),24:(-257,279,194),
}
HAND_TOOLS={2:('휘어진 철근',),3:('지시 상자',),7:('보수용 천','벗겨진 모서리'),
            9:('청소용 천',),10:('포장용 끈',),11:('손잡이','용접기','arc'),13:('내시경 모니터','검사선'),
            14:('연마지',),15:('닦는 천',),16:('태양광 하부 프레임',),19:('에어건','연결 호스','분말'),20:('용제 캔',),
            21:('접속부',),22:('세척건','세척 노즐','호스','곡선'),23:('렌치',)}
def bind_items(s,n,i,p,table,meta,response,retire):
    for prop in table['items']:
        key=prop['key'].split(' / ')[-1]
        if key=='소속 표찰 '+p['role']:
            prop.update(person=i,reply=s.bytes(serialize(response.ch['vest'][0]+s.base,response.ch['vest'][1],1.)),
                        retire=s.bytes(serialize(*retire.ch['vest'],1.)))
        if key.startswith(HAND_TOOLS.get(n,())) and (n!=7 or i==0):prop['person']=i
        if n==7 and i==1 and key.startswith(('절연 손잡이','용접 토치','팁','토치 호스','arc','스패터')):
            prop['person']=i
        if (n==7 and i==1 and key=='용접면') or (n==11 and key=='차광면'):
            head,r=response.ch['head']
            up=ease(.16,.8)
            prop.update(person=i,reply=s.bytes(serialize(head+s.base+V(0,0,11*up),r@ry(-73.*up),1.)))
        if n==24 and key=='정비 보조발판':prop['remain']=True

def preview(meta,n):
    base=np.array(meta['people'][0]['foot'])
    eye=base+VIEWS[n]
    aim=base+np.array([0.,0.,114.])
    if n==7:aim+=np.array([119.,24.,4.])
    if n==4:aim[2]-=19.
    if n==9:aim[2]-=12.
    if n==6:aim[2]-=7.
    if n==23:aim[0]-=57.
    if n==17:aim=base+np.array([-98.,-221.,205.])
    # Leave a little space on the left of the subject for the assignment card.
    fwd=unit(aim-eye)
    aim-=np.cross([0.,0.,1.],fwd)*norm(aim-eye)*.117
    meta.update(shot=dict(fromPt=eye.round(1).tolist(),to=aim.round(1).tolist(),fov=63 if n!=24 else 72))


def carry(s,n,p,i,xyz,meta,blocks):
    # The approach finishes on the near side. From there a live ten second
    # cycle checks the route, changes grip and surveys the opening. Hands
    # stay constrained to the load. The truck has its own clock and cannot
    # enter the impact segment even when the trainee walks away.
    yaw=-90. if n==3 else 0.
    angle=rz(yaw)[0]
    distance={3:112.,5:127.,16:111.}[n]
    start=xyz-angle[:,0]*distance
    move=(.08,1.98,distance,3)
    a=bell(2.24,3.2,4.37,5.43)
    b=bell(6.1,7.5,8.74,9.77)
    c=bell(9.47,10.36,11.28,12.2)
    shift=a*2.75-b*2.5+c*1.7
    av=bell(.07,.43,1.59,2.33)
    unload=bump(4.86,.26)+.7*bump(10.73,.35)
    w=Human(p['role'],start,yaw,lean=4.+1.64*av+3.17*unload,low=1.+unload*1.91,
            tilt=9.8+7.*b-6.4*a+2.64*sin(1.46*T),
            turn=(-36.*a+32.*b-17.*c if n!=5 else 33.*a-21.*b+6.*c),
            twist=shift*2.65,sway=shift*.75,width=11.,toe=2.4,walking=move)
    tracked={}
    if n==3:
        ctr=w.ch['vest'][0]+V(0,-40.5,19.7+1.68*sin(T*2.34)+4.86*unload)
        q=ang(shift*1.94,shift*.45,-2.-3*unload)
        for side0 in (-1,1):
            w.hand(side0,ctr+apply(q,[side0*36,1.,-22.]),1.,'driver',normal=(side0,0,.42))
        tracked['지시 상자']=ctr,q
    if n==16:
        ctr=w.ch['vest'][0]+V(1.,26.,12.+1.65*sin(1.75*T)+3.36*unload)
        q=ang(2.+2.57*sin(T*2.)+shift,-5.+unload*3.+1.05*sin(2.76*T),shift)
        for side0 in (-1,1):w.hand(side0,ctr+apply(q,[4.-31*side0,-1.,1.8]),1.,'driver')
        for k in ('bootR','shadeR'):
            if k in w.ch:
                pp,r=w.ch[k];w.ch[k]=pp-V(0,0,3.),r@rx(-9.9)
        tracked['태양광 하부 프레임']=ctr,q
    if n==5:
        w.hand(1,w.ch['vest'][0]+V(47.,23.,6.4+3.37*sin(T*4.53)),.86*a+.69*c,'indicate',aim=(.96,.08,-.23))
        w.hand(-1,w.ch['vest'][0]+V(19.,-37.,-6.),.62*b,'steady')
    bones,buf=w.export()
    assert bones==blocks
    tracked['소속 표찰 '+p['role']]=w.ch['vest']
    p['duty']=s.bytes(buf)
    for prop in s.manifest['items']:
        lab=prop['key'].split(' / ')[-1]
        if lab not in tracked:continue
        pos,rot=tracked[lab]
        prop.update(duty=s.bytes(serialize(pos+s.base,rot,1.)),person=i)


def prepare(s,n,p,i,xyz,heading,blocks):
    """At the perimeter one can call out to a co-worker face to face.
    A fluid operator checks the fill sheet, maintenance checks the flange
    schedule and the inspector holds a cloth outside the wet bay."""
    from field_units import B,local
    horizon=bell(.7,1.94,3.98,4.77)+bell(8.12,8.77,9.97,11.21)
    point=bell(2.21,2.8,3.47,4.18)+bell(8.9,9.53,10.33,11.02)
    reading=1.-horizon
    w=Human(p['role'],xyz,heading,lean=3.04+reading*5.+1.2*sin(T*1.532),
            tilt=29.*reading+6.*sin(T*1.8)+3*point,turn=7.4*sin(T*1.5)+26.*horizon-19.*reading,
            twist=6.1*sin(T*1.27)+7.24*point,sway=2.72*sin(T*1.04),width=11.8,toe=4)
    r=w.rot
    def duty_prop():
        # The document/cloth belongs to the live preparation only.
        row=s.channel[-1]
        row.update(person=i,duty=row['data'],preparation=True)
    if n==9:
        tan=rz(heading+7.*sin(T*2.6))
        center=w.ch['vest'][0]+apply(tan,V(36.,25.,6.+6.83*sin(2.13*T)))
        w.hand(1,center,1.,'driver',normal=apply(tan,[0,1,.24]))
        w.hand(-1,w.ch['vest'][0]+apply(r,V(43.,-19.,12.+sin(3.*T)*3.)),.92*point,
               'indicate',aim=apply(r,[1.,.28,-.31]))
        with s.prop('점검용 천',center,tan):
            for j in range(8):
                with local((2.*math.sin(j*.38),0.,-1.47*j),j*1.7,1):
                    B('skyblue',0.,0.,0.,11.+j*.56,4.8,2.93,1.1)
        duty_prop()
        for row in s.channel:
            if row['key'].endswith('/ 청소용 천'):row['incidentOnly']=True
    else:
        mount=w.ch['vest'][0]+apply(r,V(35.,-16.,8.+7.*reading+1.3*sin(T*3.1)))
        rot=r@rz(-19.+9.*sin(2.1*T))@ry(-32.-8*reading)
        def on(x,y,z):return mount+apply(rot,V(x,y,z))
        w.hand(-1,on(0.,-10.,-.65),1.,'driver',aim=apply(rot,[.87,.43,.07]),normal=apply(rot,[0,0,-1]))
        pen=on(3.1+4.35*cos(T*1.76),5.*sin(T*1.57),1.)
        goal=mix(pen,w.ch['vest'][0]+apply(r,V(57.,17.,23.+4.1*sin(T*2.37))),point)
        w.hand(1,goal,1.,'indicate',aim=unit(mix(apply(rot,[.91,-.05,-.53]),apply(r,[1.,.62,.34]),point)))
        with s.prop('공정 점검표',mount,rot):
            B('slate',0,0,0,31,22,.84,.33)
            B('paper',.5,0,.46,29.,20.1,.32)
            B('teal',11.3,0,.67,2.15,16.,.14)
            B('nickel',14.5,0,.87,2.6,8.7,.45,.17)
            for j in range(8):
                B('rail',8.3-2.6*j,0,.666,.18,16,.075)
                B('darkSteel',9.34-2.6*j,-3.71,.674,.43,7.+1.7*math.sin(j*1.31),.087)
                B('emerald' if j<3 else 'slat',9.45-2.6*j,6.,.677,1.,1.3,.111)
        duty_prop()
    keys,buf=w.export()
    assert keys==blocks
    p.update(duty=s.bytes(buf))
    for row in s.channel:
        if row['key'].endswith('표찰 '+p['role']):
            row.update(person=i,duty=s.bytes(serialize(w.ch['vest'][0]+s.base,w.ch['vest'][1],1.)))

def inspect_opening(s,p,i,xyz,blocks):
    # A separate inspection task runs while the player walks over.
    # Nothing ever interpolates the moved panel back through the worker.
    from field_units import B,X,Z,Y,local,ring
    crouch=bell(.36,1.99,4.38,5.52)+.74*bell(9.04,10.52,11.21,12.68)
    above=bell(5.52,6.69,7.81,8.92)
    scan=sin(T*2.61+.34)
    target=xyz+V(107.+19.*sin(T*2.),8.+44.*scan,-37.+19.*cos(T*1.91))
    target=mix(target,xyz+V(136.,-151.,192.),above)
    roll=2.32*sin(T*1.81)
    w=Human(p['role'],xyz,0.,lean=7.+29.*crouch,low=2.71+21.*crouch,
            gaze=target,roll=roll,twist=6.*scan-11.*above,sway=2.2*sin(T*1.62),width=13.,toe=5.)
    loc=xyz+V(41.+16.*crouch,23.+14.*scan-12.*above,108.-31.*crouch+34.*above)
    front=unit(target-loc)
    normal=unit(np.cross(V(0.,0.,1.),front))
    turn=np.stack([front,normal,np.cross(front,normal)],axis=-1)
    point=w.hand(1,loc,1.,'driver',aim=(.79,.04,-.53),normal=(0,1,0))
    # The free arm braces against the thigh and then indicates the housing.
    thigh=xyz+V(29.,-16.,74.-17.*crouch)
    high=xyz+V(52.,-41.,151.+5.*sin(2.*T))
    w.hand(-1,mix(thigh,high,above),.96*(crouch+above),'indicate',aim=unit(target-thigh))
    with s.prop('점검등',point,turn):
        X('wire',0,0,0,25.,2.65,15)
        X('ocean',-5.,0,0,12.,2.8,16)
        for u in [-12.,4.,7.]:X('amber',u,0.,0.,1.56,3.12,14)
        X('rail',11.,0.,0.,6.,4.3,15)
        X('day',14.51,0.,0.,1.03,3.49,15)
        for j in [-9,-7,-5]:X('wire',j,0.,0.,.87,2.82,17)
    s.channel[-1].update(person=i,duty=s.channel[-1]['data'],preparation=True)
    # Use a warm, moving light on the inspection surface, never a smoke cone.
    s.light(point+front*100.,(.99,.86,.58),1470.*(.68+.32*crouch),164)
    s.channel[-1].update(person=i,duty=s.channel[-1]['data'],preparation=True)
    keys,buf=w.export()
    assert keys==blocks
    p.update(duty=s.bytes(buf))
    for row in s.channel:
        if row['key'].endswith('표찰 '+p['role']):
            row.update(person=i,duty=s.bytes(serialize(w.ch['vest'][0]+s.base,w.ch['vest'][1],1.)))

def mark(s):
    n=s.number
    a,b,fade,rate=WINDOWS[n]
    assert b<min(s.hazard-.26,8.95)
    meta=dict(first=a,last=b,fade=fade,rate=rate,once=n in (3,5,16),people=[])
    table=s.manifest
    table['before']=meta
    data=np.concatenate([part.reshape(-1) for part in s.frames])
    for i,p in enumerate(table['players']):
        if p['role'].startswith('Dock_'):continue
        blocks=p['bones']
        idx=p['data'];w=len(blocks)*7
        pose=data[idx:idx+N*w].reshape(N,-1,7)
        ref=round((b if meta['once'] else (a+b)*.5)*30)
        foot=s.supports.get(i,pose[:,blocks.index('ground')])[ref]
        xyz=foot[:3].astype('d');xyz[2]=round(xyz[2]-.28)
        yaw=float(Rotation.from_quat(foot[3:]).as_euler('ZYX',degrees=True)[0])
        if n==4:xyz=np.array([109.,149.,210.]);yaw=0.
        if n in PREP:
            xyz=np.array(PREP[n][:3],'d')-s.base
            yaw=float(PREP[n][3])
        position=s.base+xyz
        assert abs(position[2]-TALK[n][2])<125,(s.key,p['role'],position)
        to=np.array(TALK[n][:2])-position[:2]
        face=math.degrees(math.atan2(to[1],to[0]))
        if n==24:face=77.
        if n==16:face=79.
        if n==7 and i==1:face=128.
        turn=(face-yaw+180.)%360-180.
        # First release the work position, then turn in two planted movements
        # and look up to the person addressing the employee.
        amount=ease(.32,1.23)
        rot=yaw+turn*(.85*amount+.15*ease(.41,.94))
        angle=math.radians(yaw)
        back=(16. if n in PREP else STEP[n])*ease(.21,1.33)
        base=xyz+V(-math.cos(angle)*back,-math.sin(angle)*back,-1.15*bell(.42,.58,.72,.86))
        look=face-rot
        nod=5.17*bump(2.15,.174)+4.1*bump(2.62,.164)+6.24*bump(5.4,.21)+2.3*sin(2.32*T)
        response=Human(p['role'],base,rot,lean=2.75+1.22*sin(1.61*T),low=.57+.32*sin(1.28*T),
                       turn=np.clip((look+180.)%360-180.,-48.,48.)*ease(.22,.72)+3.8*sin(1.124*T),
                       tilt=1.9+nod,twist=3.17*sin(T*1.13),sway=.561*sin(T*1.9),toe=3.)
        gesture=bell(2.31,2.94,3.44,4.26)+bell(6.02,6.72,7.11,7.76)
        if n not in (6,16,24):
            response.hand(1,base+apply(response.rot,V(28.,29.,118.+4.7*sin(T*6.))),.76*gesture,'greeting',
                          aim=apply(response.rot,[.91,.18,.37]))
        response.finish()
        for k,start in [(1 if turn>0 else -1,.21),(-1 if turn>0 else 1,.76)]:
            u=ease(start,start+.57)
            lift=5.1*sin(math.pi*u)
            for key in ['boot'+side(k),'shade'+side(k)]:
                if key not in response.ch:continue
                pos,rot0=response.ch[key]
                endpos=pos[48]
                startpos=pos[0]
                pos=mix(np.broadcast_to(startpos,pos.shape),endpos,u)
                r0=ang(yaw+k*5.6+turn*u,7.1*sin(math.pi*u))
                if key.startswith('boot'):pos=pos+V(0,0,lift)
                response.ch[key]=pos,r0
            knee,shin=response.ch['shin'+side(k)]
            ankle=response.ch['boot'+side(k)][0]
            hip=response.ch['thigh'+side(k)][0]
            mid,_,_=solve(hip,ankle,response.fwd,(Zhip-Zknee)*response.h,(Zknee-Zank)*response.h)
            response.ch['thigh'+side(k)]=hip,plane(hip-mid,response.right)
            response.ch['shin'+side(k)]=mid,plane(mid-ankle,response.right)
        bones,buf=response.export()
        assert bones==blocks
        p['reply']=s.bytes(buf)
        info=dict(actor=i,foot=position.round(1).tolist(),face=round(face,3),yaw=round(yaw,2),role=p['role'])
        meta['people'].append(info)
        if meta['once']:carry(s,n,p,i,xyz,meta,blocks)
        elif n==4:inspect_opening(s,p,i,xyz,blocks)
        elif n in PREP:prepare(s,n,p,i,xyz,yaw,blocks)
        retire,heading=arrival(p,blocks,s,n,i)
        info.update(safeFace=round(heading,2))
        bind_items(s,n,i,p,table,meta,response,retire)
    preview(meta,n)
    # Restore the equipment state of the task after the animation withdraws.
    assert len(meta['people'])==1+(n==7)
