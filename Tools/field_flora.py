"""Locations of real branch meshes. The game keeps one trunk collision per stem."""
from field_kit import *
import random,math
from collections import defaultdict

VARIETIES=('Plane','Lime','Fir','Elm')

def plant(kind,x,y,z,yaw,scale,cull=22800,shadow=True,lean=0.,tilt=0.):
    group=world.d.setdefault('grove',[])
    k=next((r for r in group if r['type']==kind and r['cull']==cull and r['shadow']==shadow),None)
    if k is None:
        k=dict(type=kind,cull=cull,shadow=shadow,plants=[])
        group.append(k)
    q=np.broadcast_to(np.asarray(scale),(3,))
    k['plants'].append([*cm((x,y,z)),heading(yaw),*np.round(q,4).tolist(),round(lean,3),round(tilt,3)])

def border(x,y,w,d,z,hedge,seed):
    rng=random.Random(92986+seed)
    u=rng.uniform
    curb=8.7
    B('cement',x,y,(z-7.)*.5,w,d,z+7.,1.38,256.)
    # A slightly recessed soil line and a lighter arris around the curb.
    soil_z,soil_depth=z-.33,3.
    B('verge',x,y,soil_z,w-curb*2.,d-curb*2.,soil_depth,.41,179.)
    # One walkable slab across the entire bed. Keep the low rim traversable
    # and share the visible turf height with both the pawn and the route grid.
    top,bottom=soil_z+soil_depth*.5,-7.
    hit(x,y,(top+bottom)*.5,w,d,top-bottom,trace=8)
    for sign in (-1,1):
        B('ash',x,y+sign*(d-curb)*.5,z+.89,w,curb,2.63,.68,247.)
        B('ash',x+sign*(w-curb)*.5,y,z+.91,curb,d-2*curb,2.6,.61,248.)
    span=max(w,d)
    depth=min(w,d)
    total=max(1,round(span/(121. if hedge else 247.)))
    root=z+.53
    def xy(a,b):return (x+a,y+b) if w>=d else (x+b,y+a)
    for i in range(total):
        a=(i+.5)/total-.5
        width=min(depth*.591,138.)
        off=u(-.09,.09)if hedge else u(-.24,.24)
        x0,y0=xy(span*a,off*depth)
        species='Holly' if depth<151. or rng.random()<.64 else 'Hazel'
        size=u(.684,1.16)*min(1.07,width/(86 if species=='Holly' else 142.))
        if not hedge and rng.random()<.228:continue
        plant(species,x0,y0,root,u(-180,180),(size*u(.86,1.17),size,size*u(.693,.987)),10100,True)
    grasses=min(156,max(4,round(span*min(344.,depth)/17689.)))
    for i in range(grasses):
        a=u(21.-span/2,span/2-21.)
        b=u(22.-depth/2,depth/2-22.)
        x0,y0=xy(a,b)
        s=u(.34,.872)
        plant('Fescue',x0,y0,root,u(-180.,180.),(s,s,s*u(.67,1.16)),4350,False)
def tree_at(x,y,z,yaw,s,kind,inside=True):
    v=np.broadcast_to(s,3)
    plant(kind,x,y,z,yaw,v,25100 if inside else 34200,inside)
    if inside:
        hit(x,y,z+111.,28.6*v[0],27.5*v[1],222.,trace=3)

def original_gardens():
    # Bed extents from campus_green.plant. Preserve every tree transform,
    # the gates and all walking paths when the legacy set is hidden.
    rows=[]
    def row(x0,y0,x1,y1,n,s=1.,hedge=False,kinds=()):rows.append((x0,y0,x1,y1,hedge))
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
    assert len(rows)==S['landscape']['planters']
    with surface('Campus · nursery borders',16200,ao=False):
        for i,(x,y,u,v,hedge) in enumerate(rows):border((x+u)*.5,(y+v)*.5,u-x,v-y,11.,hedge,i)
    count=0
    for key,asset in S['objects'].items():
        if key.startswith(('Tree','Planting','Avenue')) and asset['group']=='Landscape':
            world.d['disable'].append('Campus_'+key)
            if asset['mesh'].startswith('SM_Park_Tree') and key!='TreeTrunks':
                kind=asset['mesh'].split('_Tree')[1].split('_')[0]
                assert kind in VARIETIES
                tree_at(*asset['at'],asset['yaw'],asset['scale'],kind)
                count+=1
    assert count==S['landscape']['trees']
    viewpoint('ElmPlanter',(-2487.,6321.,168.),(-2181.,6586.,264.),63.)
    viewpoint('FirTree',(2153.,5998.,138.),(1914.,5703.,271.),61.)
    viewpoint('Hedge',(5369.,5566.,104.),(5313.,5864.,119.),58.)

def remap():
    # Standalone groups outside the fence have no trunk proxy.
    keep=[]
    for row in world.d['instances']:
        if row[0].startswith('Tree'):
            tree_at(*row[1:5],row[5:8],row[0][4:],False)
        else:keep.append(row)
    world.d['instances']=keep
    if world.d['name']=='Main':
        from veyron.street import roadside_plants
        roadside_plants(world.d)
    print('Grove',world.d['name'],[(key['type'],len(key['plants']))for key in world.d['grove']])

def outlying(x,y,z,illum,port):
    # True silhouettes along the nearest ridgelines, rooted at a sampled
    # vertex and extended below it so sloping ground cannot expose a base.
    rng=np.random.default_rng(27301+int(port))
    slope=np.maximum(abs(np.gradient(z,axis=0)),abs(np.gradient(z,axis=1)))
    dist=np.hypot(x,y)
    eligible=(dist<68117.)&(slope<383.)&(z>(179 if port else 459))
    if port:eligible&=(np.abs(x)>27191.)|(y<-23910.)|(y>29081.)
    else:eligible&=(np.abs(x)>31574.)|(y<-23900.)|(y>21555.)
    iy,ix=np.where(eligible)
    if not len(iy):return
    for j in rng.choice(len(iy),min(628,len(iy)),replace=False):
        row,col=iy[j],ix[j]
        h=rng.uniform(.711,1.343)
        plant(VARIETIES[int(rng.choice([0,1,2,2,2,3]))],x[row,col],y[row,col],z[row,col]-41.,
              rng.uniform(0.,360.),h,72000,False,rng.uniform(-5.,5.))
