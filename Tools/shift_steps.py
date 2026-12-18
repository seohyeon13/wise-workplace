"""Plan each individual footfall along a timed shop route.

Turning and lateral movement consume step time. A boot has exactly one
world-space anchor during support. Its next anchor is chosen for the middle
of the following support, with room for the other foot to pass.
"""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from types import SimpleNamespace
from crew_paths import (ts,FPS,route,rot,mat3,wrap,mix,ramp,gate,s_curve,
                        ground,degl,dist,travel_path,speed,side,styles,getstyle)

def actors():
    def field(width=0):
        return np.zeros((len(ts),width) if width else len(ts))
    return [steps(SimpleNamespace(style=getstyle(i),xy=field(2),yaw=field(),sway=field(),counter=field(),
            active=field(),heave=field(),feet={s:field(3) for s in [-1,1]},lift={s:field() for s in [-1,1]},
            ankle={s:field() for s in [-1,1]})) for i in range(len(styles))]

def directions(path,origin,target,clock,duration,length):
    # Include a short head start in the turn on leaving a work surface.
    delta=wrap(target-origin)
    base=origin+delta*s_curve(clock)
    seconds=duration*clock
    velocity=gaussian_filter1d(np.gradient(path,axis=0),.20*FPS,axis=0)
    heading=np.rad2deg(np.unwrap(np.deg2rad(degl(velocity))))
    heading+=360*round((origin-heading[0])/360)
    # Small relocations along a bench are side steps. No full spin in the
    # middle of a two-step move, even when the first step goes backwards.
    if length<95:return base
    turn=wrap(heading[0]-origin)
    if length<340. and abs(delta)<60.:
        along=np.degrees(np.arctan2(*(path[-1]-path[0])[::-1]))
        center=wrap(along-origin)
        if abs(center)>146.:
            return base+gate(clock,.00,.30,.69,1.)*wrap(center-180.)*.7
        heading=origin+center+np.clip(wrap(heading-along),-37.,37.)*.62
    # A smooth shoulder arc avoids a one-step 180 degree pivot. The feet
    # receive their own contact headings and do not rotate with the spine.
    goal=heading[-1]+wrap(target-heading[-1])
    front=min(.455*duration,.47+abs(turn)*.0055)
    back=min(.455*duration,.47+abs(goal-heading[-1])*.0055)
    first=mix(origin,heading,ramp(seconds,0.,front))
    return mix(first,goal,ramp(seconds,duration-back,duration))

def contacts(path,angles,phases,count,scale,sign):
    sidevec=mat3(angles)[:,:2,1]
    def point(at,s,last):
        index=np.interp(at,phases,np.arange(len(phases)))
        angle=np.interp(at,phases,angles)
        lateral=rot(angle)[:2,1]
        pos=np.array([np.interp(index,np.arange(len(phases)),a) for a in path.T])
        if last:return np.r_[pos+rot(angle)[:2,:2]@[s*2.17,s*10.72*scale],angle]
        interval=(phases>=at-.674)&(phases<=at+.72)
        # Offset the leading step to the outside of the arc. The sole and
        # the knee must remain on their own side of the moving pelvis.
        ref=sidevec[interval]*s
        gap=np.einsum('ij,ij->i',path[interval]-pos,ref)+7.13*scale
        reach=np.maximum(.56,ref@(lateral*s))
        width=max(7.94*scale,np.max(gap/reach))
        return np.r_[pos+lateral*s*width,angle]
    result=[]
    for k in range(count):
        s=sign*(-1 if k%2 else 1)
        at=count if k>=count-2 else k+1.44
        result.append((s,point(at,s,k>=count-2)))
    return result

def steps(v):
    # Keep every appointment, workstation and delivery time authored for the
    # line. Only path timing between waypoints, heading and footwork change.
    st=v.style
    start,paths=route(st.code)
    current=np.array(start,float)
    scale=st.height
    v.yaw[:]=current[2]
    v.xy[:]=current[:2]
    for k in ('sway','heave','counter','active'):
        getattr(v,k)[:]=0.
    v.roll=np.zeros(len(ts))
    v.phase=np.zeros(len(ts))
    v.swing={-1:np.zeros(len(ts)),1:np.zeros(len(ts))}
    v.walk=np.zeros(len(ts))
    v.strikes=[]
    v.shiftSpeed=np.zeros(len(ts))
    for s in (-1,1):
        v.feet[s][:]=current+rot(current[2])@[2.17*s,s*10.72*scale,0.]
        v.lift[s][:]=0.
        v.ankle[s][:]=0.
    for j,(a,b,end,via) in enumerate(paths):
        # Work exclusively on samples of this trip. Stance anchors are
        # held between trips, including through a loop at 120 seconds.
        first=int(np.floor(a*FPS))
        last=int(np.ceil(b*FPS))
        cut=slice(first,last+1)
        clock=np.clip((ts[cut]-a)/(b-a),0,1)
        duration=b-a
        end=np.asarray(end,float)
        points=np.array([current[:2],*via,end[:2]])
        hd=degl(np.diff(points,axis=0))
        swingin=abs(wrap(hd[0]-current[2]))
        swingout=abs(wrap(end[2]-hd[-1]))
        free=min(.177*duration,.70)
        start_delay=free*(.27+.71*ramp(swingin,72.,151.))
        end_delay=free*(.51+.49*ramp(swingout,74.,143.))
        run=duration-start_delay-end_delay
        rolling=np.clip((clock*duration-start_delay)/run,0.,1.)
        path,length=travel_path(points,speed(rolling,min(.25,.56/run)),68 if duration>5. else 46)
        angles=directions(path,current[2],end[2],clock,duration,length)
        v.yaw[cut]=angles
        v.yaw[last:]=angles[-1]
        v.xy[cut]=path
        v.xy[last:]=end[:2]
        # Share the step budget between turning, distance, and ordinary cadence.
        forward=mat3(angles)[:,:2,0]
        right=mat3(angles)[:,:2,1]
        delta=np.gradient(path,axis=0)*FPS
        rate=np.gradient(angles)*FPS
        along=np.einsum('ij,ij->i',delta,forward)
        across=np.einsum('ij,ij->i',delta,right)
        size=dist(delta)
        straight=np.clip(along/(size+.01),-1.,1.)
        load=np.hypot(along/(55.*scale),across/(34.*scale))
        rategoal=np.hypot(load,np.abs(rate)/60.)
        cadence=np.minimum(2.77,np.maximum(rategoal,1.54+.34*np.clip(size/100.,0.,1.)))
        effort=np.cumsum(np.r_[0.,.5*(cadence[1:]+cadence[:-1])])/FPS
        n=max(3,int(np.ceil(effort[-1])))
        # Put the last, closing step on the trailing side.
        sign0=np.mean(across[clock<.35])+.125*np.mean(rate[clock<.35])
        sign1=np.mean(across[clock>.66])-.125*np.mean(rate[clock>.66])
        if abs(sign0)>8 and abs(sign1)>8 and (sign0*sign1>0)!=(n%2==0) and n+1<2.65*duration:n+=1
        phases=effort*(n/effort[-1])
        # The foot on the inside leads a turn, the outer foot then catches up.
        initial=sign0
        sign=1 if initial>0 else -1
        if abs(initial)<4.:sign=(-1)**(j+st.id)
        sequence=contacts(path,angles,phases,n,scale,sign)
        amp=np.clip(size/104.,.36,1.)
        alpha=s_curve(np.minimum(phases,n-phases)/.84)
        phase=phases*np.pi
        # At the centre of the swing the weight is over the *other* foot.
        v.sway[cut]=-sign*np.sin(phase+.04)*alpha*(2.16+.32*(1-amp))
        v.heave[cut]=alpha*amp*(.07-1.51*np.cos(phase*2.-.69))
        v.roll[cut]=sign*np.sin(phase-.31)*alpha*2.25
        v.counter[cut]=sign*np.cos(phase-.09)*alpha*amp*straight
        v.active[cut]=alpha*amp
        v.walk[cut]=alpha*straight
        v.shiftSpeed[cut]=size
        v.phase[cut]=((phases+.069)*.5+(.5 if sign<0 else 0))%1.
        for k,(s,target) in enumerate(sequence):
            # Double support occupies ~14 percent of the step. No foot
            # slides while stationary, including on a slow production turn.
            u=np.clip((phases-k-.018)/.944,0.,1.)
            source=v.feet[s][first]
            if k>1:source=sequence[k-2][1]
            mask=(phases>=k)&(phases<k+2.001)
            if k==n-1:mask|=phases>=k
            stride=dist(target[:2]-source[:2])
            mixin=speed(u,.291)
            ref=mix(source[None],target[None],mixin[:,None])
            lateral=np.einsum('ij,ij->i',ref[:,:2]-path,right)*s
            swing=np.sin(np.pi*u)**2
            # Heel curves outward slightly as it passes the stance boot.
            extra=1.72*swing+np.maximum(0.,7.12*scale-lateral)*gate(u,0.,.187,.826,1.)
            ref[:,:2]+=right*extra[:,None]*s
            v.feet[s][cut][mask]=ref[mask]
            v.feet[s][last:]=target
            stride_dir=(target[:2]-source[:2])@rot(.5*(target[2]+source[2]))[:2,0]
            gain=np.clip(stride_dir/(93.*scale),-.54,1.)
            if stride<2.6 and abs(target[2]-source[2])<12:continue
            # Toe off before the swing, heel first on landing. For a
            # backwards step the heel and toe reverse their roles.
            upper=3.45+np.clip(stride/105.,0.,1.)*4.75
            v.lift[s][cut]+=upper*np.sin(np.pi*u)**1.76*(1.+.31*np.cos(np.pi*u))
            v.swing[s][cut]+=swing
            v.ankle[s][cut]+=gain*(30.*gate(phases,k-.216,k+.209,k+.232,k+.627)-
                                    10.6*gate(phases,k+.47,k+.795,k+.882,k+1.09))
            when=float(np.interp(k+.95,phases,ts[cut]))
            v.strikes.append((when,'boot'+side(s),float(np.clip(stride/64.,.44,1.04))))
        current=np.r_[end[:2],angles[-1]]
    v.pos=np.column_stack((v.xy,ground(*v.xy.T)))
    v.rot=mat3(v.yaw)
    for s in [-1,1]:
        # Ease the shoe rotation through toe-off and heel contact. The
        # ball of the planted foot never translates during this pivot.
        theta=np.degrees(np.unwrap(np.radians(v.feet[s][:,2])))
        v.feet[s][:,2]=gaussian_filter1d(theta,2.03,mode='nearest')
        v.ankle[s]=gaussian_filter1d(v.ankle[s],.82,mode='nearest')
    return v

if __name__=='__main__':
    for v in actors():
        relative=v.rot[:,:2,1]
        a,b=v.feet[-1],v.feet[1]
        s=np.einsum('ij,ij->i',b[:,:2]-a[:,:2],relative)
        twist=np.maximum(abs(wrap(a[:,2]-v.yaw)),abs(wrap(b[:,2]-v.yaw)))
        d=np.maximum(dist(a[:,:2]-v.xy),dist(b[:,:2]-v.xy))
        print(v.style.code,len(v.strikes),'steps','rate',round(np.max(abs(np.gradient(v.yaw)*FPS))),
              'gap',round(s.min(),2),'at',round(ts[s.argmin()],2),'twist',round(twist.max(),2),
              'reach',round(d.max(),2),'at',round(ts[d.argmax()],2))
