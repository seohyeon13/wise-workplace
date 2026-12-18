"""Static visibility at vertices of added assets. Uses the actual imported component triangles."""
from flow_layout_check import *
from bake_cast import geom,query
import sys,math,time
def trs(t,row):
    a=math.radians(row['yaw'])
    c,s=math.cos(a),math.sin(a)
    rot=np.array([[c,-s,0],[s,c,0],[0,0,1]],'f')*np.asarray(row.get('scale',[1.,1.,1.]),'f')
    return t@rot.T+np.asarray(row['xyz'],'f')
def raw(name):return np.load(cache/(name+'.npz'))
def triq(p,q):
    return p[np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])]
def pieces():
    obs=existing(site)
    for row in site['actors']:
        if row['key'] not in obs:continue
        n=obs[row['key']]['mesh']
        if n.startswith('SM_Cast'):t=np.load(art/'Patina'/(n+'.npy'))
        elif n.startswith('SM_Bay'):
            bay=np.load(root/'Saved'/(n+'.npz'))
            t=triq(bay['p'],bay['q'][bay['ids']<2])
        else:t=np.load(cache/(n+'.npy'))
        yield row['key'],trs(t,row)
    yield 'Utilities',np.load(cache/'SM_ServiceFlow.npy')
    for k,m in modules().items():
        d=raw(m['mesh'])
        yield k,triq(d['p'],d['q'][d['ids']==0])
def connected(a,b):
    x=np.concatenate([a[:,0],a[:,1],a[:,2]])
    y=np.concatenate([a[:,1],a[:,2],a[:,0]])
    r=query(geom(b),x,y-x)
    keep=(r['primID']>=0)&(r['tfar']>.0002)&(r['tfar']<.9998)
    hit=x[keep]+(y[keep]-x[keep])*r['tfar'][keep,None]
    return hit
def contact():
    stock=dict(pieces())
    pairs=[('Transfer','Crown'),('Prop_019','FeedBus'),('Prop_019','Utilities'),
           ('Hardhats','Utilities'),('OilStore','Utilities')]
    pairs.extend((k,'FeedBus') for k in ['Crown','Fixture','Reel','Transfer','Leveler'])
    hits={}
    for k,m in pairs:
        a,b=stock[k],stock[m]
        points=np.vstack([connected(a,b),connected(b,a)])
        hits[k+' '+m]=len(points)
        print(k,m,'crossings',len(points),[v.round(2).tolist() for v in (points.min(0),points.max(0))] if len(points) else '')
    write(cache/'crossings.json',hits)
def build():
    start=time.time()
    d=modules()
    assert len(d)>=40
    write(out/'models.json',d)
    packed=np.vstack([t for k,t in pieces()])
    print(len(packed),'occluder triangles',flush=True)
    np.save(cache/'world.npy',packed)
    scene=geom(packed)
    for k,row in d.items():
        data=raw(row['mesh'])
        p=data['p'];q=data['q'];a=data['a']
        v=p[q];face=np.cross(v[:,1]-v[:,0],v[:,3]-v[:,0])
        face/=np.maximum(1e-8,np.linalg.norm(face,axis=1,keepdims=True))
        norms=np.zeros_like(p)
        np.add.at(norms,q,np.repeat(face[:,None,:],4,axis=1))
        norms/=np.maximum(1.e-7,np.linalg.norm(norms,axis=1,keepdims=True))
        # Avoid mistaking the neighbouring bevel on a single solid for an occluder.
        ctr=np.zeros_like(p);counts=np.zeros(len(p),'f')
        np.add.at(ctr,q,np.repeat(v.mean(1)[:,None,:],4,axis=1))
        np.add.at(counts,q,1.)
        towards=ctr/np.maximum(1,counts[:,None])-p
        dist=np.linalg.norm(towards,axis=1,keepdims=True)
        offset=towards*(.68/np.maximum(1.,dist))+.117*norms
        org=p+offset
        hit=np.zeros(len(p),'f');weight=hit.copy()
        for i in range(64):
            z=(i+.5)/32-1;theta=2.39996*i;r=math.sqrt(1-z*z)
            ray=np.array([r*math.cos(theta),r*math.sin(theta),z],'f')
            w=(norms@ray).clip(0,1)*(.5+max(0,z-.3*ray[0]+.06*ray[1]))
            ids=np.nonzero(w>.01)[0]
            if not len(ids):continue
            o=org[ids]
            b=query(scene,o,np.broadcast_to(ray,o.shape))
            td=np.where(b['primID']>=0,b['tfar'],1.e4)
            if z<0:td=np.minimum(td,-o[:,2]/z)
            occ=.69*np.exp(-td.clip(0,700)/64.)+.31*np.exp(-td.clip(0,50)/6.)
            hit[ids]+=w[ids]*occ
            weight[ids]+=w[ids]
        shade=(1.-hit/np.maximum(.01,weight)).clip(.04,1)
        shade[q[data['ids']==1]]=np.maximum(.54,shade[q[data['ids']==1]])
        uv0=a[:,:2]
        uv1=np.stack([a[:,2],1.-shade],1)
        uv2=np.stack([a[:,3],1.-a[:,4]],1)
        np.savez(cache/(row['mesh']+'_ue.npz'),p=(p-np.array(row['pos'],'f')),q=q[:,::-1],ids=data['ids'],sm=data['sm'],
                uv0=uv0,uv1=uv1,uv2=uv2)
        print(k,len(p),round(float(shade.mean()),3),round(time.time()-start,1),flush=True)
    print('flow meshes baked',len(d),sum(i['quads'] for i in d.values()))
if __name__=='__main__':
    contact()
    if '--check' not in sys.argv:build()

