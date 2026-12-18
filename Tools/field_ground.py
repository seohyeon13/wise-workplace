"""Project the actual feet and aprons of static equipment onto the ground.
The three near-floor strata have different penumbras. All vehicles, hinged
objects, safety items, actors and event-only surfaces keep dynamic shadows.
"""
from pathlib import Path
import numpy as np
import cv2,struct,json,sys

def contact(data,root):
    name=data['name']
    xy=np.float64(data['extent']).reshape(2,2)
    span=xy[1]-xy[0]
    density=min(1/7.,5120/max(span))
    w,h=np.ceil(span*density/32).astype(int)*32
    resolution=np.float32([w,h])/span
    cv2.setNumThreads(2)
    near=np.zeros((h,w),'u1')
    low=np.zeros_like(near)
    mid=np.zeros_like(near)
    total=0
    def stamp(mask,points):
        if not points.size:return
        for poly in points:
            cv2.fillConvexPoly(mask,poly,255,lineType=cv2.LINE_8,shift=4)
    with (root/(name+'.sfmesh')).open('rb') as f:
        assert f.read(4)==b'SFM4'
        for obj in data['meshes']:
            if not obj['shadow'] or obj['state'][0] or obj['motion']:continue
            if obj['center'][2]-obj['extent'][2]>212 or obj['center'][2]+obj['extent'][2]<3:continue
            f.seek(obj['offset'])
            for idx in range(struct.unpack('<i',f.read(4))[0]):
                slot,n=struct.unpack('<ii',f.read(8))
                if slot!=0:
                    f.seek(n*36,1)
                    continue
                p=np.frombuffer(f.read(n*36),dtype='<f4').reshape(-1,4,9)[:,:,:3]+np.float32(obj['at'])
                z=p[:,:,2]
                start,end=z.min(1),z.max(1)
                rows=(start<212)&(end>3.)&(end>-4.)&((end>11.)|((end-start)>1.3))
                # No giant shadow patches from ground paint or terrain.
                rows&=((np.ptp(p[:,:,0],axis=1)*np.ptp(p[:,:,1],axis=1)<7.7e6)|((end-start)>64.))
                if not rows.any():continue
                start=start[rows];end=end[rows]
                faces=p[rows,:,:2]
                uv=np.ascontiguousarray(np.rint(((faces-xy[0])*resolution-.5)*16.).astype('i'))
                total+=len(uv)
                stamp(near,uv[start<21])
                stamp(low,uv[(start<94)&(end>16)])
                stamp(mid,uv[end>78])
    # Rasterize once, blur at two different world scales and retain a
    # separate contact term for small posts, legs and wall-foot junctions.
    def blur(a,cm):
        return cv2.GaussianBlur(a,(0,0),max(.5,cm*density))
    soft=cv2.resize(mid,(w//4,h//4),interpolation=cv2.INTER_AREA)
    soft=cv2.resize(blur(soft,22.),(w,h),interpolation=cv2.INTER_CUBIC)
    wide=cv2.resize(low,(w//2,h//2),interpolation=cv2.INTER_AREA)
    wide=cv2.resize(blur(wide,17.),(w,h),interpolation=cv2.INTER_CUBIC)
    area=cv2.addWeighted(wide,.22,soft,.135,0.)
    base=cv2.addWeighted(blur(near,7.6),.359,blur(near,20.),.254,0.)
    raster=cv2.addWeighted(base,-.93,area,-1.,255)
    np.maximum(31,raster,out=raster)
    dest=root/(name+'.ground')
    with dest.with_suffix('.ground.tmp').open('wb') as out:
        out.write(struct.pack('<ii',int(w),int(h)))
        out.write(raster.tobytes())
    dest.with_suffix('.ground.tmp').replace(dest)
    print('Floor contact',name,int(w),int(h),'surfaces',total,'min',int(raster.min()),'mean',round(float(raster.mean()),1),flush=True)

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]/'Content/FieldData'
    for key in sys.argv[1:] or ['Main','Port']:
        contact(json.loads((root/(key+'.json')).read_text('utf8')),root)
