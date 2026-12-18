"""Unique per-piece light and wear charts. No runtime unwrap and no extra draw sections.
Raw flow meshes are split at paint seams. Join each connected coplanar grid (or
unroll a single curved ribbon), then shelf-pack with independent mip borders.
"""
from flow_bake import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from dataclasses import dataclass
N=4096
PAD=5
priorities={
 'Crown':1.,'Fixture':1.085,'Leveler':1.09,'Reel':.98,'Transfer':1.,
 'Lift':.86,'OilStore':.83,'Hardhats':.77,'Packing':.84,'Weight':.76,'ShippingDesk':.68,
 'Metrology':.85,'GaugeCart':.75,'TrolleyA':.82,'TrolleyB':.82,'Strip':.85,
 'BenchDress1':.77,'BenchDress2':.77,'BenchDress3':.77,'Bins':.65,
 'SideDoorEast':.69,'SideDoorWest':.69}
revise=set(priorities)|{'FeedBus','Pier1','DepartmentSigns','Parts'}

@dataclass
class Chart:
    key: str
    idx: np.ndarray
    uv: np.ndarray
    size: np.ndarray

def groups(q,n):
    m=coo_matrix((np.ones(q.size,dtype='b'),(q.ravel(),q[:,[1,2,3,0]].ravel())),shape=(n,n))
    n,labels=connected_components(m,directed=False)
    part=labels[q[:,0]]
    ids=np.argsort(part,kind='stable')
    return np.split(ids,np.nonzero(np.diff(part[ids]))[0]+1)

def chartset(k,p,q,ids):
    charts=[]
    vs=p[q]
    dx=vs[:,1]-vs[:,0];dy=vs[:,3]-vs[:,0]
    cross=np.cross(dx,dy)
    ar=np.linalg.norm(cross,axis=1)
    normals=cross/np.maximum(ar[:,None],1e-8)
    for idx in groups(q,len(p)):
        if ids[idx[0]] or ar[idx].sum()<24:continue
        verts=vs[idx]
        n=normals[idx]
        if np.all(n@n[0]>.9997):
            a=dx[idx[0]];a/=max(.0001,np.linalg.norm(a))
            b=np.cross(n[0],a)
            uv=(verts-verts[0,0])@np.stack((a,b),1)
            uv-=uv.min((0,1))
        elif len(idx)>1 and np.all(q[idx[1:],0]==q[idx[:-1],1]):
            # Ribbon, in particular cylindrical motor covers and drum bodies.
            length=np.linalg.norm(dx[idx],axis=1)
            depth=np.linalg.norm(dy[idx],axis=1)
            if length.min()<.33 or depth.min()<.81:continue
            tang=np.r_[0.,np.cumsum(length)]
            uv=np.zeros((len(idx),4,2),dtype='f')
            uv[:,0,0]=uv[:,3,0]=tang[:-1]
            uv[:,1,0]=uv[:,2,0]=tang[1:]
            uv[:,2:,1]=depth.mean()
        else:continue
        wh=uv.max((0,1))
        if wh.min()<1.32 or wh[0]*wh[1]>1.7*ar[idx].sum():continue
        # Keep the long end horizontal unless the chart is extremely thin.
        if wh[1]>wh[0]:uv=uv[:,:,::-1];wh=wh[::-1]
        charts.append(Chart(k,idx,uv/wh,wh*priorities[k]))
    cov=sum(ar[c.idx].sum() for c in charts)/max(.01,ar[ids==0].sum())
    print(k,len(charts),'islands',round(float(cov)*100,1),'% mesh area',flush=True)
    return charts

def shelf(sizes,scale):
    w,h=np.maximum(3,np.round(sizes*scale)).astype('i').T+PAD*2
    xy=np.zeros_like(sizes,'i')
    ordered=np.lexsort([-w,-h])
    shelves=[];top=0
    for idx in ordered:
        for j in range(len(shelves)-1,-1,-1):
            end,start=shelves[j]
            if end+w[idx]<=N:break
        else:
            if top+h[idx]>N or w[idx]>N:return None
            j=len(shelves)
            end=0;start=top
            shelves.append((0,top))
            top+=h[idx]
        xy[idx]=(end+PAD,start+PAD)
        shelves[j]=(end+w[idx],start)
    return xy,np.stack((w,h),1)-PAD*2

def chart_all():
    rows=modules()
    models={};charts=[];replacements={}
    for k,row in rows.items():
        name=row['mesh']
        if k in revise:replacements[name]=name+('B' if k in ('FeedBus','Pier1','DepartmentSigns') else 'C')
        if k not in priorities:continue
        d=raw(name)
        p,q=d['p'],d['q']
        models[k]=dict(name=name,p=p,q=q,uv=np.zeros((len(q),4,2),'f'),enabled=np.zeros(len(q),bool))
        charts+=chartset(k,p,q,d['ids'])
    sizes=np.stack([c.size for c in charts])
    lo,hi=0.,4.5
    for i in range(18):
        mid=(lo+hi)*.5
        if shelf(sizes,mid) is not None:lo=mid
        else:hi=mid
    xy,wh=shelf(sizes,lo)
    for c,pos,d in zip(charts,xy,wh):
        m=models[c.key]
        assert not m['enabled'][c.idx].any()
        m['uv'][c.idx]=(pos+c.uv*d)/N
        m['enabled'][c.idx]=True
    print('atlas',N,'px',len(charts),'charts',round(lo,4),'px/cm',round(np.prod(wh,axis=1).sum()/N**2,3),'coverage',flush=True)
    allp=[];alluv=[];rates=[]
    for k,m in models.items():
        p=m['p'][m['q'][m['enabled']]]
        uv=m['uv'][m['enabled']]
        for tri in [[0,1,2],[0,2,3]]:
            allp.append(p[:,tri]);alluv.append(uv[:,tri])
            rates.append(np.full(len(p),1./(lo*priorities[k]),'f'))
        # Store per FBX polygon corner to preserve shared normals on curved parts.
        tx=m['uv'][:,::-1].copy();tx[:,:,1]=1.-tx[:,:,1]
        np.save(cache/(m['name']+'_charts.npy'),tx)
    np.savez(cache/'islands.npz',v=np.vstack(allp),uv=np.vstack(alluv),step=np.concatenate(rates),width=N)
    write(out/'revisions.json',replacements)
    write(out/'atlas.json',dict(name='T_ServiceWearC',size=N,density=round(lo,4),charts=len(charts),machines=list(models),uv_channel=4))
if __name__=='__main__':chart_all()
