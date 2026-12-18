"""Rock shelves of the two inner headlands. The unmodified CC0 scans
and their Blender export live under SourceArt/Field/Terrain/Headlands.
The controls below work in the same cm and tide datum as field_bay.
"""
from functools import lru_cache
from pathlib import Path
from PIL import Image
from scipy.ndimage import gaussian_filter1d,gaussian_filter
from field_mesh import ROOT, surface, g
from field_landscape import smooth_cut
import numpy as np

BASE=ROOT/'SourceArt/Field/Terrain/Headlands'
SCAN={'rock_face_01':.65,'coastal_cliff_01':.75,'coast_rocks_02':.875}
@lru_cache(None)
def model(name):
    with np.load(BASE/'Low'/(name+'.npz')) as a:
        xyz=a['pos'].astype('f')
        n=a['norm']
        uv=a['uv']
        tri=a['tri']
    data=np.asarray(Image.open(BASE/'textures'/(name+'_arm_2k.jpg')))[:,:,0]
    row=np.clip((uv[:,:,1]*data.shape[0]).astype('i'),0,data.shape[0]-1)
    col=np.clip((uv[:,:,0]*data.shape[1]).astype('i'),0,data.shape[1]-1)
    return xyz,n,tri,uv,data[row,col].astype('f')/255.

@lru_cache(None)
def falloff(name):
    # An unsealed photogrammetry patch has thin borders and bottom faces.
    # Use the model topology to bury every open rim in the real terrain.
    from scipy.spatial import cKDTree
    xyz,_,faces,_,_=model(name)
    pairs=np.stack((faces,np.roll(faces,1,1)),axis=2).reshape(-1,2)
    sides,count=np.unique(np.sort(pairs,axis=1),axis=0,return_counts=True)
    rim=np.unique(sides[count==1])
    if not rim.size:return np.ones(len(xyz))
    d=cKDTree(xyz[rim]).query(xyz)[0]
    span={'rock_face_01':88.,'coastal_cliff_01':614.,'coast_rocks_02':492.}
    return smooth_cut(np.clip(d/span[name],0.,1.))

def coast_path(index,level):
    from field_bay import banks
    u,v=np.meshgrid(np.arange(16500.,24600.,32.),np.arange(-16300.,-8790.,27.))
    h=banks(u*(-1 if index==0 else 1),v,index)
    i=(h>=level).argmax(1)
    x=u[np.arange(len(i)),i]
    x[i==0]=24600.
    return v[:,0],gaussian_filter1d(x,5.5)
def outcrop(name,points,rough,base,light=1.):
    # The load for the normal and AO bake is paid once in the exporter.
    # Duplicate only UV corners, leaving the source scan indexing intact.
    _,_,F,uv,ao=model(name)
    top=points[:,2]
    seam=falloff(name)
    cap=np.maximum(base-19.,-268.)
    top[:]=np.minimum(top,cap)+np.maximum(top-cap,0.)*seam
    assert np.max(top[seam==0.]-cap[seam==0.],initial=-1.)<.002
    p=points[F]
    visible=(p[:,:,2].max(1)>-259.)&np.any(p[:,:,2]>base[F]-6.,1)
    cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    valid=visible&(np.linalg.norm(cross,axis=1)>.01)
    if not valid.any():return
    p=p[valid]
    fn=cross[valid]
    fn/=np.maximum(.0001,np.linalg.norm(fn,axis=1)[:,None])
    # Slight cosine falloff, stronger occlusion where a ledge meets earth.
    vnorm=np.zeros_like(points)
    for face in F[valid].T:
        np.add.at(vnorm,face,fn)
    vnorm/=np.maximum(.0001,np.linalg.norm(vnorm,axis=1)[:,None])
    d=np.array([.53,.424,.764])
    direct=.28*np.maximum(0.,fn@d)[:,None]+.72*np.maximum(0.,(vnorm@d)[F[valid]])
    above=np.clip((p[:,:,2]-base[F[valid]])*.078+.35,.23,1.)
    sun=(.314+1.023*direct)*(.59+.64*ao[valid]**1.7)
    shadow=above*(1.-.417*rough[F[valid]])
    tint=sun*shadow*light
    colors=np.empty((len(p),3,5),'f')
    colors[:,:,:2]=uv[valid]
    colors[:,:,2]=tint
    colors[:,:,3]=SCAN[name]
    colors[:,:,4]=7.63
    face=np.arange(len(p)*3,dtype='i').reshape(-1,3)
    # The site transport stores four corners per primitive. Preserve
    # shared triangle edges without retriangulating texture islands.
    g.add(colors.reshape(-1,5),p,face[:,[0,1,2,2]])

def detail(index,x,y,z,shade):
    from field_bay import banks,LEVEL
    from scipy.ndimage import map_coordinates
    side=(index*2-1)
    rng=np.random.default_rng(6731+index)
    # Follow two surveyed tide contours. The top and outer scan boundaries
    # blend into the slope, avoiding a thin visible polygon at the seam.
    Y,X=coast_path(index,77.)
    _,high=coast_path(index,184.)
    _,beach=coast_path(index,21.)
    X=gaussian_filter1d(np.minimum(X,beach+313.),6.)
    high=gaussian_filter1d(np.minimum(high,X+316.),7.)
    def sample(pos,grid=shade):
        ix=(pos[:,0]-x[0,0])/(x[0,1]-x[0,0])
        iy=(pos[:,1]-y[0,0])/(y[1,0]-y[0,0])
        return map_coordinates(grid,[iy,ix],order=1,mode='nearest')
    def fit(kind,xx,yy,zz,exposure):
        loc=np.stack([xx,yy,zz],axis=1)
        base=LEVEL+sample(loc,z)
        outcrop(kind,loc,sample(loc),base,exposure)
    with surface('Ocean · rock beds '+str(index),35280,False,ao=False):
        for j,(centre,span,rise) in enumerate(((-11959.,.304,.336),(-15102.,.227,.265)) if index==0 else
                                                ((-12139.,.314,.413),)):
            kind='coastal_cliff_01'
            src=model(kind)[0]
            u,v,h=src.T
            yy=centre-side*u*span
            crest=smooth_cut((h-403.)/543.)
            ground=np.interp(yy,Y,X)
            summit=np.interp(yy,Y,high)
            d=ground*(1.-crest)+crest*(summit+84.)-69.+.433*v
            edge=smooth_cut((np.abs(u-84.)-3760.)/756.)
            xx=side*(d+edge*316.)
            zz=LEVEL+h*rise-46.+34.*np.sin(u*.001+index)
            fit(kind,xx,yy,zz,.942)
        # Low strata and the tongues of weathered rock at the water's edge.
        kind='coast_rocks_02'
        u,v,h=model(kind)[0].T
        for j,(cx,cy,yaw,fac) in enumerate((
                (-17623.,-11267.,81.,.631),(-19314.,-14581.,33.,.56),
                (-19180.,-9383.,126.,.34),(-18565.,-10217.,59.,.419)) if index==0 else
                ((19096.,-10931.,-93.,.71),(19967.,-13973.,-49.,.572),(20034.,-10281.,-137.,.437))):
            a=np.deg2rad(yaw)
            xx=cx+fac*(u*np.cos(a)-v*np.sin(a))
            yy=cy+fac*(u*np.sin(a)+v*np.cos(a))
            zz=LEVEL-65.+(h-22.)*fac*1.27+21.*np.sin(.0047*u+index)
            edge=np.maximum(smooth_cut((v-1170.)/351.),smooth_cut((-v-2710.)/566.))
            zz-=edge*141.
            fit(kind,xx,yy,zz,.979)
    with surface('Ocean · cleaved faces '+str(index),22148,False,ao=False):
        kind='rock_face_01'
        u,v,h=model(kind)[0].T
        low=beach
        for j in range(10):
            yd=-9920.-j*521.+rng.uniform(-133.,118.)
            xd=np.interp(yd,Y,low)
            theta=np.deg2rad(-side*90.+rng.uniform(-16.,18.))
            depth=rng.uniform(.593,.861)
            width=rng.uniform(.723,1.37)
            xx=side*xd+width*u*np.cos(theta)-depth*v*np.sin(theta)
            yy=yd+width*u*np.sin(theta)+depth*v*np.cos(theta)
            # Leave the ridge of each scan above the inclined bank. Sink
            # the low and side boundaries, wherever the tide line bends.
            zz=LEVEL-48.+rng.uniform(.418,.65)*h
            # At the two return corners the bank is almost parallel to
            # the face. Leave the edge of the solid shelf exposed instead.
            if yd>-11390.:continue
            fit(kind,xx,yy,zz,1.037)
def foliage_shade(x,y,plants):
    # Keep ground contact even on devices with shadow cascades disabled.
    if not plants:return np.zeros_like(x)
    v=np.array(plants)
    gap=x[0,1]-x[0,0]
    d=np.zeros_like(x,dtype='f')
    for sign,blur,strength in [(0.,.82,.573),(-1.,2.19,.52)]:
        out=np.zeros_like(x,dtype='f')
        i=np.clip(np.rint((v[:,0]-x[0,0])/gap+sign*v[:,2]*1.16).astype('i'),0,x.shape[1]-1)
        j=np.clip(np.rint((v[:,1]-y[0,0])/gap+sign*v[:,2]*.54).astype('i'),0,x.shape[0]-1)
        np.add.at(out,(j,i),v[:,2]*strength*blur*blur*5.2)
        d+=gaussian_filter(out,blur,mode='constant')
    return 1.-np.exp(-d)
