"""The same workpiece has exactly one visible owner and one world transform at every hand-off."""
from crew_paths import *
source=read(art/'Stock/sets.json')
def pickup(line,typ):
    st,=[a for a in source['sets'].values() if a.get('line')==line and a['type']==typ]
    return np.array(st['place'])+rot(st['yaw'])@st['top']
supply=pickup(3,'blank')
tray=pickup(3,'formed')
table=arr(-553.,115.,97.38)
inbox=arr(680.,960.,91.2)
stone=arr(714.,858.,95.34)
outbox=arr(680.,995.,91.2)
handover=arr(706.,-1163.,88.2)
carton=arr(711.,-1102.,89.73)
logistics=[
    # source, receiver, start contact, release, role, half span
    (supply,table,1.409,6.918,0,12.),
    (table,tray,13.291,18.019,0,8.),
    (tray,inbox,22.326,43.908,1,8.),
    (inbox,stone,49.087,53.338,2,8.),
    (stone,outbox,58.361,63.195,2,8.),
    (outbox,handover,68.722,95.261,3,8.),
    (handover,carton,99.391,103.076,4,8.)]
def zeros(val):return np.full(len(ts),float(val))
def series(val):
    if np.ndim(val)==2:return val.copy()
    return np.tile(np.asarray(val,float),(len(ts),1))
def point(v,coords):return v.pos+mult(v.rot,series(coords)*v.style.height)
def trajectory(knots):
    res=series(knots[0][1])
    for (a,_),(b,q) in zip(knots,knots[1:]):
        res=mix(res,series(q),ramp(ts,a,b)[:,None])
    return res
def strength(knots):
    result=zeros(knots[0][1])
    for (a,_),(b,q) in zip(knots,knots[1:]):result=mix(result,q,ramp(ts,a,b))
    return result
class RigTrack:
    def __init__(self,people):
        self.group=people;self.props={};self.grasps=[]
        self.head=[];self.devices={}
        for v in people:
            st=v.style
            d=2*pi*ts/SECONDS
            # Low-amplitude change of support, breathing and a delayed look toward the next target.
            v.breath=np.sin(d*(24+st.id*2)+st.id)
            v.shift=np.sin(d*9+st.id*2.)+.483*np.sin(d*14+st.id*1.55)
            v.lean=3.4+.84*v.breath+v.active*3.32
            v.lower=zeros(0)
            v.twist=2.15*v.shift
            v.tilt=7.2+4.39*np.sin(d*17+st.id*.43)+2.73*v.breath
            v.turn=11.18*np.sin(d*9+st.id*1.1)+6.*np.sin(d*15.+.61*st.id)+3.2*v.shift
            v.turn+=np.clip(np.gradient(v.yaw)*FPS*.114,-33.,33.)
            v.grip=[[],[]]
        self.product()
        self.neighbour(self.group[8],1,-910.,-.213,1.149,6.573,13.442,18.472)
        self.neighbour(self.group[7],4,621.,10.24,11.521,16.924,23.467,28.291)
        self.extra_actions()
        self.service()
    def prop(self,key,location,yaw=0.,pitch=0.,roll=0.,active=None,size=None):
        obj=SimpleNamespace(name=key,xyz=series(location),mat=mat3(zeros(0)+yaw,pitch,roll),scale=series([1,1,1]))
        if size is not None:obj.scale*=size[:,None]
        if active is not None:
            obj.scale*=np.where(active,1.,.001)[:,None]
            # Collapse in place. Dropping the pivot below the floor during a switch
            # produced a single streak between two sampled animation frames.
        self.props[key]=obj
        return obj
    def hand(self,v,s,xyz,amount,rot_y=-46.,rot_z=0.,rot_x=0.,tag=''):
        # Palm direction in local torso space. At rest fingers point toward -Z.
        R=mat3(zeros(0)+rot_z,rot_y,rot_x)
        g=SimpleNamespace(xyz=series(xyz),alpha=amount,orient=R,note=tag)
        v.grip[int(s>0)].append(g)
        return g
    def busy(self,v,amount,lean=16.,dip=2.6,head=22.,look=0.,torso=0.):
        for k,val in [('lean',lean),('lower',dip),('tilt',head),('turn',look),('twist',torso)]:
            setattr(v,k,mix(getattr(v,k),val,amount))
    def carry(self,v,a,b,src,dst,half):
        at=gate(ts,a-.645,a-.012,b+.018,b+.682)
        grab=ramp(ts,a,a+.837)
        drop=ramp(ts,b-.856,b)
        walk=grab*(1-drop)
        height=94.3 if v.style.id==0 else 99.45
        local=series([34.91,0.,height])
        local[:,2]+=v.heave*.346+1.063*v.breath
        local[:,0]+=.819*v.counter
        local[:,1]+=v.sway*.651
        carried=point(v,local)
        # The last centimetres leave and enter the pocket vertically.
        def raise_from(place,amt,dist):
            a=mix(series(place),carried,ramp(amt,.24,1.)[:,None])
            a[:,2]=mix(place[2],carried[:,2]+dist*np.sin(amt*pi),ramp(amt,0.,.91))
            return a
        front=raise_from(src,grab,7.7)
        rear=raise_from(dst,1-drop,8.9)
        xyz=np.where((ts<.5*(a+b))[:,None],front,rear)
        # The blank stays parallel to the two palms. The U channel has the
        # same orientation when picked up from the other side of a hand-off.
        angle=v.yaw-90.
        self.grasps.append([v.style.code,a,b,xyz,angle,half])
        posture=gate(ts,a-.916,a-.09,b+.09,b+.927)
        tilt0=(27.5 if src[2]<83 else 20.)
        tilt1=(27.5 if dst[2]<83 else 20.)
        tilt=mix(mix(tilt0,5.8,grab),tilt1,drop)
        dip=mix(mix(6.4 if src[2]<83 else 3.61,.3,grab),6.1 if dst[2]<83 else 3.6,drop)
        self.busy(v,posture,tilt,dip,24.-16.4*walk,1.5*v.shift*walk)
        for s in (-1,1):
            # The thumbs oppose the fingertips at the two ends. Reference the
            # flange itself, independent of the operator's height or direction.
            kind='UB' if half==8 else 'flat'
            (x,y,z),(rz,ry,rx),_=hands.parts[kind]
            offset=series([x,y*s,z])*v.style.height
            offset[:,1]+=half*s
            offset[:,1]+=s*(1.-at)*2.736
            offset[:,2]+=4.6*(1.-at)
            offset[:,0]-=1.8*(1.-at)
            w=xyz+mult(v.rot,offset)
            self.hand(v,s,w,at,ry,s*rz,s*rx,kind)
        return xyz,angle
    def press_controls(self,v,y,offset,suffix):
        # The moving caps, wrists, safety screen, tools and indicator share one time base.
        t=ts-offset
        reach=gate(t,7.497,8.144,12.056,12.672)
        depression=gate(t,8.174,8.387,11.782,12.053)
        self.busy(v,reach,20.4,3.1,11.)
        for s in [-1,1]:
            cap=series([-546.63,y-s*28.448,95.961])
            cap[:,2]-=.858*depression
            self.prop('cap'+side(s)+suffix,cap)
            # Align the articulated index pad with the moving cap.
            point_offset,orientation=hands.push(s)
            wrist=cap.copy()
            wrist+=rot(180.)@point_offset*v.style.height
            wrist[:,2]+=.942+1.23*(1.-gate(t,8.018,8.174,12.053,12.283))
            control=self.hand(v,s,wrist,reach,-39.,0.,0.,'buttons')
            control.orient=np.broadcast_to(orientation,(len(ts),3,3))
        stroke=gate(t,9.822,10.204,10.42,10.905)
        self.prop('shoe'+suffix,np.column_stack([zeros(-613.4),zeros(y),110.93-stroke*13.34]))
        self.prop('door'+suffix,np.column_stack([zeros(-575.41),zeros(y),105.51-6.92*gate(t,9.347,9.718,10.954,11.342)]))
        self.prop('lamp'+suffix,[-575.87,y+32.66,147.36],active=(t>=8.47)&(t<12.04))
        shuttle=gate(t,8.513,9.716,10.993,12.123)
        center=series([-553.,y,97.38]);center[:,0]-=shuttle*60.4
        self.prop('nest'+suffix,center)
        assert np.all(depression[stroke>.01]>.99) and np.all(shuttle[stroke>.01]>.99)
        return shuttle
    def neighbour(self,v,cell,y,offset,a,b,c,d):
        code='%02d'%cell
        src,dst=pickup(cell,'blank'),pickup(cell,'formed')
        nest=arr(-553.,y,97.38)
        shuttle=self.press_controls(v,y,offset,code)
        p,da=self.carry(v,a,b,src,nest,12.)
        q,db=self.carry(v,c,d,nest,dst,8.)
        bent=ts>=offset+10.305
        xyz=np.where(bent[:,None],q,p)
        xyz[:,0]-=shuttle*60.4
        yaw=np.where((ts>a)&(ts<b),da,np.where((ts>c)&(ts<d),db,90.))
        self.prop('blank'+code,xyz,yaw,active=~bent)
        self.prop('formed'+code,xyz,yaw,active=bent)
    def product(self):
        people=self.group
        blank=series(supply);bracket=series(table)
        bent=10.305
        xyz=blank.copy();yaw=zeros(90.)
        for src,dst,a,b,k,half in logistics:
            p,r=self.carry(people[k],a,b,src,dst,half)
            m=(ts>=a)&(ts<=b)
            xyz[m]=p[m];yaw[m]=r[m]
            xyz[ts>b]=dst
            yaw[ts>b]=r[np.flatnonzero(m)[-1]]
        # A sliding nest moves the sheet under a closed guard and brings the formed part back.
        shuttle=self.press_controls(people[0],115.,0.,'')
        xyz[:,0]-=shuttle*60.4
        self.prop('blank',xyz,yaw,active=(ts<bent))
        self.prop('formed',xyz,yaw,active=(ts>=bent)&(ts<116.676))
        # Verification gauge is only used while the part is on the stone.
        self.prop('caliper',[716.5,878.7,96.73])
        self.prop('accepted',[691.,977.5,107.118],active=(ts>=57.63)&(ts<69.647))
        self.prop('inspection',[691.,977.5,107.118],active=(ts>=43.878)&(ts<57.63))
        # A nesting return carton on a low gravity lane closes after the operator lets go.
        cover=gate(ts,104.547,106.367,116.766,117.981)
        shift=ramp(ts,109.687,112.325)
        c=series(carton);c[:,0]+=shift*51.0+61.*ramp(ts,112.375,114.233)
        c[:,1]-=62.45*ramp(ts,114.327,116.443)
        self.props['formed'].xyz+=c-carton
        self.prop('box',c,active=ts<116.676)
        for s in (-1,1):
            # Pivot about the score line of the long flap.
            self.prop('lid'+side(s),c+arr(0.,s*13.79,8.291),roll=-(1.-cover)*s*101.,active=ts<116.676)
        # A second empty carton enters below the bench lip as the sealed one clears the lane.
        reload=series(carton);reload[:,2]-=33.4*(1.-ramp(ts,116.229,118.524))
        self.prop('newBox',reload,active=ts>=116.137)
        v=people[4]
        amt=gate(ts,103.787,104.621,106.664,107.424)
        self.busy(v,amt,22.,3.8,18.6)
        for s in (-1,1):
            xyz=series([699.,-1102.+s*20.,117.6])
            xyz[:,1]-=s*11.73*cover
            xyz[:,2]-=9.45*cover
            self.hand(v,s,xyz,amt,-47.,-s*7.,-s*3.,'close')
        push=gate(ts,108.383,109.531,110.552,111.509)
        self.busy(v,push,18.+7.632*shift,3.2,16.6)
        for s in (-1,1):
            track=series([692.46,-1102.+s*12.6,103.7]);track[:,0]+=shift*22.799
            self.hand(v,s,track,push,-39.,2.581*s,-5.22*s,'send')
        self.prop('seal',c+arr(-6.,0.,8.656),active=(ts>=108.774)&(ts<116.676))
    def extra_actions(self):
        for k in (0,1,2,3,4,6,7,8):
            v=self.group[k]
            if k in (0,7,8):
                import shift_duties
                shift_duties.at_press(self,v)
            if k in [1,3]:
                import shift_duties
                shift_duties.cuff_task(self,v)
            if k==2:
                import workcell_motion
                workcell_motion.inspect(self,v)
            if k==4:
                import shift_duties
                shift_duties.pack_checks(self,v)
            if k==6:
                import workcell_motion
                workcell_motion.assemble(self,v)
    def service(self,ready=False):
        # A maintenance observer logs the handover outside the stopped CP–02.
        # The instructor and his tablet switch together on completion and reset.
        v=self.group[5]
        d=2*pi*ts/SECONDS
        v.grip=[[],[]]
        gaze=gate((ts+1.637)%13.333333333,1.7,2.34,7.86,8.86)
        if ready:gaze=gate((ts+.54)%10.,.45,1.1,6.804,7.726)
        v.tilt=6.73+22.1*gaze+2.343*np.cos(d*39)
        v.turn=(1-gaze)*(6.42+11.713*np.sin(d*13))-.655*gaze
        v.twist=3.53*np.sin(d*16)
        v.lean=4.1+gaze*3.183
        v.lower=.3+.263*v.breath
        center=series([37.6,-2.24,112.68])
        center[:,2]+=gaze*3.68+.742*v.breath
        center[:,1]+=1.013*v.shift
        tilt=14.3+gaze*4.31
        pad=mat3(zeros(0),-tilt,1.44*v.shift)
        v.tablet=SimpleNamespace(xyz=point(v,center),mat=v.rot@pad)
        # Bear the weight on the left palm under the case. The thumb curls over
        # the rubber frame. The right index targets the plane of the LCD.
        rest=point(v,center+mult(pad,arr(-10.52,-9.38,-4.375)))
        anchor=self.hand(v,-1,rest,zeros(1),tag='tablet')
        anchor.orient=pad@np.array([[0.,0.,-1.],[-1.,0.,0.],[0.,1.,0.]])
        localphase=(ts+.54)%10. if ready else (ts+1.637)%(SECONDS/9.)
        # Follow the three printed fields in order. The operator alone
        # changes the checklist state. Pointing at a row only reads it.
        read=(localphase+.138*np.sin(d*9)+.071*np.sin(d*18)) if not ready else localphase
        touch=zeros(0)
        for stamp in (3.141,4.432,5.839):
            touch+=gate(read,stamp-.337,stamp-.081,stamp+.136,stamp+.392)
        row=ramp(read,3.53,4.07)+ramp(read,4.86,5.447)
        v.tilt+=gaze*(2.11+row*1.41)
        select=np.column_stack([mix(-4.53,-.145-2.399*row,gaze),14.713-11.62*gaze,
            1.107+2.372*(1.-touch)+1.72*(1.-gaze)])
        # Point the pad down enough to clear the bezel with the curled
        # middle/ring fingers as they cross the lower right corner.
        tip=hands.hand_frames(1,[('screen',1.)],1)['IndexTip'][0][0]
        turn=rot(-66.16,1)@rot(-90.)
        loc=-turn@tip
        loc[2]+=hands.fingers[3][4]*.94
        angle=mat3(-44.-11.16*gaze+1.671*np.sin(d*27))
        offset=select+mult(angle,loc)
        if ready:
            gesture=gate((ts+.54)%10.,6.807,7.763,8.862,9.855)
            offset+=gesture[:,None]*arr(9.6,7.62,7.85)
            v.tilt+=5.43*gesture*np.sin(d*74)
        pointer=self.hand(v,1,point(v,center+mult(pad,offset)),zeros(1),tag='screen')
        pointer.orient=pad@angle@turn
        if ready:
            # The free hand tracks the gaze after lifting off the glass.
            pointer.orient=pad@angle@mat3(zeros(0),-17.*gesture)@turn

