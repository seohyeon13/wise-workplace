"""Build surface-space sky visibility, edge exposure and oil/oxide masks, offline."""
from pathlib import Path
import numpy as np,sys,cv2
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Saved/BakeLib'))
from embreex import rtcore_scene,mesh_construction
cv2.setNumThreads(3)
folder=root/'SourceArt/Press/Patina'
def geom(t):
    acc=rtcore_scene.EmbreeScene()
    mesh_construction.TriangleMesh(acc,np.ascontiguousarray(t,dtype='f'))
    return acc
def query(acc,o,d):
    return acc.run(np.ascontiguousarray(o,'f'),np.ascontiguousarray(d,'f'),output=1)
def unit(v):return v/np.maximum(.0000001,np.linalg.norm(v,axis=1)[:,None])
def bake(name):
    t=np.load(folder/(name+'.npy'))
    uv=np.load(folder/(name+'_uv.npy'))
    uv[:,:,1]=1.-uv[:,:,1]
    tex=geom(np.dstack([uv,np.zeros(uv.shape[:2],dtype='f')]))
    model=geom(t)
    normal=unit(np.cross(t[:,2]-t[:,0],t[:,1]-t[:,0]))
    N=2048
    masks=np.zeros((N,N,3),'f')
    covered=np.zeros((N,N),'uint8')
    rng=np.random.default_rng(677)
    for y0 in range(0,N,80):
        j,i=np.mgrid[y0:min(y0+80,N),:N].reshape(2,-1)
        ray=np.column_stack(((i+.5)/N,(j+.5)/N,np.ones_like(j))).astype('f')
        dirs=np.zeros_like(ray);dirs[:,2]=-1
        result=query(tex,ray,dirs)
        valid=result['primID']>=0
        fi=result['primID'][valid]
        i,j=i[valid],j[valid]
        if not len(fi):continue
        a,b,c=t[fi].transpose(1,0,2)
        n=normal[fi]
        p=a+(b-a)*result['u'][valid,None]+(c-a)*result['v'][valid,None]
        axis=np.zeros_like(n);axis[:,2]=1;axis[np.abs(n[:,2])>.9]=[1,0,0]
        h=unit(np.cross(axis,n));v=np.cross(n,h)
        phase=rng.random((len(p),1),dtype='f')*6.283
        start=p+.055*n
        lum=0.;near=0.;weight=0.;edge=0.
        for k in range(32):
            r=((k+.5)/32)**.5; angle=phase+k*2.399963
            u=h*np.cos(angle)+v*np.sin(angle)
            d=u*r+n*(1-r*r)**.5
            q=query(model,start,d)
            dist=np.where(q['primID']<0,1e4,q['tfar'])
            ground=np.where(d[:,2]<-.001,-p[:,2]/np.minimum(d[:,2],-.001),1e4)
            dist=np.minimum(ground,dist)
            energy=(.48+1.4*np.maximum(0,d[:,2]+.32*d[:,1]-.15*d[:,0]))
            lum+=energy*np.exp(-np.maximum(dist,0)/49)
            weight+=energy
            near+=np.exp(-np.maximum(dist,0)/2.8)
            if k<7:
                hit=query(model,start+.53*n+u*(.51+.19*k),-n)
                edge+=np.where((hit['primID']<0)|(hit['tfar']>1.09),1.,0.)
        oc=(1-lum/weight).clip(.03,1)
        edge=(edge/3.5).clip(0,1)
        # Heavy oxidation around foot plates. Tooling and the control shelf collect oil.
        x,y,z=p.T
        foot=np.exp(-abs(z)/29)
        waist=np.exp(-np.square((z-83)/16))
        grease=np.exp(-np.square((z-113)/32))*np.clip((38-np.abs(x))/17,0,1)
        rain=.5+.5*np.sin(x*1.4+y*2.24+np.sin(x*3+y)*.6+z*.022)
        dirt=(.28*foot+.19*waist+.265*grease+.49*near/32+.1*rain*(.2+waist+foot)).clip(.0,1)
        masks[j,i]=np.stack((oc,edge,dirt),axis=1)
        covered[j,i]=1
        if y0%400==0:print(name,y0,flush=True)
    # Feather subtexel visibility noise, then extend each island to protect mip edges.
    for k in range(3):
        a=masks[:,:,k]
        blur=cv2.GaussianBlur(a,(5,5),.74)
        norm=cv2.GaussianBlur(covered.astype('f'),(5,5),.74)
        a[:]=np.where(covered,blur/np.maximum(.00001,norm),0)
    for _ in range(6):
        ext=cv2.dilate(masks,np.ones((3,3),'uint8'))
        masks=np.where(covered[:,:,None]>0,masks,ext)
        covered=cv2.dilate(covered,np.ones((3,3),'uint8'))
    masks[covered==0]=[.87,.06,.09]
    cv2.imwrite(str(folder/('T_'+name[3:]+'_AO.png')),np.round(masks[:,:,::-1]*255).clip(0,255).astype('uint8'))
if __name__=='__main__':
    for name in ['SM_Cast02','SM_Cast01']:bake(name)

