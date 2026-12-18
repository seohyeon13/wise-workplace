"""Find unintentional obstructions of case replay camera tracks.
The ray checks represent fixed objects. Moving objects and changing poses
are also verified by the in-game review harness, not this geometric test.
"""
import sys, struct, os, json
from pathlib import Path
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
ROOT=Path(__file__).resolve().parents[1]/'Content/FieldData'
def read(name):return json.loads((ROOT/(name+'.json')).read_text('utf-8'))
def parts(f,area,origin,extent,skip,n):
    for m in area['meshes']:
        if m['key'] in skip:continue
        if np.any(abs(np.array(m['center'])-origin)>extent+np.array(m['extent'])):continue
        cond=m['state']
        if cond and cond[0]>0:
            code=256 if cond[0]==n else 255
            if (code&cond[1])!=cond[1] or code&cond[2]:continue
        f.seek(m['offset'])
        count,=struct.unpack('<i',f.read(4))
        for i in range(count):
            mat,vc=struct.unpack('<ii',f.read(8))
            vb=f.read(vc*36)
            if mat in (5,8,10,12,16,18):continue
            p=np.frombuffer(vb,dtype='<f').reshape(-1,4,9)[:,:,:3]+np.array(m['at'])[None,None,:]
            q=p-origin
            inside=(np.all(q.max(1)>=-extent,axis=1)&np.all(q.min(1)<=extent,axis=1))
            if np.any(inside):
                yield m['key'],mat,p[inside]
def first_hit(o,t,tri):
    vec=t-o;length=np.linalg.norm(vec)
    d=vec/length
    q=tri-o
    e=q[:,1]-q[:,0]
    b=q[:,2]-q[:,0]
    cross=np.cross(d,b)
    det=(e*cross).sum(-1)
    v=np.abs(det)>1e-9
    r=1./np.where(v,det,1.)
    a=-q[:,0]
    u=(a*cross).sum(-1)*r
    size=np.cross(a,e)
    w=(d*size).sum(-1)*r
    dist=(b*size).sum(-1)*r
    hits=v&(u>=0)&(w>=0)&(w+u<=1.)&(dist>=7.9)&(dist<=length+1400.)
    return np.where(hits,dist,1e9)
def scene(num,area,shots,times,verbose=False):
    key=f'S{num:02d}';s=shots['sequences'][key]
    v=np.fromfile(ROOT/'Cues'/(key+'.pose'),'<f')
    cam=v[s['camera']:s['camera']+7*s['frames']].reshape(-1,7)
    skip={it.get('mesh') for it in s['items']}
    bins={}
    if not times:times=np.arange(.04,12.98,.35)
    for instant in times:
        frame=round(instant*30)
        arr=cam[frame];o,t=arr[:3],arr[3:6];length=np.linalg.norm(t-o)
        mid=(o+t)*.5
        extent=.5*abs(t-o)+111.
        values=[]
        with (ROOT/(area['name']+'.sfmesh')).open('rb') as f:
            for label,mat,p in parts(f,area,mid,extent,skip,num):
                tri=p[:,[[0,1,2],[0,2,3]],:].reshape(-1,3,3)
                a=first_hit(o,t,tri);i=int(a.argmin())
                if a[i]<100000:
                    values.append((a[i],label,mat,tri[i]))
        if not values:continue
        values.sort(key=lambda v:v[0])
        dist,tag,mat,pts=values[0]
        ratio=dist/length
        if verbose:
            print(key,round(instant,2),'eye',o.round(1),'target',t.round(1),'len',round(length,2))
            for d,label,slot,p in values[:4]:print(' ',round(d,1),label,slot,np.mean(p,axis=0).round(1))
        if ratio<.66 or dist<15:bins.setdefault((key,tag,mat),[]).append((instant,ratio,dist))
    for sig,data in bins.items():
        print(*sig,'sec',round(data[0][0],2),round(data[-1][0],2),'n',len(data),'ratio',round(min(t[1] for t in data),2),'cm',round(min(t[2] for t in data),2))
def main():
    areas=[read(name) for name in ('Main','Port')]
    table={q['number']:a for a in areas for q in a['stations']}
    shots=read('Shots')
    nums=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(1,25)
    for num in nums:scene(num,table[num],shots,[float(t) for t in sys.argv[2:]],len(sys.argv)>2)
if __name__=='__main__':main()
