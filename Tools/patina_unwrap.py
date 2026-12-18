"""Allocate each exterior face a unique patch for the baked cast-iron surface."""
from pathlib import Path
import numpy as np,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Saved/BakeLib'))
import xatlas
folder=root/'SourceArt/Press/Patina'
name=sys.argv[1]
t=np.load(folder/(name+'.npy'))
area=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
idx=np.where(area>1.18)[0]
v,f=np.unique(t[idx].round(4).reshape(-1,3),return_inverse=True,axis=0)
f=f.reshape(-1,3).astype('uint32')
a=xatlas.Atlas()
a.add_mesh(v,f)
p=xatlas.PackOptions()
p.padding=4;p.resolution=2048;p.bruteForce=False;p.rotate_charts=True
a.generate(pack_options=p)
remap,tri,tex=a[0]
uv=np.full((len(t),3,2),.001,dtype='f')
assert np.allclose(v[remap[tri]],t[idx],atol=.01)
uv[idx]=.017+.966*tex[tri]
np.save(folder/(name+'_uv.npy'),uv)
print(name,'faces',len(f),'coverage',np.round(area[idx].sum()/area.sum(),4),a.width,a.height,flush=True)
