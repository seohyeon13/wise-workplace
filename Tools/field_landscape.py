"""Elevation samples and in-world coastline. The two places are fictional.
The relief is rotated, scaled, terraced beneath the visitor site and blended
with separate near ridges for a view from the pedestrian's eye height.
Sources and attribution in SourceArt/Field/Terrain and Field-References.md.
"""
from field_mesh import *
from scipy.ndimage import map_coordinates,gaussian_filter,maximum_filter,minimum_filter
LAND=ROOT/'SourceArt'/'Field'/'Terrain'
@lru_cache(None)
def dem():
    tilemeta=read(LAND/'sources.json')['tiles']
    def load(m):
        path=LAND/m['source']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==m['sha256']
        a=np.asarray(Image.open(path)).astype('f')
        return (a[:,:,0]-128.)*256.+a[:,:,1]+a[:,:,2]/256.
    a=np.block([[load(tilemeta[i*3+j]) for j in range(3)] for i in range(3)])
    return a


def smooth_cut(a):
    t=np.minimum(1,np.maximum(0,a))
    return t*t*(3.-2.*t)

def field_noise(x,y,size,number=1):
    g=np.random.default_rng(int(size+number*17))
    tile=g.normal(size=(151,151))
    return map_coordinates(tile,[y/size,x/size],order=1,mode='grid-wrap')

def relief(x,y,port):
    # Metro coastline is rotated toward the outfitting berth. Shoals are
    # brought above the water only outside the dock and breakwater limits.
    u,v=(x,y) if port else (x,y+3690.)
    if port:
        px=350.+(.66*u-.752*v)/544.
        py=291.+(.752*u+.66*v)/544.
    else:
        px=196.+(.948*u+.318*v)/718.
        py=364.+(-.318*u+.948*v)/718.
    sample=map_coordinates(dem(),[py,px],order=1,mode='reflect')
    humid=field_noise(x,y,10178)
    steep=field_noise(x,y,4300)
    small=field_noise(x,y,1747)
    crowns=field_noise(x,y,538)
    detail=field_noise(x,y,275)
    if port:
        base=-246.
        amp=smooth_cut((sample-3)/69)
        # Keep the open water to the northeast, including the outer channel.
        channel=smooth_cut((-v-21600)/4000)*smooth_cut((15420-abs(u-4133))/10027.)
        inner=np.maximum(np.abs(u)-24400.,np.maximum(v-25810.,-v-24500.))
        relief=base+sample*22-206.
        relief+=np.clip(steep*251.+small*127.+crowns*96.+detail*52.,-731.,746.)*(.45+amp)
        relief=np.minimum(13200.,relief)
        relief=np.maximum(base-222.,relief)
        relief=base-234.+(relief-base+234.)*smooth_cut(inner/7400.)*(1-channel)
        # A rock and grass shelf ties the far yard buildings to the foothills.
        flat=(1.-smooth_cut((np.abs(u)-24400.)/6500.))*(1.-smooth_cut((-v-8275.)/5310.))*(1.-smooth_cut((v-26000.)/6938.))
        apron=np.maximum(np.abs(u)-19635.,v-16551.)
        backing=flat*smooth_cut((apron-606.)/2963.)
        relief=np.maximum(relief,base-250.+backing*(449.+small*19.))
    else:
        # Halls and roads retain the level site datum, cut into a larger
        # valley. The urban skyline is seated on the same prepared benches.
        inner=np.maximum(np.abs(u)-33580.,np.abs(v)-26522.)
        amp=smooth_cut(inner/29014.)
        height=np.maximum(0.,sample*17.5+humid*731+steep*209.+small*162.+crowns*98.+detail*44.)
        relief=-27.+amp*height
    return relief

def lattice():
    # Half a metre would be appropriate for a walking path. Here the
    # nearest slopes are hundreds of metres from the camera.
    u=np.linspace(-1.,1.,253)
    return np.sign(u)*(49100.*np.abs(u)+104000.*np.abs(u)**2.67)

def contour(port):
    xs=lattice()
    x,y=np.meshgrid(xs,xs)
    z=relief(x,y,port)
    dz,dx=np.gradient(z,xs,xs)
    w=1./np.sqrt(1.+dx*dx+dz*dz)
    light=np.clip((.755-.47*dx-.35*dz)*w,.055,1.)
    valley=gaussian_filter(z,1.689)-z
    occlusion=np.clip(.924-.00035*valley,.45,1.)
    woods=np.clip(.41+.153*field_noise(x,y,8761)+.13*field_noise(x,y,3917)+.09*field_noise(x,y,1471),0.,1.)
    # A small amount of rock is exposed where slope changes abruptly.
    rock=np.clip((.887-w)*3.83+.18*field_noise(x,y,3617),0.,1.)
    return x,y,z,light*occlusion,woods,rock

def terrain(port=False):
    x,y,z,light,woods,rock=contour(port)
    # Haze and the two forest colours are interpolated on the GPU. Terrain
    # beyond the fence does not add to walking collision or goal selection.
    wet=-246. if port else -6800.
    mask=maximum_filter(z,4)>wet
    if not port:
        mask&=(np.abs(x)>16400.)|(y<-11800.)|(y>5570.)
    mask=mask[:-1,:-1]|mask[1:,1:]|mask[1:,:-1]|mask[:-1,1:]
    v=np.stack([x,y,z],axis=-1)
    rgba=np.stack([light,woods,rock],axis=2)
    world.d['relief']=1
    for i,(j,k) in enumerate(zip([0,84,168],[84,168,252])):
        with surface('View · surrounding relief '+str(i),casts=False,ao=False):
            # The normal points above the land even along the shore.
            ids=g.grids(k+1-j,x.shape[1])[mask[j:k].ravel()]
            g.add((.147,.287,.19,.14,7.62),v[j:k+1],ids,True)
            g.parts[-1][2][:,:3]=rgba[j:k+1].reshape(-1,3)
    tree_line(x,y,z,light,port)
    from field_flora import outlying
    outlying(x,y,z,light,port)

def tree_line(x,y,z,light,port):
    # Low-poly crown silhouettes break the skyline at grazing angles. Forest
    # undergrowth, granite and view-dependent haze share the relief shader.
    rng=np.random.default_rng(23006+int(port))
    sp=max(1.,x[0,-1]-x[0,0])
    picks=np.column_stack(np.where((z>(470 if port else 643)) & (x*x+y*y<96700.**2)&(x*x+y*y>60551.**2)))
    if not len(picks):return
    picks=picks[rng.integers(len(picks),size=3298)]
    ix=np.stack((picks[:,0],picks[:,1]),axis=1)
    t=np.stack([a[ix[:,0],ix[:,1]] for a in (x,y,z)],axis=1).astype(float)
    radius=rng.uniform(132.,432.,len(picks))
    phase=rng.uniform(0,2*pi,len(picks))
    t[:,:2]+=rng.uniform(-221,221,(len(t),2))
    t[:,2]-=radius*.38
    # Shared low ridge on every crown, ragged upper shoulders and a small
    # summit. One mesh for each quadrant limits stalls in the editor.
    for region in range(4):
        w=(t[:,0]>0).astype(int)*2+(t[:,1]>0)
        ok=w==region
        count=np.count_nonzero(ok)
        if not count:continue
        with surface('View · mixed woods '+str(region),casts=False,ao=False):
            r=radius[ok,None,None]
            theta=phase[ok,None]+2*pi*np.arange(5)[None,:]/5.
            ds=np.stack([np.cos(theta),np.sin(theta),theta*0.],axis=2)
            trunk=t[ok,None,:]
            crown=ds*r+trunk
            low=crown.copy()
            low[:,:,2]-=.42*r[:,:,0]
            mid=crown+np.array([0.,0.,.62])[None,None,:]*r
            mid=mid*.71+trunk*.29
            mid[:,:,2]+=rng.normal(size=(count,5))*32.
            top=trunk.copy()
            top[:,:,2]+=r[:,:,0]*rng.uniform(.88,1.69,(count,1))
            verts=np.concatenate([low,mid,top],axis=1)
            ids=[]
            for j in range(5):
                k=(j+1)%5
                ids.extend([[j,k,k+5,j+5],[j+5,k+5,10,10]])
            faces=np.asarray(ids)[None,:,:]+np.arange(count)[:,None,None]*11
            g.add((.147,.287,.19,.31,7.62),verts,faces,True)
            p=g.parts[-1][2].reshape(count,11,5)
            lum=light[ix[ok,0],ix[ok,1]][:,None]
            p[:,:,0]=lum*np.array([.24]*5+[.78]*5+[1.27])[None,:]
            p[:,:,1]=rng.uniform(.09,.83,(count,1))
            p[:,:,2]=0.

def water_depth():
    # This data texture is a signed shore mask plus the normalised skyline for
    # the reflected ridge lookup. It is generated from the same heightfield.
    from scipy.ndimage import distance_transform_edt
    n=1024
    points=np.linspace(-116000.,116000.,n,endpoint=False)+116000./n
    x,y=np.meshgrid(points,points)
    from field_bay import banks
    z=relief(x,y,True)+246.
    # The same granite banks as rendered in front of the breakwaters.
    height=banks(x,y)
    z=np.maximum(z,height)
    apron=(x<-15872.)|(x>-9918.)|(y>11733.)
    z=np.where((y>=-8960.)&(y<26600.)&(np.abs(x)<24600.)&apron,np.maximum(z,291.),z)
    for a in (-7784.,15016.):
        z=np.where((np.abs(x-a)<8090.)&(np.abs(y+22676.)<559.),774.,z)
    d=distance_transform_edt(z<=0.)*(232000./n)
    bank=smooth_cut((height+418.)/308.)
    deep=smooth_cut(d/3177.)
    depth=np.where(height>-333.,.74*smooth_cut(-height/592.)+.26*deep,deep)
    depth=np.maximum(depth,.927*smooth_cut((y+9350.)/451.)*(np.abs(x)<19380.))
    foam=np.exp(-d/412.)*(1.-.36*bank)
    edge=np.clip((z+smooth_cut((height-77.)/260.)*683.)/12000.,0,1)
    pack=np.uint8(np.clip(np.stack((depth,foam,edge),axis=2)*255.+.5,0,255))
    Image.fromarray(pack).save(LAND.parent/'Surfaces'/'haejin_depth_1k.jpg',quality=99,subsampling=0)

if __name__=='__main__':water_depth()
