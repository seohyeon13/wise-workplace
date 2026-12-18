"""Recompute shadows from the actual reorganised workshop. Output channels visibility, wear, variation.
32 directions for near occlusion, 4 disk samples per luminaire and a separate broad floor reflection field.
"""
from flow_layout import *
from bake_cast import geom,query
import numpy as np,cv2,time,sys
def blur(a,b):return cv2.GaussianBlur(a,(0,0),b)
def generate():
    t0=time.monotonic()
    photometry=read(out/'lighting.json')
    steel='--stock' in sys.argv
    tris=np.load(cache/('stock-world.npy' if steel else 'world.npy'))
    occ=geom(tris[tris[:,:,2].min(1)<505])
    w,h=1536,2560
    light=np.zeros((h,w),'f');ao=light.copy()
    rng=np.random.default_rng(72261)
    for y0 in range(0,h,128):
        j,i=np.mgrid[y0:y0+128,:w].astype('f')
        pos=np.stack([(i+.5)/w*2400-1200,(j+.5)/h*4000-2000,i*0+.31],axis=-1).reshape(-1,3)
        total=np.zeros(len(pos),'f');loss=total.copy();near=total.copy()
        for index,(lx,ly,lz) in enumerate(site['lights']):
            if abs(pos[0,1]-ly)>910:continue
            diff=np.asarray([lx,ly,lz-26],'f')-pos
            d2=np.sum(diff*diff,1)
            r2=photometry['radius'][index]**2
            ix=np.nonzero(d2<r2)[0]
            if not len(ix):continue
            wt=(photometry['intensity'][index]/1660.)*np.maximum(0.,1.-(d2[ix]/r2)**2)**2/np.power(d2[ix]*.000004,1.26)
            total[ix]+=wt
            a=pos[ix];dr=diff[ix]
            # Stratified on each source to soften shadows close to the machines.
            for off in [(-19,-18,0),(-17,18,0),(19,18,0),(19,-19,0)]:
                b=query(occ,a,dr+np.array(off,'f'))
                loss[ix]+=wt*.25*((b['primID']>=0)&(b['tfar']<1.))
        light[y0:y0+128]=(loss/np.maximum(total,.03)).reshape(128,w)
        phase=rng.random(len(pos),'f')*(2*np.pi)
        for k in range(32):
            r=((k+.5)/32)**.5;theta=phase+k*2.399963
            ray=np.stack([np.cos(theta)*r,np.sin(theta)*r,np.full_like(phase,(1-r*r)**.5)],axis=1)
            b=query(occ,pos,ray)
            dist=np.where(b['primID']>=0,b['tfar'],1e5)
            near+=(.34*np.exp(-dist/13.)+.66*np.exp(-dist/86.))/32.
        ao[y0:y0+128]=near.reshape(128,w)
        if y0%512==0:print(y0,'of',h,round(time.monotonic()-t0,1),'s',flush=True)
    sha=.48*blur(light,1.28)+.39*blur(light,4.2)+.13*blur(light,9.)
    oc=.63*blur(ao,.72)+.37*blur(ao,2.)
    xx=np.arange(w,dtype='f')[None,:]/w*2400-1200;yy=np.arange(h,dtype='f')[:,None]/h*4000-2000
    edge=np.minimum(1179-abs(xx),1979-abs(yy)).clip(0)
    visible=(1.-.686*sha)*(1.-.925*oc)*(1.-.59*np.exp(-edge/39.))
    def noise(div):
        return cv2.resize(rng.standard_normal((div*5,div*3)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
    patina=noise(14)*.059+noise(91)*.044+noise(251)*.042+noise(6)*.043
    wear=.21+patina
    for x,y in [(-499,y) for y in presses]+[(-155,-458),(-137,504),(596,-389),(618,95),(616,514),(686,-1035)]:
        wear+=rng.uniform(.23,.39)*np.exp(-np.square((xx-x)/65)-np.square((yy-y)/75))
    for x in [168,255,342,415,-306]:
        wear+=.173*np.exp(-np.square((xx-x+11*np.cos(.006*yy+x)) /16))
    # Trowel tone, equipment shadows and the subtle edge of each separate floor pour.
    seams=np.minimum(abs((xx+42)%480-240),abs((yy+62)%500-250))
    visible*=1.-.29*np.exp(-seams/.93)
    patches=rng.uniform(-.031,.028,(11,7)).astype('f')
    tone=.497+noise(3)*.095+noise(16)*.077+noise(84)*.043+patches[((yy+2312)/500).astype('i'),((xx+1482)/480).astype('i')]
    rgb=np.stack((tone,wear,visible),-1)
    encoded=(cv2.resize(rgb,(2048,4096),interpolation=cv2.INTER_LINEAR).clip(0,1)*255).astype('uint8')
    dest=out/'T_FlowGroundC.png'
    if steel:
        stock=art/'Stock'
        dest=stock/(read(stock/'sets.json')['ground']+'.png')
    assert cv2.imwrite(str(dest),encoded)
    print('visibility',visible.mean(),visible.min(),visible.max(),round(time.monotonic()-t0,1),'s')
if __name__=='__main__':generate()

