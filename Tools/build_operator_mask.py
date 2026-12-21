"""Bake a compact skinned silhouette from the existing SK_Operator07 FBX (binary 7400)."""
import struct,zlib
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
f=(root/'SourceArt/Press/Crew/SK_Operator07.fbx').open('rb')
f.seek(27)
def get(fmt):return struct.unpack('<'+fmt,f.read(struct.calcsize('<'+fmt)))
def val():
 k=f.read(1).decode()
 if k in 'SRC' and k!='C':return f.read(get('I')[0]).split(b'\0')[0].decode(errors='replace')
 if k in 'YCLIFD':return get(dict(Y='h',C='?',L='q',I='i',F='f',D='d')[k])[0]
 n,enc,l=get('III')
 b=f.read(l)
 return np.frombuffer(zlib.decompress(b) if enc else b,dtype=dict(f='<f4',d='<f8',i='<i4',l='<i8',b='?')[k])
def nodes(end):
 while f.tell()<end:
  offset,count,length,n=get('IIIB')
  if not offset:break
  name=f.read(n).decode()
  props=[val() for _ in range(count)]
  if name.startswith('Animation') or name.startswith('LayerElement'):f.seek(offset);continue
  sub=list(nodes(offset))
  yield name,props,sub
  f.seek(offset)
doc={k:s for k,p,s in nodes(2**32)}
obj=doc['Objects']

clusters=[(p[1],{n:w[0] for n,w,_ in s if w}) for k,p,s in obj if k=='Deformer' and p[2]=='Cluster']
verts=next(v[0] for k,p,s in obj if k=='Geometry' for n,v,_ in s if n=='Vertices').reshape(-1,3)*[1,-1,1]
weights=np.zeros((len(verts),len(clusters)))
for i,(name,c) in enumerate(clusters):
 if 'Indexes' in c:weights[c['Indexes'],i]=c['Weights']

# Triangulate the original faces and drop the baked ground and shadow cards.
indices=next(v[0] for k,p,s in obj if k=='Geometry' for n,v,_ in s if n=='PolygonVertexIndex')
faces=[]
start=0
for end in np.flatnonzero(indices<0):
 poly=indices[start:end+1].copy()
 poly[-1]=~poly[-1]
 faces.extend((poly[0],poly[j],poly[j+1]) for j in range(1,len(poly)-1))
 start=end+1
faces=np.asarray(faces)
body=np.array([k not in ('ground','shadeL','shadeR') for k,_ in clusters])[weights.argmax(1)]
faces=faces[body[faces].all(1)]

# Merge nearby vertices before skinning. Keep the weights of a real sample
# at each cell so the helmet, vest, sleeves and gloves follow their own bones.
_,first,ids=np.unique(np.rint(verts/1.75),axis=0,return_index=True,return_inverse=True)
faces=ids.reshape(-1)[faces]
faces=np.unique(np.sort(faces,axis=1),axis=0)
faces=faces[(np.diff(faces,axis=1)>0).all(1)]
active,remap=np.unique(faces,return_inverse=True)
keep=first[active]
assert len(keep)<65536 and len(clusters)<256
skin=weights[keep]
joints=np.argsort(-skin,axis=1)[:,:4]
amount=np.take_along_axis(skin,joints,axis=1)
amount=np.rint(amount/amount.sum(1,keepdims=True)*255).astype(int)
amount[:,0]+=255-amount.sum(1)
out=root/'Content/FieldData/OperatorMask.bin'
with out.open('wb') as dest:
 dest.write(struct.pack('<4sIII',b'SFM1',len(clusters),len(keep),faces.size))
 for key,_ in clusters:
  assert len(key)<32
  dest.write(struct.pack('32s',key.encode('ascii')))
 for p,j,a in zip(verts[keep],joints,amount):
  dest.write(struct.pack('<3f8B',*p,*j,*a))
 dest.write(remap.astype('<u2').tobytes())
print(out.name,len(keep),'vertices',len(faces),'triangles')
