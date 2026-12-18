"""Finger poses for a gloved hand in centimetres. Local -Z runs from wrist to tips,
X points toward the thumb and -side * Y is the gripping surface.
"""
import numpy as np
from math import pi
from scipy.spatial.transform import Rotation
# Distance from palm centreline, knuckle depth, segment lengths and coated radius.
fingers=[
    ('Little',-3.066,9.324,(2.594,1.769,1.463),.843),
    ('Ring',-1.021,9.769,(3.264,2.074,1.603),.906),
    ('Middle',1.067,9.758,(3.492,2.335,1.741),.968),
    ('Index',3.164,9.487,(3.267,2.209,1.62),.947),
    ('Thumb',3.01,3.593,(3.173,2.671,1.957),1.14)]
def key(f,s,i):return f[0]+str(i+1)+('R' if s>0 else 'L')
def start(f,s):return np.array([f[1],s*(-.79 if f[0]=='Thumb' else -.28),-f[2]])
def rest(origin,s):
    result={}
    for f in fingers:
        v=np.array(origin)+start(f,s)
        for i,h in enumerate(f[3]):
            result[key(f,s,i)]=v.copy()
            v[2]-=h
    return result
# Right-hand solutions from fit_glove, refined for the dipped mesh. Mirrored
# to the other side at runtime during generation. Distances reference the edge.
parts={
    'flat':((-9.2791,3.6632,7.995),(-68.9438,-43.0272,56.7652),[
        (73.,60.9857,1.,17.),(19.8209,79.4876,53.9955,2.7395),
        (-7.9965,52.9035,54.,17.),(11.3377,5.1253,6.3672,17.),(43.4117,.8573,3.0499,21.1421)]),
    'UB':((-10.7698,6.1981,7.389),(-60.5398,-65.6149,46.062),[
        (21.8185,52.9324,53.4783,-17.),(4.5958,81.,54.,-3.1385),
        (-8.,37.2267,54.,14.3584),(8.0437,7.5841,4.8455,17.),(25.8216,.9873,14.0675,33.)])}
def angles(name,j):
    # Flexion at MCP, PIP and DIP, followed by radial splay at the base.
    if name in parts:return parts[name][2][j]
    if name in ('brace','caliper'):name='driver'
    if name=='socket':
        # Normal sections of the four finger arcs sit around a 27.6 mm
        # cylindrical grip. Thumb crosses the top opposite the middle pad.
        return [(54.,36.,39.,1.32),(63.,51.,43.,.51),(61.,59.,43.,-.24),
                (56.,56.,41.,-1.17),(34.,46.,-12.,-19.)][j]
    if name=='rotary':
        # The thumb opposes the four fingertips across the small flat
        # wing of CP-02. Thumb pad and finger pads meet separate faces.
        return [(29.,71.,48.,2.),(28.,78.,51.,1.),(26.,81.,51.,-.36),
                (23.,75.,48.,-1.),(67.,15.,-46.,3.3)][j]
    if name=='write':
        return [(53.67,70.01,25.63,1.98),(46.10,65.82,32.01,1.04),
                (52.73,77.48,40.93,-.084),(26.35,59.91,32.26,-6.58),
                (42.87,10.025,-17.48,-14.39)][j]
    if name=='phone':
        # The thumb braces the inner bezel. The other pads lie along
        # the lower back, leaving the microphone and lens strip clear.
        return [(5.,28.,26.,1.5),(4.,9.,14.,.8),(4.,8.,13.,-.2),
                (4.,18.,22.,-1.),(43.,30.,-23.,-24.)][j]
    if name=='sheet':
        # Opposed thumb under the projecting lip. Both wrists are
        # registered to the PP flute frame for the whole inspection.
        return (64.7,-22.1,-56.,-7.) if j==4 else (7.,3.1,3.4,1.12*(1.5-j))
    if name=='offcut':
        # Thumb beside a thin edge, level with the other four fingertips.
        return (-5.,-3.,-1.,-28.) if j==4 else (2.,4.,2.,1.6*(1.5-j))
    if name=='steady':
        return (21.,12.,6.,-27.) if j==4 else (4.+.5*abs(j-2),6.,4.,2.68*(1.5-j))
    if name=='greeting':
        return (11.,8.,5.,-49.) if j==4 else (4.,4.,3.,5.*(1.5-j))
    if name=='screen':
        # Flex the index independently to keep the tablet hand close to
        # the forearm axis and the other pads above the case.
        if j==4:return (22.,15.,6.,-16.4)
        if j==3:return (21.2,12.7,5.31,-.416)
        return (65.-2.*j,83.2+j,36.+j,1.08*(1-j))
    if name=='indicate':
        # Fold the thumb to the side of the middle finger, clear of the index.
        if j==4:return (23.,11.,6.,-.5)
        if j==3:return (1.,2.,3.,-.9)
        return (67.-2.*j,84.+j,38.+1.5*j,0.)
    if j==4:
        return {'driver':(80.29,13.57,-50.11,-13.),'buttons':(34.,22.,15.,-23.),
                'tablet':(38.,54.,28.,-54.),
                'close':(18.,6.,5.,-21.)}.get(name,(31.,19.,14.,-26.))
    if name=='buttons':
        return (3.,5.,3.,-.4) if j==3 else (51.+j,67.,32.,0.)
    if name=='driver':return (*[(56.58,28.,9.),(66.96,28.,9.),(68.92,28.,15.21),(66.67,28.,10.45)][j],(1.53-j)*1.3)
    if name in ('guide','close','liner','send','pack label','rest','jig'):return (6.,5.,4.,2.5*(1.5-j))
    if name in ('reader','touch','counter','panel','setup','sealer','terminal','record','lot'):
        return (6.,7.,4.,-2.) if j==3 else (27.+(3-j)*3.,45.,22.,.83*(2-j))
    if name=='tablet':return (5.,7.,3.,.59*(1.5-j))
    if name=='gauge':return (24.,36.,16.,.59*(1.5-j))
    return (14.+(3-j)*3.,24.+(3-j)*1.75,13.,1.436*(1.5-j))
def hand_frames(s,poses,n,breath=None):
    # Per-joint local positions and orientations, relative to the wrist.
    out={}
    for j,f in enumerate(fingers):
        a=np.tile(angles('',j),(n,1)).astype(float)
        if breath is not None:
            a[:,0]+=breath*(.95+.15*j)
            a[:,1]+=breath*1.28
        for name,amount in poses:
            a+=(np.array(angles(name,j))[None,:]-a)*np.broadcast_to(amount,(n,))[:,None]
        p=np.tile(start(f,s),(n,1))
        for i,h in enumerate(f[3]):
            # Twist first around palm width, then around the finger's own knuckle.
            flex=-s*np.sum(a[:,:i+1],1)
            splay=a[:,3]
            q=Rotation.from_euler('YX',np.stack((splay,flex),axis=1),degrees=True).as_matrix()
            out[key(f,s,i)]=(p,q)
            p=p-h*q[:,:,2]
        out[f[0]+'Tip']=(p,q)
    return out
def push(s):
    # Align the pad of the extended index with the centre of its moving cap.
    offset=hand_frames(s,[('buttons',1.)],1)['IndexTip'][0][0]
    ori=Rotation.from_euler('YZ',[-39.,-s*90.],degrees=True).as_matrix()
    pos=-(ori@offset)
    pos[2]+=fingers[3][4]*.94
    return pos,ori
def assign(s,records,world,xyz,scale,breath,bind):
    frames=hand_frames(s,[(g.note,g.alpha) for g in records],len(xyz),breath)
    for k,(p,r) in frames.items():
        if k.endswith('Tip'):continue
        origin=xyz+np.einsum('tij,tj->ti',world,p*scale)
        bind(k,origin,world@r)
def glove(s,style):
    from crew_skin import link,local,Zwrist,Arm,side,stack,bulb,B,web,tint,skin
    suffix=side(s);palm='glove'+suffix
    with local([0.,0.,Zwrist]):
        with link(palm):
            stack('dipped',[(.51,3.385,3.143),(.863,3.533,3.179),(3.119,3.709,3.409)],16,.919)
            stack('gloveknit',[(-10.24,3.803,1.686),(-9.674,4.186,1.703),(-8.236,4.61,1.966),
                (-6.37,4.82,2.223),(-4.29,4.538,2.465),(-2.08,3.863,2.485),(-.373,3.281,2.607),(2.02,3.507,3.161)],18,.827,.133,s*1.25)
            # Dipped coating follows the palm and ends at a fine knitted seam.
            stack('dipped',[(-10.15,3.902,1.315,0.,-.823*s),(-9.273,4.198,1.421,0.,-.857*s),
                (-6.696,4.538,1.615,.175,-.884*s),(-4.28,4.25,1.487,.153,-1.159*s),
                (-2.374,3.841,1.064,.027,-1.385*s),(-1.419,2.984,.68,.19,-1.411*s)],16,.846,.064,style.id*.4)
            for j,f in enumerate(fingers[:4]):
                x=f[1]
                web(tint('gloveknit',.87),[[x*.41,s*2.22,-3.42],[x*.916,s*2.12,-6.51],[x,s*1.638,-9.1]],.087,5)
            B('denim',.11,s*2.289,-4.605,3.381,.176,1.721,.081)
            B('amber',.718,s*2.405,-4.52,1.296,.093,.686,.041)
            B('label',-.725,s*2.396,-4.51,.964,.103,.28)
            for i in range(3):B('gasket',-.248,s*2.415,-3.812+i*.185,2.431,.088,.074)
            bulb('gloveknit',[3.073,-s*.747,-4.969],[1.714,1.798,2.663],13,6)
        for j,f in enumerate(fingers):
            h0,h1,h2=f[3];th=f[4];P=start(f,s)
            names=[key(f,s,i) for i in range(3)]
            def weights(p):
                d=Zwrist+P[2]-p[:,2]
                def fade(k):
                    x=np.clip((d-k+.827)/1.654,0.,1.)
                    return x*x*(3.-2.*x)
                a,b,c=fade(-.43),fade(h0),fade(h0+h1)
                return {palm:1.-a,names[0]:a-b,names[1]:b-c,names[2]:c}
            with local(P):
                with link(weights):
                    z=h0+h1+h2
                    profile=[(-.836,1.19),(.1,1.166),(.616,1.144),(h0-.726,1.057),
                         (h0-.302,1.066),(h0,1.092),(h0+.286,1.051),(h0+.491,.964),
                         (h0+h1-.344,.945),(h0+h1,.985),(h0+h1+.276,.929),
                         (z-.41,.934),(z,.94),(z+.461*th,.821),(z+.811*th,.503),(z+.94*th,.097)]
                    profile.sort()
                    rows=[(-d,r*th,r*th*.946) for d,r in reversed(profile)]
                    stack(tint('dipped',.912+j*.025),rows,9,.931)
                    stack('gloveknit',[(-.847,th*1.169,th*1.097),(-.283,th*1.213,th*1.148),
                         (.477,th*1.246,th*1.229),(.933,th*1.16,th*1.127)],9,.973)
                    for h,r in [(h0,th*1.093),(h0+h1,th*.987)]:
                        pts=[[i*r,s*(.946-i*i*.535)*r,-h+.057*i*i] for i in [-.61,-.333,0.,.331,.616]]
                        web(tint('dipped',.75),pts,.055,4)
