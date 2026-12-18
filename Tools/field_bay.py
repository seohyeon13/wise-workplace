"""Outfitting basin, granite shelves and wooded promontories at Haejin.
Coordinates are local to the port and in centimetres. Height, foam
and the bottom visible through the shallows share one continuous field.
"""
from field_kit import *
from field_landscape import field_noise, smooth_cut
from field_flora import plant
import math

LEVEL=-246.
# (centre x,y, horizontal radii, rise, orientation, satellite lobes)
CAPES=[
    (-23040.,-10481.,4591.,4618.,1127.,-.37,
        [(-19731.,-11021.,1760.,2357.,429.,.36),(-20150.,-13427.,2286.,1696.,481.,.56),
         (-18271.,-12264.,872.,1096.,261.,-.07),(-23691.,-14312.,2111.,1729.,622.,-.54)]),
    (23961.,-11137.,4831.,4518.,962.,.26,
        [(20581.,-11937.,1518.,1837.,532.,-.31),(20973.,-10053.,2088.,1054.,341.,.31),
         (23081.,-14296.,1710.,1627.,403.,-.43)]),
    (-24220.,-33980.,9140.,4921.,2058.,.42,
        [(-15901.,-31893.,4114.,3124.,1193.,-.11),(-28872.,-37016.,6111.,6031.,2301.,-.41)]),
    (27331.,-35981.,8354.,5862.,2001.,-.27,
        [(21398.,-38412.,5811.,4233.,1109.,-.43),(33841.,-33004.,6716.,4199.,2101.,-.12)])]

def banks(x,y,index=None):
    # Distance from the tide line. Leave the dock, the launch apron
    # and the fairway clear, including at spring tide.
    m=field_noise(x,y,978.,14)
    v=field_noise(x,y,411.,31)
    b=field_noise(x,y,201.,26)
    small=field_noise(x,y,91.,73)
    dx=x+195.*m+88.*v+32.*b
    dy=y+145.*v+77.*m-55.*b
    z=np.full_like(x,-512.,dtype='f')
    for k,(cx,cy,a,t,h,r,others) in enumerate(CAPES):
        if index is not None and index!=k:continue
        for xx,yy,rx,ry,H,ang in [(cx,cy,a,t,h,r)]+others:
            u=dx-xx;w=dy-yy
            f=(u*math.cos(ang)+w*math.sin(ang))/rx
            g=(w*math.cos(ang)-u*math.sin(ang))/ry
            dist=np.sqrt(f*f+g*g+.041)
            height=H*(1.-dist)+.102*H*(1.-smooth_cut((dist-.57)*2.7))
            z=np.maximum(z,height)
    rough=57.*v+33.*b+11.*small
    z+=np.clip(rough,-158.,161.)*smooth_cut((z+393.)/300.)
    cutoff=np.where(y>-19500.,np.maximum(np.abs(x)-16507.,0.),10000.)
    z=np.minimum(z,-418.+cutoff*.566)
    margin=smooth_cut((-y-8277.)/1673.)
    z=margin*(z+431.)-431.
    z=np.minimum(z,-476.+np.maximum(0.,abs(y+19150.)-1277.)*.48)
    return z

def sea():
    # Welded borders share the same sampling in each strip. More points
    # in the visible water than beyond the shelter of the breakwaters.
    def sequence(points):
        bits=[]
        for (u,step),(v,_) in zip(points,points[1:]):
            bits.append(np.linspace(u,v,max(1,int(np.ceil((v-u)/step))),endpoint=False))
        return np.concatenate(bits+[[points[-1][0]]])
    xs=sequence([(-168500.,2860.),(-37200.,361.),(-24500.,114.),(-15908.,114.),(-9902.,114.),
                 (24630.,368.),(37900.,2860.),(168500.,0.)])
    ys=sequence([(-168500.,2880.),(-37190.,356.),(-23550.,104.),(-8770.,1194.),(11549.,1083.),
                 (29600.,3940.),(168500.,0.)])
    x,y=np.meshgrid(xs,ys)
    # No water inside the dry dock behind the gates.
    ok=(x[:,:-1]<-15908.)|(x[:,:-1]>=-9902.)|(y[:,:-1]<-8770.)|(y[:,:-1]>=11549.)
    # Tight tile bounds let the GPU skip hidden basins from the ship deck.
    # Use identical grid samples and one pivot so that texture coordinates,
    # wind displacement and wake phase stay continuous at tile edges.
    v=np.stack((x,y,np.full_like(x,LEVEL)),axis=-1)
    def spans(axis,anchors):
        cuts=[0,*np.searchsorted(axis,anchors),len(axis)-1]
        return zip(cuts,cuts[1:])
    total=0
    for j,(top,bottom) in enumerate(spans(ys,[-36000.,-22700.,-15200.,-8770.,0.])):
        for i,(left,right) in enumerate(spans(xs,[-24500.,-15908.,-9902.,-3800.,2400.,9400.,15900.,24630.])):
            region=v[top:bottom+1,left:right+1]
            q=g.grids(*region.shape[:2])[ok[top:bottom,left:right].ravel()]
            if len(q)==0:continue
            total+=len(q)
            with surface(f'Ocean · water {i:02d}-{j:02d}',casts=False,ao=False,pivot=(0.,0.,LEVEL)):
                g.add('harbour',region,q,True)
    assert total==int(ok[:-1].sum())
    chart('water',0,-12761,38678,7481,0,'','water')
    world.d['wake']=dict(key='Ocean · port service',at=[-22311.,-19550.,LEVEL])
    world.d['tide']=2

def slate(p,radius,tilt,spin,rng):
    # A cleaved weathered slab, rounded by surf but with a strong bed.
    n=8
    t=(np.arange(n)+rng.uniform(-.17,.17,n))*np.pi*2./n+spin
    v=np.stack((np.cos(t),np.sin(t)),axis=-1)
    v*=rng.uniform(.81,1.12,(n,1))
    basis=np.array([[math.cos(spin),-math.sin(spin)],[math.sin(spin),math.cos(spin)]])
    v=v@np.diag([1.,rng.uniform(.51,1.09)])@basis
    z0=rng.uniform(.47,.97)
    sweep=rng.uniform(-.24,.26)
    h=radius*z0
    pts=[]
    for i,(z,r) in enumerate([(-1.36,.92),(.01,1.),(.52,.951),(.905,.846),(1.,.303)]):
        xy=v*r*rng.uniform(.921,1.083,(n,1))+np.array([z*sweep,z*.13])
        hi=(z+xy[:,0]*tilt+xy[:,1]*.148+rng.uniform(-.124,.114,n))*h
        pts.append(np.column_stack([xy*radius,hi]))
    pts.append(np.tile(np.array([sweep*radius,.131*radius,h]),(n,1)))
    a=np.array(pts)+p
    # Retain the fractured edges on the small stones, even in shadow.
    q=np.arange(len(pts)*n).reshape(-1,n)
    g.add((.5,.69,.98,.47,7.63),a,np.stack([q[:-1],np.roll(q[:-1],-1,1),np.roll(q[1:],-1,1),q[1:]],axis=-1),False)
    c=g.parts[-1][2]
    c[:,:3]=np.array([[.15,.38,1.],[.32,.21,1.],[.687,.39,.99],[.94,.33,.94],[1.,.29,1.],[1.,.29,1.]]).repeat(n,axis=0)*rng.uniform(.66,1.077)
    c[:,0]*=np.clip(.71+v[np.arange(len(c))%n,0]*.36+v[np.arange(len(c))%n,1]*.21,.12,1.08)

def capes():
    for k,(x0,x1,y0,y1,step) in enumerate([
            (-30150.,-16400.,-17513.,-8053.,61.),
            (16429.,30253.,-17480.,-8066.,72.),
            (-40750.,-9113.,-46988.,-24211.,233.),
            (10105.,44070.,-47511.,-23675.,236.)]):
        rng=np.random.default_rng(39607+117*k)
        x,y=np.meshgrid(np.arange(x0,x1,step),np.arange(y0,y1,step))
        z=banks(x,y,k)
        dz,dx=np.gradient(z,step)
        slope=np.sqrt(dx*dx+dz*dz)
        sh=np.clip((.801-.51*dx-.39*dz)/np.sqrt(1.+slope*slope),.091,1.)
        core=smooth_cut((z-61.)/298.)
        sh*=.84+.21*core
        woods=np.clip(.58+.21*field_noise(x,y,631)-.12*field_noise(x,y,231),.18,.912)*core
        cliff=np.clip((slope-.22)*2.5+.34*field_noise(x,y,326),0.,1.)
        rock=np.maximum(cliff,1.-core)
        v=np.stack([x,y,z+LEVEL],axis=-1)
        q=g.grids(*x.shape)
        available=np.where(((z>108.)&(slope<.528)&(y<-9294.)).ravel())[0]
        # No overlap between main stems. Interleave understory and
        # shrub groups with the lower branches.
        shade_pts=[]
        stems=[]
        for u in rng.permutation(available):
            p=v.reshape(-1,3)[u]
            h=core.ravel()[u]
            low=(h<.68 or rng.random()<.417) and k<2
            if not low:
                if len(stems) and np.min(np.sum((np.array(stems)-p[:2])**2,axis=1))<(442. if k<2 else 976.)**2:continue
                stems.append(p[:2])
                kind=rng.choice(['Plane','Fir','Fir','Lime','Elm','Fir'])
                size=rng.uniform(.59,1.23)*(.711+.36*h)*(1. if k<2 else 1.438)
                shade_pts.append((p[0],p[1],size*2.5))
                root=(p[0],p[1],p[2]-50.)
                lean=rng.uniform(-9.,7.)+(4 if k==0 else -4)
                plant(kind,*root,rng.uniform(-180.,180.),[size,size,size*rng.uniform(.81,1.19)],64800,k==0,lean)
            elif rng.random()<(.143 if k==0 else .106):
                kind=rng.choice(['Hazel','Holly'])
                size=rng.uniform(.691,1.573)
                shade_pts.append((p[0],p[1],size*.91))
                plant(kind,p[0],p[1],p[2]-14.,rng.uniform(-180.,180.),size,18400,k==0)
            if len(stems)>=(139 if k<2 else 191):break
        from field_headland import foliage_shade,detail
        shade=foliage_shade(x,y,shade_pts)
        sh*=1.-.69*shade
        with surface('Ocean · headland '+str(k),casts=(k<2),ao=False):
            g.add((.477,.383,.21,.14,7.62),v,q[z.ravel()[q].max(axis=1)>-161.],True)
            g.parts[-1][2][:,:3]=np.stack((sh,woods,rock),axis=-1).reshape(-1,3)
        if k>=2:continue
        detail(k,x,y,z,shade)
        side=(x>-22241.) if k==0 else (x<21819.)
        distance=z-37.*field_noise(x,y,147.)
        ix=np.where(((distance>-54.)&(distance<94.)&(y<-8970.)&side).ravel())[0]
        with surface('Ocean · intertidal stone '+str(k),15560,False,ao=False):
            for u in rng.choice(ix,size=min(len(ix),362),replace=False):
                point=v.reshape(-1,3)[u]
                radius=6.+36.*rng.uniform()**2.4
                if z.ravel()[u]+radius*.84<-11.:continue
                slate(point+np.array([0.,0.,-2.4]),radius,rng.uniform(-.291,.39),rng.uniform(-3.,3.),rng)
