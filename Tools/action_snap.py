"""Webbing, steel hook and independent spring latch at S04 and S16.
Hook plane YZ. Fixed anchor plane XZ. Upper arc enters through the eye."""
from field_tasks import *
from action_stage import *

PIVOT=np.array([0.,-4.15,18.74])
def steel():
    # Keep the seam on the outer, visible surface of the webbing.
    for i in [-1,1]:
        with local((4.83*i,1.48,6.),5.*i,1):
            ring('apricot',(0.,0.,0.),2.2,5.4,4.77,1,22)
            for j in range(3):
                ring('signal' if j==1 else 'amber',(0.,2.42,0.),2.5+j,2.89+j,.26,1,19)
            B('wire',i*1.4,1.94,.82,2.63,6.,10.7,.33)
            B('zinc',i*1.4,5.,.82,3.53,.61,3.67,.27)
            for z in (-.05,1.48):B('shadow',i*1.4,5.34,z,1.74,.13,.77)
            tube('apricot',(-i*1.67,.1,3.2),(-i*5.,.3,7.54),1.32,11)
    B('apricot',0.,2.72,6.,5.23,7.4,9.,.6)
    B('pvcWhite',0.,6.56,6.,3.39,.41,6.46,.16)
    for i in range(5):B('wire',0.,6.79,3.88+.62*i,2.36,.12,.27)
    B('wire',0.,6.75,8.,2.5,.22,1.33)
    ring('iron',(0.,.94,14.53),1.57,2.86,2.14,0,18)
    X('zinc',0.,.17,12.31,4.24,1.1,12)
    cord('zinc',[(0.,.4,15.72),(0.,4.,18.71),(0.,4.94,22.97),(0.,5.26,27.6),
        (0.,4.83,29.29),(0.,3.53,30.63),(0.,1.92,31.48),(0.,0.,31.68),(0.,-1.67,31.48),
        (0.,-3.62,30.26),(0.,-4.83,28.64),(0.,-4.53,26.68)],1.43,14)
    cord('iron',[(0.,.4,15.72),(0.,-3.84,17.57),(0.,-4.33,19.22)],1.51,13)
    Z('ocean',0.,4.56,22.08,6.5,1.83,14)
    for z in [19.2,20.,24.,25.]:Z('wire',0.,4.56,z,.48,1.91,13)
    X('iron',0.,-4.16,18.74,3.82,1.,14)
    for s in [-1,1]:X('nickel',s*1.92,-4.16,18.74,.31,.63,12)
def tongue():
    for s in [-1,1]:B('slat',s*1.24,.21,1.9,.47,2.1,5.6,.23)
    Z('saffron',0.,-.23,4.17,8.2,1.01,11)
    Z('nickel',0.,-.23,7.13,2.41,1.13,13)
    for z in [2.82,3.63,4.44]:Z('stemRed',0.,-.23,z,.29,1.09,11)
def snap():
    steel()
    with local(PIVOT):tongue()
def clip(q,k):
    op=q.items[k]
    at=np.array(op['base'])
    close=relative(at)
    stand=np.array(op['stand'])
    if op['take']:
        q.stage(k,2.84,(0.,'안전대 걸쇠와 연결 끈을 살펴봅니다.',close((88.,111.,77.),(0.,4.,22.),57.)),
                (1.14,'한 손은 걸쇠를 잡고 다른 손으로 끈을 받칩니다.',close((75.,39.,110.),(0.,26.,19.),51.)))
        target=stand+[10.,-33.,92.]
        u=ease(.97,2.54)
        loc=mix(frames(at),frames(target),u)+V(0.,0.,14.*sin(math.pi*u))
        hold=ease(.06,.91)
        help=ease(.26,.94)
        lean=bell(.05,.73,1.09,2.35)
    else:
        length=4.79
        op.update(transfer=0.,switchAt=2.64/length,keep=False)
        q.stage(k,length,
          (0.,'고리를 잡고 부착 지점에 맞춥니다.',close((109.,85.,85.),(0.,2.,28.),55.)),
          (.76,'걸쇠를 누르고 고리 안으로 넣습니다.',close((37.,19.,39.),(0.,1.,29.),45.)),
          (2.23,'걸쇠가 닫히면 끈을 당겨 빠지지 않는지 봅니다.',close((38.,16.,31.),(0.,0.,24.),46.)),
          (3.56,'걸쇠와 부착 지점의 연결을 확인합니다.',close((55.,68.,47.),(0.,0.,20.),46.)))
        # Raise the tip through the eye. Let the lower rim sit in the bowl.
        ahead=ease(.12,1.09)
        feed=ease(1.04,1.99)
        drop=ease(1.97,2.42)
        u=bell(.62,1.04,2.25,2.64)
        check=bell(2.83,3.14,3.23,3.58)
        lift=at[2]-stand[2]-84.
        loc=at+V(1.82*(1.-ahead),7.8*(1.-feed)+17.*(1.-ahead)+.38*check,
                 -lift*(1.-ahead)+6.*(ahead-drop)-.43*check)
        hold=1.-ease(3.54,4.22)
        help=bell(.06,.65,3.4,4.08)
        lean=bell(.15,1.3,3.61,4.32)
        with rig(q,k,'hook body',loc):steel()
        with rig(q,k,'spring gate',loc+PIVOT,rx(-47.*u)):tongue()
    face=loc+V(0.,0.,27.)
    w=actor(op,lean=6.+(26. if op['take'] else 22.)*lean,low=lean*(13. if op['take'] else 4.),twist=2.*lean,gaze=face)
    grasp(w,1,loc+V(.31,4.8,21.47),hold,'driver',arc=5.9)
    left=loc+V(-6.,3.,7.)
    if not op['take']:
        # The thumb accompanies the gate. The hand then returns to the strap.
        press=loc+PIVOT+apply(rx(-47.*u),[-2.07,-.69,2.84])
        left=mix(left,press,bell(.0,.61,.84,1.44))
    grasp(w,-1,left,help,'driver',arc=4.3)
    deliver(q,k,w,held(loc))
