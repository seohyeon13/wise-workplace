"""Orthographic belt icons rendered from the actual in-game tool meshes."""
from field_items import *
from PIL import Image
import cv2
def picture(parts,scale=384):
    pos=[];rgb=[];depth=[]
    eye=np.array([.612,1.,.476])
    eye/=np.linalg.norm(eye)
    ux=np.cross(eye,[0,0,1]);ux/=np.linalg.norm(ux)
    uy=np.cross(eye,ux)
    mat=np.array([ux,uy,eye]).T
    for p,q,c,*_ in parts:
        # Winding may differ on the two sides of fabric and coloured plaques.
        t=p[q]
        n=np.cross(t[:,1]-t[:,0],t[:,3]-t[:,0])
        n/=np.maximum(1.e-8,np.linalg.norm(n,axis=1)[:,None])
        n[(n@eye)<0]*=-1.
        lum=(.38+.82*(n@np.array([-.362,.473,.783])).clip(0.,1.)+
             .31*(n@np.array([.71,.55,.45])).clip(0.,1.)**9)
        tint=np.clip(c[q[:,0],:3],.012,1.)*lum[:,None]
        tint[np.isin(c[q[:,0],4].astype(int),[4,6,8,9,11,14])]=[.17,.28,.39]
        pos.extend((t@mat)[:,:,:2]);depth.extend((t@eye).mean(axis=1))
        rgb.extend((tint.clip(0,1)**.467*255.).astype(int).tolist())
    p=np.asarray(pos)
    lo=p.min(axis=(0,1));hi=p.max(axis=(0,1))
    pts=np.rint((p-(lo+hi)/2)*(.906*scale/max(hi-lo))+scale*.5).astype('i')
    buf=np.zeros((scale,scale,4),'uint8')
    for j in np.argsort(depth):
        cv2.fillConvexPoly(buf,pts[j],(*rgb[j],255))
    return Image.fromarray(buf).resize((128,128),Image.Resampling.LANCZOS)
def icons():
    import io
    world.signs=Signs()
    world.condition=family(0)
    img=Image.new('RGBA',(128*7,128*6))
    for i,k in enumerate(SPEC):
        g.parts=[];build(k)
        pic=picture(g.parts)
        img.paste(pic,(128*(i%7),128*(i//7)))
    img.save(OUTPUT/'HandTools.png',compress_level=7)
    print(len(SPEC),'tool icons')
if __name__=='__main__':icons()
