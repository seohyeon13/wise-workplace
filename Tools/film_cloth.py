"""One continuous double-faced cloth. Sections follow the tool or roller in cm."""
from film_core import *
from field_kit import g

def cotton():
    warm=(.727,.691,.563,.011,.846)
    clean=(.802,.785,.683,.012,.797)
    edge=(.549,.541,.442,.013,.829)
    thread=(.03,.308,.261,.008,.757)
    def points(u,v,n):
        # Rolled selvage, scalloped pile, folded-over corner and loose cuff.
        u,v=np.broadcast_arrays(u,v)
        depth=(.64+.104*np.sin(7.1*u+v*.22)+.088*np.cos(4.*u-v*.25)
              +.071*np.cos(21.*u+.174*v))
        crease=np.sin(10.4*u-.064*v)+.46*np.cos(14.*u+.6*v)
        x=8.9*u*(.904+.066*np.sin(.23*v)+.029*np.cos(.41*v+3.*u))+.22*np.sin(.45*v)
        x+=.081*np.cos(v*1.64-8.*u)+.77*np.maximum(0.,.1-v/13.)*np.cos(4.*u)
        y=n*depth+crease*(.193+.559*np.abs(u)**3+.278*np.clip(-v*.1,0.,1.))
        z=v+.56*np.sin(6.32*u+.13*v)+.24*np.cos(14.*u-.038*v)+.073*np.cos(22.*u)+.88*u
        return np.stack([x,y,z],axis=-1)
    U=np.linspace(-1.,1.,37)[None,:]
    H=np.linspace(-10.8,21.8,41)[:,None]
    front,back=points(U,H,1.),points(U,H,-1.)
    g.skin(clean,front[:,::-1],True)
    g.skin(warm,back,True)
    for sign in (-1,1):
        across=np.linspace(-1.,1.,5)[:,None]
        side=sign+sign*np.sqrt(1.-across**2)*.046
        g.skin(edge,points(side,H.T,across)[::sign],True)
        for u,w,c in ((.642,.096,thread),(.788,.029,thread),(-.925,.052,warm),(.943,.054,warm)):
            # Thread follows the face grid so the seam never turns into
            # a set of disconnected bars on the sharp folds.
            def sample(x):
                j=np.clip((x+1.)*18,0.,35.9999)
                lo=int(j)
                sheet=front if sign==1 else back
                v=sheet[:,lo]*(1.-j+lo)+sheet[:,lo+1]*(j-lo)
                return v+[0.,sign*.054,0.]
            ribbon=np.stack([sample(x)for x in np.linspace(u-w*.5,u+w*.5,5)],axis=1)
            g.skin(c,ribbon[:,::-sign],True)
        z=H[0,0] if sign<0 else H[-1,0]
        g.skin(edge,points(U,z+sign*np.sqrt(1.-across**2)*.26,across)[::sign],True)
    # A second, shorter flap lying on the first, with a loose turned-under hem.
    tab=points(U,np.linspace(-10.1,-4.84,11)[:,None]+.77*np.cos(U*4.),1.96)
    g.skin(warm,tab[:,::-1],True)
    for j in [0,-1]:
        axis=tab[j]+[0,.019,0.]
        hose(edge,axis,.151,7)
    for j in np.arange(0,34,2):
        hose(clean,tab[8,j:j+2]+[0.,.12,0.],.054,5)

def draw_in(s,grip,palm,theta,rub,advance):
    with s.prop('닦는 천',grip):
        cotton()
    low,high=-13.,24.5
    offset=4.4*advance
    frameset=[]
    # Measured relative to the grip frame so rewinding does not need a
    # previous physics tick. Arriving material flattens inside the nip.
    for v in np.linspace(low,high,31):
        arc=theta*31.+v+offset
        a=np.minimum(np.pi*.5,arc/31.)
        through=np.maximum(arc-31.*np.pi*.5,0.)
        thin=1.-.932*ease(1.11,1.555,a)
        radius=31.+1.39*thin
        p=V(palm[:,0]-.056*v+.13*sin(.33*v+7.7*T)*rub,81.+radius*cos(a)-through,184.+radius*sin(a))
        r=rx(np.degrees(a))
        p-=palm
        fall=V(-.089*v,-.97-.05*v,v)
        # Before contact, the free end follows the wrist. Do not rotate
        # disconnected copies over the cloth during the exchange.
        seal=ease(4.96,6.13)
        angle=ang(12.+sin(T*3.1)*5.,-13.,14.)
        p=mix(apply(angle,fall),p,seal)
        r=steer(angle,r,seal)
        frameset.append(serialize(p,r,V(1.,thin,1.)))
    trains=np.stack(frameset,axis=1)
    center=trains[:,int(round(-low/(high-low)*30.))]
    # A lateral wipe must move the fabric with the palm. Compression
    # moves the centre down the tangent but never locks its world X.
    assert np.max(np.abs(center[(T>6.15)&(T<9.7),0]))<.28
    s.channel[-1].update(links=len(frameset),curve=s.bytes(trains),
                         firstZ=low,lastZ=high)
