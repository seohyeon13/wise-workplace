"""Compact game-site mesh compiler. Positions, collisions, signs and missions share a cm frame."""
from campus_mesh import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
import struct,sys,hashlib,time
from dataclasses import dataclass

OUTPUT=ROOT/'Content/FieldData'
OUTPUT.mkdir(parents=True,exist_ok=True)
FIELD=read(OUTPUT/'Cases.json')
SLOTS.extend(x for x in ['FieldInk','FieldWater','FieldDeck','FieldScreen','FieldInlay','FieldLens','ShellPaint','ClearLiquid'] if x not in SLOTS)
palette.update(
    wetSkin=(.71,.68,.52,.0,18.17),wetFilm=(.24,.46,.32,.0,18.11),
    wetDrip=(.85,.64,.91,.0,18.09),
    faceInk=(.6,.6,.6,.027,15.39),faceLens=(.3,.5,.62,.1,16.154),
    screenPanel=(.5,.5,.5,.01,14.6),
    msg=(.45,.46,.49,.07,11.6), harbour=(.043,.192,.24,0.,12.21),
    deck=(.182,.209,.22,.16,13.68), shopFloor=(.121,.254,.229,.03,13.64),
    apricot=(.939,.293,.016,.12,.372),slipway=(.175,.157,.143,.26,13.76),
    lighthouse=(.795,.838,.83,.05,.422),pelagic=(.017,.066,.104,.11,.477),
    oxide=(.32,.042,.023,.22,.615),merlot=(.235,.02,.02,.11,.48),
    damson=(.182,.053,.103,.08,.38),wheat=(.957,.696,.277,.04,.58),
    stemRed=(.65,.043,.012,.15,.431), skyblue=(.023,.243,.417,.17,.38),
    turquoise=(.012,.348,.352,.133,.345), auburn=(.261,.106,.033,.11,.414),
    darkSteel=(.08,.12,.13,.5,.43),plum=(.168,.061,.154,.13,.53),
    foundry=(.056,.122,.187,.21,.49),enzyme=(.018,.208,.176,.11,.323),
    roof=(.399,.46,.513,.177,.467), stripe=(.85,.515,.034,.02,.46),
    pvcWhite=(.706,.715,.723,.06,.4), iron=(.112,.142,.152,.595,.423),
    concreteDeck=(.31,.348,.358,.23,13.749), roadDeck=(.074,.081,.093,.025,13.735),
    verge=(.106,.19,.055,.626,13.83),greenDeck=(.018,.221,.145,.844,13.61),
    paleDeck=(.423,.401,.351,.4,13.711),solar=(.024,.058,.112,.23,1.32),
)
GUIDE={
    'navy':('#13344A','#F4FBFA','#28D6BB'),
    'kelp':('#0A5655','#FAFEF9','#5EECC1'),
    'cobalt':('#104D80','#FAFEFF','#5DD9EF'),
    'orange':('#B24219','#FFF8F0','#FFC472'),
    'red':('#AC2315','#FFF8ED','#FFB52D'),
    'gold':('#FFB92B','#222429','#292F32'),
    'mint':('#B7EBE6','#0B343B','#13A67F'),
    'ice':('#EDF3EF','#173444','#019D89'),
    'maroon':('#69364A','#FFFAEC','#FFC068'),
    'white':('#EEF3EF','#143042','#2476A2'),
    'dark':('#111C25','#DBEFED','#2AD8BF'),
    'teal':('#06705E','#F0FCFE','#8EE2A8'),
    'info':('#04242E','#57F4C0','#D4F8FE'),
}
@lru_cache(None)
def letters(size,bold=True):
    return ImageFont.truetype('C:/Windows/Fonts/malgun'+('bd' if bold else '')+'.ttf',int(size))
class Signs:
    def __init__(self,size=4096):
        self.size=size
        self.img=Image.new('RGB',(size,size),'#112737')
        self.d=ImageDraw.Draw(self.img)
        self.keys={}
        self.shelves=[]
        self.next_y=7
    def uv(self,txt,theme,ratio=4.):
        key=(txt,theme,round(ratio,1))
        if key in self.keys:return self.keys[key]
        bg,ink,color=GUIDE[theme] if type(theme)==str else theme
        # Keep tall bilingual boards separate from shallow strips and
        # barcode text. Best fit leaves earlier gaps for short part numbers.
        tiny=txt.isascii() and len(txt)<=12
        h=124 if '\n' in txt else (58 if tiny else 76 if ratio>5.5 else 86)
        w=max(68,min(976,round(h*ratio)))
        if self.size==1024 and '\n' in txt:w=174
        fits=[r for r in self.shelves if r[2]==h and r[0]+w+7<=self.size]
        if not fits:
            self.shelves.append([7,self.next_y,h])
            self.next_y+=h+13
            fits=self.shelves[-1:]
        shelf=max(fits,key=lambda r:r[0])
        x,y,_=shelf
        assert y+h+5<=self.size,('too many signs',len(self.keys),txt)
        shelf[0]+=w+13
        self.d.rectangle([x-5,y-5,x+w+5,y+h+5],fill=bg)
        self.d.rectangle([x,y+h-6,x+w,y+h+1],fill=color)
        def line(text,cy,maxh,fill,bold):
            if not text:return
            f=letters(maxh,bold)
            bounds=f.getbbox(text)
            size=max(8,math.floor(maxh*min(1.,(w-20)/max(1,bounds[2]-bounds[0]))))
            f=letters(size,bold)
            a,b,c,d=f.getbbox(text)
            self.d.text((x+round((w-a-c)/2),y+round(cy-(d+b)/2)),text,font=f,fill=fill)
        rows=txt.split('\n')
        if len(rows)==2:
            line(rows[0],40,57,ink,True)
            line(rows[1],93,32,color,True)
        else:line(txt,h*.469,round(h*.686),ink,True)
        rect=tuple(a/self.size for a in (x,y,x+w,y+h))
        self.keys[key]=rect
        return rect
def poster(txt,x,y,z,w,h,yaw=90,style='navy',base='dark',t=3.4,offset=.215):
    with local((x,y,z),yaw):
        if t>0:B(base,0,0,0,t,w+1.6,h+1.6)
        u,v,s,r=world.signs.uv(txt,style,w/h)
        n=t*.5+offset
        patch('msg',[(n,w*.5,-h*.5),(n,w*.5,h*.5),(n,-w*.5,h*.5),(n,-w*.5,-h*.5)],
              [(u,r),(u,v),(s,v),(s,r)])
def marking(txt,x,y,z,w,h,yaw=0.,style='kelp'):
    with local((x,y,z),yaw):
        u,v,s,r=world.signs.uv(txt,style,w/h)
        patch('msg',[(-w/2,h/2,0),(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0)],[(u,r),(u,v),(s,v),(s,r)])

def cm(p=(0.,0.,0.)):
    return np.round(g.origin+g.basis@np.asarray(p,float),3).tolist()
def heading(yaw=0.):
    return round(float(math.degrees(math.atan2(g.basis[1,0],g.basis[0,0]))+yaw),4)
def hit(x,y,z,w,d,h,yaw=0,pitch=0,roll=0,cond=None,trace=0):
    """Add simple collision. Heights are midpoints. Positive pitch rises towards +local X."""
    assert min(w,d,h)>0,(x,y,z,w,d,h)
    key=cond if cond is not None else world.condition
    world.d['boxes'].append([*cm((x,y,z)),round(float(w),3),round(float(d),3),round(float(h),3),
                            heading(yaw),round(float(pitch),4),round(float(roll),4),*key,int(trace)])
def solid(m,x,y,z,w,d,h,b=0,step=999,trace=0):
    B(m,x,y,z,w,d,h,b,step)
    hit(x,y,z,w,d,h,trace=trace)
def fence_hit(a,b,height=108.,thick=8.,base=0.,trace=0):
    x,y=a;u,v=b
    hit((x+u)*.5,(y+v)*.5,base+height*.5,math.hypot(u-x,v-y),thick,height,math.degrees(math.atan2(v-y,u-x)),trace=trace)
def block(x0,y0,x1,y1,z=0,h=92,m='dark',b=0):
    solid(m,(x0+x1)*.5,(y0+y1)*.5,z+.5*h,x1-x0,y1-y0,h,b)
def address(tag,x,y,z,yaw,desc='',kind='point'):
    assert tag not in world.d['anchors'],tag
    world.d['anchors'][tag]=dict(at=cm((x,y,z)),yaw=heading(yaw),text=desc,kind=kind)
def chart(typ,x,y,w,d,yaw=0,txt='',tone='navy',level=0):
    world.d['plan'].append([typ,*cm((x,y,0))[:2],w,d,heading(yaw),txt,tone,level])
def pin(txt,x,y,theme='navy',tier=1):
    chart('pin',x,y,0.,0.,0.,txt,theme,tier)
def viewpoint(name,eye,look,fov=70.):
    assert name not in world.d['cameras']
    world.d['cameras'][name]=dict(fromPt=cm(eye),to=cm(look),fov=fov)
def person(name,x,y,z,yaw,role='Idle',number=0,alt=0,team='Plant',scale=1.):
    world.d['crew'].append(dict(name=name,at=cm((x,y,z)),yaw=heading(yaw),job=role,story=number,alt=alt,team=team,scale=scale))
def effect(name,x,y,z,r=1300.,volume=.35,number=0):
    world.d['sound'].append(dict(name=name,at=cm((x,y,z)),radius=r,volume=volume,story=number))
def spin(axis,dps,about,phase=0.):
    return [1,axis,dps,phase,*cm(about)]
def motor(n,move,brake=1,supply=0,seconds=1.56):
    """Native shaft. The body does not respawn at a different angle after shutdown."""
    return [*move,n,brake,supply,seconds]
def travel(distance,period,phase=0.,cycle=2):
    return [cycle,0,period,phase,*np.round(g.basis@distance,4).tolist()]
def placed(asset,x,y,z,yaw=0,scale=1.,far=0,casts=True):
    world.d['instances'].append([asset,*cm((x,y,z)),heading(yaw),*([scale]*3 if np.isscalar(scale) else scale),far,int(casts)])
def family(n,need=0,avoid=0):
    # Normal operation counts as "complete". Masks 1..8 are source actions, 32 an
    # alternate repair, 64 specialist request, 128 work suspension, 256 incident present.
    return [int(n),int(need),int(avoid)]

class Stream:
    def begin(self,name,area,gate,north=0):
        self.d=dict(name=name,extent=area,gate=gate,north=north,version=4,finish=1,meshes=[],anchors={},boxes=[],crew=[],
                    plan=[],cameras={},stations=[],floors=[],sound=[],instances=[],paths=[],doors=[],blocks=[])
        self.prints=None
        self.signs=Signs(1024 if name=='Shots' else 4096)
        self.file=(OUTPUT/(name+'.sfmesh.tmp')).open('wb')
        self.file.write(b'SFM4')
        self.condition=family(0)
        self.count=0;self.keys=set()
        self.total=0
        self.start=time.time()
    def add(self,label,far,casts,cond,motion,floor,ao,origin):
        assert label not in self.keys and g.parts,label
        self.keys.add(label)
        # Use world cm directly. UE discards self-shadow in homogeneous stretches of flat pavement.
        p=np.vstack([v[0] for v in g.parts])
        start=np.cumsum([0]+[len(v[0]) for v in g.parts[:-1]])
        q=np.vstack([v[1]+i for i,v in zip(start,g.parts)]).astype('i')
        c=np.vstack([v[2] for v in g.parts])
        keys=np.repeat([int(v[2][0,4]) for v in g.parts],[len(v[1]) for v in g.parts])
        sm=np.repeat([v[4] for v in g.parts],[len(v[1]) for v in g.parts])
        assert np.isfinite(p).all() and np.isfinite(c).all() and keys.max()<len(SLOTS)
        g.parts=[]
        lo,hi=p.min(0),p.max(0)
        mid=(lo+hi)*.5
        pivot=np.asarray(origin if origin is not None else motion[4:7] if motion and motion[0]==1 else np.rint(mid),'f')
        offset=self.file.tell()
        a=p[q[:,1]]-p[q[:,0]]
        b=p[q[:,3]]-p[q[:,0]]
        normals=unit(np.cross(a,b))
        bad=np.sum(normals*normals,1)<.5
        if bad.any():
            normals[bad]=unit(np.cross(p[q[bad,1]]-p[q[bad,0]],p[q[bad,2]]-p[q[bad,0]]))
        n=np.zeros_like(p)
        for col in range(4):np.add.at(n,q[:,col],normals)
        n=unit(n)
        occ=np.ones(len(p),'f')
        if ao and '--fast' not in sys.argv and len(q)>12:
            # Locally baked, cosine distributed contact shadows at both machine and building scale.
            from campus_bake import geom,sample
            mask=np.isin(keys,[0,1,3,13])
            geomq=q[mask]
            if len(geomq):
                acc=geom(np.vstack([p[geomq[:,[0,1,2]]],p[geomq[:,[0,2,3]]]]))
                indices=np.where(np.sum(n*n,axis=1)>.7)[0]
                for i in range(0,len(indices),49000):
                    ix=indices[i:i+49000]
                    occ[ix]=sample(acc,p[ix],n[ix],4977+i,count=10)
                del acc
        textured=np.isin(c[:,4].astype('i'),[4,6,8,9,11,14,15,16,17,18])
        tex=c[:,:2].copy()
        c[textured,:3]=.78
        c[:,4]%=1.
        attr=np.column_stack((c[:,:3],occ,c[:,3:]))
        # 36 bytes per vertex, four vertices per quad. The first 16 bytes are
        # full-precision positions with a packed signed normal. UV0 stays full precision.
        fmt=np.dtype([('pos','<f4',3),('n','i1',4),('uv','<f4',2),('a','<f2',6)])
        assert fmt.itemsize==36
        slots=np.unique(keys)
        if 18 in slots:self.d['fluid']=2
        self.file.write(struct.pack('<i',len(slots)))
        for slot in slots:
            rows=np.flatnonzero(keys==slot)
            vid=q[rows].ravel()
            v=np.zeros(len(vid),dtype=fmt)
            v['pos']=p[vid]-pivot
            fn=normals[rows].repeat(4,0)
            vn=np.where(sm[rows].repeat(4)[:,None],n[vid],fn)
            v['n'][:,:3]=np.round(np.clip(vn,-1,1)*127.)
            v['a']=attr[vid]
            if slot==0:
                from field_finish import face_marks
                marks=face_marks(p,q[rows],c,normals[rows],sm[rows].astype(bool))
                v['n'][:,3]=marks.ravel().view('i1')
            if slot in (4,6,8,9,11,14,15,16,17,18):v['uv']=tex[vid]
            elif slot==13:
                lo2,hi2=np.asarray(self.d['extent']).reshape(2,2)
                v['uv']=(p[vid,:2]-lo2)/(hi2-lo2)
            else:
                k=np.argmax(np.abs(fn),1)
                rel=(p[vid]-pivot)*.01
                v['uv'][:,0]=rel[np.arange(len(vid)),(k+1)%3]
                v['uv'][:,1]=rel[np.arange(len(vid)),(k+2)%3]*-1.
            self.file.write(struct.pack('<ii',int(slot),len(vid)))
            self.file.write(v.tobytes())
        self.count+=len(q)
        self.total+=1
        self.d['meshes'].append(dict(key=label,at=pivot.tolist(),center=mid.astype(float).round(2).tolist(),
            extent=((hi-lo)*.5).astype(float).round(2).tolist(),offset=offset,bytes=self.file.tell()-offset,
            far=far,shadow=casts,state=cond,motion=[] if motion is None else motion,quads=len(q)))
    def end(self):
        path=Path(self.file.name)
        self.file.close()
        path.replace(path.with_suffix(''))
        name=self.d['name']
        if name in ('Main','Port') and OUTPUT.name=='FieldData':
            from field_ground import contact
            contact(self.d,OUTPUT)
        if self.prints is not None:
            self.prints.sheet.save(OUTPUT/(name+'Prints.png'),compress_level=3)
            self.d.update(prints=len(self.prints.uvs),printHeight=self.prints.bottom)
            print(name,'scale and plate atlas',self.d['prints'],'artworks',self.prints.bottom,'of',self.prints.h)
        self.signs.img.save(OUTPUT/(name+'Ink.png'),compress_level=3)
        if name in ('Main','Port') and OUTPUT.name=='FieldData' and '--fast' not in sys.argv:
            from field_atlas import bake_atlases
            bake_atlases(OUTPUT,name)
        (OUTPUT/(name+'.json')).write_text(json.dumps(self.d,ensure_ascii=False,separators=(',',':'),default=lambda x:x.item()),'utf8')
        print('%s  %d sections / %d quads / %d colliders / %d decals / %.1f MB / %.1fs'%
              (name,self.total,self.count,len(self.d['boxes']),len(self.signs.keys),path.with_suffix('').stat().st_size/1e6,time.time()-self.start),flush=True)

def unit(a):
    return a/np.maximum(.0000001,np.linalg.norm(a,axis=1)[:,None])
world=Stream()
@contextmanager
def surface(label,far=0,casts=True,cond=None,motion=None,floor=0.,ao=True,pivot=None):
    """A subassembly. Sublayers may move or switch independently of the containing assembly."""
    previous=g.parts
    g.parts=[]
    old=world.condition
    world.condition=cond if cond is not None else old
    try:
        yield
        world.add(str(label),int(far),bool(casts),world.condition,motion,floor,ao,cm(pivot) if pivot is not None else None)
    finally:
        g.parts=previous
        world.condition=old
