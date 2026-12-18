"""Texture sources for the grounds: daylight dome, asphalt grain, leaves and plantings."""
from campus_mesh import *
import cv2
from PIL import Image,ImageDraw
cv2.setNumThreads(3)
def rgb(file,arr):
    cv2.imwrite(str(file),cv2.cvtColor(np.clip(arr,0,255).astype('uint8'),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,2])
    print(file.name,arr.shape,flush=True)
def field(seed,w,h,frequency,wrap=True):
    rng=np.random.default_rng(seed)
    a,b=frequency if isinstance(frequency,tuple) else (frequency,frequency)
    grid=rng.standard_normal((b,a),dtype=np.float32)
    if not wrap:return cv2.resize(grid,(w,h),interpolation=cv2.INTER_CUBIC)
    xx=np.repeat(np.arange(w,dtype='f')[None,:]*(a/w),h,axis=0)
    yy=np.repeat(np.arange(h,dtype='f')[:,None]*(b/h),w,axis=1)
    return cv2.remap(grid,xx,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
def road(dest):
    n=1024
    rng=np.random.default_rng(738)
    dust=field(71,n,n,7)*6+field(225,n,n,27)*4+field(44,n,n,65)*5
    grains=field(52,n,n,290)*17+field(58,n,n,580)*18+rng.standard_normal((n,n))*14
    bits=field(61,n,n,499)
    aggregate=np.where(bits>1.39,35.,np.where(bits<-1.44,-29.,0.))
    cracks=np.zeros((n,n),'uint8')
    for j in range(13):
        x,y=rng.uniform(32,n-34,2);a=rng.uniform(0,2*pi)
        for k in range(int(rng.integers(12,56))):
            x1=x+math.cos(a)*rng.uniform(2.,8.);y1=y+math.sin(a)*rng.uniform(2.,8.)
            if min(x1,y1,n-x1,n-y1)<14:break
            cv2.line(cracks,(int(x),int(y)),(int(x1),int(y1)),int(rng.integers(67,150)),1,cv2.LINE_AA)
            x,y=x1,y1;a+=rng.normal(0,.38)
    fine=128.+grains+aggregate
    veining=128.+dust*1.1+grains*.72-.19*cracks
    rough=129.+field(95,n,n,(42,14))*15+field(941,n,n,5)*16.+grains*.4
    rgb(dest,np.stack([fine,veining,rough],-1))
def sky(dest):
    # Sampled with the view direction. The sun and the directional light agree.
    W,H=4096,1024
    s=np.linspace(0,1,W,endpoint=False,dtype='f')[None,:]
    t=np.linspace(1,0,H,dtype='f')[:,None]
    elev=np.clip(t*1.74533-.174533,-.18,1.5707964)
    az=(s-.5)*2*np.pi
    z=np.sin(elev)
    facing=(.54*np.cos(az)+.406*np.sin(az))*np.cos(elev)+.7379*z
    facing=np.clip(facing,-1.,1.)
    v=np.power(z.clip(0.,1.),.53)
    zenith=np.array([61,129,188],'f')
    air=np.array([216,229,229],'f')
    shade=air+(zenith-air)*v[:,:,None]
    shade=shade+(np.maximum(0.,facing)**5)[:,:,None]*np.array([47.,31.,12.],'f')
    # Two families of clouds with high-frequency broken edges and a few long streaks.
    a=np.zeros_like(facing)
    for i,x in enumerate([10,20,42,84,170,320,640,1280]):
        a+=field(420+i,W,H,(x,max(4,x//3)))*(.565**i)
    b=field(816,W,H,(21,48))*.39+field(52,W,H,(38,152))*.26+field(87,W,H,(78,430))*.08
    coverage=(a*.86+b*.35-.43)
    mask=(coverage*1.71).clip(0.,1.)
    mask*=mask*(3.-2.*mask)
    angle=(z*8.).clip(0.,1.)*(1.-np.maximum(0.,(z-.64)*2.78))
    mask*=angle
    soft=np.clip(.39+.55*(a-np.roll(a,18,axis=0))+.5*b,.0,1.)
    clouds=np.stack([206.+47*soft,215.+39*soft,220.+32*soft],-1)
    haze=(np.maximum(0,b-.094)*.16*angle).clip(0,.37)
    shade=shade*(1-haze[:,:,None])+np.array([235,242,249],'f')*haze[:,:,None]
    img=shade*(1.-mask[:,:,None])+clouds*mask[:,:,None]+(np.maximum(0.,facing)**94)[:,:,None]*98.
    rgb(dest,img)
def leaf_atlas(dest):
    size=512
    atlas=Image.new('RGBA',(4*size,4*size))
    for k in range(16):
        rng=np.random.default_rng(508+k)
        group=k//4
        cell=Image.new('RGBA',(size,size))
        d=ImageDraw.Draw(cell)
        tree=[(81,123,52),(111,139,47),(47,93,62),(100,145,52)][group]
        def pt(p,a,r):return (p[0]+r*math.cos(a),p[1]-r*math.sin(a))
        def col(v,w=0.):
            return tuple(int(np.clip(s*v+w,7,240)) for s in tree)+(255,)
        def blade(p,ang,L):
            q=pt(p,ang,L)
            w=L*(.104 if group>=2 else rng.uniform(.165,.27))
            shade=rng.uniform(.7,1.31)
            if min(q[0],q[1],size-q[0],size-q[1])<18:return
            right=ang+.5*pi
            c1=pt(p,ang,L*.31);c2=pt(p,ang,L*.64)
            m=pt(p,ang,L*.45)
            d.polygon([p,pt(c1,right,w*.82),pt(c2,right,w*.9),q,pt(c2,right,-w),pt(c1,right,-w*.8)],fill=col(shade))
            d.polygon([p,pt(c1,right,w*.82),pt(c2,right,w*.9),q,m],fill=col(shade*1.18,2.))
            d.line([p,q],fill=col(shade*1.34),width=1)
        def spray(p,angle,L,rank,th):
            for j in range(6):
                t=j/6
                q=pt(p,angle,L/6)
                if min(q[0],q[1],size-q[0],size-q[1])<20:return
                d.line([p,q],fill=(69,65,34,255),width=max(1,int(th*(1.-.71*t))))
                if rank and j>0:
                    for s in (-1,1):
                        if rank==1 and rng.uniform()<.15:continue
                        spray(q,angle+s*rng.uniform(.49,1.17),(.33 if rank==2 else .4)*L*rng.uniform(.65,1.32)*(1.-.31*t),rank-1,th*.52)
                else:
                    for sign in (-1,1):blade(p,angle+sign*rng.uniform(.16,.92),rng.uniform(19,53) if group<2 else rng.uniform(19,38))
                    if j==5:blade(q,angle,rng.uniform(17,42))
                p=q;angle+=rng.uniform(-.17,.17)
        if group<3:
            spray((256,489),rng.uniform(1.44,1.7),412.,2,9.)
            for s in (-1,1):
                spray((256,475),1.57+s*.73,237.,1,5.)
        else:
            for i in range(97):
                p=(rng.uniform(66,446),rng.uniform(402,494))
                a=rng.uniform(1.12,2.08)
                r=rng.uniform(57,395)*(1-abs(p[0]-255)/330)
                q=pt(p,a,r)
                if 9.<q[0]<502.:
                    d.polygon([p,(p[0]+rng.uniform(4,14),p[1]),pt(p,a-.11,r*.56),q,pt(p,a+.025,r*.48)],fill=col(rng.uniform(.45,1.34)))
        pix=np.asarray(cell).copy()
        # Edge colours survive mip generation even where the alpha test cuts away.
        tex=pix[:,:,:3].copy();a=pix[:,:,3]
        for _ in range(7):
            out=cv2.dilate(tex,np.ones((3,3),'uint8'))
            tex=np.where((tex.max(2)==0)[:,:,None],out,tex)
        pix[:,:,:3]=np.where((tex.max(2)==0)[:,:,None],np.array(tree),tex)
        atlas.paste(Image.fromarray(pix),((k%4)*size,(k//4)*size))
    atlas.save(dest)
    print('Canopy atlas',dest.name,flush=True)
if __name__=='__main__':
    rev=sys.argv[1] if len(sys.argv)>1 else 'Y01'
    for key,proc in [('Sky',sky),('Grain',road),('Leaf',leaf_atlas)]:
        if len(sys.argv)<3 or key in sys.argv[2:]:proc(ART/('T_Yard'+key+rev+'.png'))
