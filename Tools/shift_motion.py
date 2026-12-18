"""Continuous whole-body movement for the people on the existing 120 s shift.

The task scheduler owns the workpieces, station deadlines and wrist targets.
The body solver works in centimetres with linked, constant-length limbs.
"""
import json,sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from crew_ik import (ts, FPS, SECONDS, cache, art, side, mat3, mult, dist, unitrows, mix,
    solve,basis,fmt,arr,zeros,series,hands,ground,RigTrack,Zhip,Zback,Zknee,Zank,Zhead,
    Zshoulder,Zelbow,Zwrist,Arm,Leg)
from player_source import performance
from player_model import sole_profiles,vec
import shift_steps,shift_body

REVISION='U03'
PROP_SUFFIX='B1'

def follow(a,filter_width):
    # All 120 s tracks have a repeated end point, excluded from the filter.
    smooth=gaussian_filter1d(a[:-1],filter_width,axis=0,mode='wrap')
    return np.concatenate((smooth,smooth[:1]),axis=0)

def swing(axis,destination,weight):
    axis=unitrows(axis)
    destination=unitrows(destination)
    normal=np.cross(axis,destination)
    size=dist(normal)
    degrees=np.arctan2(size,(axis*destination).sum(1))
    return Rotation.from_rotvec(unitrows(normal)*(weight*degrees)[:,None]).as_matrix()

def reach(a,b,weight):
    # Only convert active intervals. Pin the endpoints at the measured contact,
    # so gestures don't accumulate numerical drift on long walks.
    result=a.copy()
    indices=np.flatnonzero(weight>0.)
    if not len(indices):return result
    for ix in np.split(indices,np.nonzero(np.diff(indices)>1)[0]+1):
        delta=a[ix].transpose(0,2,1)@b[ix]
        q=Rotation.from_matrix(delta).as_quat()
        q[1:]*=np.where(np.cumsum(np.sum(q[1:]*q[:-1],axis=1)<0)%2,-1.,1.)[:,None]
        if np.mean(q[:,3])<0:q*=-1
        angle=2.*np.arctan2(dist(q[:,:3]),q[:,3])
        r=Rotation.from_rotvec(unitrows(q[:,:3])*(weight[ix]*angle)[:,None]).as_matrix()
        result[ix]=a[ix]@r
    return result

def original_performance(v):
    # Stagger the quiet shifts of balance. Re-sample the walk by individual
    # contact phase, including partial acceleration steps and a side shuffle.
    t=(ts/SECONDS*(11+v.style.id%3)+v.style.id*.181)%1.
    idle=performance('Idle',t)
    step=performance('Walk',v.phase)
    blend=v.active*np.abs(v.walk)
    def curve(k):
        src=step[k]
        if k.endswith(('Upper','Fore')):
            src=src.copy()
            src[:,0]=np.where(v.walk<0,-src[:,0]*.71,src[:,0])
        return follow(mix(idle[k],src,blend[:,None]),1.14)
    return {k:curve(k) for k in idle}

def event_weights(v):
    active=np.zeros((len(ts),2))
    carrying=zeros(0)
    for j,group in enumerate(v.grip):
        for row in group:
            active[:,j]=np.maximum(active[:,j],row.alpha)
            if row.note in hands.parts:carrying=np.maximum(carrying,row.alpha)
    return active,carrying

def placement(v,profiles):
    st=v.style
    h=st.height
    busy,load=event_weights(v)
    active=busy.max(1)
    quiet=(1.-active)*(1.-v.active)
    signal=original_performance(v)
    lean=follow(v.lean*(1.-.36*v.active)+.46*signal['chest'][:,1]*(1.-active*.8),1.03)
    turn=follow(v.twist-4.21*v.counter*(1.-load*.79)+signal['chest'][:,0]*(1.-active*.85)*.65,1.22)
    # Transfer support ahead of a reach. When both hands are occupied the load
    # stays centred between the shoulders and limits counter-rotation.
    sway=v.sway+v.shift*quiet*1.47+follow((busy[:,1]-busy[:,0])*1.39,2.3)
    x=-.113*lean+.33*quiet*v.breath
    root=v.pos+mult(v.rot,vec(x,sway,zeros(0)))
    yaw=follow(np.rad2deg(np.unwrap(np.deg2rad(v.yaw))),.96) if abs(v.yaw[-1]-v.yaw[0])<.01 else gaussian_filter1d(v.yaw,.96,mode='nearest')
    pelvis=mat3(yaw+v.counter*5.51+.19*turn,lean*.21,v.roll-.42*(sway-v.sway))
    z=v.pos[:,2]+(Zhip-.56)*h+v.heave*.87-v.lower+.153*v.breath-.59*v.active
    table={}
    shoes={}
    hips={}
    for s in (-1,1):
        k=side(s)
        step=v.feet[s]
        deg,dx,thickness=profiles[s]
        angle=step[:,2]+s*5.41
        tilt=v.ankle[s]
        flat=mat3(angle)
        ankle=np.column_stack([step[:,:2],ground(*step[:,:2].T)+v.lift[s]])
        ankle+=mult(flat,vec(np.interp(tilt,deg,dx),zeros(0),np.interp(tilt,deg,thickness)))*h
        offset=mult(pelvis,[0.,Leg*h*s,0.])
        d2=((root[:,:2]+offset[:,:2]-ankle[:,:2])**2).sum(1)
        limit=ankle[:,2]-offset[:,2]+np.sqrt(np.maximum(.01,((Zhip-Zank-.334)*h)**2-d2))
        z=np.minimum(z,limit)
        hips[s]=offset
        shoes[s]=(ankle,flat)
        table['boot'+k]=(ankle,mat3(angle,tilt))
        table['shade'+k]=(np.column_stack([step[:,:2],ground(*step[:,:2].T)+.34]),flat)
    # Round off the compression around a planted heel, respecting both
    # maximum reaches. Avoid a sudden knee pop in the middle of a step.
    envelope=z.copy()
    for offset in range(1,6):
        envelope=np.minimum(envelope,np.minimum(np.roll(z,offset),np.roll(z,-offset))+.205*offset**2)
    root[:,2]=np.minimum(z,follow(envelope,1.25))
    table['belt']=(root,pelvis)
    table['ground']=(vec(root[:,0],root[:,1],v.pos[:,2]+.33),v.rot)
    torso=mat3(yaw+turn,lean,follow(sway*.674+.56*signal['chest'][:,2]*(1.-.79*active),1.4))
    p=root+mult(pelvis,[0.,0.,h*(Zback-Zhip)])
    table['vest']=(p,torso)
    look=follow(v.turn+.18*turn+.44*signal['head'][:,0]*(1.-active),1.6)
    nod=follow(v.tilt+.54*lean+.40*signal['head'][:,1]*(1.-active),1.41)
    head=mat3(yaw+look,nod,-.99*v.shift+.353*sway+.37*signal['head'][:,2])
    table['head']=(p+mult(torso,arr(.85,0.,Zhead-Zback)*h),head)
    info={}
    for s in (-1,1):
        k=side(s)
        ankle,flat=shoes[s]
        hip=hips[s]+root
        # Knee aims between the hip and the planted boot during changes of direction.
        aim=unitrows(.56*pelvis[:,:,0]+.44*flat[:,:,0]+s*.084*pelvis[:,:,1])
        knee,_,error=solve(hip,ankle,aim,(Zhip-Zknee)*h,(Zknee-Zank)*h)
        assert error.max()<.04,(st.code,'leg',error.max())
        info['leg'+k]=[round(float(error.max()),4),float(ts[error.argmax()])]
        table['thigh'+k]=(hip,basis(hip,knee,pelvis))
        table['shin'+k]=(knee,basis(knee,ankle,flat))
        arm(v,s,p,torso,signal,busy[:,int(s>0)],load,table,info)
    if st.code=='Service':table['tablet']=(v.tablet.xyz,v.tablet.mat)
    return table,info

def arm(v,s,p,torso,src,weight,load,table,info):
    st=v.style
    h=st.height
    k=side(s)
    who='Right' if s>0 else 'Left'
    upper=(Zshoulder-Zelbow)*h
    lower=(Zelbow-Zwrist)*h
    forward=v.rot[:,:,0]
    outward=s*v.rot[:,:,1]
    down=arr(0.,0.,-1.)
    # A clavicle reaches forward with the lifting elbow. The free arm keeps
    # moving on the opposite side of a one-handed task.
    shrug=follow(weight,2.37)
    base=p+mult(torso,arr(0,s*Arm,Zshoulder-Zback)*h)
    base+=forward*((1.6-.91*load)*shrug)[:,None]
    base[:,2]+=.71*shrug+.29*v.breath
    a=unitrows(src[who+'Upper'])
    b=unitrows(src[who+'Fore'])
    # Retain the actor's forearm swing but leave space for the radio and vest.
    a[:,0]=a[:,0]*.902-.074
    a[:,1]=s*np.clip(abs(a[:,1])*.432+.044,.101,.239)
    b[:,0]=b[:,0]*.856-.114
    b[:,1]=np.clip(b[:,1],-.183,.183)
    a=mult(v.rot,unitrows(a))
    b=mult(v.rot,unitrows(b))
    free=base+upper*a+lower*b
    relaxed=swing(series(down),b,1.)@v.rot@mat3(zeros(-s*15.)+.76*v.breath,zeros(-2.7))
    desired=free
    orient=relaxed
    fixed=zeros(0)
    grip=v.grip[int(s>0)]
    for task in grip:
        if hasattr(task,'cuff'):
            import shift_duties
            shift_duties.follow_screen(v,task,table)
        alpha=task.alpha
        desired=mix(desired,task.xyz,alpha[:,None])
        # A short outward and upward arc clears the bench edge on approach.
        curve=4.*alpha*(1.-alpha)
        lift=5.12
        if hasattr(task,'cuff'):
            # Lift the fingertip over the thick rubber bezel before
            # reaching across the screen or drawing the arm back.
            lift+=7.16
        if task.note=='close':
            # Lift clear of the closed carton before drawing the elbow back.
            lift+=8.42
        desired+=curve[:,None]*(outward*3.34-down*lift)
        orient=reach(orient,v.rot@task.orient,alpha)
        if task.note in ('UB','flat','driver','brace','caliper','steady','write','buttons','screen','indicate','tablet','close','send'):
            fixed=np.maximum(fixed,alpha)
    # Extra extension comes from shoulder protraction before arm straightening.
    excess=follow(np.maximum(0.,dist(desired-base)-upper-lower+1.65),1.31)
    base+=unitrows(desired-base)*np.minimum(4.25,excess)[:,None]
    # Preserve the captured elbow during free travel. During a carry the
    # forearm follows the handle axis and the elbow rests beside the ribs.
    pole=-forward*.737+outward*(.817-.66*load)[:,None]+1.371*down
    for task in grip:
        if hasattr(task,'cuff'):
            # Allow the elbow to abduct while the index crosses the chest.
            pole=mix(pole,-.16*forward+1.46*outward+1.13*down,follow(task.alpha,3.47)[:,None])
    free_pole=-forward+.24*outward+.16*down
    pole=mix(free_pole,pole,weight[:,None])
    elbow,wrist,error=solve(base,desired,pole,upper,lower)
    info['arm'+k]=[round(float(error.max()),4),round(float(ts[error.argmax()]),4)]
    for task in grip:
        e=abs(error)*task.alpha
        key='contact_'+task.note
        if key not in info or info[key][0]<e.max():info[key]=[round(float(e.max()),4),round(float(ts[e.argmax()]),3)]
    handdir=-orient[:,:,2]
    shaft=unitrows(wrist-elbow)
    angle=np.arccos(np.clip((handdir*shaft).sum(1),-1.,1.))
    # Separate contact actions from free gestures. A free palm may follow
    # the forearm, a palm on a control stays locked to the control.
    amount=np.maximum(0.,1.-np.radians(24.)/np.maximum(angle,.001))*(1.-fixed)
    orient=swing(handdir,shaft,amount)@orient
    uppermat=swing(series(down),elbow-base,1.)@v.rot
    lowermat=swing(series(down),wrist-elbow,1.)@v.rot
    # Distribute wrist roll into the sleeve, keeping the elbow on the same
    # axis. Palms opening at the end of a carry do not flip the forearm.
    rel=lowermat.transpose(0,2,1)@orient
    spin=np.degrees(np.arctan2(rel[:,1,0]-rel[:,0,1],rel[:,0,0]+rel[:,1,1]))
    spin=follow(np.clip(spin,-82.,82.)*.68,1.62)
    if s<0 and st.code in ('Runner','Dispatch'):
        for task in grip:
            if task.note=='support':spin+=30.4*task.alpha
    lowermat=lowermat@mat3(spin)
    uppermat=uppermat@mat3(spin*.228)
    table['arm'+k]=(base,uppermat)
    table['sleeve'+k]=(elbow,lowermat)
    table['glove'+k]=(wrist,orient)
    hands.assign(s,grip,orient,wrist,h,v.breath,lambda key,q,r:table.update({key:(q,r)}))

def fit_carton(cycle):
    # Derive the firm contact from the actual flap transform and fingertips.
    # Both hands rotate with the creases. The box then moves along the rollers
    # while the fingertips follow its rear wall until the release.
    v=cycle.group[4]
    assert v.style.code=='Packing'
    h=v.style.height
    for s in (-1,1):
        flap=cycle.props['lid'+side(s)]
        targets={g.note:g for g in v.grip[int(s>0)]}
        turn=mat3(zeros(0),0.,s*90.)@mat3(zeros(0),-90.)
        incline=mat3(zeros(-s*6.),23.)
        palm=incline@turn
        t=targets['close']
        tip=hands.hand_frames(s,[('close',1.)],1)['MiddleTip'][0][0]*h
        contact=series([1.25,-s*8.16,.275+.94*.968*h])
        t.xyz=flap.xyz+mult(flap.mat,contact-palm@tip)
        t.orient=v.rot.transpose(0,2,1)@flap.mat@palm
        t=targets['send']
        palm=mat3(zeros(0),-66.)@mat3(zeros(s*90.))
        tip=hands.hand_frames(s,[('send',1.)],1)['MiddleTip'][0][0]*h
        contact=series([-11.186-.94*.968*h,s*7.1,6.34])
        t.xyz=cycle.props['box'].xyz+contact-palm@tip
        # Keep the release pose within reach as the lane takes the carton away.
        t.xyz[:,0]=np.minimum(t.xyz[:,0],708.)
        t.orient=v.rot.transpose(0,2,1)@palm

def scene(publish=False):
    actors=shift_steps.actors()
    cycle=RigTrack(actors)
    fit_carton(cycle)
    folder=art/'Crew'
    doc=json.loads((folder/'shift.json').read_text('utf8'))
    audio=json.loads((art/'Audio/events.json').read_text('utf8'))
    profiles=sole_profiles(shift_body.base())
    rng=np.random.default_rng(2481)
    meshes=[]
    for i,v in enumerate(actors+[actors[5]]):
        ready=i==len(actors)
        # An accepted action swaps the status on the tablet at an arbitrary
        # time. The pose must match in both directions on every frame.
        role='Signed' if ready else v.style.code
        body=shift_body.make(v.style,ready)
        table,metrics=placement(v,profiles)
        row=doc['roles'][role]
        origin=np.array(row['origin'])
        data=fmt(body,table,origin)
        data['mat'][:]=data['mat']@data.pop('alignment')
        mesh='SK_Shift'+role+REVISION
        np.savez(cache/(mesh+'.npz'),**data)
        meshes.append(mesh)
        row.update(mesh=mesh,slots=data['slots'].tolist(),suit='SF01',station=v.style.station,
                   title=v.style.title,headSource=shift_body.cuts[v.style.code][0])
        doc['ik'][role]=metrics
        if v.strikes:
            audio['tracks'][role]=[dict(sound='Boot%d'%rng.integers(4),t=round(t,5),bone=b,
                 gain=round(.099*amp,5),pitch=round(rng.uniform(.957,1.048),5)) for t,b,amp in v.strikes]
        print(mesh,len(v.strikes),'steps',str({k:r for k,r in metrics.items() if r[0]>.01}),flush=True)
    # The rigid shop fittings keep their original placement and timing.
    # Only the path of the carried material is updated with its owners.
    from crew_equipment import rigged,palette,atlas
    doc['uniform']=dict(code='SF01',source='ch17',helmet='white',vest='orange',clothing='navy',
                        atlas=atlas(REVISION,workwear=True),workwearParameter=0)
    palette['case']=(.072,.084,.088,.268,.442)
    props=rigged(cycle)
    mesh='SK_ShiftTrace'+REVISION+PROP_SUFFIX
    np.savez(cache/(mesh+'.npz'),**props)
    meshes.append(mesh)
    doc['roles']['Trace']['mesh']=mesh
    doc['castRevision']=REVISION
    if publish:
        import inspection_surface,workcell_parts,drive_line
        from crew_equipment import make_fixture
        fixtures=doc['fixtures']
        fixtures['Jig']=make_fixture('Jig',workcell_parts.fixture,REVISION,'none')
        fixtures['Gauge']=make_fixture('Gauge',workcell_parts.gauge,REVISION,'none')
        fixtures['ReadQC'],doc['inspection']=inspection_surface.build(REVISION,cache)
        meshes.append(drive_line.feed_only(REVISION,doc))
        import hydro_delivery
        meshes.extend(hydro_delivery.publish(REVISION,doc,audio))
        meshes.extend(fixtures[k]['mesh'] for k in ('Jig','Gauge','ReadQC'))
    for item,path in ((doc,folder/'shift.json'),(audio,art/'Audio/events.json')):
        (path if publish else cache/('new-'+path.name)).write_text(json.dumps(item,ensure_ascii=False,indent=1),'utf8')
    (cache/'cast-meshes.txt').write_text(' '.join(meshes),'ascii')
    print('Baked',len(meshes),'assets',len(ts),'frames at',FPS,'Hz')

if __name__=='__main__':scene('--publish' in sys.argv)
