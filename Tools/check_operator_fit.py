"""Check waist overlap using skinned pants projected radially onto the high-vis vest."""
from pathlib import Path
import argparse, json
from scipy.spatial.transform import Rotation
from crew_hands import fingers
from player_graph import point_lift_deg
import numpy as np
from scipy.spatial import cKDTree
root=Path(__file__).resolve().parents[1]
def load(mesh):
    with np.load(root/'Saved/FlowData'/(mesh+'.npz')) as handle:
        return dict(handle)

def waist(d):
    pts=d['p']
    typ=d['a'][:,0]
    faces=d['q'][:,:3]
    vest=faces[((typ==3)&(pts[:,2]<117.))[faces].all(1)]
    pants=faces[((typ==5)&(pts[:,2]>88.))[faces].all(1)]
    idx=np.unique(np.concatenate((pants,vest)))
    # Sample near the hem only. Some triangles of the trousers fall outside
    # the open lower edge and have no intersecting outer surface.
    base=pts[idx]
    vest=np.searchsorted(idx,vest)
    pants=np.searchsorted(idx,pants)
    w=d['weights'][idx]
    ids=np.flatnonzero(w.max(0)>.0001)
    belt=d['bones'].tolist().index('belt')
    def probe(frame):
        r=d['mat'][frame]
        t=d['xyz'][frame]
        p=sum(((base-d['rest'][i])@r[i].T+t[i])*w[:,i,None] for i in ids)
        p=(p-t[belt])@r[belt]+d['rest'][belt]
        v=p[vest].astype('d')
        samples=np.vstack((p[np.unique(pants)],p[pants].mean(1)))
        samples=samples[samples[:,2]>93.]
        _,j=cKDTree(v.mean(1)).query(samples,k=44)
        tri=v[j]
        # Cast rays from the belt axis through the trouser vertices and
        # triangle centres. Measure the outermost vest hit along each ray.
        x,y,z=samples.T
        dist=np.hypot(x,y);unit=samples[:,:2]/dist[:,None]
        depth=np.einsum('ijkl,il->ijk',tri[:,:,:,:2],unit)
        u=np.einsum('ijkl,il->ijk',tri[:,:,:,:2],np.column_stack([-unit[:,1],unit[:,0]]))
        v=tri[:,:,:,2]-z[:,None,None]
        cross=u*np.roll(v,-1,axis=-1)-v*np.roll(u,-1,axis=-1)
        bary=np.roll(cross,1,axis=-1)
        sign=np.sign(bary.sum(-1))
        ok=(bary*sign[:,:,None]>=-1e-5).all(2)&(sign!=0)
        t=(bary*depth).sum(2)/np.where(sign!=0,bary.sum(-1),1.)
        gap=np.where(ok,t,-np.inf).max(1)-dist
        return gap[np.isfinite(gap)]
    return probe

def pointing(d,frame,lift):
    # Standing, centred view, 90 degree horizontal FOV at 1280 x 720.
    # This predicts the silhouette before UE blends the pose.
    def ry(deg):return Rotation.from_euler('Y',deg,degrees=True).as_matrix()
    pitch=-16.
    p=d['xyz'][frame]
    rot=d['mat'][frame]@d['alignment'].transpose(0,2,1)
    bone=d['bones'].tolist().index
    shoulder=p[bone('armR')]
    def project(pt):
        posed=ry(-pitch-lift)@(pt-shoulder)+shoulder
        view=ry(pitch)@(posed-[13.5,0.,164.])
        return [640.,360.]+np.array([640.,-640.])*view[1:]/view[0]
    tips={}
    for label,_,_,lengths,_ in fingers:
        i=bone(label+'3R')
        tips[label]=project(p[i]-rot[i,:,2]*lengths[-1])
    delta=min(tips[k][1]-tips['Index'][1] for k in tips if k!='Index')
    wrist=rot[bone('sleeveR')].T@rot[bone('gloveR')]
    return dict(indexPx=tips['Index'].round(1).tolist(),thumbPx=tips['Thumb'].round(1).tolist(),
                minVerticalSeparationPx=round(float(delta),2),
                wristAngleDeg=round(float(np.degrees(Rotation.from_matrix(wrist).magnitude())),2))

def measure(meta,full):
    d=load(meta['mesh'])
    fps=meta['fps']
    probe=waist(d)
    rows={}
    for kind,(start,duration) in meta['tracks'].items():
        count=round(duration*fps)
        frames=np.arange(count+1) if full else np.unique(np.rint(np.linspace(0,count,7)).astype(int))
        worst=np.inf
        samples=overlaps=0
        for f in frames:
            gap=probe(round(start*fps)+int(f))
            samples+=len(gap)
            overlaps+=int(np.count_nonzero(gap<0.))
            if gap.min()<worst:worst,when=gap.min(),int(f)
        rows[kind]=dict(frames=len(frames),samples=samples,overlaps=overlaps,
                        minClearanceMm=round(float(worst)*10.,3),localFrame=when)
    start,duration=meta['tracks']['Point']
    mid=round(fps*(start+.5*duration))
    return dict(mesh=meta['mesh'],frames=sum(r['frames'] for r in rows.values()),
                waistSamples=sum(r['samples'] for r in rows.values()),
                overlaps=sum(r['overlaps'] for r in rows.values()),
                minClearanceMm=min(r['minClearanceMm'] for r in rows.values()),
                estimatedPointView=pointing(d,mid,point_lift_deg),tracks=rows)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full',action='store_true',help='Test all frames instead of seven per track')
    args=parser.parse_args()
    meta=json.loads((root/'SourceArt/Press/Crew/operator.json').read_text('utf8'))
    result=measure(meta,args.full)
    print({k:v for k,v in result.items() if k!='tracks'})
    print('Smallest gaps',sorted((r['minClearanceMm'],k,r['localFrame']) for k,r in result['tracks'].items())[:4])
    assert result['estimatedPointView']['minVerticalSeparationPx']>30.,'Index is obscured'
    assert result['estimatedPointView']['wristAngleDeg']<30.,'Wrist bends too far'
    assert result['overlaps']==0,'Trouser samples project through the vest'
    target=root/'Review/operator-fit.json'
    target.write_text(json.dumps(result,indent=2)+'\n','utf8')

