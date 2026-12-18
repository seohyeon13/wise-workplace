"""Generate five stocked bays in local centimetres. Bake indirect visibility per surface vertex."""
import sys,math,json,random
from pathlib import Path
import numpy as np
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Saved/BakeLib'))
from embreex import rtcore_scene,mesh_construction
out=root/'SourceArt/Press/Stores'
rng=random.Random(4682)
sheet=Image.new('RGB',(2048,2048),'#aca794')
draw=ImageDraw.Draw(sheet)
@lru_cache(None)
def font(size):return ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf',size)
def typography():
    for i in range(32):
        x=(i%4)*512;y=(i//4)*256
        paper=['#e6e1d0','#e6ddbb','#edecdf','#ebe2c9'][i%4]
        ink='#222529'
        def rect(a,b,w,h,c):draw.rectangle((x+a,y+b,x+a+w-1,y+b+h-1),c)
        def text(a,b,s,pt,c=ink):draw.text((x+a,y+b),s,font=font(pt),anchor='lm',fill=c)
        rect(0,0,512,256,paper)
        if i<16:
            rect(14,14,484,53,['#1e434f','#353836','#7c422b','#24364b'][i%4])
            text(24,39,['출하검사','자재 관리','부품 식별표','공정 검사'][i%4],30,paper)
            text(354,40,'SF-0'+str(i+37),28,paper)
            text(23,96,'LOT  '+str(5022+i*53)+'–'+str(i+31),30)
            text(329,96,'QTY   '+str([50,120,80,90][i%4]),26)
            rect(14,119,484,3,ink)
            for k in range(52):rect(22+k*6,140,rng.choice([2,2,3,4,5]),63,ink)
            text(27,220,'2 5 6   1 0 4 4   '+str(i*375+11674),18)
            text(362,165,'검 수',30)
            text(363,207,'OK',31,'#9d3223')
        elif i<21:
            rect(4,4,504,248,'#1d3038')
            rect(10,10,492,236,'#d6b144')
            text(38,118,'A–0'+str(i-15),134)
        elif i<25:
            rect(6,6,500,244,'#243b45');rect(12,12,488,232,paper)
            text(23,59,['정밀부품','작업 대기','검사 완료','공정 자재'][i-21],49)
            text(25,126,'PARTS   /   '+str(1045+i*7),40)
            text(28,196,'PRESS     •    LINE  01',32)
        elif i<29:
            rect(0,0,512,256,['#dbaf38','#dbd7c5','#b0643b','#bebcaa'][i-25])
            text(34,112,'↑↑',119)
            text(254,88,'세워서',42);text(254,147,'보관',42)
            text(25,223,'HANDLE  WITH  CARE',26)
        else:
            rect(14,14,484,225,ink);rect(21,21,470,211,paper)
            text(42,68,'SF     COMPONENTS',35)
            text(37,157,'P-'+str(i+2)+' / '+str(120+i),71)
    sheet.save(out/'T_SupplyID.png')
typography()
# Unit categories in the second UV pair. Hue variation is carried in the fraction.
BLUE,ORANGE,IRON,BLACK,CREAM,RED,TEAL,GRAY,TAPE,WOOD,KRAFT,PRINT,FILM=range(13)
def begin():
    global sections,raw
    sections=[];raw=[]
def surface(mat,grid,tex=None,mix=.48):
    grid=np.asarray(grid,'f')
    nr,nc=grid.shape[:2]
    indices=np.arange(nr*nc).reshape(nr,nc)
    quads=np.stack((indices[:-1,:-1],indices[:-1,1:],indices[1:,1:],indices[1:,:-1]),axis=-1).reshape(-1,4)
    p=grid.reshape(-1,3)
    if tex is None:
        du=np.linalg.norm(grid[0,-1]-grid[0,0])
        dv=np.linalg.norm(grid[-1,0]-grid[0,0])
        v,u=np.mgrid[0:1:complex(nr),0:1:complex(nc)]
        if mat==WOOD and dv>du:u,v=v,u;du,dv=dv,du
        tex=np.stack([u*du/91.+rng.random(),v*dv/94.+rng.random()],axis=-1)
    sections.append((p,quads,np.asarray(tex,'f').reshape(-1,2),mat,mix))
def gridface(mat,p,u,v,step=28,mix=.48):
    nu=max(1,math.ceil(np.linalg.norm(u)/step));nv=max(1,math.ceil(np.linalg.norm(v)/step))
    t,s=np.mgrid[0:1:complex(nv+1),0:1:complex(nu+1)]
    surface(mat,np.asarray(p)+s[:,:,None]*np.asarray(u)+t[:,:,None]*np.asarray(v),mix=mix)
def box(mat,x,y,z,w,d,h,rad=0,mix=.48,step=120):
    mid=np.array([x,y,z]);dims=np.array([w,d,h])
    if min(dims)<=0:raise ValueError(dims)
    rd=min(rad,min(dims)*.4)
    for axis in range(3):
        i=(axis+1)%3;j=(axis+2)%3
        def vals(k):
            a=dims[k]*.5
            base=np.linspace(-a+rd,a-rd,max(2,int(1+math.ceil(2*a/step))))
            return np.r_[-a,base,a] if rd>0 else base
        u,v=np.meshgrid(vals(i),vals(j))
        for s in [1,-1]:
            q=np.empty((*u.shape,3));q[:,:,axis]=s*dims[axis]*.5
            q[:,:,i]=u*s;q[:,:,j]=v
            if rd:
                flat=np.clip(q,-dims*.5+rd,dims*.5-rd)
                off=q-flat
                q=flat+off*(rd/np.maximum(1e-6,np.linalg.norm(off,axis=2,keepdims=True)))
            surface(mat,q+mid,mix=mix)
def paper(x,y,z,w,h,idx):
    xx,yy=(idx%4)*512,(idx//4)*256
    u0,u1=(xx+5)/2048,(xx+507)/2048
    v0,v1=1-(yy+251)/2048,1-(yy+5)/2048
    p=[[[x-w*.5,y,z-h*.5],[x+w*.5,y,z-h*.5]],[[x-w*.5,y,z+h*.5],[x+w*.5,y,z+h*.5]]]
    surface(PRINT,p,[[[u0,v0],[u1,v0]],[[u0,v1],[u1,v1]]])
def rib(mat,a,b,r,n=8):
    a=np.array(a);b=np.array(b)
    axis=(b-a)/np.linalg.norm(b-a)
    i=np.cross(axis,[1,0,0] if abs(axis[2])>.8 else [0,0,1]);i=i/np.linalg.norm(i)
    j=np.cross(axis,i)
    off=np.array([(i*cos(t)+j*sin(t))*r for t in np.linspace(0,pi*2,n+1)])
    surface(mat,[a+off,b+off])
    for o,s in [(a,-1),(b,1)]:
        cap=off[::s]
        surface(mat,[o+cap,o+cap*.035])
def storage(k):
    # Fork pockets, end frames, diagonals, floor anchors and rail clamps.
    for x in (-135,135):
        for y in (-55,55):
            box(BLUE,x,y,235.66,7.25,8,471.32,.32,step=75)
            box(IRON,x,y,1,13,10,2)
            for z in range(31,468,11):
                if y>0:box(BLACK,x,59.12,z,1.88,.26,4.3)
            if y>0:
                box(ORANGE,x,61,19,15,4,38,.5)
                for n in [-1,1]:
                    box(ORANGE,x+6*n,53.5,16,2,13,32)
                    rib(IRON,(x+n*4,63,6),(x+n*4,64.4,6),1.21,6)
                for z in [22,28]:box(BLACK,x,63.2,z,13,.4,2.3)
        for i in range(5):
            a=(-1)**i
            rib(BLUE,(x,-53*a,18+89*i),(x,53*a,107+89*i),2.42,4)
        for z in (18,196,374,463):box(BLUE,x,0,z,4,108,4)
    for z in (150,300):
        for y in (-55,55):
            box(ORANGE,0,y,z,266,6,12,.39,step=64)
            for x in (-129,129):
                box(ORANGE,x,y,z,8,9,16)
                for dz in [-5,5]:rib(IRON,(x,59,z+dz),(x,61.3,z+dz),1.22,6)
        paper(-107,58.22,z,17,8.6,k+16)
        paper(103,58.22,z,16,8.5,k%4+21)
        for x in [-103,-39,39,103]:box(IRON,x,0,z+3,6,108,5.6)
def pallet(x,z):
    for y in (-46,0,46):
        box(WOOD,x,y,z+1.05,116,13,2.1,mix=rng.random(),step=28)
        for u in (-48,0,48):box(WOOD,x+u,y,z+5.45,15,12.8,6.7,mix=rng.random())
    for u in (-48,0,48):box(WOOD,x+u,0,z+9.6,15,106,1.65,mix=rng.random(),step=32)
    for i in range(8):
        y=-47.25+i*13.5
        box(WOOD,x,y,z+11.54,116,11.12,2.27,mix=rng.random(),step=26)
    for u in [-48,0,48]:
        for dx in [-4,4]:
            rib(IRON,(x+u+dx,52.3,z+6),(x+u+dx,52.85,z+6),.53)
def carton(x,y,z,w,d,h,printit,opened=False):
    shade=rng.uniform(.04,.95)
    if opened:
        for s in (-1,1):
            box(KRAFT,x+s*(w/2-.32),y,z+h/2,.64,d,h,mix=shade,step=15)
            box(KRAFT,x,y+s*(d/2-.34),z+h/2,w,.68,h,mix=shade,step=15)
            gridface(KRAFT,[x-w/2,y+s*d/2,z+h],[w,0,0],[0,s*5,8 if s==1 else 13],mix=shade)
            gridface(KRAFT,[x+w/2,y+s*d/2,z+h],[-w,0,0],[0,s*5,8 if s==1 else 13],mix=shade)
        box(BLACK,x,y,z+4,w-2,d-2,4)
    else:
        box(KRAFT,x,y,z+h*.5,w,d,h,.43,mix=shade,step=14)
        box(BLACK,x,y,z+h+.025,.29,d-.3,.055)
        if rng.random()<.84:
            box(TAPE,x,y,z+h+.086,4.9,d,.105,mix=shade)
            length=rng.uniform(4,10)
            box(TAPE,x,y+d/2+.046,z+h-length/2,4.9,.12,length,mix=shade)
        if rng.random()<.15:
            box(BLACK,x-w*.34,y,z+h+.11,1.05,d,.18)
            box(BLACK,x-w*.34,y+d*.5+.11,z+h*.5,1.05,.17,h)
    if printit:
        if rng.random()<.73:
            paper(x+rng.choice([-.24,.23])*w,y+d*.5+.22,z+h*.46,min(16,.39*w),min(8,.32*h),rng.choice([*range(16),25,26,27,28]))
        if w>50 and rng.random()<.47:paper(x+w*.31,y+d*.5+.23,z+h*.48,12,6,29+rng.randrange(3))
def crate(cx,cy,z,w,d,h,c):
    box(c,cx,cy,z+h*.5,w,d,h,.85,step=21)
    for dz in (2,h-5,h-2):
        box(c,cx,cy,z+dz,w+1.6,d+1.2,1.7)
    for dx in np.linspace(-.45*w,.45*w,7):
        box(c,cx+dx,cy+d/2+.36,z+h*.43,1.08,1.15,h-7)
    box(BLACK,cx,cy+d/2+.76,z+h-7,14,1,3.33)
    box(CREAM,cx-12,cy+d/2+1,z+h*.4,14,.55,8)
    paper(cx-12,cy+d/2+1.36,z+h*.4,13.58,7.5,rng.randrange(16))
def shipping_case(x,z):
    box(WOOD,x,0,z+33,104,94,66,.3,mix=.42,step=22)
    for i in range(8):box(WOOD,x,-43+i*12.25,z+67,107,11.95,2,mix=rng.random())
    for dx in (-48,48,0):
        box(WOOD,x+dx,48.4,z+33,8,3,65,mix=rng.random(),step=23)
        for dz in [8,58]:rib(IRON,(x+dx,49.9,z+dz),(x+dx,50.49,z+dz),.88,6)
    for dz in [4,60]:box(WOOD,x,51,z+dz,105,2,8,mix=.8)
    for dx in [-36,36]:
        box(BLACK,x+dx,52.16,z+34,2,.33,68)
        box(BLACK,x+dx,0,z+68.11,2,105,.31)
        box(IRON,x+dx,52.5,z+43,2.65,.55,6)
    paper(x+21,47.32,z+39,23,12,30)
    paper(x-20,47.32,z+25,20,11,26)
def wrap(cx,z,w,d,h):
    # Slender stretched layers with varying tension around the carton corners.
    path=[(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2),(-w/2,-d/2)]
    data=[]
    for j in range(8):
        a=j*h/7
        data.append([(cx+x*(1+.003*sin(j*3)),y*(1+.004*sin(j)),z+a+sin(j+i*pi*.5)*.9) for i,(x,y) in enumerate(path)])
    surface(FILM,np.array(data)[:,::-1])
def contents(k):
    layouts=[['C','a','b','w','d','e'],['f','b','v','c','a','-'],['d','v','a','C','-','e'],['a','c','d','b','e','v'],['w','d','v','a','f','-']]
    for i,item in enumerate(layouts[k]):
        if item=='-':continue
        x=(-1 if i%2==0 else 1)*65
        floor=(0,156,306)[i//2]
        pallet(x,floor)
        z=floor+12.73
        if item=='C':
            shipping_case(x,z)
        elif item=='v':
            for j in range(3 if i<4 else 2):
                for s in [-1,1]:
                    if j==2 and s>0 and k==2:continue
                    crate(x+s*27,0,z+j*28.3,50,87,28,[BLUE,GRAY,TEAL][(i+j//2)%3])
        else:
            u,v,rows,w,d,h={'a':(2,2,2,50,48,33),'b':(3,2,3,34,44,24),'c':(1,1,2,97,85,43),
                    'w':(2,2,2,52,47,35),'d':(2,2,3,50,45,27),'e':(2,1,1,52,82,37),'f':(1,2,2,102,44,31)}[item]
            for r in range(rows):
                for y in range(v):
                    for j in range(u):
                        if r==rows-1 and item in ['d','a','b'] and ((i+j+y+k)%4==2):continue
                        px=x+(j-.5*(u-1))*(w+.92)+rng.uniform(-.29,.29)
                        py=(y-.5*(v-1))*(d+.86)+rng.uniform(-.41,.41)
                        carton(px,py,z+r*(h+.29),w,d,h,y==v-1,opened=item=='d' and r==rows-1 and y==1 and j==0)
            if item=='w':wrap(x,z,108,98,71)
def bake(k):
    positions=[];faces=[];tags=[];uv=[];tone=[];ix=0
    for p,q,tex,m,mix in sections:
        positions.append(p);faces.append(ix+(q[:,::-1] if m==PRINT else q))
        tags.extend([m]*len(q));uv.append(tex);tone.extend([m+min(.96,max(.04,mix))]*len(p))
        ix+=len(p)
    p=np.vstack(positions).astype('f')
    quads=np.vstack(faces).astype('int32')
    uv=np.vstack(uv)
    tags=np.array(tags,dtype='int32')
    tone=np.array(tone,'f')
    world=rtcore_scene.EmbreeScene()
    solids=quads[tags<PRINT]
    tri=np.vstack([solids[:,[0,1,2]],solids[:,[0,2,3]]]).astype('int32')
    mesh_construction.TriangleMesh(world,p,tri)
    v=p[quads]
    n=np.cross(v[:,1]-v[:,0],v[:,3]-v[:,0])
    n/=np.maximum(1e-8,np.linalg.norm(n,axis=1)[:,None])
    norms=np.zeros_like(p);np.add.at(norms,quads,np.repeat(n[:,None,:],4,axis=1))
    norms/=np.maximum(1e-8,np.linalg.norm(norms,axis=1)[:,None])
    q=p+norms*.09
    ao=np.zeros(len(p),'f');total=np.zeros_like(ao)
    for i in range(56):
        z=(i+.5)/28-1
        a=i*2.399963
        d=np.array([cos(a)*math.sqrt(1-z*z),sin(a)*math.sqrt(1-z*z),z],'f')
        weight=(norms@d).clip(0,1)*(.53+max(z+.6*d[1],0))
        r=world.run(q,np.broadcast_to(d,q.shape).copy(),output=1)
        hit=np.where(r['primID']>=0,r['tfar'],10000.)
        if z<0:hit=np.minimum(hit,-q[:,2]/z)
        if d[1]<0:hit=np.minimum(hit,(-141-q[:,1])/d[1])
        ao+=weight*np.exp(-hit.clip(0,500)/55.)
        total+=weight
    ao=(1.-ao/np.maximum(.01,total)).clip(.02,1.)
    ao[tone>=PRINT]=np.maximum(.35,ao[tone>=PRINT])
    outmesh='SM_Bay0'+str(k+1)
    ids=np.where(tags==FILM,3,np.where(tags==PRINT,2,np.where(tags>=WOOD,1,0)))
    packed=np.stack([ao,1.-tone/16.],axis=-1)
    np.savez(root/'Saved'/(outmesh+'.npz'),p=p,q=quads[:,::-1],uv=uv,shade=packed,ids=ids)
    print(outmesh,len(p),len(quads),'quads',flush=True)
    return dict(name=outmesh,bounds=[p.min(axis=0).round(3).tolist(),p.max(axis=0).round(3).tolist()],new_slots=['StockMetal','StockPaper','StockPrint']+(['StockFilm'] if 3 in ids else []))
if __name__=='__main__':
    report={}
    for k in range(5):
        begin();storage(k);contents(k)
        report['Prop_%03d_SM_pallet_rack_30'%(48+k)]=bake(k)
    (out/'bays.json').write_text(json.dumps(report,indent=2),'utf8')

