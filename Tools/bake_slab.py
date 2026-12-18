"""Cast area light shadows from 18 fittings onto the slab. No runtime ray tracing."""
from bake_cast import *
import json
scene=json.loads((folder.parent/'scene.json').read_text())
parts=json.loads((folder.parent/'Detail/footprints.json').read_text())
pieces=[np.asarray(ts,'f') for key,ts in parts.items() if ts and '_SM_press_0' not in key and '_SM_press_14' not in key and 'crane' not in key]
stores='--stores' in sys.argv
if stores:
    pieces=[np.asarray(ts,'f') for key,ts in parts.items() if ts and not any(marker in key for marker in ('_SM_press_0','_SM_press_14','crane','pallet_rack'))]
    for k,cy in enumerate([-1300,-800,-300,200,700]):
        rack=np.load(root/'Saved'/('SM_Bay0'+str(k+1)+'.npz'))
        q=rack['q'][rack['ids']<2]
        p=rack['p'][np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]])]
        pieces.append(np.stack([p[:,:,1]-1040,cy-p[:,:,0],p[:,:,2]],axis=-1))
for i,y in enumerate([-1100,-400,300,1000]):
    p=np.load(folder/('SM_Cast02.npy' if i==1 else 'SM_Cast01.npy'))
    pieces.append(np.stack([p[:,:,1]-640,y-p[:,:,0],p[:,:,2]],axis=-1))
mesh=geom(np.concatenate(pieces))
w,h=1024,2048
j,i=np.mgrid[:h,:w].astype('f')
x=(i/w-.5)*2400
y=(j/h-.5)*4000
total=np.zeros_like(x)
light=np.zeros_like(x)
for lx,ly,lz in scene['lights']:
    jj,ii=np.where(((x-lx)**2+(y-ly)**2)<655**2)
    a=np.stack([x[jj,ii],y[jj,ii],ii*0+.3],axis=-1).astype('f')
    delta=np.array([lx,ly,lz-26],'f')-a
    wt=np.square((1.-(np.linalg.norm(delta,axis=1)/870)**4).clip(0,1))
    ray=query(mesh,a,delta)
    total[jj,ii]+=wt
    light[jj,ii]+=wt*((ray['primID']>=0)&(ray['tfar']<1))
print('luminaires',len(scene['lights']),flush=True)
def blur(a,b):return cv2.GaussianBlur(a,(0,0),b)
shadow=light/np.maximum(total,.001)
shadow=blur(shadow,1.8)*.58+blur(shadow,6)*.42
ao=np.zeros_like(x)
rng=np.random.default_rng(27)
for k in range(18):
    angle=k*2.399963
    d=np.array([np.cos(angle),np.sin(angle),.23+(k%6)*.185],'f')
    for lo in range(0,h,256):
        s=slice(lo,lo+256)
        origins=np.stack([x[s],y[s],x[s]*0+.19],axis=-1).reshape(-1,3)
        r=query(mesh,origins,np.broadcast_to(d,origins.shape))
        ao[s]+=np.where(r['primID']<0,0,np.exp(-r['tfar']/58.)).reshape(-1,w)/18
edge=np.minimum(1180-abs(x),1980-abs(y)).clip(0)
oc=(1.-.78*shadow)*(1.-.89*blur(ao,1.05))*(1.-.65*np.exp(-edge/45.))
seams=np.minimum(abs((x+6)%400-200),abs((y+50)%500-250))
oc*=1.-.32*np.exp(-seams/1.1)
print('floor visibility',oc.mean(),flush=True)
def noise(n):return cv2.resize(rng.standard_normal((2*n,n)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
wear=.29+noise(27)*.072+noise(114)*.067+noise(416)*.058+noise(991)*.083
for cy in [-400,300,-1100,1000]:
    factor=rng.uniform(.39,.59)
    wear+=factor*np.exp(-np.square((x+505)/74)-np.square((y-cy)/78))
for cx in [-278,-203,115,180]:
    wear+=.145*np.exp(-np.square((x-cx-12*np.sin(y*.004+cx))/10))
for _ in range(38):
    cx,cy=rng.integers(248,695),rng.integers(130,1900)
    a=int(rng.integers(-18,45))
    for k in (0,30):
        cv2.ellipse(wear,(cx,cy),(67+k,74+k),a,0,int(rng.integers(42,100)),float(rng.uniform(.44,.68)),1)
dest=folder.parent/'Stores/T_Depot.png' if stores else folder/'T_Foundry.png'
cv2.imwrite(str(dest),(np.stack([.52+.14*noise(14)+.065*noise(102),wear,oc],axis=-1).clip(0,1)*255).astype('uint8'))
if stores:sys.exit(0)
# Seamless wear field in physical centimetres. R is pitting, G is oil runoff, B is scratches.
size=1536
def tile(w,h):
    n=rng.standard_normal((h,w)).astype('f')
    return cv2.resize(np.pad(n,2,mode='wrap'),(size+4*size//w,size+4*size//h),interpolation=cv2.INTER_CUBIC)[2*size//h:2*size//h+size,2*size//w:2*size//w+size]
fine=tile(768,768)
rust=.48+.13*tile(12,12)+.084*tile(48,48)+.078*tile(128,128)+.058*tile(384,384)+.038*fine
oil=.42+.085*tile(24,6)+.088*tile(128,8)+.074*tile(384,24)+.055*fine
scr=np.zeros_like(rust)
for k in range(580):
    x0,y0=rng.integers(5,size-5,2)
    cv2.line(scr,(x0,y0),(x0+int(rng.normal(0,33)),y0+int(rng.normal(0,12))),float(rng.uniform(.19,.95)),int(rng.choice([1,1,1,2])))
cv2.imwrite(str(folder/'T_Fretting.png'),(np.stack([scr,oil,rust],axis=-1).clip(0,1)*255).astype('uint8'))

