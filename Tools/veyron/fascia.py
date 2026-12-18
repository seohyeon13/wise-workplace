"""Radiator hoop and Bentley-era EB detailing, rear lamps, wing and exhaust."""
from .shell import *
from .running_gear import monogram

def radiator():
    with part('Horseshoe grille'):
        # Smooth upper arch, inward leaning sides and two tight lower corner radii.
        half=curve([[0.,60.1],[5.83,59.35],[11.7,56.44],[16.3,50.6],[18.,42.4],[17.36,31.6],
                    [14.92,20.26],[13.82,18.38],[9.08,17.61],[0.,17.6]],32)
        rim2=np.concatenate([half,half[-2:0:-1]*[-1.,1.]])
        def hoop(scale,off):
            y,z=rim2[:,0]*scale,38.+(rim2[:,1]-38.)*scale
            # The nose behind the arch bends toward the windshield.
            return V(-off+.085*(y/18.)**2-.14*(z-38.)/22.,y,z)
        outer=hoop(1.065,-.02)
        rim3=hoop(.929,.23)
        inner=hoop(.89,-.43)
        back=V(nose(outer[:,1],np.minimum(54.,outer[:,2]))+2.6+np.maximum(outer[:,2]-53.,0.)*.85,
               outer[:,1]*1.03,outer[:,2]*1.02)
        skin(PAINT,np.stack([back,hoop(1.093,-1.14),outer,hoop(1.036,.105)]),wrap=(False,True),hint=-X)
        skin('Mirror',np.stack([hoop(1.038,.095),hoop(1.018,.291),hoop(.957,.36),rim3,inner]),
             wrap=(False,True),hint=-X)
        strip('Gunmetal',inner,hoop(.862,-1.),closed=True)
        pipe('Seam',outer,.35,6,True,axis=X)
        pipe('Polished',rim3,.115,6,True,axis=X)
        grille=hoop(.895,.018)
        plate('Honeycomb',grille,-X,.96,uv=grille[:,1:3])
        # Lower chrome tooth.
        plate('Mirror',np.array([[-.47,-1.76,18.66],[-.65,0.,22.18],[-.47,1.76,18.66]]),-X)
        center=V(-.43,0.,49.53)
        ellipse=superoval(4.83,2.41,.946,40)
        p=center+V(0,ellipse[:,0],ellipse[:,1])
        pipe('Mirror',p,.21,6,True,axis=X)
        inside=center+(p-center)*.954-X*.07
        # Viewed from the nose, the passenger side (+Y) is on the left.
        plate('Badge',inside,-X,1.,uv=xy(.5-ellipse[:,0]/9.66,.5-ellipse[:,1]/4.82))
    for k in SIDE:
        with part('Front cooling inlet'):
            e=superoval(27.36,8.41,.47,48)
            y,z=(e[:,0]+53.82)*k,31.27+e[:,1]
            a=nosep(y,z,.17)
            # A smooth perimeter, inner return, deep black cavity and mesh skin.
            b=nosep((53.67+.98*e[:,0])*k,31.28+.94*e[:,1],.59)
            c=nosep((53.56+.946*e[:,0])*k,31.28+.823*e[:,1],.42)
            skin('Black inlay',np.stack((a+X*.38,b-X*.54,c)),wrap=(False,True),hint=-X)
            pipe(PAINT,b-X*.58,.7,7,True,axis=X)
            p=nosep((53.49+.944*e[:,0])*k,31.28+.817*e[:,1],.98)
            inset=nosep(k*(53.49+.91*e[:,0]),31.28+.775*e[:,1],.91)
            strip('Seam',b-X*.4,p,-X,True)
            # A fan would take a chord through the curved nose. Nest mapped rings instead.
            r=line(9,.0001,1.)[:,None]
            y=k*(53.49+.934*e[:,0]*r)
            z=31.28+.8*e[:,1]*r
            skin('Honeycomb',nosep(y,z,.91),hint=-X,wrap=(False,True),uv=xy(y,z))
            pipe('Seam',p,.47,6,True,axis=X)
        with part('Front shut line'):
            y=line(7,19.06,26.)*k
            pipe('Seam',nosep(y,32.4,.1),.28,6)

def tailpos(y,z,off=0.):
    r=np.abs(y)/67.5
    s=LENGTH-.00355*y*y-1.6*r**6-.0061*(z-46.)**2
    s-=ease((z-62.)/22.)*(6.-2.*r)
    s-=ease((38.-z)/23.)*(1.5+9.*r**2)
    return V(s+off,y,z)

def rear(k):
    w=66.3
    with part('Tail and engine grille surround'):
        y,t=grid(line(28,0.,w),16)
        height1=81.97-1.74*(y/w)**2
        height0=15.56+2.46*(y/w)**2
        z=mix(height0,height1,t)
        skin(PAINT,tailpos(k*y,z),hint=X)
        s_end=tailpos(k*y,height1)
        deck=across(V(TAIL,k*y,top(TAIL)),s_end,t)
        deck[...,2]+=3.9*sin(pi*t)
        skin(PAINT,deck,hint=Z)
        # Compound corner from rear fascia up over the rear shoulder.
        a,t=grid(17,18)
        top0=top(TAIL)
        lo=sill(TAIL)
        sec=1.-(1.-cos(.5*pi*t))**1.24
        h0=mix(lo,top0,sec)
        h1=mix(18.02,80.23,sec)
        q=tailpos(k*w,h1)
        y0=depth(TAIL,h0)
        s=mix(TAIL,q[...,0],sin(a*pi*.5))
        y=mix(y0,w,1.-cos(a*pi*.5))
        y-=ease((48.-h0)/34.)*sin(a*pi)*3.75
        z=mix(h0,h1,a)
        z+=2.35*sin(a*pi)*sec
        corner=V(s,k*y,z)
        skin(PAINT,corner,hint=X+Y*k)
        # Fair the small panel between the wing shelf and the outer ridge.
        f=line(6)
        p=corner[:,0]
        bridge=np.stack([V(mix(TAIL,point[0],f),mix(w,abs(point[1]),f)*k,
                          mix(top0,point[2],f)+2.5*sin(pi*f)*i/len(p)) for i,point in enumerate(p)])
        skin(PAINT,bridge,hint=Z)
        pipe('Seam',corner[-1,:],.23,6)
        def cornerp(u,z):
            f=clip((z-18.02)/(80.23-18.02),0.,1.)
            d=mix(sill(TAIL),top(TAIL),f)
            s=mix(TAIL,tailpos(k*w,z)[...,0],sin(u*pi*.5))
            y=mix(depth(TAIL,d),w,1.-cos(u*pi*.5))
            return V(s,k*y,z)
        u,t=grid(line(18,.06,.714),4)
        z=49.15+4.22*t+1.22*u
        band=cornerp(u,z)+V(.41,Y[1]*k*.42,0)
        skin('Red jewel',band,hint=k*Y+X)
        pipe('Seam',band[:,0],.3,5)
        pipe('Seam',band[:,-1],.25,5)
        z=np.full(len(a),54.46)
        pipe('Seam',cornerp(a[:,0],z)+.09*k*Y,.19,5)
        # Behind the two supports the continuous dark vent reaches the rear lights.
        block('Seam',(404.,k*26.,82.5),(47.,52.9,4.6),1.76)
        block('Carbon',(403.,k*27.,84.7),(42.7,53.42,.6),.24)
    with part('Tail lamps '+side(k)):
        for idx,y in enumerate((38.34,55.63)):
            z=67.42+.52*idx
            axis=unit(V(1.,k*(.0071*y+.09*idx),.45))
            center=tailpos(k*y,z,.92)
            # Three concentric lens rings and a clear central optic.
            barrel('Seam',center-axis*3.2,center+axis*.28,8.49,35)
            torus('Black chrome',center+axis*.21,axis,8.27,.31,35)
            disk('Red jewel',center+axis*.39,axis,8.04,32)
            torus('Rear lamp',center+axis*.585,axis,6.27,1.58,39,8)
            torus('Red jewel',center+axis*.96,axis,7.52,.38,38,5)
            torus('Mirror',center+axis*.983,axis,4.91,.245,32,6)
            disk('Reverse',center+axis*.78,axis,4.71,25)
            torus('Ice',center+axis*.93,axis,4.11,.47,32,6)
            disk('Gunmetal',center+axis*.838,axis,3.47,23)
            disk('Polished',center+axis*1.07,axis,2.64,21)
            torus('Reverse',center+axis*1.15,axis,2.28,.28,18,5)
            # A thin convex clear cover.
            u,a=grid(7,circle(28))
            v,h=ortho(axis)
            dome=center+(2.43-1.86*u**2)[...,None]*axis+7.87*u[...,None]*(cos(a)[...,None]*v+sin(a)[...,None]*h)
            skin('Lens',dome,hint=axis,wrap=(False,True))
    with part('Rear aperture and diffuser'):
        u,v=grid(line(29),line(13,-1.,1.))
        y=k*(65.2*u*(1.-.071*v**8))
        z=48.12+8.47*v
        grille=tailpos(y,z,.327)
        skin('Honeycomb',grille,hint=X,uv=xy(y,z))
        pipe('Black inlay',np.vstack((grille[:,0],grille[-1,1:],grille[-2::-1,-1]))+.48*X,.976,7,axis=X)
        # Central, subtly convex plate blank.
        a,b=grid(line(12,0.,27.2),line(4,39.47,56.87))
        panel=tailpos(k*a,b,.82)
        skin('Black inlay',panel,hint=X)
        pipe('Black chrome',panel[-1],.41,5)
        y=k*line(32,0.,w)
        top_d=tailpos(y,35.4-14.28*np.exp(-(y/13.16)**6),.18)
        end_d=tailpos(y,15.56+2.46*(y/w)**2,.15)
        f=line(9)[:,None]
        mat_z=mix(end_d[:,2],top_d[:,2],f)
        p=tailpos(y,mat_z,.58)
        skin('Carbon',p,hint=X)
        pipe('Gunmetal',top_d+.76*X,.42,6)
        strip('Liner',end_d,V(405.,y,17.),-Z)
        for h in (21.,44.,60.):
            block('Carbon',(421.-(h/60.)**2*5.,k*h,17.1),(24.,1.2,6.2),.51)

def wing():
    with part('Central exhaust'):
        edge=superoval(8.73,7.35,.41,36)
        y=edge[:,0]*(1.+.0124*edge[:,1])
        z=edge[:,1]+26.74
        p=tailpos(y,z,1.12)
        q=p.copy()
        q[:,0]=445.9
        frame=p.mean(0)+(p-p.mean(0))*1.355
        plate('Seam',frame+X*.08,X)
        pipe('Gunmetal',frame,.85,7,True,axis=X)
        strip('Exhaust',p-X*.5,q,closed=True)
        pipe('Polished',q,.85,8,True,axis=X)
        pipe('Brushed alloy',p-X*.47,.49,6,True,axis=X)
        plate('Seam',p-X*.17,X,.1)
        r=q.mean(0)+.88*(q-q.mean(0))
        pipe('Black chrome',r,.34,6,True,axis=X)
        for y in np.linspace(-5.6,5.6,5):
            pipe('Exhaust',np.array([[445.25,y,22.2],[445.25,y,31.1]]),.17,4)
    with part('Tail badge'):
        center=tailpos(0.,68.2,1.4)
        v=unit(Z-.48*X)
        monogram(center,Y,v,10.78,'Mirror',.065)
    with part('Raised aerofoil'):
        # Two distinct horizontal surfaces. The silver uprights sit in sockets in the lower shelf.
        for k in SIDE:
            u,t=grid(line(16),10)
            y=k*57.6*u
            base=V(405.+30.*t-4.92*u*u,y,85.7+3.64*t*t+.76*sin(t*pi)-1.21*u*u)
            skin(PAINT,base,hint=Z)
            skin('Carbon',base-Z*2.2,hint=-Z)
            strip('Black inlay',base[:,-1],base[:,-1]-Z*2.2,X)
            strip('Black inlay',base[-1],base[-1]-Z*2.2,Y*k)
            strip('Black inlay',base[:,0],base[:,0]-Z*2.2,-X)
            for y0 in (41.9,49.45):
                a=V(406.,k*y0,84.5)
                b=V(420.,y0*k,107.5)
                barrel('Brushed alloy',a,b,2.38,12)
                barrel('Mirror',b,b+V(3.75,0.,6.85),1.51,10)
            block('Dark alloy',(415.,k*45.66,100.),(6.7,10.91,12.),.85,turn(Y,.52))
            hook=np.array([[417.,k*45.9,102.],[412.,k*45.9,111.5],[429.,k*45.9,113.1]])
            pipe('Machined',hook,1.41,7,True,axis=Y)
            barrel('Dark alloy',V(422.,k*50.6,108.91),V(423.,k*50.6,113.),1.16,8)
            y=k*62.02*u
            x=398.6+42.4*t+1.16*u**2
            h=112.48+6.09*t+1.21*sin(pi*t)-2.17*u*u
            topfoil=V(x,y,h)
            under=topfoil-Z*(.46+2.44*sqrt(np.maximum(0.,sin(pi*t)))*(1.-.55*t))[...,None]
            skin(PAINT,topfoil,hint=Z)
            skin('Carbon',under,hint=-Z)
            for a,b,hint in ((topfoil[:,0],under[:,0],-X),(topfoil[:,-1],under[:,-1],X),(topfoil[-1],under[-1],k*Y)):
                strip('Black inlay',a,b,hint)
            pipe(PAINT,topfoil[:,0],.38,6)
            pipe('Carbon',topfoil[:,-1],.28,5)
        band=tailpos(line(19,-26.,26.),79.82,.81)
        pipe('Rear lamp',band,.65,6)
