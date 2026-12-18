"""Clocked shop-floor work. Positions are local cm with an operator looking -Y.
One clock samples both palms, actual tools, movable parts and HMI pages.
"""
from field_units import *
from film_pose import *
from contextlib import contextmanager
from scipy.spatial.transform import Rotation
from pathlib import Path
import struct, json
from functools import lru_cache
from PIL import Image,ImageDraw
from work_indicators import diagram

class Screens:
    def __init__(self):
        self.width=4096
        self.image=Image.new('RGB',(self.width,self.width),'#09121b')
        self.cache={}
        self.draw=ImageDraw.Draw(self.image)
        self.documents={}
    def tile(self,title,stage,index,code,digits,unit='',warning=False):
        k=(title,stage,index,code,digits,unit,warning)
        if k in self.cache:return self.cache[k]
        i=len(self.cache);x=i%14*292+2;y=i//14*172+2
        assert y+170<2926,('screen table full',i,title)
        d=self.draw
        ink='#edf8ff';sub='#9eb9cc';accent='#ffc25e' if warning else '#51edc1'
        def box(a,b,c,e,color):d.rectangle((x+a,y+b,x+c,y+e),fill=color)
        def text(a,b,value,size,color=ink,align='lm',width=244):
            font=letters(size)
            while font.getlength(str(value))>width and size>10:size-=1;font=letters(size)
            d.text((x+a,y+b),str(value),fill=color,anchor=align,font=font)
        box(-2,-2,289,169,'#0b1c28')
        box(1,0,287,33,'#23465d')
        box(0,0,6,33,accent)
        text(14,15,title,20,width=185)
        text(278,15,code,16,sub,'rm',79)
        text(14,57,stage,23,accent,width=249 if warning else 157)
        box(14,81,272,82,'#385260')
        text(14,108,digits,31,ink,width=116 if unit else 153)
        text(169,110,unit,17,sub,'rm',36)
        if not warning and code in ('TH-09','PI-13','VI-11'):
            # Process-specific visual readings alongside the numeric value.
            # These are authored training indications, never live measurements.
            box(172,40,282,133,'#05111b')
            def circle(px,py,r,c,stroke=None):
                d.ellipse((x+px-r,y+py-r,x+px+r,y+py+r),fill=c,outline=stroke)
            if code=='TH-09':
                for j in range(3):
                    a=180+34*j
                    box(a,44,a+24,128,'#23397c')
                    box(a+4,47,a+21,77,'#2850a7')
                    box(a+7,82,a+18,124,'#6f3197')
                    for g in range(3):box(a+4,52+7*g,a+20,55+7*g,'#061a50')
                    for q in range(2):
                        mid=78+34*q
                        h=6+2*math.cos(index+j+q)
                        if j==index%3:h+=2.8
                        for b,col in enumerate(['#6642ba','#b33992','#f05654','#ffa437','#ffeb80']):
                            circle(a+12,mid,h*(1.-b*.192),col)
                text(278,46,'IR',10,ink,'rm',24)
            elif code=='PI-13':
                # Circular bore with seams and the position of the camera head.
                for n in range(48,0,-1):
                    q=int(42+n*1.24+5*math.cos(n*.75-index))
                    circle(222+min(14,int((48-n)*.37*math.sin(.87*index))),86+int((48-n)*.18*math.cos(index)),n,
                        (q-8,q+8,q+17),'#091c26' if (n+index*7)%22==0 else None)
                circle(222+int(12*math.sin(.87*index)),86+int(8*math.cos(index)),12,'#031018','#576f7e')
                box(220,85,232,86,'#ffb140');box(225,80,226,92,'#ffb140')
                text(275,125,'CAM',10,ink,'rm',39)
            else:
                box(179,51,273,119,'#224662')
                for j in range(10):
                    a=181+j*9
                    box(a,53,a+4,117,'#2a5674' if j in (2,7) else '#488db6')
                a=176+int(min(1.,index/6.)*91.)
                box(a,46,a+2,124,'#8dffbe')
                text(276,128,'SCAN',10,ink,'rm',43)
        elif not warning:
            diagram(d,x,y,code,index,stage,digits)
        else:text(270,109,'HOLD',17,accent,'rm',75)
        for j in range(8):box(14+33*j,140,40+33*j,151,accent if j<index else '#284757')
        self.cache[k]=(x+.5,y+.5)
        return self.cache[k]
    def form(self,site,heading,unit,items):
        # A separate print layout in the lower part of the plant texture.
        # Use the same paper for the board and the clipboard at this job.
        key=site,heading,unit,tuple(items)
        if key in self.documents:return self.documents[key]
        i=len(self.documents)
        x=i%15*270+3;y=2929+i//15*387+3
        assert y+380<=self.width,('form atlas full',i,heading)
        d=self.draw
        ink='#213543';muted='#44535a';rule='#8f9a9d';blue='#095b8a';green='#176456'
        def r(x0,y0,x1,y1,c,edge=None):d.rectangle((x+x0,y+y0,x+x1,y+y1),fill=c,outline=edge,width=1)
        def line(x0,y0,x1,y1,c=rule,w=1):d.line((x+x0,y+y0,x+x1,y+y1),fill=c,width=w)
        def t(x0,y0,title,size=9,c=ink,anchor='lm',w=220,bold=False):
            font=letters(size,bold)
            while font.getlength(str(title))>w and size>7:size-=1;font=letters(size,bold)
            d.text((x+x0,y+y0),str(title),font=font,fill=c,anchor=anchor)
        r(-3,-3,265,382,'#fafaf6')
        t(13,15,'HJ   해진조선' if world.d['name']=='Port' else 'SF   생산기술팀',10,green,bold=True)
        t(250,15,site+'   /   Rev. 02',9,muted,'rm')
        line(12,26,250,26,ink,2)
        t(132,49,heading,19,ink,'mm',215,True)
        t(13,76,'■  작업 개요',10,ink,bold=True)
        r(13,86,250,121,None,rule)
        for j,(lab,a) in enumerate([('공정',unit),('설비 번호',site)]):
            top=86+17*j
            r(14,top+1,69,top+16,'#e6eaec')
            t(41,top+8,lab,9,ink,'mm',56,True)
            t(79,top+8,a,10,ink,w=111)
        line(13,103,250,103);line(192,86,192,121)
        t(221,94,'확인',9,ink,'mm')
        t(221,112,' / ',10,blue,'mm')
        t(13,141,'■  검토 항목',10,ink,bold=True)
        r(13,151,250,167,'#e8eceb')
        r(13,151,250,272,None,rule)
        for col in [33,174,215]:line(col,151,col,272)
        for j,(u,a) in enumerate([(22,'No'),(101,'작업 내용'),(195,'상태'),(232,'비고')]):t(u,158,a,9,anchor='mm',bold=True)
        for q in range(5):
            top=167+21*q
            line(13,top,250,top)
            t(23,top+10,q+1,9,muted,'mm')
            if q<len(items):
                t(40,top+10,items[q],10,w=132)
                if q<=1 and site not in ('S11','S19','S23'):
                    line(189,top+9,193,top+14,blue,2);line(193,top+14,201,top+5,blue,2)
                    t(232,top+10,'-',9,blue,'mm')
        t(13,291,'■  인계 사항',10,ink,bold=True)
        r(13,302,250,341,None,rule)
        line(13,321,250,321,'#d5d7d8')
        t(19,311,'이상 발견 시 담당자에게 연락',9,muted)
        if len(site)==3 and site.startswith('S') and site[1:].isdigit():
            t(19,331,'현장 확인   /   서명',9,muted)
            line(121,338,232,338,'#bfc7cd')
        for i in range(28):
            a=i*2+13
            line(a,353,a,365,ink,(i*i%7)%2+1)
        t(250,360,site+'     1 / 1',9,muted,'rm')
        result=np.array([x+.5,y+.5,x+262.5,y+376.5])/self.width
        self.documents[key]=result
        return result
    def patch(self,tile,width,height):
        x,y=tile
        u,v,a,b=np.array([x,y,x+287,y+167])/self.width
        w,h=width*.5,height*.5
        patch('screenPanel',[(0.,w,-h),(0.,w,h),(0.,-w,h),(0.,-w,-h)],[(u,b),(u,v),(a,v),(a,b)])

def closed(array,step,tail=17):
    out=array.copy().reshape(N,-1,step)
    # Settle a continuous motion through the repeat point, including breath.
    a=ease(DURATION-tail/FPS,DURATION)[:,None,None]
    p=out[:,:,:3]
    p[:]=p*(1.-a)+a*p[0]
    q=out[:,:,3:7]
    sign=np.where(np.sum(q*q[0],axis=-1)<0,-1.,1.)[:,:,None]
    q[:]=q*(1.-a)+a*sign*q[0]
    q[:]/=np.maximum(1.e-9,np.linalg.norm(q,axis=2,keepdims=True))
    if step==10:
        out[:,:,7:]=out[:,:,7:]*(1.-a)+a*out[0,:,7:]
    return out.reshape(array.shape)

def start():
    global spool,screens
    screens=Screens()
    spool=(OUTPUT/(world.d['name']+'.shift.tmp')).open('wb')
    spool.write(b'SFW1')
    world.d['cells']=[]
    world.d['crewJobs']=[]
    world.d['forms']=True
def end():
    from field_observe import attach
    attach(world.d)
    path=Path(spool.name)
    spool.close()
    path.replace(path.with_suffix(''))
    screens.image.save(OUTPUT/(world.d['name']+'Panels.png'),compress_level=2)
    n=sum(len(c['players']) for c in world.d['cells'])
    parts=sum(len(c['props']) for c in world.d['cells'])
    print(world.d['name'],'staff',n,'groups',len(world.d['cells']),'channels',parts,'screens',len(screens.cache),flush=True)

@lru_cache(None)
def patch_grid(role):
    with np.load(OUTPUT.parents[1]/'Saved'/'FlowData'/('SK_Shift'+role+'U03.npz')) as src:
        corners=np.unique(src['q'][src['ids']==1])
        p=src['p'][corners]
        loc=p[(p[:,0]<0)&(np.abs(p[:,1])<13)&(p[:,2]>115)].reshape(9,15,3).astype(float)
        loc-=src['rest'][list(src['bones']).index('vest')]
    loc[:,:,0]-=.23
    loc[:,:,1]*=1.066
    loc[:,:,2]+=(loc[:,:,2]-loc[4,7,2])*.052
    return loc

class Cell:
    def __init__(self,number,code,job,title,base,yaw=0,period=DURATION,offset=None,extent=3840,mask=0):
        self.number=number;self.code=code;self.job=job;self.title=title
        self.base=np.array(cm(base))
        self.angle=heading(yaw)
        self.rot=rz(self.angle)
        self.phase=(offset if offset is not None else ((len(world.d['cells'])+1)*2.17153)%period)
        self.extent=extent
        self.desc=dict(number=number,code=code,title=title,job=job,at=self.base.tolist(),yaw=self.angle,
                     frames=N,period=float(period),phase=float(self.phase),far=extent,players=[],props=[],marks=[],monitor=[],mask=mask)
        self.samples=0;self.buffers=[];self.ident='Work '+code+' · '
        self.layers=0
    def set(self,states):
        assert len(states)>=2 and states[0][0]==0 and all(states[i][0]<states[i+1][0] for i in range(len(states)-1))
        self.states=states
        self.desc['marks']=[[round(t*FPS),v] for t,v,*_ in states]
    def bytes(self,buf):
        start=self.samples
        self.buffers.append(buf.astype('<f'))
        self.samples+=buf.size
        return start
    @contextmanager
    def block(self,name='작업대',far=4380,casts=True,ao=True):
        with surface(self.ident+name,far,casts,ao=ao):yield
    @contextmanager
    def part(self,name,p=(0,0,0),r=None,scale=1.,casts=True,cycle=True,start=0.,stop=14.,pivot=(0,0,0),freeze=True):
        k=self.ident+name
        pivot=np.asarray(pivot)
        row=dict(key=k,begin=start*FPS,end=stop*FPS,follow=freeze)
        # Each part is authored about its mechanical pivot, then rotated once
        # into its local shop coordinate system by the nested local() scope.
        with surface(k,self.extent,casts,ao=False,pivot=pivot):
            yield
        rot=self.rot if r is None else self.rot@r
        orientation=rot@np.swapaxes(self.rot,1,2)
        buf=serialize(apply(self.rot,frames(p))+self.base,orientation,scale)
        if cycle:buf=closed(buf,10)
        row['data']=self.bytes(buf)
        self.desc['props'].append(row)
    def cast(self,w,tag,job=None):
        w.finish()
        if w.error:raise ValueError((self.ident,w.role,'workspace reach exceeded',w.error))
        with self.part('명찰 '+tag,*w.ch['vest'],casts=False):
            loc=patch_grid(w.role)
            code=self.code.replace('-','')
            left,top,right,bottom=world.signs.uv(tag+'\n'+code,'navy' if world.d['name']=='Main' else 'kelp',1.78)
            u=np.linspace(right,left,15);v=np.linspace(bottom,top,9)
            for j in range(8):
                for i in range(14):
                    seq=[(j,i+1),(j+1,i+1),(j+1,i),(j,i)]
                    patch('msg',[loc[c,d] for c,d in seq],[(u[d],v[c]) for c,d in seq])
        w.transform((0,0,0),self.rot)
        bones,buf=w.export()
        at=self.base+w.ch['ground'][0][0]
        self.desc['players'].append(dict(role=w.role,bones=bones,data=self.bytes(closed(buf,7)),at=self.base.tolist(),begin=0.,end=14.))
        world.d['crewJobs'].append(dict(code=self.code,role=tag,job=job or self.job,at=at.round(1).tolist()))
        return w
    def finish(self):
        row=self.desc
        row['samples']=self.samples
        row['offset']=spool.tell()
        for v in self.buffers:spool.write(v.tobytes())
        self.buffers=[]
        assert self.samples>0 and len(row['marks'])
        world.d['cells'].append(row)
        return row
    def monitor(self,x,y,z,w=54,yaw=90,kind='slate',pole=True,pedestal=0.,led=True,codes=True):
        # The screen and the eye line are set from this same bezel.
        count=len(self.desc['monitor'])
        board={'stages':[],'hold':[]}
        h=w*7/12
        with local((x,y,z),yaw):
            with self.block('모니터 %d'%count,self.extent):
                B('darkSteel',-7,0,0,12,w+9,h+10,1.7)
                B(kind,-1.2,0,0,3.6,w+7.85,h+8.6,1.)
                B('shadow',.19,0,0,1,w+1.67,h+1.66,.39)
                for u in [-1.,1.]:
                    for v in [-1.,1.]:
                        X('zinc',.81,u*(w/2+2.1),v*(h/2+2.39),1.,.71,6)
                if pole:
                    B('rail',-11,0,.5*(pedestal-z),8,9,z-pedestal)
                    B('steel',-11,0,pedestal-z+2.3,34,47,4.6,1.)
                    for k in range(4):
                        Z('nickel',-11+12*(-1)**k,18*(-1)**(k//2),pedestal-z+5.,2.,1.23,6)
                    if pedestal<9.:hit(-11,0,-z*.5,21,w*.72,z,trace=3)
                    else:hit(-7,0,0,16,w+4,h+8,trace=3)
                for j in range(8):
                    B('shadow',-12.8,0,-h*.4+j*h*.108,1.2,w*.55,1.12)
            def page(title,stage,number,amount,unit='',fault=False):
                k=self.ident+'HMI %d / '%count+str(number)+stage+str(fault)
                with surface(k,self.extent,False,ao=False):
                    with local((.91,0,0)):
                        screens.patch(screens.tile(title,stage,number,self.code,str(amount),unit,fault),w,h)
                    if led:
                        X('tail' if fault else 'greenGlow',.97,-w*.34,-h*.5-2.31,.65,.8,8)
                return k
            for k,(t,stage,amount,unit) in enumerate(self.states):
                board['stages'].append(page(self.title,stage,max(1,round(8.*(k+1)/len(self.states))),amount,unit))
            total=BOOK['cases'][self.number-1]['fullMask'].bit_count() if self.number else 1
            for i in range(total+1):
                board['hold'].append(page(self.title,'작업 중지' if not i else ('인계 대기' if i==total else '조치 확인 중'),
                                          round(i*8/total),('%d / %d'%(i,total)),'건',True))
            self.desc['monitor'].append(board)
    def badge(self,who,job=None):
        self.desc['role']=who
        if job:self.desc['job']=job
    def mark_body(self,x=0,y=0,z=0,w=43,d=38,angle=0):
        hit(x,y,z+82.,w,d,164,yaw=angle,trace=3)
    def view(self,eye=(188,177,161),focus=(7,-38,117),fov=55.,name=None,track=None,weight=.8):
        key=name or self.code
        viewpoint(key,eye,focus,fov)
        if track:
            item=next(p for p in self.desc['props'] if p['key']==self.ident+track)
            assert 0.<weight<=1.
            world.d['cameras'][key].update(track=item['data'],weight=weight)

@contextmanager
def cell(n,code,job,title,base,yaw=0,period=DURATION,offset=None,extent=4380,mask=0):
    c=Cell(n,code,job,title,base,yaw,period,offset,extent,mask)
    with local(base,yaw):
        yield c
        c.finish()

def checklist(x,y,z,code,unit,heading,items,flat=False,width=21.,clip=True,tilt=0.,tint='iron'):
    # The local +Y side is the reader's side. A sheet sits slightly above
    # the steel clip base so grazing camera angles do not shimmer.
    h=width*1.42
    with local((x,y,z),tilt if not flat else 0,0):
        u,v,a,b=screens.form(code,heading,unit,items)
        with local((0,0,0),90. if flat else 0.,0):
            if clip:
                B(tint,0,-.41,0,width+2,.76,h+3.5,.27)
                B('slat',0,.12,h*.5+1.33,10,.48,2.71,.19)
            B('pvcWhite',0,.108,0,width+.4,.22,h+.3)
            pts=[(-width*.5,.26,-h*.5),(-width*.5,.26,h*.5),(width*.5,.26,h*.5),(width*.5,.26,-h*.5)]
            patch('screenPanel',pts,[(u,b),(u,v),(a,v),(a,b)])
            if clip:
                B('nickel',0,.46,h*.5-.32,10,.61,1.83,.18)
                for side0 in (-1,1):Y('darkSteel',side0*3.5,.83,h*.5-.24,.24,.35,8)
def marker_pen(x,y,z,r=.49,a=0.):
    with local((x,y,z),a):
        Y('navy' if 'navy' in palette else 'foundry',0,0,0,11.9,r,9)
        Y('nickel',0,-6.26,0,1.57,r*.76,9,r2=.04)
        B('zinc',0,3,r,2*r,4.,.21)
        Y('dark',0,5.75,0,3.6,r*1.15,8)
def bin_box(x,y,z,w=31,d=37,h=18,color='ocean',label='',qty=0):
    with local((x,y,z)):
        B(color,0,0,1.,w,d,2.,.45)
        for j in (-1,1):
            B(color,j*(w*.5-.81),0,h/2,1.62,d,h,.23)
            B(color,j*(w*.5-.81),0,h,2.12,d+1,1.2,.18)
            B(color,0,j*(d*.5-.63),h*.5 if j<0 else h*.28,w-2,1.26,h if j<0 else h*.56)
        B('iron',0,d*.5+.49,h*.29,w*.64,.37,h*.374)
        if label:poster(label,0,d*.5+.77,h*.29,w*.58,h*.314,90,'ice',t=0)
        for i in range(qty):
            with local((.33*w*math.sin(7.21*i),.33*d*math.cos(i*5.13),3.5+i*.18),63.*i):
                X('zinc',0,0,0,7.,.72,7)
                X('darkSteel',3.61,0,0,1.47,1.33,6)
def fastener(x,y,z,r=1.55,tone='zinc'):
    Z('darkSteel',x,y,z+.22,.44,r*1.19,14)
    Z(tone,x,y,z+r*.44,.74*r,r,6)
    Z('dark',x,y,z+r*.824,.07,.486*r,6)
def rubber_mat(x,y,w=154.,d=91.,edge='stripe'):
    B('wire',x,y,1.32,w,d,1.98,.63)
    for s in (-1,1):B(edge,x,y+s*(d*.5-2.1),2.35,w-1.3,3.2,.18)
    for j in range(int(w*.297)):B('rubber',x-w*.5+2.+j*3.33,y,2.38,2.32,d-8.,.22)
def shop_drawer(x,y,z,w=50,d=62,h=66,count=4,m='ocean'):
    B('iron',x,y,z+h/2,w,d,h,1.23)
    for i in range(count):
        u=(h-5)/count
        B(m,x,y+d/2,z+2.+u*(i+.5),w-3,3.6,u-1.,.53)
        B('alu',x,y+d/2+2,z+2.+u*(i+.75),w-8,1.74,2.55,.52)
        B('label',x-8,y+d/2+1.97,z+2.+u*(i+.31),w*.39,.4,u*.24)
        B('rail',x-8,y+d/2+2.23,z+2.+u*(i+.31),w*.28,.2,.69)
def light_bar(x,y,z,w=150):
    B('iron',x,y,z,w+4,18.,8.,1.71)
    B('ash',x,y,z-1.2,w-1,18.6,4.5)
    B('day',x,y,z-4.7,w-4,14,2.2,.85)
    for k in (-1,1):
        B('chrome',x+k*w*.429,y,z+7.,4.,17.,8.)
