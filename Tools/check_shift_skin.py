"""Offline diagnostics for suit seams, drape, and joint attachment."""
from pathlib import Path
import numpy as np
import json,sys
root=Path(__file__).resolve().parents[1]
folder=root/'Saved/FlowData'
def geometry(role,revision=None):
    if not revision:revision=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))['castRevision']
    return dict(np.load(folder/('SK_Shift'+role+revision+'.npz')))
def cloth_edges(d):
    cloth=d['q'][(d['ids']>=4)&(d['a'][d['q'][:,0],0]==4)][:,:3]
    edges=np.unique(np.sort(np.vstack([cloth[:,[a,b]] for a,b in [(0,1),(0,2),(1,2)]]),axis=1),axis=0)
    return edges
def skin(d,t):
    p,w=d['p'],d['weights']
    x=np.zeros(p.shape)
    for i in np.flatnonzero(np.any(w>0,axis=0)):
        k=w[:,i]>0.
        x[k]+=((p[k]-d['rest'][i])@d['mat'][t,i].T+d['xyz'][t,i])*w[k,i,None]
    return x
def seams(d,verbose=False):
    e=cloth_edges(d)
    dist=lambda p:np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
    length=dist(d['p'])
    worst=np.zeros(len(e))
    for t in list(range(0,len(d['xyz']),79))+[38,123,206,1289,2541]:
        delta=dist(skin(d,t))-length
        worst=np.maximum(worst,delta)
    if verbose:
        for i in np.argsort(worst)[-4:]:
            print('stretch',round(worst[i],2),'from',round(length[i],2))
            for p in e[i]:
                print(d['p'][p].round(2),{str(k):round(float(v),2) for k,v in zip(d['bones'],d['weights'][p]) if v>.001})
    return dict(worst=round(float(worst.max()),3),extreme=int(sum(worst>3.)),p99=round(float(np.quantile(worst,.99)),3))
if __name__=='__main__':
    result={}
    for role in sys.argv[1:] or ['Press','Assembly','Packing','Line','Service','Runner','Quality','First','Dispatch']:
        d=geometry(role)
        result[role]=seams(d,bool(sys.argv[1:]))
        print(role,result[role])
        if not sys.argv[1:]:
            assert result[role]['worst']<3.5 and result[role]['p99']<1.25,role
    if not sys.argv[1:]:
        (root/'Review/crew-fabric.json').write_text(json.dumps(dict(
            measure='Additional edge length in cm at sampled poses',samples='Every 79th frame and hand contacts',
            roles=result),indent=1),'utf8')

