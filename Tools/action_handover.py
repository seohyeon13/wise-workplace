"""S12. Handover of the coiled lead, fitting by the technician and a joint check."""
from field_tasks import *
from action_stage import *

ORIGIN=np.array([-11046.,-10289.,0.])

def fit_line(q,k):
    shot=relative(ORIGIN)
    duration=6.21
    swap=2.71
    install=ease(3.38,4.26)
    snug=ease(4.39,5.09)
    op=q.items[k]
    op.update(transfer=swap/duration,switchAt=5.03/duration)
    q.stage(k,duration,
        (0.,'교체할 전선을 전기 담당자에게 건넵니다.',shot((38.,369.,159.),(116.,286.,118.),74.)),
        (1.11,'담당자가 양손으로 전선을 받습니다.',shot((68.,349.,155.),(115.,281.,112.),60.)),
        (swap,'전선 교체 후 담당자가 외함 연결부를 고정합니다.',shot((166.,293.,68.),(135.,216.,84.),51.)),
        (5.33,'외함 연결부와 전선관이 고정됐는지 함께 확인합니다.',shot((235.,375.,199.),(169.,203.,101.),69.)))
    # The point of contact is at the two bands binding the coil. The
    # technician takes the top turns before the lower grips open.
    give=ease(.15,1.267)
    leave=ease(1.81,2.35)
    shift=ease(2.26,2.87)
    bag=ORIGIN+V(133.-15.*give-7.*leave+2.*shift,301.-16.7*give-2.*leave-8.*shift,
             68.+24.*give-4.*leave-6.*shift)
    rot=ang(-52.-6.*give+12.*shift,3.61-3.61*give,2.1*sin(T*3.1))
    joint=ORIGIN+V(135.,213.,72.+12.6*install)
    lower=bell(2.16,3.34,5.21,6.52)
    start=bell(.53,1.337,2.63,3.16)
    gl=mix(bag+V(0.,0.,16.),joint,ease(2.14,2.94))
    op1=actor(op,lean=7.+5.*give-6.*leave,twist=4.-3.*give+17.*leave,
              low=4.+1.6*sin(T*1.6),gaze=gl)
    tech=Human(specialist(q.n),ORIGIN+[86.,258.,0.],-4.,lean=6.+3.5*start+19.*lower,
          twist=24.*start-24.*lower,low=3.+26.*lower,gaze=gl,width=11.)
    for s in (-1.,1.):
        a=bag+apply(rot,V(s*13.57,4.71,13.92))
        b=bag+apply(rot,V(-s*9.83,-3.12,25.07))
        # Only the technician touches the hardware. The inspector releases
        # after the second hand has closed on the opposite side of the coil.
        grasp(op1,s,a,1.-ease(1.57+.094*s,2.31+.061*s),'driver',arc=4.8)
        if s>0:
            angle=(126.-61.*snug)*np.pi/180.
            back=joint+V(7.18*cos(angle),7.18*sin(angle),1.4)
        else:
            back=ORIGIN+V(121.,220.6,104.)
        steer=ease(2.24,3.32)
        touch=mix(b,back,steer)+V(-6.,5.,9.3)*col(4.*steer*(1.-steer))
        amount=bell(.51+.121*s,1.29+.154*s,5.11+.092*s,5.94+.08*s)
        grasp(tech,s,touch,amount,'driver' if s==1 else 'steady',arc=7.)
    # At the edit the camera cuts from the handover to the same cabinet,
    # after the specialist has routed the replacement. Only one run exists.
    move_existing(q,k,'S12 · split lead',end=swap)
    move_existing(q,k,'S12 · replaced cable',start=swap)
    with rig(q,k,'cable boot',joint,rz(-61.*snug),start=swap):
        Z('iron',0.,0.,0.,18.,4.75,22)
        Z('wire',0.,0.,-8.89,7.,4.1,19)
        Z('rail',0.,0.,1.3,7.7,6.34,20)
        Z('nickel',0.,0.,6.11,2.2,5.48,20)
        Z('iron',0.,0.,8.42,3.63,5.19,20)
        for a in range(16):
            with local((0.,0.,0.),22.5*a):
                B('slat',6.31,0.,1.4,.8,1.2,7.11,.22)
        B('saffron',0.,6.7,1.4,1.16,.68,6.94,.16)
        for z in (-12.23,-10.61,-8.94,-7.34,-5.73):Z('rubber',0.,0.,z,1.05,4.51,20)
    deliver(q,k,op1,held(bag,rot),tech)

def enclosure():
    with local(ORIGIN):
        for t in (-1,1):
            Z('nickel',330.+t*18.,76.,94.,46.,2.4,15)
            for row in (-1.,1.):
                Y('zinc',330.+t*21.,73.74,96.+22.*row,2.6,1.28,6)
            B('rail',330.+t*12.,75.,96.,7.,3.84,17.,.8)
            for j in range(4):
                B('wire',330.+t*12.,77.,91.+3.2*j,3.57,.6,.77)
            for height in (-1.,1.):
                fromY=96.+22.*height
                B('darkSteel',330.,75.,fromY,28.,6.,8.16,.78)
                for j in range(9):
                    B('rubber',317.98+j*3.,78.41,fromY,.84,1.28,6.41,.36)
        B('steel',330.,74.,96.,29.,3.12,6.7,.29)
        B('nickel',330.,75.,99.,29.,1.,.64)
        B('nickel',330.,75.,93.,29.,1.,.64)
        B('iron',330.,70.,131.,34.,6.,9.,1.)
        poster('누전차단기',330.,77.,130.,47.,11.,90.,'navy',t=2.4)
        for v in (-1.,1.):
            for j,colr in enumerate(('wire','skyblue')):
                xx=327.+j*6.
                Z(colr,xx,77.,96.+11.54*v,10.55,.95,11)
                Z('rail',xx,77.,96.+8.71*v,2.93,1.13,13)
def take_parts(q,k):
    op=q.items[k]
    coil=op['item']=='cable'
    origin=np.array(op['base'])
    shot=relative(origin)
    q.stage(k,2.78,
        (0.,'전선 묶음의 양쪽을 잡습니다.' if coil else '부품의 양쪽을 잡습니다.',
         shot((73.,77.,46.),(0.,2.,19. if coil else 10.),47. if coil else 42.)),
        (1.23,'운반할 수 있게 몸 쪽으로 당깁니다.',
         shot((79.,20.,66.),(-5.,25.,23.),57.)))
    lift=ease(1.07,2.36)
    pull=ease(1.29,2.46)
    up=bell(.94,1.51,1.56,2.47)
    rise=(9. if coil else 6.)*up
    loc=origin+V(-12.6*pull,27.*pull,rise+(2. if coil else 11.)*lift)
    orient=ang(-6.1*pull,1.56*pull,2.4*lift)
    focus=loc+V(0.,0.,17. if coil else 8.)
    reach=bell(.06,.961,1.29,2.33)
    w=actor(op,lean=8.+21.*reach,low=3.4+6.13*reach,twist=(16.-4.*pull)*reach,gaze=focus)
    for s in (-1,1):
        pt=(s*14.81,2.83,15.42) if coil else (s*6.01,2.,7.81)
        grasp(w,s,loc+apply(orient,pt),ease(.21+.037*s,1.+.033*s),
              'driver' if coil else 'steady',normal=(s,.04,-.1),arc=6.)
    deliver(q,k,w,held(loc,orient))

def fit_module(q,k):
    op=q.items[k]
    shot=relative(ORIGIN)
    op.update(switchAt=4.12/5.92)
    q.stage(k,5.92,
      (0.,'전기 담당자에게 보호기기를 건넵니다.',shot((347.,237.,155.),(340.,135.,117.),68.)),
      (1.818,'담당자가 외함 안의 장착 위치에 맞춥니다.',shot((346.,170.,129.),(337.,109.,111.),60.)),
      (3.07,'담당자가 기기를 고정하고 체결 상태를 점검합니다.',shot((306.,158.,103.),(332.,85.,97.),45.)),
      (4.86,'외함 접지 연결부와 확인 표지를 점검합니다.',shot((-438.,344.,174.),(-426.,181.,112.),63.)))
    ret=ease(.14,1.17)
    bring=ease(1.808,2.92)
    seat=ease(3.11,3.97)
    look=bell(1.76,2.78,4.77,5.88)
    carried=ORIGIN+V(327.+19.*ret,144.-13.*ret,86.+19.*ret)
    dest=np.array(op['base'])
    obj=mix(carried,dest+V(2.31*(1.-seat),19.*(1.-seat),3.36*(1.-seat)),bring)
    turn=ang(-34.*(1.-bring),4.*(1.-bring),8.*bring*(1.-seat))
    gaze=obj+V(0.,0.,9.)
    w=actor(op,lean=8.+6.4*ret-6.*look,low=5.,gaze=gaze,twist=7.19-19.*look)
    tech=Human(specialist(q.n),ORIGIN+[384.,121.,0.],-159.,lean=7.+14.*look,
               low=4.+9.*look,twist=18.*look-8.,gaze=gaze)
    grasp(w,1,obj+apply(turn,(-5.,3.,5.)),1.-ease(1.416,1.939),'driver',arc=4.)
    w.hand(-1,obj+apply(turn,(-5.43,-2.,1.)),.426*(1.-ease(.456,1.18)),'steady')
    # The same protective unit is handed over, snapped into its seat, and
    # retained in the scene and on checkpoint reload. No permanent duplicate.
    grasp(tech,-1,obj+apply(turn,(8.57,7.71,8.39)),bell(.47,1.242,4.06,4.867),'steady',arc=6.,normal=(.97,.29,.13))
    grasp(tech,1,obj+apply(turn,(.24,4.181,14.91)),bell(1.48,2.87,4.197,5.14),'steady',
          normal=(.11,.04,1.),arc=9.7)
    move_existing(q,k,'S12 · protective earth',start=4.16)
    deliver(q,k,w,held(obj,turn),tech)
