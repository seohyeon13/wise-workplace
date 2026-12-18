"""Read the player's live UE skeleton. Convert positions to a moving, unrotated view."""
from pathlib import Path
from collections import defaultdict
import numpy as np
from scipy.spatial.transform import Rotation
import json,re,sys
root=Path(__file__).resolve().parents[1]
def read(tag,clip=None):
    lines=(root/'Saved/Logs'/('Field-'+tag+'.log')).read_text('utf8',errors='ignore').splitlines()
    indices={}
    frames={}
    values=defaultdict(dict)
    phases={}
    for line in lines:
        if 'SF_CHECK SPEED Fast' in line:
            m=re.search(r'SPEED Fast(\d+) .*phase=([\d.]+)',line)
            if m:phases[int(m[1])]=float(m[2])
        if 'SF_SKIN_' not in line:continue
        k=line.split('SF_SKIN_')[-1].split()
        if k[0]=='BIND':indices[k[2].lower()]=int(k[1])
        elif k[0]=='FRAME' and (not clip or k[2]==clip):
            frames[int(k[1])]=(k[2],np.array(k[3:],float))
        elif k[0]=='DATA' and int(k[1]) in frames:
            values[int(k[1])][int(k[2])]=np.array(k[3:],float).reshape(-1,10)
    assert len(indices)==53 and frames and len(frames)==len(values)
    n=np.array(list(frames))
    row=np.stack([v[1] for v in frames.values()])
    raw=np.stack([np.vstack([m[k] for k in sorted(m)]) for m in values.values()])
    xy=np.column_stack((row[:,1:3],row[:,3]-90.15))
    inv=Rotation.from_euler('z',-row[:,4:5],degrees=True).as_matrix()
    pos={key:np.einsum('tij,tj->ti',inv,raw[:,i,:3]-xy) for key,i in indices.items()}
    mat={key:inv@Rotation.from_quat(raw[:,i,3:7]).as_matrix() for key,i in indices.items()}
    return dict(t=row[:,0],center=xy,world=raw,yaw=row[:,4],speed=row[:,5],frame=n,
        index=indices,p=pos,r=mat,tag=np.array([v[0] for v in frames.values()]),phase=phases)
def result(name,verbose=False):
    m=read(name,'Straight')
    s=m['speed']
    # Reject stale takes and a clip that never reaches the new 462 cm/s cap.
    assert abs(s.max()-462.)<.2, (name,s.max())
    fresh=np.flatnonzero(s>=460.)
    first=fresh[0]
    fps=round(1./np.median(np.diff(m['t'])))
    print(name,fps,'fps',len(fresh),'frames at top speed')
    slide=[]
    heights=[]
    body=np.load(root/'Saved/FlowData/SK_Operator07.npz')
    keys=[n.lower() for n in body['bones']]
    for bone in ('bootl','bootr'):
        j=keys.index(bone)
        k=m['index'][bone]
        xyz=body['p'][body['weights'][:,j]>.999]-body['rest'][j]
        raw=m['world'][fresh,k]
        pose=Rotation.from_quat(raw[:,3:7]).as_matrix()
        points=np.einsum('tij,nj,tj->tni',pose,xyz,raw[:,7:])+raw[:,None,:3]
        points[:,:,2]-=m['center'][fresh,2,None]
        low=points[:,:,2].min(1)
        heights.append(low)
        # Track the same material point of the boot through adjacent frames.
        # Averages of both frames' heights find the common support area.
        support=(low[1:]<1.5)&(low[:-1]<1.5)
        vertex=(points[1:,:,2]+points[:-1,:,2]).argmin(1)
        delta=points[1:]-points[:-1]
        drift=np.linalg.norm(delta[np.arange(len(vertex)),vertex,:2],axis=1)
        slide.extend(drift[support])
        if verbose:
            print('rest',body['rest'][j],'shoe range',xyz.min(0),xyz.max(0))
            print('heights',low[:21].round(1),'drift',drift[:21].round(1))
            print('support',drift[support].round(2))
    a=np.array(heights)
    print('height min/max',*np.round([a.min(),a.max()],2),'airborne',round((a.min(0)>1.5).mean(),3),
          'contact pairs',len(slide),'median/avg/max cm',np.round([np.median(slide),np.mean(slide),np.max(slide)],2) if slide else '-')
    return m

if __name__=='__main__':
    for t in sys.argv[1:]:result(t,True)
