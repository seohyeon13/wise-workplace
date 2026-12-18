"""Cabin geometry shared by cockpit view and the exterior. A metre of body equals 100 model units."""
from .geometry import *
from .running_gear import monogram

WHEEL=V(178.,-38.6,68.3)
AXIS=unit(X+.32*Z)
UP=unit(np.cross(AXIS,Y))
RAD=17.16

def upholstered(k):
    y=k*38.6
    with part('Quilted bucket '+side(k)):
        # Floor pan, centre cushion, raised thigh wings and an inclined padded backrest.
        block('Liner',(190.,k*34.,16.5),(174.,71.,5.3),2.)
        block('Gunmetal',(213.,y,20.26),(49.,44.,3.),1.)
        block('Leather',(205.,y,23.31),(50.,46.,6.1),2.94)
        a,b=grid(line(12,-1.,1.),line(15,-1.,1.))
        p=V(204.+a*21.9,y+b*19.02,26.2+2.56*b**2-1.64*a+.22*cos(a*11))
        skin('Suede',p,hint=Z)
        shape=cubic([(0.,217.,27.,21.),(.2,228.,41.,24.),(.48,239.,67.,23.7),(.69,244.,84.,24.),
                     (.79,247.,91.,16.),(.85,250.,97.,11.8),(.95,251.,105.,12.6),(1.,253.,107.2,9.7)],False)
        a,b=grid(line(18),line(14,-1.,1.))
        xx,z,w=np.moveaxis(shape(a),-1,0)
        c=clip((a-.66)/.18,0.,1.)
        bend=(5.21-2.98*c)*b**4+.74*cos(a*4.85)
        mid=V(xx-bend,y+b*w,z+.74*(1.-b*b))
        skin('Leather',mid,hint=-X)
        rear=V(xx+5.21,y+b*(w-.91),z)
        skin('Black inlay',rear,hint=X)
        for edge in (0,-1):
            strip('Leather',mid[edge],rear[edge],hint=Z)
            strip('Leather',mid[:,edge],rear[:,edge],hint=-Y if not edge else Y)
            pipe('Stitch',mid[:,edge]-.19*X,.096,4)
            pipe('Red stitch',mid[:,edge]-.3*X+Y*(.54 if not edge else -.54),.142,5)
        for sg in SIDE:
            ball('Leather',V(206.,y+sg*20.6,28.4),[23.42,4.84,5.82],16,8)
            ball('Leather',V(227.,y+sg*19.37,53.5),[6.4,5.32,22.1],17,10,turn(Y,.4))
            pipe('Stitch',mid[1:14,2 if sg<0 else -3]-.18*X,.124,4)
        # Embossed head restraint.
        monogram(V(249.99,y,99.9),-Y,Z,4.55,'Stitch',.051)
        # Belt receivers and the shoulder strap on the outside bolster.
        block('Belt',(222.,y-k*23.8,33.),(5.2,3.16,10.2),.86,turn(Y,.27))
        block('Red jewel',(223.,y-k*23.8,38.),(4.32,2.87,1.85),.46)
        block('Belt',(245.,k*64.2,68.),(4.55,2.18,65.),.68,turn(Y,.3))
    with part('Instument fascia and leather dash'):
        # Instrument brow follows the windscreen base.
        u,t=grid(12,13)
        s=103.+u*54.+14.*t*t*(1.-u)
        h=82.4-9.7*u**5+1.45*sin(pi*u)-1.46*t**2
        p=V(s,k*t*77.,h)
        skin('Leather',p,hint=Z)
        end=V(np.full(14,150.),k*t[-1]*74.6,45.2+1.28*t[-1])
        skin('Leather',np.stack([p[-1],p[-1]+X*1.8-6.*Z,end]),hint=X)
        strip('Liner',p[:,-1],p[:,-1]-Z*34.,Y*k)
        strip('Liner',end,end-X*26.,-Z)
        pipe('Stitch',p[-2]+Z*.08,.085,5)
        # Three slats behind each polished circular air outlet.
        origin=V(159.13,k*63.5,68.64)
        disk('Seam',origin,X,5.76,20)
        torus('Polished',origin+X*.36,X,5.84,.75,24,6)
        for j in [-1,0,1]:
            block('Gunmetal',origin+Y*j*2.32+X*.22,(2.,.78,8.52))
        block('Liner',(205.,k*65.,20.7),(110.,9.1,5.2),.91)

def instruments():
    with part('Driver binnacle'):
        block('Leather',(148.,-38.6,72.07),(17.6,41.2,12.42),3.71)
        a,b=grid(9,arc(-69.,69.,20))
        brow=V(133.7+26.88*a,-38.6+24.16*sin(b),74.+13.41*cos(b)-2.8*(1.-a))
        skin('Leather',brow,hint=Z)
        pipe('Leather',brow[-1],.75,7)
        for i in range(-2,3):
            r=6.34 if not i else (4.71 if abs(i)==1 else 3.32)
            c=V(158.,-38.6+i*(11.21 if abs(i)<2 else 9.84),76.71-.84*abs(i)**1.85)
            disk('Instrument',c,AXIS,r,24)
            torus('Polished',c+.25*X,AXIS,r,.38,24,5)
            for a in arc(-150.,150.,12):
                p=sin(a)*Y+cos(a)*UP
                pipe('Index',np.stack([c+p*r*.72,c+p*r*.918])+.31*AXIS,.106,4)
            pipe('Rear lamp',np.stack([c-.15*Y,c-.61*r*Y-.25*r*UP])+.36*AXIS,.141,5)
            disk('White enamel',c+.38*AXIS,AXIS,.46,8)
        barrel('Liner',WHEEL-34.*AXIS,WHEEL-2.*AXIS,4.98,19)
        for k in SIDE:
            barrel('Black inlay',WHEEL-9.*AXIS,WHEEL-7.*AXIS+15.*k*Y,.81,8)
        for y in (-43.,-28.5):
            block('Brushed alloy',(129.,y,29.),(3.2,7.2,10.1),1.1,turn(Y,.46))
    with part('Leather steering wheel','Steering'):
        torus('Leather',WHEEL,AXIS,RAD,1.73,48,9)
        torus('Stitch',WHEEL+.71*AXIS,AXIS,RAD-1.58,.115,42,4)
        for i in (-1,1,0):
            v=unit(.14*UP+i*Y) if i else -UP
            block_axis=np.stack([AXIS,np.cross(v,AXIS),v],axis=-1)
            block('Polished',WHEEL+v*10.62-AXIS*1.31,(2.4,4.32,11.6),.97,block_axis)
            block('Black inlay',WHEEL+v*9.64-AXIS*.43,(1.74,3.36,8.8),.76,block_axis)
            if i:
                ball('Leather',WHEEL+v*15.25-AXIS*.6,[2.37,2.45,3.82],14,7)
        barrel('Polished',WHEEL-AXIS*5.,WHEEL+AXIS*.45,7.93,29)
        barrel('Leather',WHEEL-AXIS*.7,WHEEL+AXIS*1.05,7.45,28)
        monogram(WHEEL+AXIS*1.23,Y,UP,5.23,'Polished',.05)
    with part('Brushed centre console'):
        block('Leather',(199.,0.,29.),(110.,26.,29.),5.)
        block('Leather',(217.,0.,43.),(50.,23.,8.),3.83)
        # Curved polished waterfall blends into transmission tunnel.
        path=curve([[137.,0.,80.9],[151.,0.,79.],[159.,0.,73.],[167.,0.,53.],
                    [174.,0.,45.81],[183.,0.,44.5],[192.,0.,44.5]],28)
        i,u=grid(np.arange(len(path)),line(8,-1.,1.))
        w=(11.6-3.04*(i/28.)**2)*sqrt(1.-.984*clip(1.-i/10.,0.,1.)**3)
        p=path[i]+V(.26*(1.-u*u),w*u,.27*(1.-u*u))
        skin('Machined',p,hint=X+Z)
        for k in (0,-1):pipe('Black chrome',p[:,k],.88,7)
        for i,rad in ((6,2.25),(11,1.2),(14,2.48),(19,2.82)):
            c=path[i]+X*.76+Z*.51
            n=unit(np.cross(Y,path[i+1]-path[i-1]))
            if n[0]<0:n=-n
            if i>11:block('Instrument',c,(1.7,16.86,2.2),.82,turn(Y,-.38))
            barrel('Polished',c,c+n*2.4,rad,17)
            disk('Red jewel' if i==11 else 'Instrument',c+n*2.49,n,rad*.815,16)
        for k in SIDE:
            c=path[10]+Y*k*5.51+X*1.14
            torus('Mirror',c,AXIS,2.76,.44,18,5)
            disk('Gunmetal',c,AXIS,2.34,16)
            for i in (-1.,0.,1.):block('Machined',c+.42*X+Y*i*1.04,(.32,.27,3.84))
        barrel('Polished',V(182.,0.,44.4),V(181.,0.,54.9),1.36,12)
        ball('Leather',V(181.,0.,54.7),[2.7,2.9,5.64],16,8)
        torus('Mirror',V(182.,0.,45.5),Z,3.38,.41,17,5)
        for k in SIDE:
            for i in range(5):
                block('Black inlay',(176.5+2.05*i,k*6.,45.15),(1.42,2.25,.43))
    with part('Headliner'):
        block('Suede',(263.,0.,54.6),(8.,134.6,77.4),2.87)
        block('Leather',(260.,0.,92.18),(14.,132.,7.81),2.99)
        barrel('Black inlay',V(174.,0.,114.),V(178.,0.,103.81),1.2,8)
        block('Black inlay',(178.,0.,103.81),(2.41,22.61,6.45),.94)
        block('Mirror',(179.25,0.,103.81),(.48,21.43,5.52),.18)

def cabin():
    for k in SIDE:upholstered(k)
    instruments()
