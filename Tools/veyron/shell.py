"""Coachwork sections. The door shut lines and glazing share the same analytic curves."""
from .geometry import *

NOSE=52.
TAIL=407.
PAINT='Black pearl'
# Shoulder station, half-width at the crown, crown height, max half breadth, rocker half breadth.
DIM=cubic([(44,81.,77.6,98.,96.5),(52,81.1,80.65,99.1,97.4),(73,81.2,85.84,99.72,97.8),
           (93,80.6,87.8,99.9,97.8),(116,79.,87.3,99.24,96.7),
           (138,77.3,86.8,97.,95.8),(170,77.5,85.9,94.3,94.2),
           (202,78.35,84.6,93.95,93.1),(242,80.4,82.65,94.05,93.2),
           (266,82.3,81.27,94.4,94.1),(294,83.8,80.15,96.3,95.6),
           (320,84.1,79.92,98.4,96.3),(348,83.7,80.1,99.7,97.95),
           (364,82.8,80.33,99.9,98.2),(386,79.,80.12,99.81,98.2),
           (407,72.2,78.5,99.32,97.1),(416,68.,77.4,98.,94.8)])
def top(s):return DIM(s)[...,1]
def edge(s):return DIM(s)[...,0]
def rail(s,sgn):return V(s,sgn*edge(s),top(s))
def sill(s):return 13.1+ease((s-392.)/43.)*8.8
def arch_curve(s):
    return np.maximum.reduce([sill(s),35.1+np.sqrt(np.maximum(0,39.32**2-(s-FRONT)**2)),
                              36.7+np.sqrt(np.maximum(0,41.03**2-(s-REAR)**2))])
def depth(s,z):
    width,height,wide,low=np.moveaxis(DIM(s),-1,0)
    f=ease((s-122.)/34.)*ease((323.-s)/44.)
    equator=55.-8.1*f
    section=3.0-.87*f
    v=clip((z-equator)/(height-equator),0.,1.)
    d=wide-(wide-width)*(1.-np.maximum(0.,1.-v**section)**(1./section))
    d-=ease((equator-z)/(equator-13.))*(wide-low)
    d-=f*1.95*np.exp(-((z-33.5)/7.9)**2)
    d-=f*1.38*np.exp(-((z-60.)/9.)**2)
    return d
def skinpos(s,z,sgn,shift=0.):return V(s,sgn*(depth(s,z)+shift),z)
def rim_station(t):
    return cubic([(0.,263.6),(.12,282.),(.26,296.7),(.41,301.1),(.56,299.),
                  (.72,287.),(.89,265.),(1.,239.25)],False)(t)
def height(s,t,lower):return top(s)+(lower-top(s))*(1.-cos(t*pi*.5))**1.24
def door_station(which,t):
    # t runs downwards from the window trim to the rocker.
    if which==0:return 139.1+18.6*t-5.1*t*t
    return 263.6-24.35*t+1.65*sin(t*pi)
def bottom(s):return 31.5+3.*ease((s-166.)/111.)
def doorpos(s,t,sgn,shift=0.):
    return skinpos(s,height(s,t,bottom(s)),sgn,shift)
def across(a,b,t):
    return mix(a,b,np.asarray(t)[...,None])
def reflect(sgn):return np.diag([1.,sgn,1.])

def sidewalls(k):
    # Continuous upper lips over the wheel cuts and rolled inner returns.
    for idx,(s0,y,r,w) in enumerate(AXLES):
        rad=39.32 if not idx else 41.03
        center=35.1 if not idx else 36.7
        angle=arc(-1.,181.,40)[::-1]
        s=s0+rad*cos(angle)
        z=center+rad*sin(angle)
        s[0],s[-1]=s0-rad,s0+rad
        z[0]=z[-1]=center
        with part(('Front' if not idx else 'Rear')+' • rolled wheel arch'):
            u,t=grid(np.arange(len(s)),14)
            a=s[u]
            b=height(a,t,z[u])
            skin(PAINT,skinpos(a,b,k),hint=k*Y)
            f=np.r_[s[0],s,s[-1]]
            h=np.r_[sill(s[0]),z,sill(s[-1])]
            p=skinpos(f,h,k)
            outward=unit(V(f-s0,0.,np.maximum(0,h-center)))
            lip=np.stack([p+outward*.58,p+k*Y*.1,p-outward*.37-k*Y*.35,p-outward*.53-k*Y*1.75])
            skin(PAINT,lip,hint=Y*k)
            pipe('Black inlay',p-outward*.48-k*Y*1.61,.3,5)
            strip('Liner',p-k*Y*1.7,p-k*Y*(w+11.),hint=-Z)
            plate('Liner',p-k*Y*(w+11.),Y*k,.41)
    with part('Jambs and rocker panel'):
        # Shoulder between the front lamp and the first arch and behind the last one.
        for a,b in ((NOSE,FRONT-39.32),(REAR+41.03,TAIL)):
            s,t=grid(line(2,a,b),14)
            skin(PAINT,skinpos(s,height(s,t,sill(s)),k),hint=Y*k)
        for which,limit in [(0,FRONT+39.32),(1,REAR-41.03)]:
            u,t=grid(6 if not which else 18,16)
            a=rim_station(t) if which else door_station(0,t)
            s=mix(a,limit,u)
            lip=2.73*np.maximum(0.,sin(t*pi))**1.5*(1.-u)**2 if which else 0.
            skin(PAINT,doorpos(s,t,k,lip),hint=Y*k)
        s,t=grid(line(28,FRONT+39.32,REAR-41.03),6)
        z=mix(bottom(s),sill(s),t)
        skin(PAINT,skinpos(s,z,k),hint=Y*k)
        s=line(32,FRONT+39.32,REAR-41.03)
        p=skinpos(s,sill(s),k)
        skin('Black inlay',np.stack((p+Z*1.41,p+Y*k*.66,p-.72*Z,p-.95*Z-Y*k*8)),hint=Y*k)
        pipe('Carbon',p-.75*Z,.48,5)
        # A dark, recessed step and weather seal remain in the aperture as the door opens.
        s=line(14,door_station(0,1.),door_station(1,1.))
        floor=skinpos(s,bottom(s),k)
        skin('Leather',np.stack((floor-Z*.35,floor-Y*k*3.3-Z*.8,V(s,k*69.,26.5),V(s,k*65.,17.6))),hint=Z)
        pipe('Rubber',floor-Y*k*2.15-Z*.08,.68,5)
        block('Machined',(195.,k*82.,29.),(58.,6.,.84),.35)
        for i in (0,1):
            t=line(15)
            p=doorpos(door_station(i,t),t,k)
            strip('Seam',p,p-k*Y*13.,hint=X*(1-2*i))
            pipe('Rubber',p-k*Y*1.65,.76,6)
        block('Liner',(140.,k*68.,53.),(10.,21.,48.),2.2)
        block('Liner',(261.,k*68.,54.),(7.1,17.,48.),2.)
    with part('Door skin '+side(k),'Door'+side(k)):
        u,t=grid(17,17)
        s=mix(door_station(0,t),door_station(1,t),u)
        pos=doorpos(s,t,k)
        skin(PAINT,pos,hint=Y*k)
        for edge_pos in (pos[0],pos[-1],pos[:,-1]):
            pipe('Seam',edge_pos+k*.035*Y,.235,6)
        inner=pos.copy()
        inner[...,1]=k*(70.8+3.83*t+2.1*cos(2*pi*t))
        inner[...,2]-=.4
        skin('Leather',inner,hint=-Y*k)
        for a,b,h in ((pos[0],inner[0],-X),(pos[-1],inner[-1],X),(pos[:,0],inner[:,0],Z),(pos[:,-1],inner[:,-1],-Z)):
            strip('Black inlay',a,b,h)
        pipe('Rubber',pos[:,0],.55,6)
        for p in (inner[0],inner[-1],inner[:,-1]):pipe('Rubber',p,.54,5)
        # Interior pull, lock surround, armrest and speaker.
        block('Black inlay',(193.,k*72.,54.),(69.,11.,6.8),2.6)
        block('Leather',(205.,k*69.,57.5),(45.,8.,3.5),1.3)
        pipe('Brushed alloy',curve([[161.,k*71.5,77.],[173.,k*67.,69.],[188.,k*65.,57.5]],12),1.16,7)
        block('Polished',(192.,k*69.7,72.8),(13.,2.4,1.5),.65)
        disk('Honeycomb',V(172.,k*72.,44.),-k*Y,7.2,22)
        torus('Machined',V(172.,k*71.7,44.),-k*Y,7.55,.38,28)
        # Flushed pull handle with fingertip recess and key cylinder.
        at=skinpos(242.,67.3,k)
        ball('Seam',at,[11.,1.18,3.5],20,8)
        ball('Black inlay',at+Y*k*.76,[9.86,1.3,3.33],20,8)
        block('Polished',at+Y*k*1.84+Z*.37,(20.8,2.62,2.9),1.24)
        disk('Dark alloy',at+Y*k*3.22+X*6.86+Z*.33,Y*k,.7,12)
    # Concave side intake bounded by the door and a long swept lip on the rear quarter.
    with part('Side intake'):
        u,t=grid(10,32)
        a=door_station(1,t)
        s=mix(a,rim_station(t),u)
        lip=np.maximum(0.,sin(pi*t))
        offset=2.73*lip**1.5*u-13.1*lip**.84*ease(u)
        p=doorpos(s,t,k,offset)
        skin(PAINT,p,hint=Y*k,bright=.29+.71*(1.-u)**2)
        edge_out=doorpos(s[-1],t[-1],k,2.73*lip[-1]**1.5)
        skin('Honeycomb',np.stack((p[-1],edge_out)),hint=-X,bright=.48)
        pipe(PAINT,edge_out,.72,7)
        pipe('Seam',p[0],.235,5)
    with part('Wheelhouse floor'):
        block('Liner',(233.,45.*k,16.),(197.,78.,5.),1.9)
        block('Liner',(102.,35.*k,21.),(130.,48.,12.))
        block('Liner',(353.,35.*k,24.),(140.,42.,10.))

# The bumper fascia, wheel shoulder and hood all meet at the same transverse ring.
def nose(y,z):
    r=np.abs(y)/edge(NOSE)
    return .36+21.9*r*r+6.1*r**5+4.6*((z-32.5)/22.)**2-(1.-ease((z-13.)/9.))*2.56
def nosep(y,z,off=0.):return V(nose(y,z)-off,y,z)
def centerline(s):
    return cubic([(44,76.8),(52,78.6),(68,81.28),(86,83.31),(104,85.34),(133,86.1)])(s)
def hoodz(s,y):
    r=clip(np.abs(y)/edge(s),0.,1.)
    height=mix(centerline(s),top(s),ease((r-.54)/.46))
    return height+(1.-ease((s-84.)/52.))*((1.-r*r)*.15-1.37*np.exp(-((r-.695)/.171)**2))
def nosepatch(y,t):
    base=nose(y,54.)
    h=hoodz(NOSE,y)
    dy=NOSE-base
    # Smooth highlight from the rising front bumper to the wheel shoulder.
    f=1.-t
    s=base+dy*(.344*t+.872*t*t-.216*t*t*t)
    z=mix(54.,h,t*(1.-.18*t)+.18*t)+(t*(1-t))*((h-54.)*.82-.30*dy)
    z+=2.18*(1.-(y/edge(NOSE))**2)*f*f*ease(t*7.)
    return V(s,y,z)
def screenbase(r,k):
    s=99.3+39.8*(r**2.58)
    y=edge(s)*r
    return V(s,k*y,hoodz(s,y))

def front(k):
    w=edge(NOSE)
    with part('Front deck and fenders'):
        y,t=grid(line(30,0.,w),17)
        skin(PAINT,nosepatch(y*k,t),hint=Z-X*.5)
        u,r=grid(22,30)
        a=screenbase(r,k)[...,0]
        s=mix(NOSE,a,u)
        y=edge(s)*r
        skin(PAINT,V(s,k*y,hoodz(s,y)),hint=Z)
        u,t=grid(line(38,0.,w),line(12,13.1,54.))
        skin(PAINT,nosep(u*k,t),hint=-X)
        # Bumper corner sweeps continuously to the flank at the arch.
        u,t=grid(14,16)
        a=height(NOSE,t,sill(NOSE))
        f=1.-(1.-cos(t*pi*.5))**1.24
        h=mix(sill(NOSE),54.,f)
        b=nosepatch(k*w,u)
        base_s=mix(nose(w,sill(NOSE)),NOSE,.67*u+.33*u**2)
        z=mix(sill(NOSE),b[...,2],f)
        s=mix(base_s,b[...,0],f)+(nose(w,h)-mix(nose(w,sill(NOSE)),nose(w,54.),f))*(1.-u)
        y=mix(w,depth(NOSE,a),1.-(1.-u)**1.56)
        skin(PAINT,V(s,k*y,z),hint=k*Y-X)
        # Panel gap sweeps from the horse-shoe past the two headlamps to the A pillar.
        t=line(22)
        u=41.37+16.*t+1.5*sin(pi*t)
        p=nosepatch(k*u,t)
        r=mix(57.37/w,.986,t**.83)
        s=mix(NOSE,screenbase(r,k)[...,0],t)
        dh=V(s,k*r*edge(s),hoodz(s,r*edge(s)))
        low=nosep(k*mix(23.,41.37,t),mix(32.,54.,t),.16)
        seam=np.concatenate((low[:-1],p[:-1],dh))
        pipe('Seam',seam,.374,6)
        pipe('Black inlay',seam+Y*k*.48,.15,5)
        # Lower chin and the dark leading edge under each intake.
        y=line(32,0.,w)
        a=nosep(k*y,13.1)
        b=skinpos(NOSE,13.1,k)
        tips=np.vstack((a,curve([a[-1],[41.,k*94.5,13.1],b],8)[1:]))
        skin('Black inlay',np.stack([tips+Z*1.15,tips-X*.53,tips-Z*.67+X,tips-Z*.69+X*4.12]),hint=-X)
        pipe('Carbon',tips-Z*.34,.49,6)
        strip('Liner',tips,V(np.full(len(tips),52.5),tips[:,1],13.),-Z)
    headlights(k)

def headlights(k):
    # Curved projector recess and clear polycarbonate cover following the fender.
    def surface(a,f):
        y=42.58+37.55*a+f*(6.85-5.7*a)
        t=.018+f*(.242+.113*a)*np.maximum(.0,1-(2.*a-1.)**6)**.47
        return nosepatch(y*k,t)
    # Local outward offsets keep the bezel and lenses separate from the painted skin.
    beam=unit(np.array([-.76,.32*k,.63]))
    with part('Headlamps'):
        u,t=grid(21,9)
        pos=surface(u,t)
        up=unit(np.cross(tangent(pos,0,False),tangent(pos,1,False)))
        if dot(up,beam).sum()<0:up=-up
        edge_ring=np.vstack((pos[:,0],pos[-1,1:],pos[-2::-1,-1],pos[0,-2:0:-1]))
        pipe('Seam',edge_ring+.44*beam,.57,6,True,axis=beam)
        pipe('Mirror',edge_ring+.65*beam,.21,5,True,axis=beam)
        skin('Polished',pos+.56*beam,hint=beam,uv=xy(u,t))
        for i,(x,rad) in enumerate(((.237,4.12),(.576,5.17),(.837,3.38))):
            p=surface(x,.51)+.96*beam
            normal=unit(beam+np.array([-.21,k*(x-.2)*.17,0]))
            disk('Gunmetal',p,normal,rad,22)
            torus('Mirror',p+.24*normal,normal,rad,.42,24,6)
            torus('Ice',p+.51*normal,normal,rad*.79,.25,18,5)
            disk('Headlamp' if i==1 else 'Ice',p+.45*normal,normal,rad*.693,21)
            ball('Headlamp',p+.75*normal+Z*.46,[.76,.44*rad,.535*rad],14,7)
        p=surface(.78,.135)
        bar=surface(line(16,.63,.94),.135)+beam*.89
        pipe('White enamel',bar,.37,6)
        strength=(np.maximum(0.,sin(pi*u)*sin(pi*t)))**.59
        lens=pos+beam*(.81+1.76*strength)[...,None]
        skin('Lens',lens,hint=beam)
