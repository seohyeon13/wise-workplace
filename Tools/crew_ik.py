"""Two-link inverse kinematics at keyed contacts with independent leg plant and gaze."""
from crew_timing import *
from dataclasses import dataclass
def basis(a,b,ref):
    # Rest limbs point down the negative Z axis. The side vector fixes twist.
    z=unitrows(a-b)
    x=unitrows(np.cross(ref[:, :,1],z))
    y=np.cross(z,x)
    return np.stack((x,y,z),axis=2)
def solve(a,b,pole,r,t):
    vec=b-a;length=dist(vec);direction=unitrows(vec)
    distance=np.clip(length,abs(r-t)+.051,r+t-.086)
    axial=(r*r-t*t+distance**2)*.5/distance
    lateral=np.sqrt(np.maximum(0.,r*r-axial*axial))
    perp=unitrows(pole-direction*np.sum(direction*pole,axis=1)[:,None])
    j=a+direction*axial[:,None]+perp*lateral[:,None]
    return j,a+direction*distance[:,None],length-distance
def smooth(v,r=1.32):return gaussian_filter1d(v,r,axis=0,mode='nearest')
def pose(v,b,ready=False):
    scale=v.style.height
    bones=b['bones'].tolist()
    base=series([0,0,0])
    org=np.round(v.pos[0]).astype(float);org[2]=0
    table={};report={}
    def bind(name,p,r):
        assert np.isfinite(p).all() and np.isfinite(r).all(),name
        table[name]=(p,r)
    h=(Zhip-Zank)*scale
    zf=Zank*scale
    foot={}
    angles=smooth(v.yaw,1.6)
    a=mat3(angles)
    sway=v.sway+v.shift*(1.-v.active)*1.387
    clearance=dist(v.xy-v.feet[1][:,:2])
    root=v.pos+mult(a,np.column_stack([-.078*v.lean,sway,zeros(0)]))
    lateral=mat3(angles+v.counter*4.55+v.twist*.231,v.lean*.103,-.706*sway)
    z=Zhip*scale-1.226+v.heave*.618-v.lower+v.pos[:,2]+.22*v.breath
    for s in [-1,1]:
        xy=v.feet[s][:,:2]
        direction=v.feet[s][:,2]+s*6.4
        yaw=mat3(direction)
        d=v.ankle[s]
        pitch=mat3(direction,d,zeros(0))
        p=ground(*xy.T)
        sock=arr(0.,0.,zf)
        heel=np.column_stack((xy,p+v.lift[s]))
        ankle=heel+mult(pitch,sock)
        ankle[:,2]+=(np.maximum(0.,np.sin(np.radians(d)))*14.+np.maximum(0.,-np.sin(np.radians(d)))*7.6)*scale
        foot[s]=(ankle,yaw)
        delta=mult(lateral,arr(0,s*Leg*scale,0))
        hdist=dist((root+delta-ankle)[:,:2])
        limit=ankle[:,2]-delta[:,2]+np.sqrt(np.maximum(0.,(h-.227)**2-hdist**2))
        z=np.minimum(z,limit)
        bind('boot'+side(s),ankle,pitch)
        bind('shade'+side(s),np.column_stack((xy,p+.29)),yaw)
    root[:,2]=np.minimum(smooth(z,1.36),z+.06)
    bind('belt',root,lateral)
    shadow=root.copy();shadow[:,2]=v.pos[:,2]+.324
    bind('ground',shadow,a)
    pivot=root+mult(lateral,arr(0.,0.,scale*(Zback-Zhip)))
    torso=mat3(angles+v.twist-5.79*v.counter,v.lean,1.143*sway)
    neck=pivot+mult(torso,arr(.85,0.,Zhead-Zback)*scale)
    gaze=mat3(angles+v.twist+v.turn,v.tilt+.647*v.lean,-1.448*v.shift+.539*sway)
    bind('vest',pivot,torso)
    bind('head',neck,gaze)
    for s in [-1,1]:
        suff=side(s)
        ankle,yaw=foot[s]
        hip=root+mult(lateral,arr(0,s*Leg*scale,0))
        knee,out,err=solve(hip,ankle,mult(a,arr(1.,s*.136,0.)),(Zhip-Zknee)*scale,(Zknee-Zank)*scale)
        report['leg'+suff]=[round(float(err.max()),4),round(ts[err.argmax()],3)]
        bind('thigh'+suff,hip,basis(hip,knee,lateral));bind('shin'+suff,knee,basis(knee,ankle,yaw))
        shoulder=pivot+mult(torso,arr(0,s*Arm*scale,(Zshoulder-Zback)*scale))
        # The hands swing opposite to the travelling foot, with a relaxed elbow.
        ahead=np.einsum('ti,ti->t',ankle-hip,a[:,:,0])
        phi=np.radians(-np.clip(ahead*.881,-30.,30.))
        d=np.column_stack((57.31*np.sin(phi+.224),s*(4.128+1.66*v.shift),-56.1*np.cos(phi+.224)))
        desired=shoulder+mult(torso,d*scale)
        orient=mat3(zeros(0),-24.6-np.degrees(phi)*.847,zeros(s*2.41))
        records=v.grip[int(s>0)]
        for task in records:
            desired=mix(desired,task.xyz,task.alpha[:,None])
            # Body yaw has a slight inertial delay. The object in the grip is the
            # reference for the final wrist rotation even when changing direction.
            ori=mix(orient,a.transpose(0,2,1)@v.rot@task.orient,task.alpha[:,None,None])
            orient=Rotation.from_matrix(ori).as_matrix()
        upper=(Zshoulder-Zelbow)*scale;lower=(Zelbow-Zwrist)*scale
        # Translate a little at the clavicle for the forward part of the reach.
        req=dist(desired-shoulder)
        excess=smooth(np.maximum(req-upper-lower+1.712,0.),1.013)
        shoulder+=unitrows(desired-shoulder)*np.minimum(3.6,excess)[:,None]
        pole=mult(torso,arr(-.664,s*.79,-1.345))
        elbow,wrist,err=solve(shoulder,desired,pole,upper,lower)
        report['arm'+suff]=[round(float(err.max()),3),round(ts[err.argmax()],3)]
        for row in records:
            key='contact_'+row.note
            if np.max(row.alpha)<.8:continue
            e=np.abs(err)*row.alpha
            if not key in report or report[key][0]<e.max():report[key]=[round(float(e.max()),3),round(ts[e.argmax()],3)]
        bind('arm'+suff,shoulder,basis(shoulder,elbow,torso))
        bind('sleeve'+suff,elbow,basis(elbow,wrist,torso))
        bind('glove'+suff,wrist,a@orient)
        hands.assign(s,records,a@orient,wrist,scale,v.breath,bind)
    if 'tablet' in bones:bind('tablet',v.tablet.xyz,v.tablet.mat)
    return fmt(b,table,org),org,report
def fmt(b,transforms,org):
    bones=b['bones'].tolist()
    xyz=np.zeros((len(ts),len(bones),3),'f')
    mat=np.tile(np.eye(3,dtype='f'),(len(ts),len(bones),1,1))
    scale=np.ones_like(xyz)
    for k,key in enumerate(bones[1:],1):
        p,r,*more=transforms[key]
        xyz[:,k]=p-org
        mat[:,k]=r
        if more:scale[:,k]=more[0]
        assert np.isfinite(xyz[:,k]).all() and np.isfinite(r).all()
        if len(more)==0:
            assert abs(p[-1]-p[0]).max()<.3,(key,p[-1]-p[0])
            assert abs(r[-1]-r[0]).max()<.03,(key,r[-1]-r[0])
            mat[-1,k]=mat[0,k];xyz[-1,k]=xyz[0,k]
    return dict(b,xyz=xyz,mat=mat,scale=scale,fps=FPS)
def attach(b,more,sc=1.):
    assert more['bones'][0]=='root'
    keys=b['bones'].tolist()
    target=keys+[key for key in more['bones'] if key not in keys]
    out={}
    weights=np.zeros((len(b['p'])+len(more['p']),len(target)),'f')
    weights[:len(b['p']),:len(keys)]=b['weights']
    for i,name in enumerate(more['bones']):
        weights[len(b['p']):,target.index(name)]=more['weights'][:,i]
    out['weights']=weights;out['bones']=np.array(target)
    out['rest']=np.array(b['rest'].tolist()+[more['rest'][i]*sc for i,name in enumerate(more['bones']) if name not in keys],'f')
    for key in ['p','q','sm','a','uv','ids']:
        moredata=more[key]
        if key=='q':moredata=moredata+len(b['p'])
        if key=='p':moredata=moredata*sc
        out[key]=np.concatenate([b[key],moredata],axis=0)
    out['slots']=b['slots']
    return out
def accessories(st,ready=False):
    b=dict(np.load(cache/('face'+st.code+'.npz')))
    if st.id in (1,3):
        begin_rig({'root':[0,0,0],'sleeveL':[0.,-Arm,Zelbow]})
        with local([0,-Arm,91.23]):
            with link('sleeveL'):
                Z('gasket',0,0,0,5.15,5.999,14)
                B('protector',5.961,0.,0.,2.613,6.355,8.608,.711)
                B('glass',7.338,0.,.4,.247,5.31,6.129,.088)
                B('emerald',7.517,.16,-3.276,.159,1.733,.386)
            with link('sleeveL',1):label_patch(16,[7.479,0.,.38],5.137,6.467)
        return attach(b,collect(False),st.height)
    if st.id==5:
        begin_rig({'root':[0,0,0],'tablet':[0,0,0]})
        with link('tablet'):
            B('protector',0,0,0,18.84,26.11,1.604,.664)
            B('rubberized',0,0,-1.004,12.56,23.033,.759,.354)
            B('abs',0,0,.774,17.601,25.142,.619,.281)
            for s in [-1,1]:
                for j in [-1,1]:B('gasket',s*8.11,j*11.855,.081,3.894,3.287,2.403,.788)
            Z('emerald' if ready else 'amber',0.,-11.835,1.129,.083,.252,7)
        with link('tablet',1):label_patch(18 if ready else 17,[0.,0.,1.107],22.436,15.317,axis=2)
        return attach(b,collect(False),st.height)
    return b
def run_people(version='A',save=False,limited=None):
    group=actors()
    cycle=RigTrack(group)
    meta={};report={}
    for stid in range(len(group)+1):
        if limited!=None and stid not in limited:continue
        end=stid==len(group)
        if end:cycle.service(True)
        v=group[5 if end else stid];st=v.style
        body=accessories(st,end)
        name=st.code if not end else 'Signed'
        data,org,result=pose(v,body,end)
        mesh='SK_Shift'+name+version
        meta[name]=dict(mesh=mesh,origin=org.tolist(),style=st.id,title=st.title,slots=data['slots'].tolist())
        report[name]=result
        print(name,result,flush=True)
        if save:np.savez(cache/(mesh+'.npz'),**data)
    return meta,report,cycle
if __name__=='__main__':
    import sys
    run_people('A','--save' in sys.argv)

