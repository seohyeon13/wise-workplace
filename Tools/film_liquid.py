"""Keyed liquid silhouettes, calculated in real world centimetres."""
from film_core import *
def falling_stream(s,label,rim,direction,start,end,floor,radius):
    # Emission times are independent of playback speed. Follow a parcel
    # from the rim until it hits the grate. This avoids a rigid line.
    speed=133.+8.16*sin(T*8.4)+3.17*sin(T*17.)
    v=direction*col(speed)
    gravity=981.
    rise=np.maximum(0.,rim[:,2]-floor)
    total=(v[:,2]+np.sqrt(v[:,2]**2+2.*gravity*rise))/gravity
    def delayed(p,x):
        return np.stack([np.interp(x,T,c) for c in p.T],axis=-1)
    def point(f):
        age=total*f
        launch=np.clip(T-age,start,end)
        # Re-evaluate the duration at the launch time.
        age=np.interp(launch,T,total)*f
        launch=np.clip(T-age,start,end)
        p=delayed(rim,launch)+delayed(v,launch)*col(age)
        p+=V(.22*sin(31.*launch)*f,.31*sin(36.*launch)*f,-.5*gravity*age**2)
        return p,launch,age
    m=15
    def shape(j):
        f=j/m
        a,launch,age=point(f)
        width=radius*(.27+.73*ease(start,start+.28,launch))*(1.-.37*f)
        width*=.93+.088*sin(launch*29.)+.037*sin(launch*56.)
        return a,width,age
    first=round(start*30)
    last=round(end*30)
    for j in range(m):
        a,w,age=shape(j)
        b,w1,_=shape(j+1)
        t0=start+age[first]
        t1=end+age[last]+.026
        mid,r,d=strip_to(a,b,1.)
        sc=d*V(1.066,1.11*w,w)
        with s.prop(label+' %02d'%j,mid,r,sc,t0,t1,False):
            X('wetSkin',0.,0.,0.,1.,1.,19,cap=False,r2=.96)
            X('day',0.,-.37,.911,1.02,.059,6,r2=.051)
            X('coolGlass',0.,.662,-.735,1.02,.129,6,r2=.104)
    splash,stamp,age=point(1.)
    for j in range(25):
        age0=start+(end-start)*(j+.17)/25.
        rim0=delayed(rim,[age0])[0]
        vel=delayed(v,[age0])[0]
        vel+=np.array([s.rng.uniform(-13.,12.),s.rng.uniform(-11.,6.),s.rng.uniform(-17.,14.)])
        t=(vel[2]+np.sqrt(vel[2]**2+2.*gravity*max(0.,rim0[2]-floor)))/gravity
        a=np.clip(T-age0,0.,t)
        p=rim0+col(a)*vel+V(0.,0.,-.5*gravity*a**2)
        stretch=V(.21,.27,.46)*s.rng.uniform(.67,1.26)
        with s.prop(label+' 방울 %02d'%j,p,rx(-37.),stretch,age0+.08,age0+t,False):
            from field_liquid import bead
            bead(mini=True)
    return splash


def dosing_leak(s):
    from field_liquid import RIM,DZ,bead
    # The live trickle continues independently while the worker is on
    # duty. A cinematic replay owns these same two positions exclusively.
    for k in (9,10):
        s.suppress('S08 · seepage %d'%k)
        s.channel[-1]['incidentOnly']=True
    stamps=[.46,1.18,1.99,2.89,3.751,4.624,5.376,6.161,6.98,7.677,8.41,9.081,9.89,10.72,11.48,12.12]
    last=.0
    for j,split in enumerate(stamps):
        size=.952+s.rng.random()*.14
        grow=ease(last,split-.031)
        neck=ease(split-.186,split)
        # The drop stretches while it is attached. The next drop starts
        # behind the flange at the instant this one detaches.
        r=(.22+.78*grow)*size
        h=(.103+.897*grow+.304*neck)*size
        with s.prop('맺힌 방울 %02d'%j,RIM-[0.,0.,.214],None,V(r,r,h),last,split,False):
            bead(neck=True)
        s.channel[-1]['incidentOnly']=True
        last=split
        d0=2.23*size
        duration=math.sqrt((DZ-d0-.44)/490.5)
        t=np.clip(T-split,0.,duration)
        wx=s.rng.uniform(2.68,4.13)
        wy=s.rng.uniform(16.7,18.5)
        pt=RIM+V(wx*t,wy*t,-d0-490.5*t*t)
        # Surface tension rounds out the neck, followed by a short damped
        # oscillation. The secondary satellite is physically much smaller.
        squeeze=1.+.35*(1.-ease(split,split+.081))+.143*np.cos(t*97.+.3)*np.exp(-7.*t)
        r0=.739*size
        with s.prop('떨어지는 방울 %02d'%j,pt,None,V(r0/np.sqrt(squeeze),r0/np.sqrt(squeeze),r0*squeeze),split,split+duration,False):
            bead()
        s.channel[-1]['incidentOnly']=True
        u=np.clip(T-split-.024,0.,duration)
        with s.prop('잔방울 %02d'%j,RIM+V(wx*u,wy*u,-.737-490.5*u*u),None,
                    V(.196,.193,.277),split+.021,split+duration+.021,False):
            bead(mini=True)
        s.channel[-1]['incidentOnly']=True
        if not 2.8<split<6.87:continue
        start=duration+split
        pos=RIM+np.array([wx*duration,wy*duration,-DZ+.63])
        # A bead first flattens, then coalesces with the wet run on the
        # sloping shoulder. Its centre stays on the moulded radius as
        # it accelerates towards the vertical wall.
        wet=np.clip(T-start,0.,.846)
        gain=ease(start,start+.094)
        splitoff=ease(start+.51,start+.746)
        run=(wet/.846)**1.21
        h=pos[2]-9.97*run-12.33*run*run
        radius=np.interp(h,[197.2,207.33,210.1,214.4,216.1,217.16,231.61],
                         [55.43,55.,55.54,55.,54.81,54.08,27.41])+.296
        angle=.439+.023*run+.006*np.sin(46.*wet)
        centre=V(83.+radius*np.sin(angle),39.+radius*np.cos(angle),h)
        width=(1.074-.41*gain)*(1.-.946*splitoff)
        with s.prop('어깨면 맺힘 %02d'%j,centre,ang(-25.,0.,-24.*gain),
                    V(.832*width,.76*width,width*(.37+1.44*gain)),start,start+.73,False):
            bead()
        s.channel[-1]['incidentOnly']=True
        for i in range(6):
            age=start+s.rng.random()*.014
            out=s.rng.uniform(11.,32.)
            v0=s.rng.uniform(16.,42.)
            v1=s.rng.uniform(-20.,20.)
            flight=(v0+.5*out)*2./981.
            tau=np.clip(T-age,0.,flight)
            with s.prop('미세 튐 %02d %d'%(j,i),pos+V(v1*tau,out*tau,v0*tau-490.5*tau*tau),None,
                        s.rng.uniform(.088,.223),age,age+flight,False):bead(mini=True)
            s.channel[-1]['incidentOnly']=True

def release_mist(s):
    from field_liquid import MIST,bead
    # Unsteady short jets, followed by individually lit drops. A fine
    # secondary mist occupies the space near the leaking seal only.
    r=s.rng
    for j in range(126):
        age=9.061+r.random()*.371
        v=np.array([r.uniform(-186.,101.),r.uniform(241.,412.),r.uniform(-268.,-54.)])
        if j%5==1:
            # Track the core of the spray to the plane of the worker's
            # hands and visor. The outer droplets retain their scatter.
            age=9.066+r.random()*.181
            v=np.array([r.uniform(-94.,-61.),r.uniform(268.,314.),r.uniform(-237.,-183.)])
        start=MIST+[r.uniform(-.29,.26),r.uniform(-.28,.31),r.uniform(-.23,.28)]
        end=min(r.uniform(.19,.45),(r.uniform(129.,191.)-start[1])/v[1])
        if j%5==1:end=(r.uniform(141.,151.)-start[1])/v[1]
        t=np.clip(T-age,0.,end)
        p=start+col(t)*v+V(0.,0.,-490.5*t*t)
        d=v+V(0.,0.,-981.*t)
        unit_z=unit(d)
        unit_y=unit(np.cross(unit_z,V(1.,0.,.01)))
        basis=np.stack([np.cross(unit_y,unit_z),unit_y,unit_z],axis=-1)
        size=r.uniform(.216,.61)
        a=size*(.77+.23*ease(age,age+.033))*(1.-.85*ease(age+end-.032,age+end))
        elongate=1.+r.uniform(.28,2.9)*np.exp(-11.*t)
        with s.prop('분무 방울 %02d'%j,p,basis,V(a,a,a*elongate),age,age+end,False):
            bead(mini=True)
    for j in range(5):
        start=9.073+.027*j
        t=np.clip(T-start,0.,.294)
        v=np.array([r.uniform(-118.,23.),r.uniform(277.,345.),r.uniform(-185.,-132.)])
        grow=np.maximum(.003,np.minimum(1.,t/.121))
        for k in range(6):
            # A short coherent stream only near the point of release.
            def knot(f):
                u=grow*f*(.158 if j<3 else .109)
                return MIST+col(u)*v+V(.48*sin(60.*t+j)*f,.236*sin(38.*t)*f,-490.5*u*u)
            a=knot(k/6.);b=knot((k+1)/6.)
            mid,rot,dims=strip_to(a,b,r.uniform(.271,.586))
            with s.prop('비산 흐름 %d %d'%(j,k),mid,rot,dims,start,start+.26-.067*k/6.,False):
                X('wetSkin',0.,0.,0.,1.04,1.,9,cap=False,r2=.91)
                X('day',0.,.17,.93,1.,.076,5,r2=.073)
    s.cloud(MIST,9.096,5,9,(-11.,76.,-66.),42.,.031,-16.,.347)
