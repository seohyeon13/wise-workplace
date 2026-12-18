"""Bake small leafy and needle-bearing shoots for the field tree meshes.
Inputs remain unmodified, 2K CC0 diffuse, cutout and tangent normal maps.
The origin of each shoot is the lower centre of the tile; borders
use nearest visible texel extension for mip and anisotropic filtering.
"""
from pathlib import Path
import numpy as np, cv2, math, random, json
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'SourceArt/Field/Grove'
SRC=BASE/'Sources'
DATA=BASE/'Maps'
DATA.mkdir(exist_ok=True,parents=True)
def sprites(name):
    px=lambda tag,ext:np.asarray(Image.open(SRC/(name+'_'+tag+'_2k.'+ext)))
    diff=px('diff','jpg');normal=px('nor_dx','jpg')
    mat=px('alpha','png')
    if mat.ndim>2:mat=mat[:,:,0]
    a=(mat.astype('f')/float(mat.max()))
    n,clusters,box,cents=cv2.connectedComponentsWithStats(np.uint8(a>=.52))
    out=[]
    if name=='tree_small_02_leaves':
        # Centre, stem end and size in the source. These leaves have
        # overlapping strip UVs in the original unbaked twig texture.
        for i,(start,end,width) in enumerate([
            ((170,101),(118,100),28),((161,161),(120,144),25),
            ((321,106),(267,84),30),((324,166),(275,145),29),
            ((332,78),(352,23),29),((341,135),(390,84),41),
            ((345,199),(404,180),32),((325,277),(279,269),24),
            ((197,274),(127,282),38),((187,220),(119,218),34),
            ((192,388),(130,380),34),((201,442),(140,450),37)]):
            st=np.float32(start)*2048/480.;en=np.float32(end)*2048/480.
            d=st-en
            norm=np.array([-d[1],d[0]],'f')/np.linalg.norm(d)
            m=np.stack([(st+en)*.5+norm*width*2.14,st,en])
            A=cv2.getAffineTransform(np.float32(m),np.float32([[219.,164.],[110.,327.],[110.,0.]]))
            samp=lambda im:cv2.warpAffine(im,A,(220,328))
            v,u=np.mgrid[0:328,0:220]
            w=np.clip(v/326.,0.,1.)
            outline=np.sin(w*np.pi)**.749*103.*(1.+.025*np.cos(w*74+i*4.))*(1.-.236*(w-.5))
            mask=np.float32(np.clip(outline-abs(u-109.),0.,1.))
            mask*=cv2.warpAffine(a,A,(220,328))
            nmap=norm2(samp(normal))
            sx=np.dot(nmap[:,:,:2],norm)
            sy=np.dot(nmap[:,:,:2],d/np.linalg.norm(d))
            out.append((samp(diff),mask,np.stack([sx,sy],axis=-1)))
        return out
    take=[1,2,3,4,5,7,8] if name.startswith('island') else [2,3,7,14,15]
    for k in take:
        x,y,w,h,area=box[k];r=np.s_[y:y+h,x:x+w]
        mask=a[r]*(clusters[r]==k)
        if name.startswith('fir'):mask=cv2.dilate(mask,np.ones((2,2),'u1'))
        out.append((diff[r],mask,norm2(normal[r])))
    return out
def norm2(pic):
    return np.float32(pic[:,:,:2])/127.5-1.
def grown_tile(index,leaves):
    rand=random.Random(1711+index*271)
    u=rand.uniform
    size=512
    paper=np.zeros((size,size,6),'f')
    def drawstem(a,b,w):
        pt=lambda p:tuple(map(round,p))
        # Draw into a temporary local map; cv2.line supports 4 channels.
        mask=np.zeros((size,size),'u1')
        cv2.line(mask,pt(a),pt(b),255,max(1,round(w)),cv2.LINE_AA)
        ok=mask>=95
        paper[ok]=[75.,68.,38.,1.,.12,.02]
    def snap(source,stem,tip,width,tone):
        diff,alpha,norm=source
        h,w=alpha.shape
        a=np.float32(stem);b=np.float32(tip)
        v=a-b;v/=max(1.,np.linalg.norm(v))
        axis=np.array([v[1],-v[0]],'f')
        corners=np.stack([a-axis*.5*width,a+axis*.5*width,b-axis*.5*width,b+axis*.5*width])
        x0,y0=np.maximum([5,5],np.floor(corners.min(0)-2.).astype(int))
        x1,y1=np.minimum([506,506],np.ceil(corners.max(0)+2.).astype(int))
        if x1<=x0 or y1<=y0:return
        A=cv2.getAffineTransform(np.float32([[.5*w,h-1],[w-1,h-1],[.5*w,0.]]),
                    np.float32([a,a+axis*.5*width,b])-[np.float32([x0,y0])])
        def sample(im):return cv2.warpAffine(im,A,(int(x1-x0),int(y1-y0)))
        col=sample(diff).astype('f')*np.asarray(tone,'f')
        mat=sample(alpha)
        nmap=sample(norm)
        grad=nmap[:,:,0:1]*axis+nmap[:,:,1:2]*v
        panel=paper[y0:y1,x0:x1]
        ok=mat>.425
        panel[ok,:3]=col[ok]
        panel[ok,3]=mat[ok]
        panel[ok,4:]=np.clip(grad[ok]+axis*u(-.206,.206)+v*u(-.17,.18),-.78,.78)
    if index>=16:
        # Project several shoots into a single cluster at lower detail.
        # The lower cards carry the same foliage within their outline,
        # including gaps where light should still reach the ground.
        deck=leaves[-1]
        fir=index>=28
        sample=deck[12:16] if fir else deck[:9]
        dense=index>=24
        root=np.array([256.,508.])
        top=np.array([256.+u(-59,59),u(96,150)])
        drawstem(root,top,8.2)
        for level in range(5 if dense else 3):
            centre=root+(top-root)*(.13+.73*level/(4 if dense else 2))
            for side in (-1.,1.):
                l=u(115.,205.)-level*12.
                branch=centre+np.array([side*l*.53,u(-111.,-29.)])
                drawstem(centre,branch,u(2.,5.))
                for j in range(3 if dense else 2):
                    base=centre+(branch-centre)*u(.14,.91)
                    tip=base+np.array([side*u(23.,136.),u(-193.,36. if not fir else -14.)])
                    tip=np.clip(tip,58.,454.)
                    dz=tip-base
                    dist=np.linalg.norm(dz)
                    if dist<41.:continue
                    snap(rand.choice(sample),base,tip,u(.84,1.24)*dist,np.ones(3)*np.float32(u(.62,1.08)))
        for k in range(5):
            tip=top+np.array([u(-137.,137.),u(-153.,-6.)])
            snap(rand.choice(sample),top+[0,52],np.clip(tip,22.,467.),u(112,204),np.ones(3)*u(.81,1.14))
    elif index>=12:
        t=leaves[2]
        lean=u(-62.,62.)
        drawstem((255,510),(255+lean,90),6.)
        for i in range(5):
            h=428.-i*65.
            x=255.+lean*(501.-h)/420.
            for s in (-1.,1.):
                y=h+u(-13,13)
                tip=x+(201.-i*19.)*s+u(-22,22)
                b=rand.choice([t[0],t[3],t[4]])
                snap(b,(x,y),(tip,y-u(76,153)),u(134.,223.),[.83,u(.87,1.13),1.04])
        snap(t[3],(255+lean*.7,225),(243+lean,8),241.,[.894,1.17,.941])
    elif index>=9:
        deck=leaves[0] if index<11 else leaves[1]
        snap(deck[(index+2)%len(deck)],(255,504),(248,9),[324.,283.,311.][index-9],[.947,1.105,1.012])
    else:
        deck=leaves[1] if index in [0,2,3,6] else leaves[0]
        lean=u(-74.,74.)
        root=np.array([256.,509.]);end=np.array([256.+lean,93.])
        drawstem(root,end,7.)
        leavesToDraw=[]
        for i in range(3):
            for direction in [-1.,1.]:
                start=root+(end-root)*(.12+i*.228+u(-.058,.058))
                q=np.array([256.+direction*(157.-16.*i)+u(-23.,23.),start[1]-u(82.,151.)])
                drawstem(start,q,3.9-i*.52)
                for j in range(5 if index<6 else 4):
                    anchor=start+(q-start)*(j/5.+.18)
                    sign=direction if j%2 else -direction
                    ht=u(71.,111.)
                    aim=anchor+np.array([sign*ht*u(.24,.92)+direction*29.,-ht*u(.37,1.05)])
                    aim=np.maximum([14.,14.],np.minimum(aim,[496.,496.]))
                    leavesToDraw.append((anchor,aim))
        leavesToDraw.append((end+[0.,37.],end+[u(-31,31),-78.]))
        random.Random(91+index).shuffle(leavesToDraw)
        for k,(anchor,aim) in enumerate(leavesToDraw):
            d=aim-anchor;length=max(13.,np.linalg.norm(d))
            width=min(83.,u(.47,.75)*length)
            q=u(.704,1.02)+.121*k/len(leavesToDraw)
            val=rand.choice(deck)
            if deck is leaves[0]:
                tone=np.array([.835,1.063,1.06])*q
            else:tone=np.array([1.18,1.18,.943])*q
            drawstem(anchor,anchor+d*.17,3.1)
            snap(val,anchor+d*.088,aim,width,tone)
    mask=paper[:,:,3]>.44
    assert mask.sum()>8100,(index,mask.sum())
    _,labels=cv2.distanceTransformWithLabels(np.uint8(~mask),cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL)
    buf=paper[mask][labels-1]
    mag=np.sqrt(np.maximum(.03,1.-(buf[:,:,4:6]**2).sum(2)))
    color=np.clip(buf[:,:,:3],0.,255.).astype('u1')
    rgba=np.dstack([color,np.uint8(paper[:,:,3]*255.)])
    normal=np.uint8(np.clip(np.dstack([buf[:,:,4:6],mag])*127.5+127.5,0,255))
    return rgba,normal,mask.mean()
def bake():
    leaves=[sprites(k) for k in ['island_tree_01_leaves','tree_small_02_leaves','fir_tree_01_twig']]
    maps=[np.zeros((2048,4096,c),'u1') for c in [4,3]]
    shoots=[]
    dens=[]
    for j in range(32):
        color,normal,cov=grown_tile(j,leaves+[shoots])
        if j<16:shoots.append((color[:,:,:3],np.float32(color[:,:,3])/255.,norm2(normal)))
        dens.append(round(float(cov),2))
        x=((j%4)+(j//16)*4)*512;y=(j%16)//4*512
        for im,pic in zip(maps,(color,normal)):im[y:y+512,x:x+512]=pic
    Image.fromarray(maps[0]).save(DATA/'T_Branch_Sprays.png',compress_level=3)
    Image.fromarray(maps[1]).save(DATA/'T_Branch_Normal.png',compress_level=3)
    for suffix,prefix in [('Diffuse','T_Bark_Sapwood'),('nor_dx','T_Bark_Normal')]:
        sample=[]
        for tree in ('bark_brown_02','bark_willow_02'):
            p=next(f for f in SRC.glob(tree+'*'+suffix+'*') if f.is_file())
            pix=np.array(Image.open(p).convert('RGB'))
            assert pix.shape==(2048,2048,3),p
            sample.append(pix)
        Image.fromarray(np.concatenate(sample,axis=1)).save(DATA/(prefix+'.png'),compress_level=2)
    print('Branch cutouts',dens)
if __name__=='__main__':bake()
