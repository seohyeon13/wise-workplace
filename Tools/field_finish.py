"""Tag visible outer edges and finish types without adding geometry or changing SFM4.
Each group of four packed normals has four spare bytes. Runtime expands those
to face-edge coordinates and quantized dimensions in the vertex color.
"""
from functools import lru_cache
import numpy as np

@lru_cache(None)
def _lookup():
    from flow_geo import palette
    groups={1:'cast ivory ice ocean teal sage green orange rust amber lemon red blue slate frame ram gray drum cherry bay baydark mint sea cargo saffron slat ash frost shadow dark tap pale shutter apricot lighthouse pelagic oxide merlot damson stemRed skyblue turquoise auburn plum foundry enzyme',
            2:'steel nickel chrome zinc tool sheet bronze copper darkSteel alu rail motor chrome2 brass iron',
            3:'wood wood2',
            4:'stock stock2 fold',
            5:'plaster cement walk brick sand',
            6:'cladding roof',
            7:'chalk street path pathblue stripe'}
    keys=[]
    for group,names in groups.items():
        for name in names.split():
            rgbm=palette[name]
            # tint() changes only albedo. m/r codes identify the physical finish.
            keys.append((round(rgbm[3]*10000)*10001+round(rgbm[4]*10000),group))
    t=dict(keys)
    ids=np.array(sorted(t),dtype=np.int64)
    return ids,np.array([t[i] for i in ids],dtype=np.uint8)

def face_marks(p,q,color,normal,smooth):
    count=len(q)
    packed=np.zeros((count,4),np.uint8)
    ids,kind=_lookup()
    mr=np.rint(color[q[:,0],3:]*10000).astype(np.int64)
    target=mr[:,0]*10001+mr[:,1]
    k=np.minimum(np.searchsorted(ids,target),len(ids)-1)
    family=np.where(ids[k]==target,kind[k],np.where(mr[:,0]>3800,2,0)).astype('u1')
    # Fuse duplicated vertices, e.g. the wrap seam of a turned part. Remove
    # coplanar subdivisions, and keep the actual cut edge on a bevel or flange.
    rel=np.rint((p-p.min(0))*40.).astype(np.int64)
    stride=rel.max(0)+1
    indices=np.unique((rel[:,0]*stride[1]+rel[:,1])*stride[2]+rel[:,2],return_inverse=True)[1].reshape(-1)
    u=indices[q];v=np.roll(u,-1,axis=1)
    code=(np.minimum(u,v)*np.int64(len(p))+np.maximum(u,v)).reshape(-1)
    order=np.argsort(code,kind='stable')
    edge=code[order]
    a=np.flatnonzero(edge[1:]==edge[:-1])
    left=order[a];right=order[a+1]
    n1=left//4;n2=right//4
    dot=(normal[n1]*normal[n2]).sum(1)
    continuous=(dot>.791)|((smooth[n1]&smooth[n2])&(dot>.371))
    outer=(u!=v).reshape(-1)
    outer[left[continuous]]=False
    outer[right[continuous]]=False
    outer=outer.reshape(-1,4)
    # Each edge spans the next vertex in CCW order. Width/height are
    # distances *between* edges. Half-resolution coords signal internal seams.
    points=p[q]
    lengths=np.linalg.norm(points-np.roll(points,-1,axis=1),axis=2)
    span=(lengths[:,:2]+lengths[:,2:])*.5
    span*=np.where(outer[:,[3,0]]!=outer[:,[1,2]],2.,1.)
    dims=np.rint((np.log2(np.maximum(.25,span))+2.)*2.45).clip(0,31).astype('u1')
    packed[:,0]=np.sum(outer*np.array([1,2,4,8],dtype='u1'),axis=1)
    packed[:,1]=dims[:,0]+32*family
    # Identify vertical faces, and the projected long axis of each plank.
    axis=np.argmax(np.abs(normal),axis=1)
    xy=np.ptp(points,axis=1)
    row=np.arange(count)
    along=xy[row,(axis+1)%3]<xy[row,(axis+2)%3]
    packed[:,2]=dims[:,1]+32*axis.astype('u1')+128*along.astype('u1')
    return packed
