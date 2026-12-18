"""Analytic body blocking for the case re-enactments. Coordinates are centimetres.
The same tagged shift meshes, bind pose, PPE, hands and boot profile are used
by the floor and by the playback component. No stock film is involved.
"""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
from scipy.interpolate import PchipInterpolator
from crew_hands import hand_frames
from crew_skin import Zhip,Zank,Zknee,Zhead,Zback,Zshoulder,Zelbow,Zwrist,Arm,Leg,side,styles
from player_body import elbow_bind
import math
FPS=30
DURATION=13.
T=np.arange(round(DURATION*FPS)+1)/FPS
N=len(T)
TAU=math.pi*2.
sin=np.sin;cos=np.cos
ARR=np.asarray
def frames(v):
    v=np.asarray(v,'d')
    return np.full(N,v) if not v.ndim else np.broadcast_to(v,(N,3)).copy() if v.shape==(3,) else v
def V(x=0.,y=0.,z=0.):return np.stack(np.broadcast_arrays(x,y,z,T)[:3],axis=1).astype('d')
def col(k):return np.array(k)[...,None]
def dot(x,y):return np.sum(np.asarray(x)*y,-1)
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(1.e-8,col(norm(x)))
def apply(R,v):return np.einsum('tij,tj->ti',R,v) if np.ndim(v)>1 else R@v
def ang(yaw=0.,pitch=0.,roll=0.):return Rotation.from_euler('ZYX',V(yaw,pitch,roll),degrees=True).as_matrix()
def rx(q):return ang(0,0,q)
def ry(q):return ang(0,q,0)
def rz(q):return ang(q)
def mix(x,y,a):
    return np.asarray(x)+(np.asarray(y)-x)*(col(a) if np.ndim(x)>1 or np.ndim(y)>1 else np.asarray(a))
def ramp(t0,t1,t=T):return np.clip((t-t0)/(t1-t0),0.,1.)
def ease(t0,t1,t=T):
    a=ramp(t0,t1,t)
    return a*a*(3.-2.*a)
def bell(a,b,c,d):return ease(a,b)*(1.-ease(c,d))
def bump(t,width=.17):return np.exp(-.5*((T-t)/width)**2.)
def through(*pts):
    s=[p[0] for p in pts]
    return PchipInterpolator(s,np.array([p[1] for p in pts],'d'),axis=0)(np.clip(T,s[0],s[-1]))
def travel_curve(t0,t1,lead=.126):
    assert 0.<lead<.49 and t0<t1
    s=ramp(t0,t1)
    a=np.minimum(s,1.-s)
    d=np.where(a<lead,.5*a*a/lead,a-.5*lead)/(1.-lead)
    return np.where(s<.5,d,1.-d)
def swing(a,b):
    axis=np.cross(a,b)
    return Rotation.from_rotvec(unit(axis)*col(np.arctan2(norm(axis),dot(a,b)))).as_matrix()
def plane(z,y):
    z=unit(z)
    x=unit(np.cross(y,z))
    yy=np.cross(z,x)
    return np.stack((x,yy,z),axis=-1)
def solve(a,b,pole,u,v):
    delta=b-a;L=norm(delta);ax=unit(delta)
    length=np.clip(L,abs(u-v)+.08,u+v-.08)
    m=(u*u-v*v+length*length)/length*.5
    lateral=np.sqrt(np.maximum(0.,u*u-m*m))
    perp=unit(pole-ax*col(dot(ax,pole)))
    return a+ax*col(m)+perp*col(lateral),a+ax*col(length),L-length
def serialize(p,r,scale=None):
    q=Rotation.from_matrix(r).as_quat()
    q[1:]*=np.where(np.cumsum(np.sum(q[1:]*q[:-1],axis=1)<0)%2,-1.,1.)[:,None]
    v=[frames(p),q]
    if scale is not None:
        sc=frames(scale)
        v.append(np.repeat(sc[:,None],3,axis=1) if sc.ndim==1 else sc)
    a=np.column_stack(v).astype('<f')
    if not np.isfinite(a).all():raise ValueError('non-finite track')
    return a
def rotate_about(pos,pivot,rot):
    return apply(rot,frames(pos)-frames(pivot))+frames(pivot)
def writing_frame(yaw):
    # Calibrated from the same three-point glove grip as the press hall
    # (workcell_motion). The nib, not the wrist, is the contact reference.
    grip=rz(-12.40781)@ry(4.43607)@rx(54.64369)@ry(-90.)
    nib=apply(np.transpose(grip,(0,2,1)),[9.59958,-6.71509,-6.86930])
    barrel=swing(V(0,0,1),unit(V(-.42384,-.09738,1.)))
    frame=rz(yaw)
    return frame@grip,nib,frame@barrel
def steer(a,b,amount):
    rel=Rotation.from_matrix(np.transpose(a,(0,2,1))@b).as_rotvec()
    return a@Rotation.from_rotvec(rel*col(amount)).as_matrix()
INITIAL,CORRECT=elbow_bind()
SCALE={v[0]:v[3] for v in styles}
class Human:
    """Arm goals are grip points in the same frame as the apparatus. A bend
    target is used for every elbow and knee. Feet are planted between swings."""
    def __init__(self,role,pos,yaw=-90.,lean=5.,low=0.,turn=0.,tilt=9.,roll=0.,twist=0.,sway=0.,gait=0.,start=0.,stop=13.1,width=12.,toe=5.,phase=0.,gaze=None,walking=None,curved=None,sole_shift=None,knee_splay=.09):
        self.role=role;self.h=SCALE[role];self.ch={};self.pins={}
        self.start=start;self.stop=stop
        h=self.h
        self.yaw=frames(yaw);self.rot=rot=ang(yaw)
        p=frames(pos).copy()
        self.phase=phase+len(role)*.317
        breathe=self.breath=sin(T*1.93+self.phase)
        balance=sin(T*.761+self.phase+.56)
        self.gait=frames(gait)
        self.fwd=fwd=rot[:,:,0]
        self.right=right=rot[:,:,1]
        ankle={};sole={};shoe={};heave=0
        if walking:
            # Use constant-speed contact timing, smooth end bands, no root skating.
            startt,endt,dist=walking[:3]
            steps=int(walking[3]) if len(walking)>3 else max(2,round(abs(dist)/54.))
            period=(endt-startt)/steps
            dv=travel_curve(startt,endt,walking[4] if len(walking)>4 else .126)
            walkwave=sin((T-startt)*math.pi/period)
            f=bell(startt-.11,startt+.22,endt-.195,endt+.12)
            self.gait=walkwave*f
            heave=-1.64*f*(1.-walkwave**2)
            sway=frames(sway)-self.gait*2.45
        if curved:
            # For a curved track p and yaw are already sampled. A foot
            # advances only during its own interval and stays fixed in the
            # world while the torso turns after the moving hand target.
            ta,tb,steps=curved
            times=np.linspace(ta,tb,steps+1)
            phase=(T-ta)/(tb-ta)*steps*math.pi
            move=bell(ta-.06,ta+.165,tb-.16,tb+.06)
            self.gait=sin(phase)*move
            heave=-1.56*move*(1.-self.gait**2)
            sway=frames(sway)-2.4*self.gait
        for s in [-1,1]:
            offset=V(toe*s,s*width,0)
            foot=p+apply(rot,offset)
            swing=0.
            if walking:
                dd=T*0.
                for j in range(steps):
                    if j%2!=int(s>0):continue
                    a=startt+j*period
                    u=ramp(a-period*.114,a+period*1.111)
                    v=u*u*(3.-2.*u)
                    dst=float(np.interp(a+period*1.525,T,dv))
                    if j+2>=steps:dst=1.
                    dd=mix(dd,dst,v)
                    swing=swing+np.sin(u*np.pi)**1.44
                foot+=fwd*col(dd*dist)
            foot_yaw=self.yaw
            if curved:
                pos0=frames(foot[0])
                foot_yaw=frames(self.yaw[0])
                for j in range(steps):
                    if j%2!=int(s>0):continue
                    lo,hi=times[j],times[j+1]
                    u=ramp(lo-.045,hi+.045)
                    q=u*u*(3.-2.*u)
                    at=tb if j+2>=steps else hi+.5*(hi-lo)
                    i=int(np.argmin(np.abs(T-at)))
                    pos0=mix(pos0,foot[i],q)
                    foot_yaw=mix(foot_yaw,self.yaw[i],q)
                    swing=swing+np.sin(math.pi*u)**1.48
                foot=pos0
            if sole_shift is not None and s in sole_shift:
                foot=foot+frames(sole_shift[s])
            sole[s]=foot
            shoe[s]=ang(foot_yaw+s*5.6,swing*8.)
            ankle[s]=foot+V(0,0,Zank*h+5.51*swing)
        if walking:p+=fwd*col(dv*dist)
        lean=frames(lean)+.52*breathe
        sway=frames(sway)+.625*balance
        pelvis=ang(self.yaw+frames(twist)*.22+1.3*self.gait,lean*.19,frames(roll)*.24-.42*sway)
        aim=p+apply(rot,V(-.093*lean+.34*breathe,sway,0.))
        aim[:,2]+=(Zhip-.74)*h+heave-frames(low)+.18*breathe
        axes={s:apply(pelvis,[0,Leg*h*s,0]) for s in (-1,1)}
        for s in [-1,1]:
            d2=np.sum((ankle[s][:,:2]-(aim[:,:2]+axes[s][:,:2]))**2,axis=1)
            top=ankle[s][:,2]-axes[s][:,2]+np.sqrt(np.maximum(.01,((Zhip-Zank-.24)*h)**2-d2))
            aim[:,2]=np.minimum(aim[:,2],top)
        lim=aim[:,2].copy()
        for j in range(-5,6):lim=np.minimum(lim,aim[np.clip(np.arange(N)+j,0,N-1),2]+.185*j*j)
        aim[:,2]=np.minimum(aim[:,2],gaussian_filter1d(lim,1.23,mode='nearest'))
        self.ch['belt']=aim,pelvis
        self.ch['ground']=V(aim[:,0],aim[:,1],p[:,2]+.28),rot
        self.torso=torso=ang(self.yaw+twist-self.gait*3.33,lean,frames(roll)+balance*.618)
        b=aim+apply(pelvis,[0.,0.,h*(Zback-Zhip)])
        self.ch['vest']=b,torso
        self.shoulder={s:b+apply(torso,[0.,s*Arm*h,(Zshoulder-Zback)*h]) for s in [-1,1]}
        head=b+apply(torso,[.85*h,0.,(Zhead-Zback)*h])
        if gaze is not None:
            d=frames(gaze)-(head+V(0.,0.,8.))
            look=np.degrees(np.arctan2(d[:,1],d[:,0]))
            turn=np.clip((look-self.yaw+180.)%360-180.,-64.,64.)
            tilt=np.clip(-np.degrees(np.arctan2(d[:,2],norm(d[:,:2])))*.72,-42.,55.)-.41*lean
        self.ch['head']=head,ang(self.yaw+turn+1.63*balance,frames(tilt)+.53*lean+.21*breathe,frames(roll)*.49-.611*balance)
        for s in [-1,1]:
            k=side(s)
            base=aim+axes[s]
            # Let the knee track the outside of a floor load while feet stay planted.
            pole=fwd+s*col(frames(knee_splay))*right
            knee,_,er=solve(base,ankle[s],pole,(Zhip-Zknee)*h,(Zknee-Zank)*h)
            self.ch['thigh'+k]=(base,plane(base-knee,pelvis[:,:,1]))
            self.ch['shin'+k]=(knee,plane(knee-ankle[s],shoe[s][:,:,1]))
            self.ch['boot'+k]=(ankle[s],shoe[s])
            self.ch['shade'+k]=(sole[s]+V(0,0,.3),rot)
        self.error={}
    def hand(self,s,goal=None,amount=1.,pose='driver',normal=None,aim=None,elbow=None,strict=False,arc=4.,grasp=None,pen=None,hold_frame=None):
        k=side(s);h=self.h
        shoulder=self.shoulder[s].copy()
        a=(Zshoulder-Zelbow)*h;b=(Zelbow-Zwrist)*h
        alpha=frames(amount if goal is not None else 0.)
        q=col(alpha)
        f=self.fwd;outer=self.right*s;down=V(0,0,-1.)
        upper=unit(apply(self.rot,V(-.14+.016*self.breath+.263*self.gait*s,.129*s,-1.)))
        lower=unit(apply(self.rot,V(.269+.019*self.breath+.269*self.gait*s,-.018*s,-1.)))
        free=shoulder+a*upper+b*lower
        rest=swing(down,lower)@self.rot@ang(-s*14.+.9*self.breath,-3.1)
        shapes=[(pose,alpha)]
        if pen is not None:
            yaw,writing=pen
            fixed,nib,_=writing_frame(yaw)
            shapes.append(('write',writing*alpha))
        if pose=='sheet' and hold_frame is not None:
            # Return the thumb from under the sheet before the hand
            # opens flat against the cabinet.
            shapes.append(('steady',alpha*(1.-frames(hold_frame[1]))))
        pointer=hand_frames(s,shapes,N,self.breath)
        if grasp is not None:pad=frames(grasp)*h
        elif pose in ('indicate','buttons','screen'):pad=pointer['IndexTip'][0]*h
        elif pose in ('steady','flat','greeting','send','close'):pad=V(0,-s*2.52,-10.4)*h
        else:pad=V(.79,-s*3.61,-7.74)*h
        if pen is not None:pad=mix(pad,nib*h,writing)
        touch=free if goal is None else frames(goal)
        direct=frames(aim) if aim is not None else touch-shoulder+V(0,0,14.)
        normal=outer if normal is None else frames(normal)
        stance=unit(-.65*f+.842*outer+1.24*down) if elbow is None else unit(frames(elbow))
        support=shoulder+(1.73*f+.78*V(0,0,1.))*q
        for j in range(7):
            ortho=normal*s
            keyframe=plane(-unit(direct),ortho)
            if pen is not None:keyframe=steer(keyframe,fixed,writing)
            if hold_frame is not None:keyframe=steer(keyframe,*hold_frame)
            if goal is None:keyframe=rest
            reached=touch-apply(keyframe,pad)
            desired=mix(free,reached,alpha)+(outer*3.15-arc*down)*q*(1.-q)*4.
            extra=np.clip(norm(desired-support)-a-b+1.25,0.,4.2)
            base=support+unit(desired-support)*col(extra)
            elb,wrist,error=solve(base,desired,unit(mix(-f+.27*outer+.18*down,stance,alpha)),a,b)
            if goal is not None:
                if aim is None:
                    direct=unit(direct)*.232+.768*unit(touch-elb)
                else:
                    # Match the grip point without demanding that an extended
                    # hand bend backwards against its forearm.
                    u=unit(direct)
                    v=unit(wrist-elb)
                    theta=np.arccos(np.clip(dot(u,v),-1.,1.))
                    axis=unit(np.cross(u,v))
                    direct=apply(Rotation.from_rotvec(axis*col(np.maximum(0.,theta-.76)*.84)).as_matrix(),u)
        if goal is None:orient=rest
        else:
            delta=np.transpose(rest,(0,2,1))@keyframe
            vec=Rotation.from_matrix(delta).as_rotvec()
            # Continue through pi during an arm lift instead of reversing wrist roll.
            if np.any((alpha>0)&(alpha<1)):
                for j in range(1,N):
                    if .001<alpha[j]<.999 and np.dot(vec[j],vec[j-1])<0 and norm(vec[j])>2.6:vec[j]*=(1.-2.*math.pi/max(norm(vec[j]),1.e-3))
            orient=rest@Rotation.from_rotvec(vec*q).as_matrix()
        if goal is not None:
            # Limit extension while a hand is in transit. Smoothing signed
            # quaternions removes the pronation flip near a vertical reach.
            phi=Rotation.from_matrix(orient).as_quat()
            phi[1:]*=np.where(np.cumsum(dot(phi[:-1],phi[1:])<0.)%2,-1.,1.)[:,None]
            smoothed=gaussian_filter1d(phi,1.88,axis=0,mode='nearest')
            orient=Rotation.from_quat(smoothed).as_matrix()
            # Measure bend at the middle knuckle, not the palm's up vector.
            vec=unit(apply(orient,pointer['Middle1'+k][0]))
            arm=unit(wrist-elb)
            angle=np.arccos(np.clip(dot(vec,arm),-1.,1.))
            shift=unit(np.cross(vec,arm))*col(np.maximum(0.,angle-(.71+.19*alpha)))
            orient=Rotation.from_rotvec(shift).as_matrix()@orient
            if pen is not None:
                # Preserve the calibrated finger triangle until the pen
                # is put back in its holder. Idle hands retain their swing.
                orient=steer(orient,fixed,writing*alpha**3)
            if hold_frame is not None:
                fixed,roll_in=hold_frame
                orient=steer(orient,fixed,roll_in*alpha**3)
        high=swing(down,elb-base)@self.rot
        fore=swing(down,wrist-elb)@self.rot
        if pose=='phone':
            # When the forearm passes straight through vertical on lifting
            # and lowering, down-to-up has no unique twist. Use the elbow
            # plane in the wearer's frame as the continuous axial reference.
            fore=plane(elb-wrist,self.right)
        rel=np.transpose(fore,(0,2,1))@orient
        # Blend the forearm's axial twist continuously. A hard clamp of
        # atan2 jumps from +84 to -84 when the palm turns through 180 deg.
        # The sine projection fades naturally near an antiparallel grip.
        sine=rel[:,1,0]-rel[:,0,1]
        cosine=rel[:,0,0]+rel[:,1,1]
        twist=sine/np.maximum(.29,np.hypot(sine,cosine))
        roll=gaussian_filter1d(61.5*np.tanh(1.23*twist),1.81,mode='nearest')
        self.ch['arm'+k]=(base,high@rz(roll*.231))
        self.ch['sleeve'+k]=(elb,fore@rz(roll))
        self.ch['glove'+k]=(wrist,orient)
        for name,(dots,rots) in pointer.items():
            if not name.endswith('Tip'):self.ch[name]=(wrist+apply(orient,dots*h),orient@rots)
        self.pins[s]=wrist+apply(orient,pad)
        err=np.where((alpha>.985)&(T>=self.start)&(T<=self.stop),np.maximum(0.,error),0.)
        if goal is not None and err.max()>1.1:
            self.error[k]=[round(float(err.max()),1),round(float(T[err.argmax()]),2)]
            if strict:assert err.max()<2.25,self.error
        return self.pins[s]
    def finish(self):
        for s in [-1,1]:
            if s not in self.pins:self.hand(s)
        return self
    def transform(self,pivot,rot,add=(0,0,0)):
        self.finish();pivot=frames(pivot);add=frames(add)
        for k,(p,r) in self.ch.items():self.ch[k]=(rotate_about(p,pivot,rot)+add,rot@r)
        for s in self.pins:self.pins[s]=rotate_about(self.pins[s],pivot,rot)+add
        return self
    def export(self):
        self.finish()
        bones=[k for k in INITIAL if k!='root']
        if self.role=='Service':
            bones.append('tablet')
            self.ch['tablet']=V(0,0,-599),rz(0.)
        assert all(k in self.ch for k in bones),set(bones)-set(self.ch)
        buf=[serialize(self.ch[k][0],self.ch[k][1]@CORRECT[k] if k in CORRECT else self.ch[k][1]) for k in bones]
        return bones,np.concatenate(buf,axis=1)

class RigTrack:
    """Retimed motion for one of the paired NPC truck/driver skeletal meshes."""
    def __init__(self,role,path,time,offset=(0.,0.,0.),yaw=0.,except_for=(),start=0.,stop=14.):
        from scipy.spatial.transform import Slerp
        self.role=role
        self.start=start;self.stop=stop
        self.error={};self.tracks={}
        with np.load(path,allow_pickle=False) as data:
            xyz,rotation=data['xyz'],data['mat']
            stamps=np.arange(len(xyz))/float(data['fps'])
            idx=frames(time)*float(data['fps'])
            first=np.clip(np.floor(idx).astype('i'),0,len(xyz)-2)
            interp=np.clip(idx-first,0.,1.)
            rotor=ang(yaw)
            for j,k in enumerate(data['bones'].tolist()):
                if j==0:continue
                if k.startswith(except_for):
                    self.tracks[k]=(V(0.,0.,-1700),rz(0.))
                    continue
                x=mix(xyz[first,j],xyz[first+1,j],interp)
                R=Slerp(stamps,Rotation.from_matrix(rotation[:,j]))(time).as_matrix()
                self.tracks[k]=apply(rotor,x)+frames(offset),rotor@R
    def export(self):
        return list(self.tracks),np.concatenate([serialize(*q) for q in self.tracks.values()],axis=1)
