"""Secondary duties in factory space. Targets are physical pads, frames and stock."""
import numpy as np
from crew_timing import ts, gate, ramp, rot, mat3, point, mult, zeros, series, hands, arr

# The left cuff and screen are part of the sleeve, not a free-floating target.
CUFF=arr(7.479,0.,91.23+.38-111.6)
READERS={
    'Runner':[(6.436,10.993),(16.03,18.97),(50.323,53.224),(67.74,72.77),
              (80.57,84.966),(95.28,101.122),(113.48,118.99)],
    'Dispatch':[(6.66,12.356),(23.03,26.91),(37.21,44.88),(52.28,55.83),
                (61.12,64.93),(99.44,104.38),(111.21,114.38)]}
def confirm_times(a,b):
    # One deliberate confirmation. Longer checks include a previous-page tap.
    return ([a+1.86] if b-a>5.11 else [])+[b-1.39]
def cuff_task(c,v):
    read=zeros(0)
    ready=zeros(0)
    press=zeros(0)
    previous=zeros(0)
    for a,b in READERS[v.style.code]:
        read+=gate(ts,a,a+.77,b-.74,b)
        ready+=gate(ts,a+.455,min(a+1.31,b-1.58),b-1.185,b-.399)
        taps=confirm_times(a,b)
        if len(taps)>1:
            previous+=gate(ts,a,a+1.,taps[0]+.42,taps[-1]-.31)
        for peak in taps:press+=gate(ts,peak-.263,peak-.073,peak+.097,peak+.32)
    c.busy(v,read,7.2,.69,36.1+2.31*press,-11.63+4.07*previous,-1.6)
    # Bring the reader inside the field of view. Shoulders stay relaxed.
    hold=c.hand(v,-1,point(v,arr(35.423,1.87,114.54)),read,tag='support')
    hold.orient=mat3(zeros(43.81),-95.,-9.6)
    finger=c.hand(v,1,point(v,arr(28.,13.,120.)),ready,tag='buttons')
    finger.cuff=(press,previous)
def follow_screen(v,task,table):
    # Evaluate after the left elbow IK. The finger is placed by its index
    # pad along the *animated* normal, even as the wearer shifts their weight.
    press,previous=task.cuff
    elbow,base=table['sleeveL']
    surface=elbow+mult(base,CUFF*v.style.height)
    normal=base[:,:,0]
    orient=mat3(-61.+3.2*previous,-83.6)@rot(-90.)
    tip=hands.hand_frames(1,[('buttons',1.)],1)['IndexTip'][0][0]
    radius=hands.fingers[3][4]*.94
    target=surface+base[:,:,2]*((2.295*previous-1.083)*v.style.height)[:,None]
    target+=base[:,:,1]*((previous-.5)*1.317*v.style.height)[:,None]
    target+=normal*(radius*v.style.height+2.48*(1.-press))[:,None]
    task.xyz=target-mult(v.rot@orient,tip*v.style.height)
    task.orient=orient

# Snapshot times and line geometry come from the same station route as
# the return trolley. Coordinates are relative to each physical stock cart.
PRESS_CHECKS={
 'First':(1,-910.,((34.613,40.224),(85.82,91.684)),((44.529,50.748),(108.781,116.341)),
              ((19.34,22.37),(65.263,70.272)),((26.6,30.991),(55.265,61.211),(75.008,81.94),(95.788,103.296))),
 'Press':(3,115.,((28.14,33.004),(84.36,89.224)),((44.22,49.26),(104.4,110.96)),
              ((65.,70.31),),((22.24,24.96),(53.278,60.63),(75.26,80.61),(95.,99.96),(111.,119.331))),
 'Line':(4,621.,((46.66,54.817),(98.291,106.986)),((.25,4.17),(59.082,63.42),(111.582,118.225)),
              ((29.087,34.),(78.182,85.498)),((38.376,41.328),(68.594,73.552),(90.62,94.875)))}

def contact(c,v,s,pos,orient,active,pose='buttons',part=3,normal=(0.,0.,1.)):
    # Resolve the requested surface at the fingertip rather than at the
    # wrist. The sloping approach leaves the remaining fingers clear.
    digit=hands.fingers[part]
    tip=hands.hand_frames(s,[(pose,1.)],1)[digit[0]+'Tip'][0][0]
    pivot=series(pos)+(digit[4]*.94-.02)*v.style.height*np.asarray(normal)
    wrist=pivot-mult(orient,tip)*v.style.height
    control=c.hand(v,s,wrist,active,tag=pose)
    control.orient=v.rot.transpose(0,2,1)@orient
    return control

def stock_locations(cell):
    from crew_timing import source
    def stand(kind):
        (st,)=[r for r in source['sets'].values() if r.get('line')==cell and r['type']==kind]
        assert st['yaw']==-90
        return st
    raw,cart=stand('blank'),stand('formed')
    x,y,_=raw['place']
    outer=max((a for a in raw['stacks'] if a[1]>25.),key=lambda a:a[0])
    return (arr(x+outer[1],y-outer[0],79.725+.2*outer[2]),
            arr(x+30.1,y-3.,81.125),arr(x+40.33,y+20.,82.6895),
            np.asarray(cart['place'])+arr(29.,15.7,80.6105))

def at_press(c,v):
    cell,y,panels,materials,trays,watch=PRESS_CHECKS[v.style.code]
    outer,stack,rim,lip=stock_locations(cell)
    for idx,(a,b) in enumerate(panels):
        # Read the six digit tally. Keep the hand off the power controls.
        present=gate(ts,a,a+.873,b-.85,b)
        start=a+(.83 if idx==0 else .46)
        end=min(b-.37,start+3.668)
        showing=gate(ts,start,start+.942,end-.86,end)
        across=ramp(ts,start+.964,end-1.061)
        check=gate(ts,a+.28,a+.963,b-1.63,b-.557)
        c.busy(v,present,6.63+3.4*showing,1.1,3.59+8.86*check,
               -21.7+check*(23.1+9.96*across),-3.54+8.71*showing)
        line=series([-584.99,y+70.96,128.12])
        line[:,1]-=9.67*across
        line[:,0]+=1.18*(1.-showing)
        gesture=mat3(zeros(141.8)+7.85*across,-105.1)@rot(-44.)
        contact(c,v,1,line,gesture,showing,'indicate',3,[1,0,0])
    for idx,(a,b) in enumerate(materials):
        # Visually follow the stock edge to the active stack, resting the
        # opposite glove on the lip. The full stack is a separate lot.
        hold=gate(ts,a,a+.906,b-.775,b)
        index=gate(ts,a+.24,a+1.27,b-1.03,b-.16)
        u=(ts-a)/(b-a)
        across=ramp(u,.396,.654)
        if idx%2:across=1.-across
        lift=gate(u,.357,.479,.554,.687)
        c.busy(v,hold,24.36+2.73*index,5.51,28.22,20.6-19.82*across,4.1-6.1*across)
        tip=outer+(stack-outer)*across[:,None]
        tip[:,2]+=5.82*lift+3.42*(1.-index)
        contact(c,v,-1,rim,rot(178.3)@rot(-48.,1)@rot(90.),hold,'steady',2)
        contact(c,v,1,tip,mat3(185.4-19.87*across,-43.2)@rot(-90.),index)
    for idx,(a,b) in enumerate(trays):
        hold=gate(ts,a,a+.901,b-.845,b)
        look=ramp(ts,a+1.,b-.923)
        if idx%2:look=1.-look
        # Check the pocket which received the channel, then the adjacent
        # row. A bracing hand takes the load while leaning over the cart.
        c.busy(v,hold,25.82+1.41*look,5.49,27.62,
               12.1-29.62*look,4.81-9.24*look)
        contact(c,v,-1,lip,rot(183.)@rot(-47.,1)@rot(90.),hold,'steady',2)
    for idx,(a,b) in enumerate(watch):
        # Watch the return shuttle then the count indicator, anticipating
        # the next walk instead of waving at the tooling.
        hold=gate(ts,a,a+.767,b-.775,b)
        see=gate(ts,a+.406,a+1.308,b-1.143,b-.252)
        if idx%2:see=1.-see
        c.busy(v,hold,8.4-3.41*see,.439,21.12-12.22*see,3.-29.716*see,1.97-8.43*see)

# The next parcel rests at Y=-857 after the previous one clears the sealer.
# A compact reader can see the aisle-facing label without reaching into the rollers.
SCANS=((9.135,15.65),(49.736,54.85),(71.,78.),(89.93,93.89))
DOCK=arr(758.38,-847.12,102.38)
PARK=arr(749.3,-856.906,102.597)
# The shipping artwork uses y=221..292 on a 320-pixel cell. The UVs trim
# 1.2% from both edges. Aim through the lower third of the printed label.
BAR_CENTER=88.106+22.641+12.497*(.5-((221.+292.)/640.-.012)/.976)
def scan_height(origin_z):
    # The head sweeps upward. A fixed downward optical offset and a damped
    # mirror keep the projected line between the tops and bottoms of the bars.
    return BAR_CENTER+.45*(origin_z-PARK[2])
CHECK_FLAPS=((.353,4.33),(38.173,43.18))
def fit_lids(c,v):
    # Test the scored hinges, return them to the open position. The same
    # glove constraint subsequently closes the loaded carton for good.
    for s in (-1,1):
        task=next(k for k in v.grip[int(s>0)] if k.note=='close')
        flap=c.props['lidL' if s<0 else 'lidR']
        for index,(a,b) in enumerate(CHECK_FLAPS):
            if index and s>0:continue
            t=ts-(.123 if s>0 else 0.)
            hold=gate(t,a,a+.932,b-.914,b)
            test=gate(t,a+1.043,a+1.886,b-1.713,b-1.003)
            task.alpha=task.alpha+hold
            flap.mat=flap.mat@mat3(zeros(0),0.,s*test*(28.4 if index==0 else 18.6))
            c.busy(v,hold,19.1+2.28*test,3.96,23.1,-13.9 if index else s*3.6,-3.47 if index else 0.)

def pack_checks(c,v):
    from workcell_motion import hold_vertical
    from crew_timing import trajectory
    fit_lids(c,v)
    for a,b in ((20.24,25.267),(28.931,34.02),(43.451,45.197)):
        # Look across the incoming pocket and the next dispatch lane.
        q=gate(ts,a,a+.712,b-.729,b)
        glance=gate(ts,a+.308,a+.843,b-.742,b-.16)
        c.busy(v,q,9.13+4.83*glance,1.47,14.93+7.6*glance,
               (19.27 if a>26. else -24.6)*glance,6.27 if a>26. else -7.4)
    take=zeros(0);line=zeros(0);ok=zeros(0)
    pivot=series(DOCK)
    for a,b in SCANS:
        grasp=gate(ts,a,a+.84,b-.868,b)
        take+=grasp
        # One upward read, then a visual confirmation on the rear indicator.
        t0=a+1.681
        t1=t0+min(.781,b-a-3.038)
        t2=b-1.413
        line+=gate(ts,t0-.076,t0,t1,t1+.063)
        ok+=gate(ts,t1,t1+.096,b-1.06,b-.911)
        parked=DOCK+arr(0.,0.,6.21)
        marked=PARK+arr(0.,0.,1.696)
        path=trajectory([(a,DOCK),(a+.87,DOCK),(a+1.254,parked),
                         (t0,PARK-arr(0.,0.,1.961)),(t1,marked),
                         (t2,marked),(b-1.114,parked),(b-.91,DOCK)])
        pivot[ts>=a]=path[ts>=a]
        look=gate(ts,a+.765,a+1.342,t1,t1+.327)
        c.busy(v,grasp,13.62-3.11*look,2.27,22.71-4.11*look,
               20.62-14.51*look,4.69-1.71*look)
    hold_vertical(c,v,1,pivot,take,zeros(0),'driver')
    c.prop('scanner',pivot)
    c.prop('scanFlag',pivot,active=ok>.5)
    laser=series([790.202,-856.906,BAR_CENTER])
    laser[:,2]=scan_height(pivot[:,2])
    c.prop('scanLine',laser,active=line>.5)
    for a,b in ((59.13,66.837),(82.386,86.144)):
        # The wrap display is at X=746.9. Read across it while staying
        # outside the guard. Do not cycle any of the four real buttons.
        eyes=gate(ts,a,a+.87,b-.82,b)
        tap=gate(ts,a+.201,a+1.132,min(a+2.876,b-1.116),min(a+3.752,b-.238))
        seek=ramp(ts,a+1.151,min(a+2.738,b-1.24))
        c.busy(v,eyes,7.31+2.68*tap,.842,18.81-2.17*tap,
               4.79-13.1*seek-11.38*(1.-tap),-3.153*seek)
        pt=series([743.37,-959.,120.3]);pt[:,1]-=11.82*seek
        contact(c,v,1,pt,mat3(-19.-16.74*seek,-108.85)@rot(-46.),tap,'indicate',3,[-1,0,0])

def reader_geometry(bone):
    from crew_skin import B,X,Z,link
    with link('root'):
        x,y,z=DOCK
        # Bracket anchored to the aisle side of the blue conveyor rail.
        B('ocean',765.89,y,84.61,15.5,7.42,3.93,.326)
        B('tool',x,y,89.8,5.23,5.994,9.1,.451)
        B('teal',x,y,95.21,11.83,10.42,1.901,.744)
        B('rubber',x,y,96.243,8.87,8.41,.257,.102)
        for s in [-1,1]:
            B('frame',x,y+4.64*s,97.166,7.78,1.08,3.543,.431)
            X('zinc',771.66,y+s*2.536,84.57,.725,.661,12)
    with bone('scanner'):
        Z('rubber',0.,0.,-.323,10.45,2.201,18)
        for i in range(9):
            Z('slate',0.,0.,-3.647+i*.827,.089,2.221,18)
        Z('tool',0.,0.,-5.735,.528,2.671,16)
        B('teal',.214,0.,5.74,8.541,5.94,2.243,.649)
        B('tool',.717,0.,8.25,13.34,6.656,5.423,.854)
        B('teal',.38,0.,10.69,11.735,6.514,1.041,.477)
        B('rubber',7.417,0.,8.15,1.372,6.878,5.083,.534)
        B('case',8.12,0.,8.15,.196,5.357,3.899,.151)
        B('red',8.269,0.,8.15,.183,3.871,.405,.128)
        B('amber',2.299,0.,4.418,.668,1.941,1.783,.284)
        B('case',-5.996,0.,8.333,.188,3.918,1.597,.19)
    with bone('scanFlag'):
        B('emerald',-6.155,0.,8.33,.171,3.564,1.006,.081)
    with bone('scanLine'):
        B('red',0.,0.,0.,.091,19.682,.229,.019)
