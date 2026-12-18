"""Find possible intersections with movable equipment across the baked trajectories.
This is a broad phase for checking captures. Large concave equipment and fittings
can legitimately surround the worker, so a flag needs an exact geometry check.
"""
from review_field_actors import ROOT,walk_tracks,Rotation,matrices,samples,np,json
def all_tracks(area,root=ROOT):
    raw=json.loads((root/(area+'.json')).read_text('utf8'))
    ops=[]
    for job in raw['stations']:
        for item in job['objects']:
            item['s']=job['number']
            ops.append(item)
    for op,data in walk_tracks(root/(area+'.hands'),b'SFH1',ops):
        off=op['carry']
        if off<0 or op['mesh']<0:continue
        m=raw['meshes'][op['mesh']]
        motion=data[off:off+10*op['frames']].reshape(-1,10)
        players=[('Operator',raw['operatorBones'],op['stand'],0)]
        if 'partner' in op:
            t=op['partner']
            players.append((t['role'],t['bones'],t.get('at',[0.,0.,0.]),t['data']))
        yield op,m,players,data,motion
def forms(actor):
    for bone,coords,radius in samples(actor):yield bone,coords,radius
    for s in 'LR':
        for d in [.31,.66]:
            yield 'thigh'+s,actor['thigh'+s]*d+actor['shin'+s]*(1-d),7.4
            yield 'arm'+s,actor['arm'+s]*d+actor['sleeve'+s]*(1-d),5.31
        yield 'toe'+s,actor['boot'+s]*.33+actor['shin'+s]*.67,5.3
    yield 'spine',actor['belt']*.46+actor['vest']*.54,11.46
def triangles(root,area,mesh):
    import struct
    xyz=[]
    with (root/(area+'.sfmesh')).open('rb') as f:
        f.seek(mesh['offset'])
        sets,=struct.unpack('<i',f.read(4))
        for i in range(sets):
            slot,vertices=struct.unpack('<ii',f.read(8))
            chunk=f.read(vertices*36)
            xyz.append(np.ndarray((vertices,3),dtype='<f4',buffer=chunk,strides=(36,4)))
        assert f.tell()==mesh['offset']+mesh['bytes']
    q=np.concatenate(xyz).reshape(-1,4,3)
    tri=np.concatenate((q[:,[0,1,2]],q[:,[0,2,3]])).astype('d')
    a,b,c=tri.transpose(1,0,2)
    good=np.sum(np.cross(b-a,c-a)**2,axis=1)>1.e-10
    return tri[good]

def radius_margin(path,radius,tri):
    # Compare a joint sweep to the triangles on the visible mesh. The
    # closest candidate can lie anywhere on the face, not just at a corner.
    def dot(a,b):return np.einsum('ij,ij->i',a,b)
    lo,hi=tri.min(1),tri.max(1)
    lower=path[:,None,:]-radius
    upper=path[:,None,:]+radius
    xn,tn=np.nonzero(np.all((lower<hi[None])&(upper>lo[None]),axis=2))
    if not len(tn):return 0.,-1
    p=path[xn]
    a,b,c=tri[tn].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    sep=dot(n,p-a)**2/dot(n,n)
    interior=np.ones(len(a),bool)
    closest=np.full(len(a),1.e10)
    for v,w in ((a,b),(b,c),(c,a)):
        d=w-v
        x=p-v
        interior&=dot(np.cross(d,x),n)>=-.0001
        alpha=np.clip(dot(x,d)/dot(d,d),0.,1.)
        h=x-alpha[:,None]*d
        closest=np.minimum(closest,dot(h,h))
    dsq=np.where(interior,sep,closest)
    j=dsq.argmin()
    return np.sqrt(dsq[j])-radius,xn[j]
def detect(actor,op,mesh,motion,tri=None):
    a=np.asarray(mesh['center'])-mesh['at']
    b=np.asarray(mesh['extent'])
    if op['item']=='can':a,b=[0.,.03,16.41],[12.26,12.41,16.41]
    axes=Rotation.from_quat(motion[:,3:7]).as_matrix()
    scale=np.maximum(motion[:,7:],.001)
    live=np.arange(len(motion))<op.get('transfer',1.2)*(len(motion)-1)
    for label,pts,r in forms(actor):
        delta=pts-motion[:,:3]
        p=np.einsum('bi,bij->bj',delta,axes)
        sep=np.abs(p-a*scale)-b*scale
        gap=np.linalg.norm(np.maximum(sep,0.),axis=1)+np.minimum(sep.max(1),0.)-r
        gap[~live]=np.inf
        t=gap.argmin()
        if gap[t]>=-.51:continue
        if tri is not None:
            margin,j=radius_margin(p[live],r,tri)
            if margin>=-.51:continue
            yield round(float(margin),2),label,int(j)
        else:yield round(float(gap[t]),2),label,int(t)
def check():
    total=0
    for site in ('Main','Port'):
        for op,m,people,data,track in all_tracks(site):
            total+=1
            geometry=None
            for role,names,base,offset in people:
                body=matrices(data,names,offset,base,len(track))
                results=sorted(detect(body,op,m,track))
                if results:
                    if geometry is None:geometry=triangles(ROOT,site,m)
                    results=sorted(detect(body,op,m,track,geometry))
                if results:print('%02d/%02d %-11s %-8s'%(op['s'],op['token'],op['item'],role),results[:2])
    print('Checked',total,'held object tracks')
if __name__=='__main__':check()