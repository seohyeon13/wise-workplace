"""Bake stationary equipment coverage and service wear in workshop coordinates."""
from pathlib import Path
import cv2, numpy as np, json
cv2.setNumThreads(3)
base=Path(__file__).resolve().parents[1]/'SourceArt/Press/Detail'
triangles=json.loads((base/'footprints.json').read_text())
w,h=1024,2048
layers=[np.zeros((h,w),np.uint8) for i in range(4)]
for name,ts in triangles.items():
    if 'crane' in name:continue
    for tri in ts:
        p=np.array(tri)
        high=p[:,2].min()
        xy=np.rint((p[:,:2]/[2400,4000]+.5)*[w,h]).astype(np.int32)
        if high>280:continue
        cv2.fillConvexPoly(layers[np.searchsorted([5,35,110],high)],xy,255)
def blur(img,sigma):
    return cv2.GaussianBlur(img.astype(np.float32)/255,(0,0),sigmaX=sigma*w/2400,sigmaY=sigma*h/4000)
occ=1.
merged=np.zeros_like(layers[0])
for layer,sigma,strength in zip(layers,[3.2,11,29,68],[.83,.70,.53,.43]):
    merged=cv2.max(merged,layer)
    occ=occ*(1.-blur(merged,sigma)*strength)
y,x=np.mgrid[:h,:w].astype(np.float32)
x=(x/w-.5)*2400
y=(y/h-.5)*4000
edge=np.minimum(1180-abs(x),1980-abs(y)).clip(0)
occ*=1.-.68*np.exp(-edge/54.)
# Darken expansion cuts, and mark the aggregate along the aisle. The green channel
# is paint wear, blue is a low frequency gloss field for the epoxy.
rng=np.random.default_rng(123)
def noise(size):
    return cv2.resize(rng.standard_normal((size*2,size)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
field=noise(9)*.11+noise(36)*.07+noise(126)*.08+noise(510)*.105
seams=np.minimum(abs((x+6)%400-200),abs((y+50)%500-250))
occ*=1.-.47*np.exp(-seams/1.28)
wear=(.46+field).clip(.06,.94)
for centre in [-305,-230,-14,79,294,370]:
    lane=x-centre-8*np.sin(y*.004+centre)-2*np.cos(y*.009)
    wear+=(.22+.08*noise(24))*np.exp(-np.square(lane/8))
for _ in range(65):
    cx,cy=rng.uniform(-650,750),rng.uniform(-1700,1700)
    cv2.ellipse(wear,(int((cx/2400+.5)*w),int((cy/4000+.5)*h)),(int(rng.uniform(25,72)),int(rng.uniform(32,80))),0,int(rng.uniform(0,40)),int(rng.uniform(50,130)),float(rng.uniform(.5,.85)),int(rng.integers(1,4)))
packed=np.dstack([(.48+noise(14)*.13+field*.32),wear,occ])
assert cv2.imwrite(str(base/'T_Slab.png'),np.rint(255*packed.clip(0,1)).astype(np.uint8))
print('Floor response:',len(triangles),'groups',w,h)
