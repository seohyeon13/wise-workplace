"""A pair of transfer robots loads each end of a closed two-lane conveyor.
The hub path and the wrist solver share the same coordinates. The stamp, nest
and fingers stay rigid. Each index advances every identical part by one pitch.
"""
from campus_buildings import *
from campus_entry import enclosure
from contextlib import contextmanager
import hashlib
FPS=24
L=864.
PITCH=216.
R=173.
Y0=-525.
LINES=(-4940.,-6070.)
def sat(a,b,t):
    u=max(0.,min(1.,(t-a)/(b-a)))
    return u*u*u*(u*(u*6.-15.)+10.)
I=np.eye(3)
def pose(pos=(0.,0.,0.),o=I):return (np.asarray(pos,float),np.asarray(o,float))
def stack(name,locs,dur,amplitude=1.0,folder='B1'):
    steps=int(round(dur*FPS))+1
    moments=np.linspace(0.,1.,steps)
    names=['root'];xyz=[np.zeros((steps,3))];frames=[np.broadcast_to(I,(steps,3,3))]
    nparts=[];rest=[np.zeros(3)]
    @contextmanager
    def bone(id_,sample):
        p0=len(g.parts)
        transforms=[sample(t) for t in moments]
        p=np.array([v for v,r in transforms]);o=np.array([r for v,r in transforms])
        assert np.max(abs(np.linalg.det(o)-1))<1e-5
        names.append(id_);xyz.append(p);frames.append(o@o[0].T)
        rest.append(p[0])
        yield
        # Bind in the actual first pose, for correct skin bounds and normal import.
        for v in g.parts[p0:]:
            v[0][:]=v[0]@o[0].T+p[0]
            nparts.append((len(v[0]),len(names)-1))
        assert len(g.parts)>p0,id_
    def emit():
        data=merge()
        g.parts=[]
        weights=np.zeros((len(data['p']),len(names)),'f')
        bones=np.repeat([k for n,k in nparts],[n for n,k in nparts])
        weights[np.arange(len(bones)),bones]=1.
        data.update(weights=weights,xyz=np.stack(xyz,1).astype('f'),mat=np.stack(frames,1).astype('f'),
                    rest=np.array(rest,'f'),fps=FPS,bones=np.array(names))
        file='SK_Park_'+name+'_'+db['revision']
        np.savez(CACHE/(file+'.npz'),**data)
        db.setdefault('motions',{})[file]=dict(label=name,group=folder,slots=data['slots'].tolist(),
          bones=names,duration=dur,samples=steps,fps=FPS,quads=len(data['q']),boundsScale=amplitude,instances=locs)
        return file
    return bone,emit
# arm segments in cm
SHOULDER=143.;UP=136.;FORE=148.;CARRY=83.;BELT=97.;JAW=65.
def job(t):
    # Contact through 0.13 -> 0.65. Begin conveying only after separation.
    stroke=sat(.222,.526,t)-sat(.753,.989,t)
    yaw=180.*stroke
    rise=1.-sat(0.,.089,t)+sat(.131,.25,t)-sat(.512,.623,t)+sat(.694,.796,t)
    clutch=sat(.088,.13,t)-sat(.652,.694,t)
    advance=sat(.729,.992,t)
    q=rot(yaw)
    tip=np.array([R,0.,BELT+JAW+rise*CARRY])
    dz=tip[2]-SHOULDER
    r=math.hypot(R,dz)
    beta=math.atan2(dz,R)+math.acos((r*r+UP*UP-FORE*FORE)/(2*r*UP))
    phi=math.atan2(dz-UP*sin(beta),R-UP*cos(beta))
    c=np.array([0.,0.,SHOULDER])
    a=q@rot(-math.degrees(beta),1)
    b=q@rot(-math.degrees(phi),1)
    elbow=c+a[:,0]*UP
    wrist=q@tip
    assert np.linalg.norm(wrist-elbow-b[:,0]*FORE)<1e-5
    obj=wrist-[0.,0.,JAW]
    if t<.131:obj=np.array([R,0.,BELT])
    if t>.623:obj=np.array([-R,-PITCH*advance,BELT])
    out={'pedestal':pose([0.,0.,95.],q),'upper':pose(c,a),'forearm':pose(elbow,b),'wrist':pose(wrist,q),
         'part':pose(obj), 'jawL':pose(wrist+q[:,1]*(21.8+8.7*(1.-clutch)),q),
         'jawR':pose(wrist-q[:,1]*(21.8+8.7*(1.-clutch)),q)}
    for i in range(1,8):
        out['part%02d'%i]=pose([-R,-(i+advance)*PITCH,BELT])
    return out
def hub():
    Z('rail',0.,0.,2.,4.,20.,20)
    Z('alu',0.,0.,6.,6.,19.,20)
    ring('chrome2',(0.,0.,13.),8.,18.4,12.,2,18)
    ring('steel',(0.,0.,23.),8.,13.,8.,2,18)
    ring('zinc',(0.,0.,27.),8.,11.,3.,2,18)
    Z('shadow',0.,0.,9.2,1.,8.6,14)
    for i in range(6):
        a=i*pi/3.
        Z('dark',15.5*cos(a),15.5*sin(a),19.4,.8,1.64,7)
def base_plate():
    Z('rail',0.,0.,14.,26.,71.,20)
    Z('baydark',0.,0.,43.,53.,59.,20,r2=45.)
    Z('cargo',0.,0.,73.,16.,50.,20)
    Z('dark',0.,0.,87.,15.,43.,20)
    for i in range(8):
        with local([0.,0.,0.],45.*i):Z('zinc',61.,0.,29.,9.,4.,6)
def cabinet(x,y,yaw=0.):
    with local([x,y,0.],yaw):
        B('rail',0.,0.,12.,81.,99.,24.)
        B('cladding',0.,0.,109.,76.,95.,182.,3.)
        B('slat',40.,0.,109.,6.,85.,163.)
        B('dark',46.,0.,143.,11.,68.,48.,2.)
        badge('Status',52.,0.,143.,62.,39.,0.,'rail',2.)
        for j in range(4):X(('greenGlow','dark','rail','signal')[j],53.,j*16.-24.,99.,8.,4.,9)
        flue(0.,54.,64.,35.,46.,True)
        Z('dark',0.,0.,224.,55.,3.,8)
        for k,m in enumerate(('greenGlow','amber','red')):Z(m,0.,0.,246.+k*13.,12.,6.,9)
        Z('rail',0.,0.,279.,5.,6.,8)
def transfer_line():
    for s in [-1,1]:
        x=R*s
        B('baydark',x,0.,81.,83.,1817.,24.)
        B('rubber',x,0.,93.,63.,1811.,7.)
        for q in (-1.,1.):
            B('slat',x+q*38.,0.,89.,7.,1810.,17.)
            B('bay',x+q*44.,0.,78.,8.,1821.,19.)
            B('zinc',x+q*31.,0.,105.,3.,1527.,8.)
        for j in range(-4,5):
            y=PITCH*j
            for d in (-1.,1.):
                B('rail',x+d*31.,y,35.,9.,11.,71.)
                B('dark',x+d*31.,y,4.,19.,23.,8.)
                B('cargo',x+d*43.,y,81.,5.,33.,16.)
            X('steel',x,y,50.,65.,4.,7)
            for h in (0.,1.,2.,3.):
                a=y+h*54.
                if a<890:X('tool',x,a,92.,59.,4.8,9)
        for i in range(-4,4):
            y=i*PITCH+89.
            Z('dark',x+52.*s,y,88.,113.,5.,8)
            X('rail',x+26.*s,y,146.,63.,6.,8)
            B('blue',x,y,136.,21.,17.,18.)
            Z('greenGlow',x,y,127.,4.,5.,10)
        with local([0.,s*L,0.]):
            base_plate()
            B('bay',0.,0.,3.,205.,209.,6.)
            for u in (-1.,1.):
                line('street',(u*113.,-117.),(u*113.,117.),6.,1.)
        for j in (-1,1):
            y=j*417.
            # Roller and vision inspection tunnel with a physical gap for the hubs.
            for d in (-1.,1.):
                B('dark',x+62.*d,y,119.,15.,61.,233.)
                B('saffron',x+62.*d,y,151.,19.,15.,74.)
            B('bay',x,y,226.,154.,73.,38.,2.)
            B('rail',x,y,195.,39.,44.,36.)
            Z('dark',x,y,169.,19.,13.,12)
            Z('coolGlass',x,y,156.,8.,9.,12)
            for q in (-1.,1.):B('day',x+q*34.,y,177.,12.,55.,8.)
            badge('Line2' if s*j==1 else 'Line3',x+81.*s,y,224.,113.,33.,0 if s>0 else 180,'baydark',7.)
        cabinet(305.*s,245.*s,0 if s>0 else 180)
    for s in (-1.,1.):
        for x in (-339.,339.):
            B('rail',x,s*675.,36.,32.,62.,72.)
            B('dark',x,s*675.,94.,17.,28.,66.)
            badge('Button',x+21.*np.sign(x),s*675.,115.,44.,26.,0 if x>0 else 180,'dark',4.)
    B('baydark',0.,0.,19.,109.,1122.,38.)
    for j in range(-3,4):B('ash',0.,154.*j,39.,112.,5.,5.)
    for s in (-1.,1.):
        Y('rust' if s>0 else 'mint',41.*s,0.,47.,1232.,5.,9)
        B('cladding',0.,264.*s,89.,131.,149.,159.)
        B('rail',0.,264.*s,172.,137.,156.,15.)
        flue(264.*s,103.,119.,84.,67.)
def rotors():
    locs=[{'at':p,'yaw':0.,'start':i*.133} for i,p in enumerate(db['fanBank'])]
    bone,emit=stack('CoolingFan',locs,1.,1.79,'E1')
    with bone('fan',lambda t:pose(o=rot(360.*t))):
        for i in range(7):
            with local([0.,0.,0.],i*360./7.):
                with local([81.,0.,0.],19.,0):B('slat',0.,0.,0.,113.,29.,6.,2.)
        Z('dark',0.,0.,0.,27.,34.,15)
        Z('alu',0.,0.,14.,11.,22.,12)
    emit()
def movement():
    locs=[dict(at=[x,Y0,0.],yaw=0.,start=j*2.461) for j,x in enumerate(LINES)]
    bone,emit=stack('RollerCell',locs,7.,1.45)
    for s,prefix in [(1,'south_'),(-1,'north_')]:
        a=rot(0 if s>0 else 180.)
        origin=np.array([0.,L*s,0.])
        old={}
        def component(k):
            def motion(t):
                if t not in old:old[t]=job(t)
                p,q=old[t][k]
                return pose(a@p+origin,a@q)
            return bone(prefix+k,motion)
        with component('pedestal'):
            Z('cargo',0.,0.,5.,21.,46.,20)
            Z('saffron',0.,0.,16.,4.,47.,20)
            B('cargo',0.,0.,31.,58.,62.,46.,7.)
            B('rail',-32.,0.,27.,29.,44.,41.,4.)
            Y('dark',0.,0.,48.,79.,29.,16)
        with component('upper'):
            B('cargo',65.,0.,0.,139.,29.,38.,9.)
            for s1 in (-1.,1.):
                Y('cargo',0.,s1*38.,0.,13.,29.,15)
                Y('dark',0.,s1*47.,0.,8.,20.,15)
                Y('alu',0.,s1*52.,0.,6.,12.,12)
                B('cargo',71.,s1*18.,0.,109.,12.,22.,4.)
                badge('Mark',65.,s1*25.,0.,46.,19.,s1*90.,'rail',2.)
            hose('rubber',[(18.,-27.,0.),(53.,-28.,29.),(98.,-28.,30.),(117.,-28.,4.)],4.2,8)
        with component('forearm'):
            Y('cargo',0.,0.,0.,74.,25.,16)
            Y('rail',0.,0.,0.,83.,19.,16)
            Y('slat',0.,0.,0.,89.,13.,15)
            B('cargo',47.,0.,0.,98.,49.,39.,7.)
            B('dark',-31.,0.,0.,45.,43.,36.,5.)
            B('baydark',-49.,0.,0.,13.,47.,35.,4.)
            X('cargo',108.,0.,0.,89.,15.,14,r2=12.)
            for u in [87.,128.]:X('dark',u,0.,0.,6.,16.,12)
            Y('cargo',148.,0.,0.,42.,19.,14)
            Y('dark',148.,0.,0.,49.,12.,14)
            hose('rubber',[(-28.,8.,18.),(-5.,8.,37.),(33.,8.,42.),(105.,8.,25.),(139.,8.,7.)],3.2,7)
        with component('wrist'):
            Z('dark',0.,0.,-13.,21.,16.,16)
            Z('alu',0.,0.,-21.,5.,19.,16)
            B('rail',0.,0.,-26.,29.,71.,11.,2.)
            B('blue',0.,0.,-32.,25.,24.,5.)
            B('greenGlow',15.,0.,-25.,3.,21.,3.)
        for k in ('jawL','jawR'):
            with component(k):
                B('alu',0.,0.,-43.,19.,6.8,34.,1.)
                B('dark',0.,-1. if k=='jawL' else 1.,-53.,16.,4.8,14.,.7)
        for j in range(8):
            with component('part' if j==0 else 'part%02d'%j):hub()
    emit()
def audit():
    times=np.linspace(0.,1.,169)
    def pts(t):
        return sorted(tuple(np.round(Rz@p+[0.,s*L,0.],3)) for s,Rz in ((1,I),(-1,rot(180.))) for k,(p,q) in job(t).items() if k.startswith('part'))
    assert pts(0.)==pts(1.)
    profiles=[job(t) for t in times]
    errors=[np.linalg.norm(v['part'][0]+[0.,0.,JAW]-v['wrist'][0]) for t,v in zip(times,profiles) if .131<=t<=.623]
    assert max(errors)<.001
    V=np.stack([v['part'][0] for v in profiles])
    assert abs(V[:,2].min()-BELT)<.01
    db['transport']={'duration':7.,'lanes':4,'robots':4,'hubs':32,'pitch':PITCH,
        'pickup':.131*7.,'release':.623*7.,'lift':CARRY,'maxGripErrorCm':max(errors),'closed':True}
def automation():
    with layer('B1Safety','solid',True,'B1',dist=0.):
        a,b,c,d=-6594.,-1798.,-4409.,754.
        for start,end in [((a,b),(c,b)),((a,d),(c,d)),((a,b),(a,d)),((c,b),(c,d))]:
            enclosure(start,end,178.,216.,'street',19.)
        for x in (-4940.,-6070.):
            for y,dir_ in ((-1798.,-90.),(754.,90.)):
                badge('Control',x-376.,y+dir_*.111,147.,124.,43.,dir_,'rail',5.)
                for v in (-415.,415.):bollard(x+v,y+dir_*.77,74.,7.)
        for x in (a,c):
            for y in (-1632.,-299.,631.):
                badge('Safety',x+(-9. if x==a else 9.),y,159.,138.,53.,180 if x==a else 0,'rail',7.)
    with layer('B1Machinery','solid',True,'B1',at=[0.,0.,0.],dist=6600.):transfer_line()
    at('B1Machinery',[LINES[0],Y0,0.])
    instance('B1MachineryWest','B1Machinery',[LINES[1],Y0,0.])
    with layer('B1Stores','solid',True,'B1',dist=6430.):
        for i in range(3):
            with local([-4430.-i*1027.,2083.,0.],90.):shelf(4,3,181.,'bay',i)
        for i in range(4):
            with local([-4440.-i*852.,-2599.,0.],90.):shelf(3,2,217.,'rail',i+2)
        for i in range(3):
            for j in range(2):freight(-4814.-i*944.,1466.+j*172.,0.,148.,158.,65.,j,i)
        for y in (-1732.,-655.,129.,1705.):cabinet(-7221.,y)
    movement();rotors();audit()
