"""Visibility, exposed lips, short-range occlusion and lubricant residue for UV4.
All ray queries happen offline against the same triangles used in the level.
"""
from flow_layout import *
from bake_cast import geom,query,unit
import numpy as np,cv2,time
def bake():
    start=time.monotonic()
    d=np.load(cache/'islands.npz')
    v=d['v'];uv=d['uv'];step=d['step']
    width=int(d['width'])
    world=geom(np.load(cache/'world.npy'))
    plane=geom(np.dstack([uv,np.zeros(uv.shape[:2],'f')]))
    nrm=unit(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]))
    rng=np.random.default_rng(427106)
    mask=np.zeros((width,width,3),'f')
    covered=np.zeros((width,width),'uint8')
    rays=36
    for y0 in range(0,width,48):
        j,i=np.mgrid[y0:min(y0+48,width),:width].astype('i').reshape(2,-1)
        o=np.column_stack(((i+.5)/width,(j+.5)/width,np.ones_like(i))).astype('f')
        q=query(plane,o,np.broadcast_to(np.array([0,0,-1],'f'),o.shape))
        keep=q['primID']>=0
        fi=q['primID'][keep];i=i[keep];j=j[keep]
        if not len(fi):continue
        n=nrm[fi];a,b,c=v[fi].transpose(1,0,2)
        p=a+(b-a)*q['u'][keep,None]+(c-a)*q['v'][keep,None]
        axis=np.zeros_like(n);axis[:,2]=1;axis[abs(n[:,2])>.895]=[0,1,0]
        h=unit(np.cross(axis,n));w=np.cross(n,h)
        phase=rng.random((len(p),1),dtype='f')*6.28318
        src=p+n*.064;px=step[fi,None]
        light=0.;wsum=0.;seam=0.;lip=0.;hitfloor=p[:,2]<.08
        for k in range(rays):
            theta=phase+k*2.399963
            r=((k+.5)/rays)**.5
            tang=h*np.cos(theta)+w*np.sin(theta)
            ray=tang*r+n*((1.-r*r)**.5)
            res=query(world,src,ray)
            far=np.where(res['primID']>=0,res['tfar'],9.e3)
            floor=np.where(ray[:,2]<-.001,-src[:,2]/np.minimum(-.001,ray[:,2]),1.e4)
            far=np.maximum(0,np.minimum(floor,far))
            weight=.493+1.42*np.maximum(0.,ray[:,2]-.232*ray[:,0]+.121*ray[:,1])
            light+=weight*(.68*np.exp(-far/62.)+.32*np.exp(-far/14.))
            seam+=np.exp(-far/3.17)
            wsum+=weight
            if k<9:
                # Offset a few millimetres over the adjacent surface and look back down.
                out=src+.53*n+tang*(.74+.269*k)*px
                other=query(world,out,-n)
                lip+=np.where((other['primID']<0)|(other['tfar']>1.12),1.,0.)
        oc=(1.-light/np.maximum(1.,wsum)).clip(.042,1.)
        oc[hitfloor]=.043
        edge=(lip/4.05).clip(0,1)
        x,y,z=p.T
        base=np.exp(-np.maximum(0,z)/30.)
        handle=np.exp(-((z-86)/17.)**2)
        throat=np.exp(-((z-117)/34.)**2)*np.exp(-((x+63)/97.)**2)
        streak=.5+.5*np.cos(.25*x+.714*y+.021*z+.51*np.sin(.212*y+.234*x))
        stain=(.27*base+.115*handle+.21*throat+.64*seam/rays+.117*streak*(.22+base+handle)).clip(0,1)
        mask[j,i]=np.stack((oc,edge,stain),1)
        covered[j,i]=1
        if not y0%384:print(y0,'of',width,round(time.monotonic()-start,1),'s',flush=True)
    # Feather noise without drawing values across UV gutters, then bleed under minification.
    weight=cv2.GaussianBlur(covered.astype('f'),(5,5),.59)
    for idx in range(3):
        buf=mask[:,:,idx]
        blur=cv2.GaussianBlur(buf,(5,5),.59)
        buf[:]=np.where(covered,blur/np.maximum(.00001,weight),0)
    print('coverage',covered.sum(),np.round(mask[covered>0].mean(0),4),flush=True)
    for _ in range(6):
        ex=cv2.dilate(mask,np.ones((3,3),'uint8'))
        mask[covered==0]=ex[covered==0]
        covered=cv2.dilate(covered,np.ones((3,3),'uint8'))
    mask[covered==0]=[.81,.02,.08]
    path=out_dir/'T_ServiceWearC.png'
    assert cv2.imwrite(str(path),np.uint8(mask[:,:,::-1].clip(0,1)*255+.5))
    print(path,round(time.monotonic()-start,1),'s',flush=True)
out_dir=out
if __name__=='__main__':bake()
