"""Local ambient visibility + an outdoor 10cm/texel pavement lighting atlas, in world cm."""
from campus_mesh import *
from bake_cast import geom,query,unit,cv2
import time,gc
D=read(ART/'site.json')
N=2048
offset=np.array([10240.,9216.],'f')
span=20480.
def load(k):return dict(np.load(CACHE/(k+'.raw.npz'),allow_pickle=False))
def ray(t,org,dirs,extent=999999.):
    v=query(t,org,dirs)
    return np.where(v['primID']<0,float(extent),v['tfar'])
def scene():
    batches=[]
    for name,item in D['meshes'].items():
        rows=[r for r in D['objects'].values() if r['mesh']==name]
        row=rows[0]
        if row['group']=='Horizon' or not row['cast'] or 'Planting' in name:continue
        d=load(name)
        q=d['q'][np.isin(d['keys'],[0,1,3])]
        if not len(q):continue
        tris=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
        p=d['p']
        for r in rows:
            pts=(p*np.asarray(r['scale'],'f'))@g.rot(r['yaw']).astype('f').T + np.asarray(r['at'],'f')
            batches.append(pts[tris])
    total=np.vstack(batches)
    batches.clear()
    print('Rays on',len(total),'triangles',flush=True)
    return geom(total)
def sample(acc,p,n,seed,count=12):
    rng=np.random.default_rng(seed)
    eps=.41
    axis=np.zeros_like(n);axis[:,2]=1.;axis[np.abs(n[:,2])>.9]=[1.,0.,0.]
    h=unit(np.cross(axis,n));v=np.cross(n,h)
    phase=rng.random((len(n),1),dtype='f')*6.283185
    start=p+eps*n
    total=np.zeros(len(n),'f');weight=np.zeros(len(n),'f')
    for k in range(count):
        a=phase+2.399963*k
        f=(k+.5)/count
        d=n*math.sqrt(1-f)+(h*np.cos(a)+v*np.sin(a))*math.sqrt(f)
        dist=ray(acc,start,d)
        gr=np.where(d[:,2]<-.001,np.maximum(start[:,2],.1)/np.maximum(-d[:,2],.001),1e5)
        dist=np.minimum(dist,gr)
        sky=.54+np.maximum(0.,d[:,2]+.146*d[:,1]+.161*d[:,0])
        total+=sky*(.71*np.exp(-dist/55.)+.29*np.exp(-dist/297.))
        weight+=sky
    return (1.-.674*(total/weight)).clip(.28,1.)
def shading(acc,name,row,seed):
    d=load(name)
    if row['ao']:
        p=d['p'].copy()
        q=d['q']
        obj=next(v for v in D['objects'].values() if v['mesh']==name)
        p=(p*np.asarray(obj['scale'],'f'))@g.rot(obj['yaw']).astype('f').T + np.asarray(obj['at'],'f')
        n=np.zeros_like(p)
        valid=d['keys']<2
        q=q[valid]
        a=p[q[:,1]]-p[q[:,0]];b=p[q[:,3]]-p[q[:,0]]
        normals=unit(np.cross(a,b))
        for side in range(4):np.add.at(n,q[:,side],normals)
        n=unit(n)
        live=np.where(np.sum(n*n,axis=1)>.7)[0]
        for i in range(0,len(live),57000):
            ix=live[i:i+57000]
            d['a'][ix,3]=sample(acc,p[ix],n[ix],seed+i)
        # Average a small amount on each quad, leaving enough contrast at the base.
        adj=np.zeros((len(n),2),'f')
        av=d['a'][q,3].mean(axis=1)
        for r in q.T:
            np.add.at(adj[:,0],r,av)
            np.add.at(adj[:,1],r,1.)
        d['a'][live,3]=.81*d['a'][live,3]+.19*adj[live,0]/np.maximum(1.,adj[live,1])
    assert np.isfinite(d['a']).all()
    np.savez(CACHE/(name+'.npz'),**d)
def streaks():
    rng=np.random.default_rng(212)
    mask=np.zeros((N,N),'uint8')
    def coords(array):return np.rint((np.asarray(array)+offset)*(N/span)).astype('i')
    def paint(pts):
        pts=coords(pts)
        for i in range(12):
            w=int(rng.integers(1,4))
            pos=pts+np.rint(rng.normal(0,1.65,(1,2))).astype('i')
            cv2.polylines(mask,[pos],False,int(rng.integers(34,187)),w,cv2.LINE_AA)
    for s in (-1.,1.):
        for d in (-1.,1.):
            for pos in (119.,264.):
                r=541.+pos*d
                pts=[(s*(2430.+pos*d),y) for y in np.linspace(-4130.,2920.,8)]
                paint(pts)
                paint([(s*(1890.+r*math.cos(t)),2920.+r*math.sin(t)) for t in np.linspace(0.,pi/2,46)])
                paint([(s*(1890.+r*math.cos(t)),-4190.-r*math.sin(t)) for t in np.linspace(0.,pi/2,46)])
                paint([(x,3460.+d*pos) for x in (-7967.,7836.)])
                paint([(x,-4730.+d*pos) for x in (-1910.,1950.)])
                paint([(d*pos,3550.),(d*pos,8276.)])
        for x in (5040.,5834.,6628.,7422.):
            paint([(x+s*91.,-4230.),(x+s*91.,-2510.)]+[(x-752.+752.*cos(t)+s*91.,-2500.+811.*sin(t)) for t in np.linspace(0.,1.4,29)])
        for x in (-7068.,-6332.,-4620.):
            paint([(x+s*91.,-4721.),(x+s*91.,-4090.),(x+s*95.,-3548.)])
    return cv2.GaussianBlur(mask,(7,7),1.61)
def ground(acc):
    atlas=np.zeros((N,N,3),'uint8')
    atlas[:,:,2]=streaks()
    rng=np.random.default_rng(828)
    for y0 in range(0,N,48):
        yr,xr=np.mgrid[y0:min(N,y0+48),:N].reshape(2,-1)
        o=np.column_stack([xr+.5,yr+.5,np.zeros(len(xr))]).astype('f')
        o[:,:2]*=span/N
        o[:,:2]-=offset
        o[:,2]=3.41
        phase=rng.random(len(xr),dtype='f')*6.283185
        p=np.zeros(len(xr),'f')
        S=13
        for j in range(S):
            a=phase+j*2.399963
            f=(j+.5)/S
            d=np.column_stack([np.cos(a)*sqrt(f),np.sin(a)*sqrt(f),np.full(len(xr),sqrt(1.-f),'f')])
            dist=ray(acc,o,d)
            p+=.64*np.exp(-dist/138.)+.36*np.exp(-dist/650.)
        sun=np.tile(np.array([[.54,.406,.7379]],'f'),(len(xr),1))
        seen=ray(acc,o,sun)>6000.
        atlas[yr,xr,0]=(255.-p*(255./S)).clip(0.,255.)
        atlas[yr,xr,1]=np.where(seen,255,0)
        if y0%384==0:print('Paving',y0,N,flush=True)
    atlas[:,:,0]=cv2.GaussianBlur(atlas[:,:,0],(11,11),1.65)
    atlas[:,:,1]=cv2.GaussianBlur(atlas[:,:,1],(7,7),.98)
    dest=ART/(D['assets']['Ground']+'.png')
    assert cv2.imwrite(str(dest),atlas[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
    cv2.imwrite(str(CACHE/'lighting.jpg'),cv2.resize(atlas[:,:,:2].mean(2).astype('uint8'),(850,850)))
    print(dest,flush=True)
if __name__=='__main__':
    t=time.monotonic()
    scene_=scene()
    args=set(sys.argv[1:])
    allgeo=not args or 'all' in args
    for i,(name,r) in enumerate(D['meshes'].items()):
        if not allgeo and not any(k in name for k in args-{'ground'}):continue
        print('Face bake',i+1,name,round(time.monotonic()-t,2),flush=True)
        shading(scene_,name,r,851+i)
    if allgeo or 'ground' in args:ground(scene_)
    print('Bake OK',round(time.monotonic()-t,2),flush=True)
