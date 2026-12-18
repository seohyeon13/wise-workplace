"""Planting plan. Each tree has a structural trunk and separate, nonblocking leaf clusters."""
from campus_mesh import *
def spray(base,az,tilt,w,h,i,tint_=1.):
    inset=.0028
    u0=i%4*.25+inset;v0=i//4*.25+inset
    u1=u0+.25-2*inset;v1=v0+.25-2*inset
    m=(.4,.4,.4,tint_*.62,6.84)
    with local(base,az):
        with local([0.,0.,0.],tilt,1):
            patch(m,[(0,w*.5,0),(0,w*.5,h),(0,-w*.5,h),(0,-w*.5,0)],[(u0,v1),(u0,v0),(u1,v0),(u1,v1)])
def pod(col,p,w,z,rng,sides=7,n=5):
    al=np.linspace(0.,2*pi,sides+1)
    rings=[]
    for j in range(n+1):
        v=(j/n-.5)*(pi-.024)
        radius=rng.uniform(.83,1.18,sides)
        r=w*np.append(radius,radius[0])*cos(v)
        rings.append(np.column_stack([np.cos(al)*r,np.sin(al)*r,np.full(len(al),z*sin(v))])+p)
    skin(col,rings,True)
def canopy(seed,kind=0):
    rng=np.random.default_rng(seed)
    pine=kind==2
    total=562. if pine else 482.
    hue=['ivy','beech','fir'][kind]
    segments=[]
    p=(0.,0.,0.)
    for j in range(4):
        q=(p[0]+rng.uniform(-9.,9.),p[1]+rng.uniform(-8.,8.),total*(.43+j*.156))
        tube('bark' if pine else 'stem',p,q,13.-j*2.2,8,r2=10.3-j*2.45)
        if j==0:
            for i in range(5):
                with local([0.,0.,2.],i*72.):tube('bark',(0.,0.,36.),(24.,0.,0.),8.,6,r2=4.)
        p=q
        level=total*(.354+.162*j)
        arms=(6-j) if not pine else (7-j)
        for k in range(arms):
            r0=(150.-j*34.) if pine else 127.-(max(0,j-1)*36)
            length=r0*rng.uniform(.77,1.3)
            theta=2*pi*(k/arms+j*.381+rng.uniform(-.067,.067))
            a=np.array([p[0],p[1],level+rng.uniform(-27.,13.)])
            m=a+[cos(theta)*length*.46,sin(theta)*length*.46,rng.uniform(19.,43.)]
            b=m+[cos(theta+.09)*length*.54,sin(theta+.09)*length*.54,rng.uniform(1.,9.) if pine else rng.uniform(34.,73.)]
            tube('stem',a,m,5.7-j*.56,6,r2=4.1-j*.56)
            tube('bark',m,b,4.6-j*.75,6,r2=2.1-j*.23)
            segments.append((theta,m,b,j))
    for theta,m,b,j in segments:
        q=m*.25+b*.75
        v=rng.uniform(.78,1.16)
        # Darker opaque canopy heart, cutout leaf silhouettes on the outside.
        if not pine or j<3:
            pod(tint(hue,v*.825),q+[0.,0.,19.],v*(58. if pine else 64.),v*(47. if pine else 68.),rng)
        for i in range(7):
            az=math.degrees(theta)+i*121.6+rng.uniform(-18.,18.)
            tilt=(rng.uniform(43.,118.) if pine else rng.uniform(9.,87.))
            p0=m*.36+b*.64+np.array([0.,0.,6. if pine else -18.])
            size=v*rng.uniform(129.,191.)*(.846 if pine else 1.)
            spray(p0,az,tilt,size*.96,size,int(kind*4+rng.integers(4)),v)
    for a in range(11):
        spray(np.asarray(p)+[0,0,-19.],a*137.,12.+4.*a,123.,135.,int(4*kind+rng.integers(4)),.95)
def bed(x,y,u,v,z=11.,hedge=False):
    w=u-x;h=v-y
    assert min(w,h)>80.
    B('cement',(u+x)*.5,(v+y)*.5,(z-7.)*.5,w,h,z+7.)
    B('lawn',(u+x)*.5,(v+y)*.5,z,w-19.,h-19.,6.)
    if hedge:
        if w>h:
            for j in range(max(1,int(w/199.))):
                m=w/max(1,int(w/199.))
                B(tint('ivy',.85+.16*sin(j*3.)),x+(j+.5)*m,(y+v)*.5,z+33.,m+8.,min(102.,h*.56),61.,12.)
        else:
            for j in range(max(1,int(h/199.))):
                m=h/max(1,int(h/199.))
                B(tint('ivy',.93+.2*cos(j*3.)),(x+u)*.5,y+(j+.5)*m,z+33.,min(103.,w*.66),m+8.,61.,12.)
def shrub(x,y,z,rng,k=0):
    v=rng.uniform(.64,1.27)
    c=['ivy','beech','fir'][k]
    pod(tint(c,v),[x,y,z+v*19.],v*51.,v*35.,rng)
    for i in range(9):spray([x,y,z+3.],i*136.,18.+i*8.,v*82.,v*74.,int(k*4+rng.integers(4)),v)
def plant():
    plants=[]
    beds=[]
    rng=np.random.default_rng(11923)
    def row(x0,y0,x1,y1,n,s=1.,hedge=False,kinds=(0,1,0,2)):
        beds.append((x0,y0,x1,y1,11.,hedge))
        for j in range(n):
            v=(j+.5)/n+rng.uniform(-.13,.13)/n
            if x1-x0>y1-y0:x,y=x0+(x1-x0)*v,(y0+y1)*.5
            else:x,y=(x0+x1)*.5,y0+(y1-y0)*v
            plants.append((x+rng.uniform(-21.,21.),y+rng.uniform(-19.,19.),int(rng.choice(kinds)),s*rng.uniform(.91,1.12)))
    row(-8840.,-7953.,-8508.,3007.,16,1.23,False,(2,2,0))
    row(8614.,-7960.,9017.,2995.,16,1.28,False,(2,2,0))
    row(-8488.,-8140.,-2820.,-7726.,10,1.1,False,(2,0))
    row(1550.,-8137.,8611.,-7726.,12,1.04,False,(2,0))
    row(-8958.,3905.,-8252.,7057.,5,1.15,True)
    row(8314.,3997.,8954.,6981.,6,1.15,True)
    row(-8179.,3937.,-6555.,4363.,3,.79,True)
    row(-4167.,3893.,-3920.,4212.,1,.69)
    row(-2588.,4038.,-1790.,4712.,2,.84)
    row(-2586.,6194.,-1788.,6997.,2,.98)
    row(1719.,6400.,2018.,7056.,2,.75)
    row(1841.,5370.,2003.,6066.,1,.81)
    row(2457.,5393.,2980.,5991.,1,1.07)
    row(3488.,4694.,3950.,5239.,1,1.09)
    row(3513.,5599.,3979.,5981.,1,.81)
    row(3564.,6842.,7804.,7126.,8,.98,True,(0,0,1))
    row(5246.,4449.,5469.,5193.,1,.73)
    row(5261.,5631.,5514.,6098.,1,.83)
    row(3580.,3929.,5291.,4044.,3,.71)
    row(5908.,3930.,8001.,4328.,4,.96,True)
    row(7818.,4412.,8170.,6881.,4,.94,True)
    row(7569.,669.,8030.,2645.,4,.87,True)
    row(4950.,2782.,5830.,2986.,2,.75,True)
    row(6272.,2781.,7403.,2985.,2,.71,True)
    row(-1617.,-1797.,-1383.,-1034.,1,.53)
    row(1397.,1743.,1552.,2286.,1,.52)
    row(-1541.,-427.,-1385.,504.,2,.61)
    row(1373.,-1384.,1549.,-475.,2,.55)
    row(-7236.,2673.,-6821.,2928.,1,.78)
    row(1367.,-3190.,1507.,-2934.,1,.56)
    with layer('PlantingBeds','floor',True,'Landscape',True):
        for b in beds:bed(*b)
    with layer('TreeTrunks','solid',False,'Landscape',False,dist=0):
        for x,y,k,s in plants:
            Z('bark',x,y,85.*s,165.*s,10.9*s,7,r2=7.8*s)
    for key,k,seed in [('Plane',0,13),('Lime',1,82),('Fir',2,109),('Elm',0,752)]:
        with layer('Tree'+key,'none',True,'Landscape',False,at=[0.,0.,0.],dist=11700.):canopy(seed,k)
    used=set()
    for i,(x,y,k,s) in enumerate(plants):
        name='Tree'+(['Plane','Lime','Fir'][k] if k or i%2 else 'Elm')
        xyz=[x,y,12.5]
        yaw=float(rng.random()*360)
        scale=[s,s,s*rng.uniform(.915,1.16)]
        if name in used:instance('Avenue%03d'%i,name,xyz,yaw,scale)
        else:at(name,xyz,yaw,scale);used.add(name)
    for n,region in enumerate([(-1,-1),(1,-1),(-1,1),(1,1)]):
        with layer('Planting'+str(n),'none',True,'Landscape',False,dist=6750.):
            for x,y,u,v,z,hedge in beds:
                if (u+x)*region[0]<0 or (v+y)*region[1]<0:continue
                length=max(u-x,v-y)
                total=round(length/(147. if hedge else 258.))
                for i in range(max(1,total)):
                    a=x+rng.uniform(38.,u-x-38.);b=y+rng.uniform(37.,v-y-37.)
                    if u-x>v-y:a=x+(i+.5)*(u-x)/max(1,total)
                    else:b=y+(i+.5)*(v-y)/max(1,total)
                    shrub(a,b,z+(23. if hedge else 3.),rng,int(rng.integers(3)))
                for j in range(min(486,round((v-y)*(u-x)/8314.))):
                    a=x+rng.uniform(31.,u-x-31.);b=y+rng.uniform(31.,v-y-31.)
                    for t in range(2):spray((a,b,z+1.3),rng.uniform(0.,360.),rng.uniform(1.,47.),rng.uniform(38.,72.),rng.uniform(16.,43.),int(12+rng.integers(4)),rng.uniform(.8,1.21))
    db['landscape']={'trees':len(plants),'planters':len(beds)}
