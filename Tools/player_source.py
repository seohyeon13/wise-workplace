"""Read the local glTF bake cache in the operator's X forward, Y right, Z up space."""
from pathlib import Path
import json
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from scipy.interpolate import interp1d
from crew_skin import cache

AXES=np.array([[0.,0.,1.],[-1.,0.,0.],[0.,1.,0.]])
class Rig:
    def __init__(self,name):
        src=cache/'Operator'
        self.d=json.loads((src/(name+'.json')).read_text('utf8'))
        self.bin=(src/(name+'.bin')).read_bytes()
        self.nodes=self.d['nodes']
        self.names=[v['name'].split(':')[-1] for v in self.nodes]
        self.parents={child:i for i,v in enumerate(self.nodes) for child in v.get('children',[])}
        self.parents[0]=None
        self.clip=self.d['animations'][0]
        self.length=max(float(self.values(s['input'])[-1,0]) for s in self.clip['samplers'])
    def values(self,i):
        row=self.d['accessors'][i]
        if 'bufferView' not in row:
            assert row['type']=='SCALAR' and 'sparse' not in row
            return np.zeros((row['count'],1))
        view=self.d['bufferViews'][row['bufferView']]
        off=view.get('byteOffset',0)+row.get('byteOffset',0)
        size={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[row['type']]
        dtype=np.dtype({5120:'i1',5121:'u1',5122:'i2',5123:'u2',5125:'u4',5126:'f4'}[row['componentType']])
        step=dtype.itemsize
        v=np.ndarray((row['count'],size),dtype,self.bin,off,(view.get('byteStride',size*step),step))
        if row.get('normalized',False):
            return np.maximum(-1,v.astype(float)/np.iinfo(dtype).max)
        return v
    def frames(self,times=None):
        n=1 if times is None else len(times)
        loc=np.array([v.get('translation',[0.,0.,0.]) for v in self.nodes])
        q=np.array([v.get('rotation',[0.,0.,0.,1.]) for v in self.nodes])
        local=np.tile(np.eye(4),(n,len(self.nodes),1,1))
        local[:,:,:3,3]=loc
        local[:,:,:3,:3]=Rotation.from_quat(q).as_matrix()
        if times is not None:
            for channel in self.clip['channels']:
                i=channel['target']['node']
                key=channel['target']['path']
                src=self.clip['samplers'][channel['sampler']]
                t=self.values(src['input'])[:,0]
                v=self.values(src['output'])
                date=np.clip(times,t[0],t[-1])
                if key=='translation':
                    local[:,i,:3,3]=interp1d(t,v,axis=0)(date) if len(t)>1 else v[0]
                elif key=='rotation':
                    r=Rotation.from_quat(v)
                    local[:,i,:3,:3]=(Slerp(t,r)(date) if len(t)>1 else r).as_matrix()
        for i in range(1,len(self.nodes)):
            local[:,i]=local[:,self.parents[i]]@local[:,i]
        return local
    def joints(self,times=None):
        frames=self.frames(times)
        return {key:(frames[:,i,:3,3]@AXES.T)*100. for i,key in enumerate(self.names)}
    def meshes(self):
        bind=self.frames()[0]
        for node in self.nodes:
            if 'mesh' not in node:continue
            m=self.d['meshes'][node['mesh']]
            sk=self.d['skins'][node['skin']]
            joints=np.array(sk['joints'])
            ibm=self.values(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
            transforms=bind[joints]@ibm
            for prim in m['primitives']:
                block={key:self.values(val) for key,val in prim['attributes'].items()}
                tris=self.values(prim['indices']).reshape(-1,3).astype(int)
                idx=block['JOINTS_0']
                weights=block['WEIGHTS_0']
                weights=weights/weights.sum(axis=1,keepdims=True)
                xyz=block['POSITION']
                tr=np.einsum('ni,nijk->njk',weights,transforms[idx])
                rest=(np.einsum('nij,nj->ni',tr[:,:3,:3],xyz)+tr[:,:3,3])@AXES.T*100.
                normals=np.einsum('nij,nj->ni',tr[:,:3,:3],block['NORMAL'])@AXES.T
                normals/=np.maximum(1e-10,np.linalg.norm(normals,axis=1,keepdims=True))
                yield (m['name'].split('_')[-1],rest,normals,tris,block['TEXCOORD_0'],joints[idx],weights)

def performance(kind,t):
    # The source strides start in mid-swing. Synchronize heel strikes with
    # the procedural supports and remove the source's translational travel.
    if kind not in ('Idle','Walk','Run'):return {}
    from scipy.interpolate import CubicSpline
    model=Rig(kind.lower())
    n=round(model.length*24)
    frames=model.frames(np.linspace(0,model.length,n+1))
    bind=model.frames()[0]
    time=(t+{'Idle':0.,'Walk':.266,'Run':.264}[kind])%1.
    def loop(v):
        samples=np.concatenate((v,v[:1]),axis=0)
        return CubicSpline(np.linspace(0.,1.,len(samples)),samples,bc_type='periodic')(time)
    def joint(name):
        return frames[:,model.names.index(name),:3,3]@AXES.T
    def rotation(name):
        i=model.names.index(name)
        angles=Rotation.from_matrix(AXES@frames[:,i,:3,:3]@bind[i,:3,:3].T@AXES.T).as_euler('ZYX',degrees=True)
        return loop(angles-angles.mean(axis=0))
    table={'head':rotation('Head'),'chest':rotation('Spine2')}
    for k in ('Right','Left'):
        table[k+'Upper']=loop(joint(k+'ForeArm')-joint(k+'Arm'))
        table[k+'Fore']=loop(joint(k+'Hand')-joint(k+'ForeArm'))
    return table

def adjust_arm(m,reference,amount):
    # Shortest swing only. Keep authored forearm roll and finger articulation.
    a=-m[:,:,2]
    b=reference/np.linalg.norm(reference,axis=1,keepdims=True)
    axis=np.cross(a,b)
    sine=np.linalg.norm(axis,axis=1,keepdims=True)
    angle=np.arctan2(sine,(a*b).sum(axis=1,keepdims=True))
    return Rotation.from_rotvec(axis*amount*angle/np.maximum(sine,1.e-9)).as_matrix()@m
