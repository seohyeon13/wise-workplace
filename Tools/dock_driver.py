"""Seated SF01 worker. Steering knob, joystick, foot pedals and driver use
one set of local pivots, then ride the vehicle pose in dock_motion.
"""
import numpy as np
from types import SimpleNamespace
import crew_ik as ik
import crew_skin as sk
import shift_body
from shift_motion import swing,follow
from flow_geo import rot
from dock_motion import ts,t,mat3,series,mult,vec,window,BASE,cache

HIP=np.array([-77.,-2.,96.])
STEER=np.array([-33.,-10.,124.])
COLUMN=rot(-17.,1)
STICK=np.array([-46.,26.,93.])
LEVER=20.
PAD={-1:np.array([-27.,-19.,42.6]),1:np.array([-25.,14.,42.6])}
SCALE=.977
SPINNER=np.array([0.,-12.85,8.05])
HANDRAIL=np.array([-102.,48.,135.])
RAIL_YAW=132.
RAIL_TILT=-27.


def controls(v):
    lift=window(t,6.48,6.87,8.34,8.67)
    lower=window(t,33.22,33.58,35.47,35.81)
    tilt=window(t,8.50,8.86,9.54,9.88)-window(t,32.,32.41,33.09,33.41)
    lever=mat3(0.,-13.*lift+12.*lower,tilt*9.4)
    steer=COLUMN@mat3(v.grip)
    knob=STEER+mult(steer,SPINNER)
    stick=STICK+mult(lever,[0.,0.,LEVER])
    toe={-1:np.clip(-v.accel*np.sign(v.speed),0.,95.)*.096,
         1:np.clip(np.abs(v.speed)*.068+np.sign(v.speed)*v.accel*.044,0.,12.)}
    pedal={s:mat3(t*0.+s*8.2,-17.5+follow(val,2.1),0.) for s,val in toe.items()}
    return SimpleNamespace(lever=lever,steer=steer,knob=knob,stick=stick,pedal=pedal)


def solve_local(v,h=SCALE):
    controls_v=controls(v)
    twopi=2.*np.pi
    breath=np.sin(t*twopi/4.)*.83+np.cos(t*twopi/5.)*.17
    scan=window(t,9.23,10.82,15.49,17.52)
    scan-=window(t,35.59,36.69,41.08,42.84)
    guide=window(t,.12,2.47,8.03,9.46)+window(t,27.68,30.04,34.4,35.66)
    glance=window(t,17.55,18.06,18.52,19.37)-window(t,42.91,43.53,44.15,45.05)
    turn=window(t,24.51,26.56,27.14,28.45)-window(t,51.97,53.83,54.76,56.83)
    watch=window(t,57.47,58.69,58.98,59.97)
    acceleration=follow(v.accel,3.)
    load=v.fork-22.
    balance=follow(v.speed**2*v.curvature/101.,2.)
    vibration=.132*np.sin(t*2.*np.pi*2.4)*np.abs(v.speed)/181.
    braced=np.maximum(0.,scan)
    reach=window(t,9.95,11.13,16.08,17.58)
    half=np.sin(np.pi*reach)
    yaw=scan*20.+braced*9.+turn*5.7+glance*6.1
    lean=4.1+guide*5.56+.63*breath-.012*acceleration
    sway=-1.11*balance+1.5*guide
    waist=mat3(yaw*.16,2.+.56*breath,sway*.22)
    torso=mat3(yaw,lean,sway)
    gaze=mat3(102.*scan+12.*braced+37.6*turn+31.*glance-16.*watch+1.65*breath,
              4.+25.*guide+4.5*scan**2-.20*load+.85*breath,sway*1.25)
    root=HIP+vec(-.001*acceleration,.13*sway,.024*breath+.15*vibration)
    pivot=root+mult(waist,[0.,0.,h*(ik.Zback-ik.Zhip)])
    head=pivot+mult(torso,np.array([.85,0.,ik.Zhead-ik.Zback])*h)
    table={'belt':(root,waist),'vest':(pivot,torso),'head':(head,gaze)}
    # Place the garment's small contact cards on the footwell and seat.
    table['ground']=(root+vec(0.,0.,-10.65),waist)
    metrics={}
    def put(k,p,r):
        table[k]=(p,r)
    for s in (-1,1):
        name=ik.side(s)
        foot=controls_v.pedal[s]
        ankle=PAD[s]+mult(foot,[0.,0.,ik.Zank*h+.61])
        hip=root+mult(waist,[0.,ik.Leg*s*h,0.])
        knee,_,err=ik.solve(hip,ankle,series([1.,s*.117,.48]),h*(ik.Zhip-ik.Zknee),h*(ik.Zknee-ik.Zank))
        metrics['knee'+name]=float(np.abs(err).max())
        put('thigh'+name,hip,ik.basis(hip,knee,waist))
        put('shin'+name,knee,ik.basis(knee,ankle,foot))
        put('boot'+name,ankle,foot)
        put('shade'+name,series(PAD[s])+vec(0.,0.,.54),foot)
        # A swivel spinner lets the palm keep its orientation through a turn.
        if s<0:
            handle=controls_v.knob
            angle=5.+(handle[:,1]+23.)*.97+yaw*.26
            hand=COLUMN@mat3(angle)
        else:
            # Look over the shoulder and hold the rear grab bar on loaded
            # reverse. Clear the lever top before the wrist sweeps rearwards.
            handle=controls_v.stick+(HANDRAIL-controls_v.stick)*reach[:,None]
            handle+=vec(3.1*half,16.*half,5.5*half)
            hand=controls_v.lever@mat3((-6.+yaw*.34)*(1.-reach)+reach*RAIL_YAW-half*18.,-9.*half+RAIL_TILT*reach)
        pos=handle+mult(hand,np.array([-7.27,s*5.08,0.])*(h/.958))
        orient=hand@rot(-86.,1)
        shoulder=pivot+mult(torso,[0.,s*ik.Arm*h,(ik.Zshoulder-ik.Zback)*h])
        a=(ik.Zshoulder-ik.Zelbow)*h
        b=(ik.Zelbow-ik.Zwrist)*h
        excess=follow(np.maximum(0.,ik.dist(pos-shoulder)-a-b+2.01),1.2)
        metrics['reach'+name]=float(excess.max())
        shoulder+=ik.unitrows(pos-shoulder)*np.minimum(3.69,excess)[:,None]
        pole=mult(torso,[-.73,s*.7,-1.13])
        support=np.minimum(1.,reach+half)[:,None]
        if s>0:pole=pole*(1.-support)+np.array([-.23,.59,-1.])*support
        elbow,wrist,err=ik.solve(shoulder,pos,pole,a,b)
        metrics['wrist'+name]=float(ik.dist(wrist-pos).max())
        down=series([0.,0.,-1.])
        upper=swing(down,elbow-shoulder,1.)
        lower=swing(down,wrist-elbow,1.)
        rel=lower.transpose(0,2,1)@orient
        spin=np.degrees(np.arctan2(rel[:,1,0]-rel[:,0,1],rel[:,0,0]+rel[:,1,1]))
        spin=follow(np.clip(spin,-76.,76.)*.59,1.56)
        upper=upper@mat3(.21*spin)
        lower=lower@mat3(spin)
        if s>0:
            # Construct the sleeve from the palm rather than the down axis
            # when the wrist sweeps upward. This avoids a forearm flip.
            lower=swing(-orient[:,:,2],wrist-elbow,1.)@orient
        put('arm'+name,shoulder,upper)
        put('sleeve'+name,elbow,lower)
        put('glove'+name,wrist,orient)
        grip=1.-.95*(window(t,9.84,10.08,10.99,11.32)+window(t,15.96,16.25,17.46,17.82)) if s>0 else np.ones(len(ts))
        ik.hands.assign(s,[SimpleNamespace(note='driver',alpha=grip)],
                         orient,wrist,h,breath,put)
    return table,metrics


def make(v,revision):
    st=sk.getstyle(2)
    st.code='Loader'
    st.station='FL-01'
    st.height=SCALE
    # The driver's face and build vary, while the PPE and work clothes are SF01.
    shift_body.cuts['Loader']=('ch18',1.084,.99,1.045,.97)
    sk.palette['case']=(.072,.084,.088,.268,.442)
    body=shift_body.make(st)
    local,m=solve_local(v)
    print('operator fit',m)
    assert max(m['wristR'],m['wristL'],m['kneeL'],m['kneeR'])<.03
    world={k:(v.pos+mult(v.rot,p),v.rot@r) for k,(p,r) in local.items()}
    data=ik.fmt(body,world,np.zeros(3))
    data['mat'][:]=data['mat']@data.pop('alignment')
    name='SK_DockDriver'+revision
    np.savez(cache/(name+'.npz'),**data)
    return dict(mesh=name,origin=BASE.tolist(),slots=data['slots'].tolist(),station='FL-01',
                uniform='SF01',title='팔레트 이송',suitHeight=SCALE,metrics=m,
                driverMaterial='Quality')


if __name__=='__main__':
    from dock_motion import route
    v=route()
    D,m=solve_local(v)
    print(m)
    for k in ('head','shinL','bootR','armL','sleeveL','gloveL','sleeveR','gloveR'):
        xyz=D[k][0]
        print(k,xyz[0].round(2),xyz.min(0).round(1),xyz.max(0).round(1))
