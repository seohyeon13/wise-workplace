"""Independent object lifetimes at S07 and S20. The pedal, linkage, lid
and cloth share one trajectory. Hinged doors only move on a can transfer."""
from field_tasks import *
from action_stage import *

def waste_body(q,x,y):
    with q.base('pedal bin'):
        with local((x,y,0.)):
            # Annular wall and dark inner liner, no cap across the mouth.
            ring('stemRed',(0.,0.,42.),26.32,28.,78.,2,48)
            ring('rail',(0.,0.,42.),25.72,26.46,76.5,2,48)
            Z('iron',0.,0.,4.52,6.,27.5,40)
            Z('shadow',0.,0.,7.43,.64,25.98,36)
            for z in [3.,8.5,68.,75.]:
                ring('nickel',(0.,0.,z),27.8,28.6,1.75,2,40)
            ring('red',(0.,0.,80.45),25.44,28.57,3.11,2,48)
            ring('rubber',(0.,0.,82.09),25.82,27.71,.48,2,48)
            X('iron',0.,-28.5,82.4,27.,2.14,16)
            for s in (-1,1):
                B('red',s*11.,-26.8,77.46,4.,6.,11.,.64)
                X('zinc',s*13.5,-28.5,82.4,2.7,1.5,8)
                Z('iron',s*7.,-28.9,46.,67.,1.1,12)
                for z in (17.,64.):B('red',s*7.,-28.,z,5.,5.,3.1,.55)
                B('iron',s*8.,27.,5.,2.3,12.,9.,.51)
            X('zinc',0.,30.,4.,20.,1.84,11)
            # A tangent name plate needs stand-offs. At centre the drum
            # reaches +28, so even the metal back is in front of +30.
            for s in (-1,1):
                B('slat',s*20.,25.,46.,4.,15.7,9.,.47)
            B('iron',0.,31.,46.,49.,1.91,16.,.86)
            poster('오염포 전용',0.,32.59,46.,44.,12.68,90,'ice',t=.93,offset=.16)
            for s in (-1,1):
                for t in (-1,1):Y('nickel',s*23.1,32.34,46.+t*5.9,.92,.87,8)
            hit(0.,0.,42.,56.,56.,84.,trace=2)

def lid():
    Z('signal',0.,28.5,3.37,5.84,29.13,44)
    ring('red',(0.,28.5,2.17),28.5,29.5,2.33,2,44)
    Z('stemRed',0.,28.5,6.32,.56,24.41,41)
    Z('slat',0.,28.5,.03,.72,24.97,43)
    for s in (-1,1):
        Y('signal',s*6.2,1.,1.2,12.,1.4,11)
        X('slat',s*6.2,.24,.13,6.2,2.21,13)
        Z('zinc',s*7.,28.5,7.01,.98,2.6,13)
    handrail(0.,28.5,11.72,16.)
def pedal():
    for s in (-1,1):B('slat',s*5.,6.,0.,2.5,19.,2.,.51)
    B('wire',0.,12.,1.47,22.,14.,2.22,.78)
    for i in range(6):B('rail',0.,6.8+i*2.,2.9,20.,.94,.87,.16)
    B('lemon',0.,18.7,2.21,20.,1.,1.61,.15)

def waste(q,op):
    k=op['token']
    ground=np.array([op['at'][0],op['at'][1],0.])
    shot=relative(ground)
    arm=ease(.14,.84)
    leave=ease(3.21,4.04)
    raised=arm-leave
    press=bell(.88,1.34,3.11,3.49)
    opening=bell(.91,1.48,3.33,4.13)
    p=ground+[0.,30.,4.]
    toe=V(0.,-16.*raised,raised*(10.95-3.59*press)+
          10.71*(sin(math.pi*arm)+sin(math.pi*leave)))
    # The rest pose is literally the closing pose. No secondary closed lid.
    with rig(q,k,'pedal',p,rx(-17.*press),state=family(7)):
        with local((0.,0.,0.),17.,0):pedal()
    hinge=ground+[0.,-28.5,82.4]
    with rig(q,k,'lid',hinge,rx(82.*opening),state=family(7)):lid()
    with rig(q,k,'lifting rod',ground+V(0.,-30.7,41.+4.4*opening),state=family(7)):
        Z('zinc',0.,0.,0.,67.,1.21,12)
        for z in (-33.,33.):X('slat',0.,0.,z,15.,2.23,13)
    q.stage(k,4.94,
        (0.,'오염포 전용통 앞에 섭니다.',shot((113.,144.,136.),(0.,10.,62.),55.)),
        (.46,'페달을 밟아 뚜껑을 엽니다.',shot((76.,75.,28.),(0.,43.,12.),54.)),
        (1.13,'뚜껑이 열린 뒤 천을 입구 위에 놓습니다.',shot((88.,58.,146.),(0.,10.,96.),58.)),
        (2.04,'손을 펴서 천을 통 안으로 떨어뜨립니다.',shot((43.,28.,187.),(0.,2.,79.),55.)),
        (3.17,'손을 뺀 뒤 페달에서 발을 뗍니다.',shot((113.,64.,132.),(0.,4.,72.),60.)),
        (4.17,'뚜껑이 완전히 닫혔는지 확인합니다.',shot((58.,117.,86.),(0.,22.,47.),52.)))
    op.update(keep=True,switchAt=4.13/4.94)
    op.pop('transfer',None)
    op['base']=show(ground+[-2.,-1.65,9.32])
    rest=np.array(op['base'])
    feed=ease(1.29,2.29)
    center=rest+V(27.*(1.-feed),48.*(1.-feed),91.+4.*(1.-feed)+13.*sin(math.pi*feed))
    fall=ramp(2.37,2.37+math.sqrt(91./490.))
    lift=91.*(1.-fall**2)+1.22*bell(2.81,2.89,2.9,3.02)
    loc=center+V(0.,0.,lift-91.)
    angle=rz(17.*(1.-feed)-17.*sin(math.pi*fall))@rx(-21.*(1.-feed)+29.*sin(math.pi*fall))
    release=ease(2.34,2.82)
    interest=bell(1.1,2.19,2.46,3.28)
    gaze=mix(ground+V(0.,43.,19.),center,ease(.3,1.36))
    w=actor(op,lean=5.+26.*interest,low=5.*interest+3.*raised,
            twist=-7.*interest,roll=-3.*raised,sway=-4.*raised,width=13.,toe=5.,
            gaze=gaze,sole_shift={1:toe})
    for s in (-1,1):
        grip=center+apply(rz(17.*(1.-feed))@rx(-21.*(1.-feed)),[s*9.+2.,5.,3.3])
        grip+=V(9.*s*release,10.*release,9.*sin(math.pi*release))
        weight=(1.-release) if s>0 else bell(1.36,2.15,2.34,2.81)
        grasp(w,s,grip,weight,'steady',arc=6.1)
    assert opening[fall.argmax()]>.999 and np.max(loc[opening<.99,2][T[opening<.99]>3.2])<10.
    deliver(q,k,w,held(loc,angle))

def cabinet(q,x,y):
    pivot=np.array([x,y+44.,0.])
    for s in (-1,1):
        for leaf in (0,1):
            home=pivot+[s*(79.-39.*leaf),0.,0.]
            with q.base('yellow door %d %d'%(s,leaf),home):
                with local(home):
                    mid=-s*19.5
                    B('saffron',mid,0,72.,38.63,4.32,127.,1.)
                    B('amber',mid,2.01,72.,33.75,2.31,116.,1.)
                    for h in (20.,64.,119.):Z('nickel',0,.39,h,12.,1.46,13)
                    B('iron',mid,-2.,72.,4.,2.,96.,.36)
                    for j in range(5):
                        h=19.+j*3.19
                        B('iron',mid,3.13,h,26.,.53,1.67,.14)
                        B('saffron',mid,3.8,h+.53,26.,1.72,.63,.17)
                    for a in (-1,1):
                        for t in (11.,132.):Y('zinc',mid+a*15.,3.,t,1.1,.94,9)
                    if not leaf:
                        poster('인화물',mid,3.64,96.,29.,12.,90,'red',t=.74)
                        B('rail',mid,3.43,111.,24.,11.,7.,.37)
                        B('paper',mid,9.22,111.,22.,.64,5.,.31)
                    else:
                        B('rail',-s*29.4,3.12,82.,9.7,1.56,31.,.67)
                        for z in (71.,93.):Y('zinc',-s*29.4,6.,z,8.,2.1,14)
                        Z('wire',-s*29.4,10.,82.,26.,1.75,14)
                        Y('nickel',-s*29.4,6.,63.,4.,2.76,14)
                        B('wire',-s*29.4,8.17,63.,.87,.31,2.32)
        B('darkSteel',x+78.*s,y+46.,74.,4.,6.,128.,.35)
    B('rail',x,y+44.,54.21,155.,4.,5.65,.63)
    for s in (-1,1):
        B('shadow',x+s*29.,y+22.,55.61,28.,31.,.36,.17)
        for h in [-1,1]:B('lemon',x+s*29.+h*14.,y+22.,55.82,2.,34.,.41)

def close_up(q,op):
    # Each can has its own shelf. Both bifold panels can open independently,
    # whichever order is chosen and even after loading a partial checkpoint.
    k=op['token']
    s=-1 if op['source']==0 else 1
    pivot=np.array(op['base'])-[29.*s,25.,55.7]
    shot=relative(pivot)
    opened=bell(.78,1.94,5.11,6.43)
    r=rz(-s*82.*opened)
    rr=rz(s*82.*opened)
    anchor=frames(pivot+[79.*s,44.,0.])
    knuckle=anchor+apply(r,[-39.*s,0.,0.])
    grip=knuckle+apply(rr,[-29.4*s,10.,82.])
    for j,axes in enumerate(((anchor,r),(knuckle,rr))):
        joins(q,k,q.code+' : yellow door %d %d'%(s,j),*axes)
    up=ease(1.62,2.49)
    insert=ease(2.34,3.61)
    down=ease(3.54,3.99)
    base=np.array(op['base'])
    loc=base+V(-41.*s*(1.-up),42.*(1.-insert),10.62*(1.-down)+2.*sin(math.pi*insert))
    lean=bell(1.77,3.19,4.06,4.82)
    engage=bell(.1,.69,1.98,2.72)+bell(4.23,5.07,6.56,7.24)
    focus=mix(grip,loc+V(0.,0.,36.),bell(1.24,2.33,4.38,5.15))
    w=actor(op,lean=8.+34.*lean+13.*engage,low=5.+13.5*lean+4.*engage,
            twist=s*(12.8*lean-3.81*engage),gaze=focus,width=13.6)
    grasp(w,-s,loc+V(0.,-4.,37.),1.-ease(4.06,4.84),'driver',arc=5.,normal=(0.,-.21,1.),aim=(0.,-.9,-.436))
    # Fold the elbow back toward the operator as the two panels meet.
    # Both sleeves have to clear the inner leaf on its full closing arc.
    grasp(w,s,grip,engage,'driver',arc=5.31,normal=(s,0.,.03),elbow=(.42*s,.98,-1.24))
    q.stage(k,7.54,
        (.0,'남은 보관 자리를 확인합니다.',shot((-s*153.,141.,133.),(s*8.,57.,84.),55.)),
        (.66,'한 손으로 보관대 문을 엽니다.',shot((-s*38.,86.,147.),(s*29.,59.,83.),62.)),
        (1.98,'통을 문턱보다 높이 듭니다.',shot((-s*91.,72.,123.),(s*17.,65.,90.),48.)),
        (2.94,'선반 안쪽에 밀어 넣고 바닥에 내려놓습니다.',shot((s*56.,77.,100.),(s*29.,31.,77.),67.)),
        (4.41,'손을 뺀 뒤 손잡이로 문을 닫습니다.',shot((-s*94.,108.,139.),(s*29.,56.,78.),51.)),
        (6.6,'문이 닫힌 상태를 확인합니다.',shot((-s*83.,174.,126.),(0.,43.,92.),56.)))
    op.update(switchAt=6.4/7.54,keep=True)
    deliver(q,k,w,held(loc))

def take_can(q,op):
    k=op['token']
    loc=np.array(op['base'])
    shot=relative(loc)
    ground=loc[2]<20.
    duration=3.41 if ground else 2.66
    take=1.51 if ground else .96
    anchor=np.array(op['stand'])
    close=ease(take,duration-.19)
    path=mix(frames(loc),frames(anchor+([10.,-43.,60.] if ground else [24.,-32.,60.])),close)
    path[:,2]+=sin(math.pi*close)*(11. if ground else 18.)
    if ground:path[:,1]-=5.62*sin(math.pi*close)
    reach=bell(.04,take-.18,take+.13,duration-.31)
    w=actor(op,lean=5.+(48. if ground else 20.)*reach,
        low=(44. if ground else 2.)*reach,gaze=path+V(0.,0.,37.),twist=3.1*reach,
        width=18.2 if ground else 12.,toe=1.6 if ground else 5.,knee_splay=.09+(.59 if ground else 0.)*reach)
    grasp(w,1,path+V(0.,-4.,37.),ease(.16,take-.06),'driver',arc=6.1)
    catch=bell(.31,take,1.78 if ground else 1.23,duration-.23)
    grasp(w,-1,path+V(-11.4,7.,22.),catch,'steady',arc=4.4)
    if ground:
        q.stage(k,duration,
            (0.,'통의 손잡이와 마개를 살핍니다.',shot((-108.,-38.,126.),(0.,19.,58.),61.)),
            (take-.39,'손잡이를 잡고 옆면을 받칩니다.',shot((-51.,-56.,72.),(0.,2.,33.),55.)),
            (2.23,'통을 몸 쪽으로 천천히 들어 올립니다.',shot((-85.,-38.,126.),(6.,17.,68.),61.)))
    else:
        q.stage(k,duration,
            (0.,'통의 손잡이와 마개를 살핍니다.',shot((117.,71.,71.),(0.,11.,34.),55.)),
            (take-.31,'손잡이를 잡고 옆면을 받쳐 듭니다.',shot((-76.,18.,71.),(-1.,8.,41.),56.)))
    deliver(q,k,w,held(path))

def put_away(q):
    for op in q.items:
        if op['style']=='waste':waste(q,op)
        if op['item']=='can':
            (take_can if op['take'] else close_up)(q,op)
