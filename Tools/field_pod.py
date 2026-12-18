"""Import the original floating safety coach, keeping its GLB node transforms.
Run at bake time for both campuses. Requires no server or community plugin.
"""
from field_mesh import ROOT,world,np,g,family,surface,json,struct

SOURCE=ROOT/'SourceArt/Field/Pod/pod.glb'
def geometry():
    raw=SOURCE.read_bytes()
    magic,version,length,jslen,tag=struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,length,tag)==(b'glTF',2,len(raw),b'JSON')
    scene=json.loads(raw[20:20+jslen])
    size,tag=struct.unpack_from('<I4s',raw,20+jslen)
    assert tag==b'BIN\0'
    chunk=memoryview(raw)[28+jslen:28+jslen+size]
    def values(index):
        a=scene['accessors'][index]
        v=scene['bufferViews'][a['bufferView']]
        kind=np.dtype({5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
        dim={'SCALAR':1,'VEC3':3}[a['type']]
        return np.ndarray((a['count'],dim),dtype=kind,buffer=chunk,
             offset=v.get('byteOffset',0)+a.get('byteOffset',0),
             strides=(v.get('byteStride',kind.itemsize*dim),kind.itemsize))
    def visit(i,parent):
        node=scene['nodes'][i]
        assert not set(node).intersection(('rotation','scale','translation'))
        m=parent@np.array(node.get('matrix',np.eye(4))).reshape(4,4,order='F')
        for child in node.get('children',[]):yield from visit(child,m)
        if 'mesh' not in node:return
        for part in scene['meshes'][node['mesh']]['primitives']:
            assert part.get('mode',4)==4
            pos=values(part['attributes']['POSITION'])
            # Positions which share the same smoothing group may be joined.
            # Distinct normals at the lip of the visor stay separate.
            normals=values(part['attributes']['NORMAL'])
            _,at,group=np.unique(np.round(np.hstack((pos,normals)),5),axis=0,
                                 return_index=True,return_inverse=True)
            points=(pos[at]@m[:3,:3].T+m[:3,3])[:,[2,0,1]]*16.
            index=values(part['indices']) if 'indices' in part else np.arange(len(pos))
            idx=group.reshape(-1)[index.reshape(-1,3)]
            if np.linalg.det(m[:3,:3])<0.:idx=idx[:,::-1]
            idx=idx[(idx[:,0]!=idx[:,1])&(idx[:,1]!=idx[:,2])&(idx[:,2]!=idx[:,0])]
            mat=scene['materials'][part['material']]
            b=mat['pbrMetallicRoughness']
            rgb=b['baseColorFactor'][:3]
            shader=2 if 'emissiveFactor' in mat else 1
            finish=(*rgb,b['metallicFactor'],shader+b['roughnessFactor'])
            yield finish,points,idx
    for root in scene['scenes'][scene.get('scene',0)]['nodes']:yield from visit(root,np.eye(4))

def companion(data):
    data['pod']=len(data['meshes'])
    # The game owns this one visual. The static site loader never streams
    # it by proximity to the mesh's (0,0,0) export pivot.
    with surface('Pod · 안전 도우미',1200,False,family(5,256,256),ao=False,pivot=(0.,0.,0.)):
        for material,p,index in geometry():
            g.add(material,p,index[:,[0,1,2,2]],smooth=True)
