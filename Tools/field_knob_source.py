"""Extract the original CP-02 dial from the generated in-house press model.
Rebuild after lesson_model.py if the control enclosure is revised.
"""
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
def build():
    raw=root/'Saved/FlowData'
    target=root/'SourceArt/Press/Lesson/Rotary.npz'
    with np.load(raw/'SM_Flow_Stop.npz') as f:
        p,q,a,sm=map(f.__getitem__,('p','q','a','sm'))
        # Wheel and hub rotate. The control lamp and meter do not.
        select=(p[q,1].min(1)>-6.)&(p[q,2].max(1)<7.)
        slots,remap=np.unique(q[select],return_inverse=True)
        v=p[slots].copy()
        v[:,2]+=.28
        uv=a[slots]
        indices=remap.reshape(-1,4).astype('<i4')
        smooth=sm[select]
    with np.load(raw/'SM_Flow_Live.npz') as f:
        x=f['p'][:len(v)].copy();x[:,2]+=.28
        rotated=v[:,[0,2,1]].copy();rotated[:,1]*=-1
        diff=np.linalg.norm(rotated-x,axis=1)
        assert diff.max()<.003,diff.max()
    assert len(v)>2500 and uv.shape[1]==5 and uv[:,4].max()<1.
    np.savez_compressed(target,p=v,q=indices,a=uv,sm=smooth)
    print(target.name,len(v),len(indices),'max deviation',diff.max())
if __name__=='__main__':build()
