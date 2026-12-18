"""Runtime scene authoring utilities. Every incident gets a captioned, animated take.
Bodies, props, lights and lens tracks are sampled by the same game clock."""
from field_units import *
from film_pose import *
from scipy.signal import butter,sosfilt
from pathlib import Path
from contextlib import contextmanager
import random,json,sys
DATA=OUTPUT/'Cues'
DATA.mkdir(exist_ok=True)
def camera(eye,target,fov=59):return [*eye,*target,fov]
def axes(theta):
    return np.array([math.cos(math.radians(theta)),math.sin(math.radians(theta)),0.])
def uv_image():
    patch('msg',[(.5,0,-.5),(-.5,0,-.5),(-.5,0,.5),(.5,0,.5)],[(1.,1.),(0.,1.),(0.,0.),(1.,0.)])
def strip_to(aa,bb,r=1.):
    # local x is the long direction
    a=frames(aa);b=frames(bb)
    d=b-a
    y=unit(np.cross(V(.021,.015,1.),d))
    return (a+b)*.5,np.stack([unit(d),y,unit(np.cross(d,y))],axis=-1),V(norm(d),r,r)
def events_of_motion(s):
    g={'machine':[50,133,275],'vehicle':[70,95,233],'fall':[55,109,332],'heat':[71,154,482],
       'arc':[60,180,239],'fluids':[43,89,174],'gas':[54,119,281]}
    return g.get(s,g['machine'])
class Scene:
    def __init__(self,n,base,focus,lines,impact=9.2,sound='machine',hide=()):
        self.number=n;self.key='S%02d'%n
        self.base=np.array(base,float)
        self.hazard=impact
        self.kind=sound
        self.frames=[];self.count=0;self.views=[];self.paths=[]
        # Stretch only the instant of lost support or entanglement. The moving
        # camera, subtitle queue and soundtrack keep the normal 13 s programme.
        hold={1:9.818,2:9.303,14:9.304,15:9.51}
        self.rng=random.Random(26000+n)
        self.manifest=dict(id=n,focus=(self.base+focus).tolist(),lines=lines,impact=impact,duration=DURATION,fps=FPS,frames=N,hideActors=hide,items=[],players=[],hold=hold.get(n,0))
        self.channel=self.manifest['items']
        self.supports={}
        self.seen=set()
        self.anchor=BOOK['cases'][n-1]
        self.passive=9.
        self.cues=[]
        self.shaking=.48
        assert len(lines)>=3 and lines[0][0]==0 and all(len(z[1])>2 for z in lines)
        assert n not in [v['id'] for v in world.d['sequences'].values()]
    def cut(self,time,eye,target,lens=60.,to=None,look=None,end=None):
        self.views.append((round(time*FPS)/FPS,np.asarray(camera(eye,target,lens)),np.asarray(camera(to or eye,look or target,end or lens))))
    def bytes(self,buf):
        j=self.count
        self.count+=buf.size
        self.frames.append(buf.astype('<f'))
        return j
    def vest_patch(self,person):
        # Each uniform is one of the original rigged SF meshes. Fit a stitched
        # name patch to its actual label vertices and track the vest bone.
        active={2:'선별',4:'시설',5:'배관',6:'전기',7:'보전',8:'충전',9:'시설',11:'가공',12:'분쇄',13:'검사',
                14:'선반',15:'제분',16:'시공',17:'의장',18:'코일',19:'혼합',20:'포장',21:'용접',22:'세척',23:'정비',24:'정비'}
        if self.number not in active or not isinstance(person,Human):return
        role=active[self.number]
        if self.number==7 and person.role=='Press':role='용접'
        from field_badge import badge
        with self.prop('소속 표찰 '+person.role,*person.ch['vest'],begin=person.start,end=person.stop,casts=False):
            badge(person.role,role,self.number)
    def cast(self,person):
        bones,buf=person.export()
        if hasattr(person,'support'):
            self.supports[len(self.manifest['players'])]=person.support
        self.vest_patch(person)
        if person.error:print(self.key,person.role,'reach (cm, s)',person.error,flush=True)
        self.manifest['players'].append(dict(role=person.role,bones=bones,data=self.bytes(buf),at=self.base.tolist(),begin=person.start,end=person.stop))
        return person
    def place(self,desc,p,rot=None,scale=1.,pivot=(0,0,0)):
        buf=serialize(frames(p)+self.base,rot if rot is not None else ang(),scale)
        desc.update(pivot=(self.base+pivot).tolist(),data=self.bytes(buf))
        return desc
    def affect(self,key,p=None,rot=None,scale=1.,pivot=(0,0,0),begin=0.,end=14.):
        row=dict(key=key,begin=begin,end=end)
        if p is not None:self.place(row,p,rot,scale,pivot)
        self.channel.append(row)
    def suppress(self,*keys):
        for k in keys:self.affect(k,end=-1)
    def light(self,p,color,amount,radius=268,begin=0.,end=14.):
        row=dict(key='light',power=1500.,radius=radius,color=color,at=self.base.tolist(),begin=begin,end=end)
        self.place(row,p,None,np.maximum(.0001,frames(amount)/1500.))
        self.channel.append(row)
    @contextmanager
    def prop(self,key,p=(0,0,0),rot=None,scale=1.,begin=0.,end=14.,casts=True,kind=None):
        k=self.key+' / '+key
        row=dict(key=k,mesh=len(world.d['meshes']),begin=begin,end=end)
        if kind is not None:row.update(vfx=kind,seed=round(self.rng.uniform(0,634),4))
        with surface(k,casts=casts,ao=False,pivot=tuple(self.base)):
            with local(self.base):yield
        self.place(row,p,rot,scale)
        self.channel.append(row)
    def link(self,key,aa,bb,r=2.,m='wire',begin=0.,end=14.,casts=True):
        mid,rot,scale=strip_to(aa,bb,r)
        with self.prop(key,mid,rot,scale,begin,end,casts):X(m,0.,0.,0.,1.,1.,7)
    def puff(self,name,kind,p,w,height,begin,end,angle=0.):
        # Keep a small physical core as well when the scene is viewed with fallback materials.
        with self.prop(name,p,rz(angle),V(w,1.,height),begin,end,False,kind):
            uv_image()
    def cloud(self,p,t,kind=3,count=10,drift=(0,0,0),radius=89.,run=.16,yaw=0.,time=1.8):
        r=self.rng
        for k in range(count):
            age=t+k*run
            span=time*r.uniform(.78,1.31)
            a=ramp(age,age+span)
            intensity=ease(age,age+.22*span)*(1.-ease(age+.41*span,age+span))**.45
            dx,dy,dz=[r.uniform(-.6,.6)*radius for _ in range(3)]
            travel=V(dx*.36*a,dy*.53*a,(radius*(1.37 if kind==1 else .42)+abs(dz))*a)
            center=frames(p)+col(a)*np.asarray(drift)+travel
            wid=radius*intensity*(.52+a*1.15)
            self.puff('plume%d-%d-%d'%(kind,round(t*100),k),kind,center,wid,wid*(1.+.09*k%1.),age+.001,age+span,yaw+r.uniform(-22,22))
    def firebed(self,p,t,count=5,height=112.,foot=37.,stop=13.8,soot=1.,gain=1.,spread=.36,ignite_from=None,velocity=85.):
        # Stagger the arrival of a single front across the footprint. Each
        # flame has a distinct core/fine-detail pass with independent phase.
        r=self.rng
        p=np.asarray(p,dtype=float)
        source=p if ignite_from is None else np.asarray(ignite_from,dtype=float)
        first=fired=min(13.7,t)
        for j in range(count):
            a=j*2.39996+.25
            rr=(j/max(1,count-1))**.56
            centre=p+foot*rr*np.array([math.cos(a),.51*math.sin(a),.032])
            if j==0:centre=source
            delay=np.linalg.norm(source-centre)/velocity if ignite_from is not None else rr*spread
            age=t+delay+(r.uniform(0.,.081) if j else 0.)
            if age>stop-.34:continue
            fired=max(fired,age)
            t0=age+.032
            start=ease(age,age+(.28 if height<30 else .45)*r.uniform(.73,1.07))
            fade=1.-ease(stop-.68,stop)
            # Width grows outwards before the tongues accelerate upwards.
            gain0=start*fade
            phase=r.uniform(0.,6.28)
            breath=.957+.054*sin(8.6*T+phase)+.021*sin(13.7*T+phase*2.3)
            h=height*gain0*breath*(.97-.44*rr)*r.uniform(.94,1.18)
            if j==0 and ignite_from is not None:
                h*=.29+.33*ease(age+.08,age+.93)
            w=h*r.uniform(.443,.635)
            foot_at=frames(centre)
            # Lower few texels are feathered into the contact plane, so
            # there is no bright horizontal bar above the origin.
            q=foot_at+V(0.,0.,h*.439)
            self.puff('fire-%d-%02d'%(int(t*1000),j),7 if j%3 else 0,q,w,h,t0,stop)
        if soot>0:
            start=first+.25
            rad=max(12.,height*.72)*soot
            count=max(1,int((stop-start)/.302))
            self.cloud(p+[0.,0.,height*.34],start,1,count,
                       (height*-.11,height*.057,height*.64),rad,.302,0.,2.53)
        # Nearby surfaces and the clothing receive moving, local light.
        pulse=ease(t,max(t+.24,fired+.086))*(1.-ease(stop-.59,stop))
        pulse*=.91+.092*sin(19.73*T)+.067*sin(45.*T+.29)+.045*sin(10.91*T)
        hotspot=mix(frames(source),frames(p),ease(first,first+.41))
        self.light(hotspot+V(0.,1.2,height*.23),(1.,.293,.046),gain*min(4571.,height*26.4)*pulse,
                   min(716.,113.+height*3.1),t,stop)
    def bloom(self,p,t,d,axis,soot=True,ratio=.95):
        # The core stays lit before the expanding outer layer overtakes it.
        # One impulse at the vent, moving out and then lifting. The hot
        # fringe, smoke and flash below are sampled with the replay clock.
        r=self.rng
        p=frames(p)
        for j in range(2 if soot else 1):
            age=t+j*.052
            front=ease(age-.009,age+.421)
            move=ramp(age,age+1.18)
            u=(.52*front+move*.48)
            drift=col(u)*np.array(axis)*(1. if j==0 else .47+j*.09)
            drift+=V((1 if j==1 else -1)*.16*d*front*(j>0),0.,d*.211*move*move)
            m=p+drift
            scale=1.-.239*j
            size=d*scale*(.055+.882*front+.18*move)
            if not soot:size*=.73
            if soot and j==1: size*=1.46
            typ=9 if soot and j==1 else 8
            self.puff('vent-%d-%d'%(int(t*100),j),typ,m,size,size*ratio,
                       age,age+(1.252 if typ==9 else .634))
    def streak(self,key,src,dest,t0,t1,r=.87,m='yellowGlow',arcHeight=11.):
        # A small incandescent fragment follows the parabola. The short trail is
        # parallel to its instantaneous velocity instead of a fixed screen sprite.
        a=ramp(t0,t1);dur=t1-t0
        u=(np.asarray(dest)-src)
        p=np.asarray(src)+col(a)*u+V(0,0,arcHeight*a*(1.-a)*4.)
        axis=(u+V(0,0,arcHeight*4.*(1.-2.*a)))
        trail=.011 if key.startswith('liquid') else .028
        self.link(key,p,p-trail*axis/max(.24,dur),r,m,t0,t1,False)
    def welding(self,p,t0,t1,az=0.,power=1.):
        r=self.rng
        g=bell(t0,t0+.075,t1-.065,t1)
        bright=(.69+.23*sin(T*57)+.17*sin(T*73.14))*g
        self.light(frames(p)+V(0,4.6,2.16),(.46,.655,1.),bright*466*power,191,t0,t1)
        self.puff('arc'+str(t0),2,frames(p)+V(.63,1.87,.4),bright*36.,bright*36.,t0,t1,az)
        for j in range(29):
            a=t0+r.uniform(0.,t1-t0-.14);b=a+r.uniform(.255,.669)
            home=frames(p)[min(N-1,round(a*FPS))]
            dest=home+[r.uniform(-96,67),r.uniform(-23,68),-r.uniform(11,71)]
            self.streak('drop%d-%d'%(int(t0*100),j),home,dest,a,b,r.uniform(.26,.83),'yellowGlow',r.uniform(9,29))
    def electric(self,p,t,tilt=0.):
        r=self.rng
        # The flash must start at contact, never a frame before it.
        strength=(bump(t+.044,.039)+.26*bump(t+.167,.031))*ease(t-.006,t+.028)
        self.light(frames(p)+V(0,3.7,2.),(.39,.55,.93),strength*703.,162.,t,t+.292)
        self.puff('contact',2,frames(p)+V(0.,2.1,.43),strength*47.,strength*38.,t,t+.291,tilt)
        if self.number==12:return
        for j in range(7):
            self.streak('flash%d'%j,p,np.asarray(p)+[r.uniform(-11.,13.),r.uniform(-6.,12.),r.uniform(-13.,12.)],t+r.random()*.052,t+.083+r.random()*.083,.176,'day',2.9)
    def curtain(self,p,t,drift=(0,85,-72),r=.6,count=14,span=.46,kind=3):
        rnd=self.rng
        for i in range(count):
            a=t+rnd.random()*.44;b=a+rnd.uniform(.36,.62)
            d=np.array(drift)*rnd.uniform(.74,1.24)+[rnd.uniform(-29,29),rnd.uniform(-19,19),rnd.uniform(-16,16)]
            start=frames(p)[round(a*FPS)]
            self.streak('liquid%d-%d'%(int(t*100.),i),start,start+d,a,b,r*rnd.uniform(.63,1.54),'coolGlass' if i%3 else 'ice',rnd.uniform(16,43))
        self.cloud(p,t+.07,kind,10,drift,63.,span*.29,4.,.89)
    def audio(self):
        # Mono mono-compatible 24 kHz cues. The clock is exactly the pose clock.
        n=round(24000*DURATION); tt=np.arange(n)/24000.
        rng=np.random.default_rng(8756+self.number)
        noise=rng.standard_normal(n)
        def wave(hz):return sin(TAU*hz*tt)
        def env(a,b,c,d):
            return ease(a,b,tt)*(1.-ease(c,d,tt))
        def hiss(low=184,high=2350):
            y=sosfilt(butter(2,[low,high],btype='bandpass',fs=24000,output='sos'),noise)
            return y/np.std(y)
        f,g,h=events_of_motion(self.kind);impact=self.hazard
        track=(.047*wave(f)+.027*wave(g)+.013*wave(h)+.032*hiss(74,864))*(.91+.092*wave(.33))
        track*=env(.06,.58,impact-.01,impact+.57)
        thump=env(impact,impact+.031,impact+.063,impact+1.07)
        if self.kind in ('gas','fluids'):
            track+=.115*hiss(1231,6717)*env(impact-.04,impact+.192,impact+.83,impact+2.76)
            track+=.17*thump*wave(57)
        elif self.kind=='arc':
            track+=.12*hiss(1547,7611)*(.4+.59*wave(133))*env(impact-.021,impact+.03,impact+.24,impact+.761)
            track+=.16*thump*wave(67)
        elif self.kind=='heat':
            track+=.165*hiss(75,762)*env(impact-.17,impact+.342,impact+.84,impact+2.65)
            if self.number==7:
                track+=.053*hiss(123.,2911.)*env(impact+.03,impact+.49,12.17,12.98)
            else:track+=.244*thump*wave(46)
        elif self.kind=='vehicle':
            track+=.059*(wave(935)+wave(940))*(wave(1.58)>.34)*env(impact-4.11,impact-3.57,impact-.82,impact-.59)
            track+=.15*hiss(1752,3940)*env(impact-.82,impact-.41,impact-.33,impact+.11)+.19*wave(72)*thump
        else:
            track+=.131*hiss(109,661)*env(impact-.4,impact-.21,impact+.021,impact+.28)
            track+=(wave(83)+wave(49))*thump*.18
        for k,a,b in self.cues:
            dd=min(.04,(b-a)*.22)
            sig=env(a,a+dd,b-dd,b)
            if k=='weld':track+=.115*hiss(1618,6233)*sig*(.677+.316*wave(49.))
            if k=='cloth':track+=.041*hiss(379,1894)*sig*(.6+.38*wave(2.85))
            if k=='air':track+=.058*hiss(713,5000)*sig
            if k=='beep':track+=.069*wave(787)*sig
            if k=='motor':track+=(wave(179)*.038+.046*hiss(94,231))*sig
            if k=='step':track+=(hiss(66,453)*.086+wave(95)*.063)*sig
            if k in ('land','knee','settle'):
                # A short, dull cloth-covered impact. Different layers for
                # the first contact and the weight settling onto the floor.
                gain,pitch,decay={'land':(.44,76.,16.),'knee':(.25,112.,21.),
                                  'settle':(.16,95.,27.)}[k]
                u=np.maximum(0.,tt-a)
                attack=env(a,a+.007,b-.03,b)
                bump=sin(TAU*(pitch*.6*u+.63*(1.-np.exp(-.7*pitch*u))))
                track+=gain*attack*(np.exp(-decay*u)*(.76*bump+.41*hiss(52,372))+
                                   .19*np.exp(-28.*u)*hiss(346,2123))
            if k=='metal':
                u=tt-a
                track+=(.189*wave(547)+.08*wave(1377)+.14*hiss(219,3681))*np.exp(-9.*np.maximum(0.,u))*sig
        track+=.021*wave(64)*env(impact-.8,impact,12.3,12.9)
        (np.tanh(track*1.45)*30012).astype('<i2').tofile(DATA/(self.key+'.pcm'))
    def end(self):
        assert self.views[0][0]==0.
        stops=[v[0] for v in self.views]+[DURATION]
        coords=np.zeros((N,7))
        for j,(t,start,end) in enumerate(self.views):
            ix=T>=t
            coords[ix]=mix(start[None,:],end[None,:],ease(t,stops[j+1])[ix])
        for t0,t1,curve in self.paths:
            ix=(T>=t0)&(T<=t1)
            coords[ix]=curve[ix]
        punch=bump(self.hazard+.165,.26)*self.shaking
        coords[:,:3]+=V(.33*sin(T*2.13)+2.*punch*sin(T*42),.23*cos(T*1.47),.427*sin(T*1.27)+punch*3.281*sin(T*35))
        coords[:,3:6]+=V(.23*sin(T*1.81),.13*cos(T*1.57),.31*sin(T*1.21)+1.45*punch*sin(T*47))
        coords[:,:3]+=self.base;coords[:,3:6]+=self.base
        assert np.all(norm(coords[:,:3]-coords[:,3:6])>1.)
        from film_prevent import mark
        mark(self)
        cam=self.bytes(coords)
        self.manifest.update(camera=cam,cuts=stops[1:-1],samples=self.count,source=self.anchor['reference'])
        with (DATA/(self.key+'.pose')).open('wb') as file:
            for buf in self.frames:file.write(buf.tobytes())
        self.audio()
        world.d['sequences'][self.key]=self.manifest
        print('%s  %d cast · %d props · %d cuts · %d titles'%(self.key,len(self.manifest['players']),len(self.channel),len(self.views),len(self.manifest['lines'])),flush=True)
