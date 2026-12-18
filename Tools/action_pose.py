"""Animate the real floor operator. The survey position in each job is a
hand contact in world centimetres, shared by the hit target and the tool.
The inspector's skeleton has the same 48 moving bones as the crew, with
four additional locomotion-only guides and the operator's own bind scale."""
from film_pose import *
from field_items import SPEC
SCALE['Operator']=1.
def show(v):
    return np.asarray(v,dtype=float).round(3).tolist()
def rot2(a):
    r=np.radians(a)
    return np.array([[np.cos(r),-np.sin(r),0.],[np.sin(r),np.cos(r),0.],[0,0,1.]])
def mount(k):
    return {'trestle':(34.,20.,18.),'can':(0.,-4.,37.),'stage':(0.,47.5,92.),'dust':(0.,25.,91.),'lock':(0.,0,5.4),
            'tag':(0,1.,11.),'line':(0.,4.8,21.47),'guard':(0,8.5,25.),'shield':(0,7.5,27.),'cover':(32.,6.5,16.),
            'roof':(32.,6.5,16.),'deck':(32.,6.5,16.)}.get(k,(0.,0.,SPEC[k][1]))
def path(op):
    # Frame zero is a relaxed stance or the item coming up from the belt.
    what=op.get('item')
    kind=op['style']
    grab=op['take']
    gear=SPEC.get(what,('',0,0,0,0))
    span=gear[4] if what else 0.
    two=span>0.
    heavy=what in ('stage','dust','fence','fan','trestle','cloth')
    top=op['at'][2]-op['stand'][2]
    low=top<78.
    height=op['stand'][2]
    stand=np.asarray(op['stand'],'d')
    yaw=float(op['yaw'])
    yawMat=rot2(yaw)
    rot=rz(yaw)
    target=yawMat.T@(np.array(op['at'])-stand)
    x,y,h=target
    turn_yaw=float(op.get('orientation',yaw+90))-yaw
    u=rot2(turn_yaw)
    r=u[:,0]
    # Gradual wrist closure before the load leaves its support.
    # An assisting operator may need to finish a movement first.
    # Retain independent balance and breathing during that interval.
    from film_pose import ease as blend
    lead=op.get('leadIn',0.)
    t=T-lead
    def ease(a,b):return blend(a,b,t)
    def bell(a,b,c,d):return ease(a,b)*(1.-ease(c,d))
    approach=ease(.16,.94)
    contact=ease(.18,.88)
    applypart=ease(1.06,1.88)
    release=ease(2.16,2.81)
    if grab:
        contact=ease(.07,.89)
        approach=ease(.1,.81)
        release=ease(1.15,2.16)
    span_end=2.33 if grab else 3.12
    if kind in ('curtain','gate','line','barrier','fold','brace','deck','exchange','frame'):
        release=ease(2.46,3.16);span_end=3.38
    if kind=='line':release=ease(1.76,2.47)
    if kind in ('verify','measure','log','status','clear','inspect','read'):
        release=ease(2.72,3.36);span_end=3.58
    if kind=='log':
        release=ease(4.24,4.92)
        contact=ease(.09,.71)
        approach=ease(.06,.69)
    focus=approach*(1.-release)
    carry=frames(what!='' and what is not None)
    proc=applypart
    hand=V(x,y,h)
    attitude=rz(turn_yaw)
    # The palm stays at the handle. Shape motion is resolved from this same
    # contact rather than tweening the hand and object on separate clocks.
    hold=V(33. if two else 22.,0 if two else 31.,109. if two else 98.)
    if what in ('can','mitt'):hold=V(25.,31.,94.)
    if heavy:hold=V(32.,0.,h)
    if what=='fan':hold=V(52.,0.,86.)
    if low and what in ('marker','mop'):hold=V(41.,15.,92.)
    weight=contact*(1.-release)
    if grab:
        u0=ease(.98,2.18)
        hand=mix(hand,hold,u0)
        if not heavy:hand[:,2]+=sin(math.pi*u0)*(7. if low else 12.)
        else:hand[:,0]-=1.62*sin(math.pi*u0)
        weight=contact
        attitude=rz(turn_yaw+(-4. if two else 14.)*u0)@rx(0. if two else 4.*u0)
    elif what:
        u0=ease(.07,1.03)
        hand=mix(hold,hand,u0)
        if not heavy:hand[:,2]+=sin(math.pi*u0)*(11.4 if h>92 else 7.6)
        weight=1.-release
        attitude=rz(turn_yaw+(4. if two else 12.)*(1.-u0))@rx(0. if two else 3.*(1.-u0))
    if not grab:
        if kind in ('press','switch'):
            hand[:,0]+=2.4*bell(.89,1.12,1.51,1.78)
        if kind=='lever':
            theta=ease(1.,1.68)*math.pi/2.
            hand[:,1]+=7.*cos(theta)
            hand[:,2]+=7.*sin(theta)
        if kind=='isolate':
            # The rotary wing is 6.9 cm proud of its panel. Pronate
            # the wrist about the same pivot and axis as the actual dial.
            dial=ramp(1.,1.64)*90.
            hand[:,0]+=1.69
            dialframe=rx(dial)@rz(47.)
        if kind=='turn':
            ph=applypart*2.33
            hand+=V(0,10.*sin(ph),10.*cos(ph))
        if kind=='lock':
            # The cuff seats upwards against the held hoop. The fingers
            # steady the eyelet while the body takes the last 3.26 cm.
            ratio=op.get('fitScale',1.)
            hand[:,2]-=3.26*ratio*bell(.44,.98,1.23,1.61)
            hand[:,0]-=4.75*bell(.48,.82,1.09,1.23)
        if kind in ('snap','harness','secure'):
            hand[:,2]+=2.9*bell(.46,1.05,1.35,1.72)
            hand[:,0]-=3.8*bell(.58,.81,1.07,1.21)
        if kind in ('bolt','fix','guard','pin','repair','fit','strap','tool'):
            hand[:,0]-=3.4*bell(.42,.87,1.02,1.28)
        if kind in ('store','waste','offer','plug','return'):
            hand[:,2]+=4.*bell(.72,1.04,1.26,1.62)
            hand[:,0]-=8.*bell(.48,.91,1.04,1.55)
        if kind=='measure' and what=='gauge':
            # Keep the body flush to the test socket until the reading is seen.
            delta=ease(3.13,3.89)
            hand[:,0]-=delta*5.28
            hand[:,2]+=delta*3.04
            weight=1.-ease(4.57,5.46)
            attitude=rz(turn_yaw+11.*delta)
        elif kind in ('measure','verify','read','inspect'):
            hand[:,0]-=4.*bell(.43,.87,1.25,1.56)
            hand[:,2]+=3.2*bell(.32,.84,1.23,1.63)
            attitude=attitude@rx(14.*bell(.1,.51,1.16,1.58))
        if kind=='line':
            hand[:,0]-=8.55*bell(.31,.83,1.11,1.49)-1.10*ease(1.13,1.55)
            hand[:,2]+=7.21*bell(.63,1.02,1.34,1.57)
        if kind=='clean':
            sweep=bell(.93,1.13,2.01,2.39)
            hand[:,1]+=sweep*(23.*sin((T-1.)*(8.9))-11.)
            hand[:,0]+=sweep*3.5*cos(7.*T)
        if kind in ('sling','cable','valve'):
            hand[:,2]+=bell(.72,1.04,1.2,1.53)*6.
            hand[:,1]-=3.22*sin(applypart*math.pi)
        if kind in ('curtain','gate','barrier','fold','deck','brace','frame'):
            hand[:,0]-=8.1*bell(.6,1.01,1.23,1.71)
            hand[:,2]+=4.2*bell(.8,1.16,1.42,1.73)
        if kind=='log':
            from action_paper import target
            hand,ink_yaw,on_paper=target(x,y,h,op['pageWidth'])
            attitude=steer(rz(-yaw),writing_frame(ink_yaw)[2],bell(.71,.97,3.94,4.23))
        if kind=='signal':
            hand[:,1]+=10.*sin(6.*T)
            hand[:,2]+=8.*sin(4.*T)
    if what in ('cloth','fence'):
        # Roll the loaded frame on its casters. Keep the axle level
        # while the operator seats the wheels and locks the two grips.
        hand[:,2]=h
        attitude=rz(turn_yaw)
        if not grab:hand[:,0]=33.+(x-33.)*ease(.095,1.52)
    # Approach the point with the chest before extending an elbow.
    avail=43.+24.*low
    crouch=float(np.clip((91.-h)*.72,0.,64.))
    tilt=float(np.clip((111.-h)*.49+5.+(x-48.)*.52,1.,57.))
    if x>73.:tilt=min(55.,tilt+min(28.,(x-73.)*1.24))
    lean=2.25+focus*tilt
    # Lower the eyes in advance of a low reach, keep the feet on the same deck.
    look=V(x,y,h+3.)
    gaze=mix(V(133.,6.,136.),look,bell(.0,.55,2.29,3.38))
    if kind=='log':
        gaze=mix(V(133.,6.,136.),hand,bell(.0,.51,4.21,4.94))
    if op.get('watch'):
        see=yawMat.T@(np.array(op['watch'])-stand)
        gaze=mix(frames(see),gaze,blend(lead-.15,lead+.37))
    twist=focus*np.clip((y-15.)*.29,-8.,8.)
    if kind in ('clean','line'):twist+=.39*focus*(hand[:,1]-y)
    if two:twist*=.14
    sway=focus*np.clip(y*.117,-3.,4.)
    around=low and what in ('mop','marker','tape','fan')
    w=Human('Operator',(0.,0.,0.),0.,lean=lean,low=focus*crouch,twist=twist,
            sway=sway,width=17.4 if around else 13. if low else 11.2,
            toe=1.7 if around else 4.3,knee_splay=.09+.54*focus if around else .09,gaze=gaze)
    active=weight
    palm='driver' if what else 'buttons' if kind in ('press','switch','inspect') else 'greeting' if kind=='signal' else 'steady' if kind in ('read','status','verify') else 'driver'
    if what in ('tag','fall','danger','permit','check','mop','rag'):palm='steady'
    def aim_for(s):
        if what in ('can','mitt','lock','marker','rag','tape','mop'):return None
        if kind in ('tag','read','status','verify','guard','attach','fix','fit','seal','curtain','barrier'):return V(1.,-.11*s,-.28)
        return None
    hands={}
    for side0 in ([1,-1] if two else [1]):
        goal=hand+apply(attitude,[span*side0*.5,0.,0.])
        hands[side0]=goal
        if kind=='log':
            w.hand(side0,goal,active,'driver',pen=(ink_yaw,frames(1.)),arc=4.)
        elif kind=='isolate':
            w.hand(side0,goal,active,'rotary',aim=dialframe[:,:,0],
                   normal=dialframe[:,:,1],grasp=(0.,-5.95,-8.20),arc=4.7)
        else:
            w.hand(side0,goal,active,palm,aim=aim_for(side0),arc=5.7 if not two else 3.6)
    if not two:
        if not grab and kind in ('lock','harness','snap','secure','tag','hold','log','meter','bolt','pin','valve','turn','sling','clip','read','verify','strap','cable','fit','plug','exchange','store'):
            # The free hand stabilises the clasp, smooths the placard or
            # engages a retainer. It never crosses through the right wrist.
            move=bell(.69,1.27,1.85,2.34)
            px=min(57.,x-3.)
            if kind in ('lock','tag'):px=x-4.6
            other=V(px,min(-5.,y-12.),min(152.,h+7.))
            tool='steady'
            if kind in ('lock','secure','pin','snap','harness','clip'):
                other[:,1]=min(5.,y-4.2)
                other[:,2]-=3.3*ease(1.35,1.73)
                tool='buttons'
            if kind=='lock':
                other[:,1]=min(3.,y-4.6)
                other[:,2]=h+5.2-1.26*ease(1.39,1.79)
            if kind=='tag':
                other[:,2]+=5.-15.*ease(1.39,2.02)
                other[:,1]=min(3.,y-6.)
                other[:,0]+=2.26*ease(1.07,1.34)
            if kind=='log':
                other=V(x-4.3,y-15.52,h+4.07)
                w.hand(-1,other,bell(.49,1.12,3.57,4.18),tool,
                       normal=(0.,0.,-1.),aim=(.71,.43,-.29),arc=4.4)
            else:w.hand(-1,other,move,tool,arc=3.)
        elif low:
            w.hand(-1,mix(V(14.,-31.,78.),V(21.,-23.,39.),focus),.67*focus,'steady')
    w.finish()
    keys,pose=w.transform((0,0,0),rot).export()
    stop=round(op.get('seconds',span_end)*30)+1
    pose=pose[:stop]
    # The item follows the centre of the animated grips during the lift,
    # snapped to the exact surveyed contact at both ends.
    result=None
    if what:
        observed=np.mean([w.pins[s] for s in hands],axis=0)
        predicted=apply(rot,hand)
        fix=col(ease(.95,1.33) if grab else 1.-ease(.42,.99))
        tether=predicted+(observed-predicted)*fix
        if what in ('cloth','fence'):tether[:,2]=h
        orient=rot@attitude
        pivot=tether-apply(orient,mount(what))
        result=serialize(pivot+stand,orient,1.)[:stop]
    if kind=='log':
        pivot=apply(rot,hand)
        diff=norm(w.pins[1]-pivot)
        assert diff[(on_paper>.99)].max()<.12,(op['label'],diff.max(),diff[46:97].max())
        result=serialize(pivot+stand,rot@attitude,1.)[:stop]
    err=0.
    for s in hands:
        diff=norm(w.pins[s]-apply(rot,hands[s]))
        err=max(err,float(np.max(diff[27:30] if grab else diff[round(lead*30.)+31:round(lead*30.)+53])))
    return keys,pose,result,err
