"""Foundry structures and interactive equipment shared across both sites."""
from field_mesh import *
import random
CREW=['강민호','박현서','노우진','김시훈','하은석','한지성','신동우','서지호','주현진','오경수','김진혁','백승원','전도현','정민석','곽준호','권재호','유시원','정우철','임지한','한민재','박재민','강태수','조현욱','서지운']
TEAM=['공정 책임자  이주원','생산 반장  도인호','선별 반장  차성진','현장 반장  최희준','설비 책임자  송정민','작업 책임자  유지훈']
BOOK=read(OUTPUT/'Training.json')
S=read(ART/'site.json')
def seq(*pts):return [cm(t) for t in pts]
def route(number,*pts):
    j=next(i for i in world.d['stations'] if i['number']==number)
    j['via']=seq(*pts)
def entry(code,inside,rect,hint,angle=0):
    h=world.d.setdefault('entries',{})
    assert code not in h
    h[code]=dict(at=inside,rect=rect,hint=hint,yaw=angle,level=inside[2])
def surface_xy(m,x,y,z,w,h):
    flat(m,x-w*.5,y-h*.5,x+w*.5,y+h*.5,z)
def rim(x,y,w,d,m='stripe',z=.62,wide=6,fill=None):
    if fill:surface_xy(fill,x,y,z-.13,w,d)
    for i in [-1,1]:
        surface_xy(m,x+i*(w-wide)/2,y,z,wide,d)
        surface_xy(m,x,y+i*(d-wide)/2,z,w-wide*2,wide)
def strip(a,b,w=180,z=.34,col='path',edge='chalk'):
    dx,dy=b[0]-a[0],b[1]-a[1]
    length=math.hypot(dx,dy)
    with local(((a[0]+b[0])*.5,(a[1]+b[1])*.5,z),math.degrees(math.atan2(dy,dx))):
        surface_xy(col,0,0,0,length,w)
        for k in [-1,1]:surface_xy(edge,0,k*(w-7)/2,.091,length,6)
    p=cm((*a,0));q=cm((*b,0))
    world.d['paths'].append([p[:2],q[:2],w])
def crash(a,b,h=103,m='saffron',collide=True,post=174,base=0):
    # Pressed double-bead crash rail. The two bends in each rail catch
    # separate highlights. The contact footprint is the existing post line.
    dx,dy=b[0]-a[0],b[1]-a[1]
    ln=math.hypot(dx,dy)
    if ln<5:return
    from field_hardware import stud
    with local((*a,base),math.degrees(math.atan2(dy,dx))):
        count=math.ceil(ln/post)
        for i in range(count+1):
            x=ln*i/count
            B('rail',x,0,1.12,19.,18.,2.2)
            B(m,x,0,2.81,18.,17.,1.37)
            B(m,x,0,h*.5+4.,9.04,8.3,h+3.91)
            B('wire',x,0,h+6.13,9.62,8.82,2.3)
            B('shadow',x,0,h*.77,9.19,8.51,13.41)
            B('iron',x,0,4.8,11.,10.,2.8)
            for s in (-1.,1.):
                for v in (-1.,1.):stud(x+6.58*s,v*6.23,3.51,1.13)
            for z in (h*.464,h-4.):
                B('iron',x,0,z,11.1,10.4,12.02)
                for d in (-1.,1.):stud(x,6.05*d,z,1.71,1,d)
        for z in [h*.464,h-4.]:
            for side in [-1.,1.]:
                prof=np.array([(0.,-6.3),(4.64,-6.3),(7.12,-4.38),
                              (7.12,-2.91),(5.72,-1.77),(5.72,1.77),
                              (7.12,2.91),(7.12,4.38),(4.64,6.3),(0.,6.3)])
                prof[:,0]*=side
                if side<0:prof=prof[::-1]
                points=np.array([[(x,y,q+z) for y,q in prof] for x in (-3.1,ln+3.1)])
                g.skin(m,points,False)
            for x in (-2.62,ln+2.62):
                B('wire',x,0,z,1.77,14.58,13.)
                B('stripe',x,0,z,1.85,14.65,3.4)
        if collide:hit(ln*.5,0,h*.5,ln+5,10,h,trace=3)

def rail(a,b,h=109,m='saffron',base=0,collide=True,plinth=True):
    # Tubular handrail with a smaller mid-rail and a steel toe board.
    dx,dy=b[0]-a[0],b[1]-a[1];ln=math.hypot(dx,dy)
    if ln<5:return
    with local((*a,base),math.degrees(math.atan2(dy,dx))):
        for x in np.linspace(0,ln,math.ceil(ln/182)+1):
            B('iron',x,0,1.51,9.6,9.6,3.)
            Z(m,x,0.,.5*h,h,2.51,10,cap=False)
            Z('iron',x,0.,5.28,7.41,3.31,10,cap=False)
            Z(m,x,0.,h*.53,6.76,2.863,10,cap=False)
        for z,r in [(h*.53,2.13),(h,2.63)]:X(m,ln*.5,0,z,ln+4.61,r,12)
        if plinth:B(m,ln*.5,0,5.2,ln,2.6,10)
        if collide:hit(ln*.5,0,h*.5,ln+4,8,h,trace=3)

def tube_leg(a,b,w,m='iron'):
    delta=np.asarray(b)-a
    mid=(np.asarray(a)+b)/2
    length=float(np.linalg.norm(delta))
    delta=delta/length
    with local(mid,math.degrees(math.atan2(delta[1],delta[0]))):
        with local((0,0,0),-math.degrees(math.asin(max(-1,min(1,float(delta[2]))))),1):B(m,0,0,0,length,w,w)
def i_beam(a,b,w,d,m='rail'):
    delta=np.asarray(b)-a
    mid=(np.asarray(a)+b)/2
    length=float(np.linalg.norm(delta))
    delta=delta/length
    with local(mid,math.degrees(math.atan2(delta[1],delta[0]))):
        with local((0,0,0),-math.degrees(math.asin(max(-1,min(1,float(delta[2]))))),1):
            B(m,0,0,0,length,w*.15,d)
            for k in [-1,1]:B(m,0,0,k*d*.46,length,w,d*.105)
def steps(x,y,z,dx,h,w=127,yaw=0,style='slat',sides=(-1,1)):
    with local((x,y,z),yaw):
        n=math.ceil(h/17.)
        l=math.hypot(dx,h)
        a=math.degrees(math.atan2(h,dx))
        for j in range(n):
            q=dx*(j+.5)/n;v=h*(j+1)/n
            B(style,q,0,v-3,dx/n+3,w,6)
            B('stripe',q-dx*.47/n,0,v+.065,3.6,w,.22)
        for k in [-1,1]:
            y=k*(w/2-1.4)
            tube_leg((0,y,-4),(dx,y,h-4),11,'darkSteel')
            if k in sides:
                for t in np.linspace(0,1,math.ceil(dx/128)+1):B('stripe',dx*t,y,h*t+52,5,5,110)
                for u in [56,107]:tube_leg((0,y,u),(dx,y,h+u),5.5,'saffron')
                hit(dx*.5,y,h*.5+48,l,8,114,pitch=a,trace=3)
        # A single uninterrupted walk surface at the average tread height.
        # Keep the bottom lip under the capsule's step limit, including at
        # the steepest approach. Thin rails have independent camera responses.
        lift=h/n*.5-32.*(l/dx-1.)
        hit(dx*.5,0,h*.5+lift-13.*l/dx,l+9,w,26.,pitch=a)
        world.d.setdefault('stairs',[]).append(dict(bottom=cm(),top=cm((dx,0,h)),yaw=heading(),width=w,rise=h/n,steps=n))
        if h>98:
            for k in [-1,1]:
                y=k*(w/2-1.4)
                for u in [.067,.49,.927]:
                    B('steel',u*dx,y,h*u-9,16,14,13)
                    Y('zinc',u*dx,y,h*u-9,15,3.,6)
                B('iron',15,y,3,46,22,6,1.)
            for j in range(n):
                x=dx*(j+.5)/n
                for v in [-.25,.24]:B('nickel',x+v*dx/n,0,h*(j+1)/n+.06,1.85,w-18,.15)
def grille(x,y,z,w,d,step=9,m='dark'):
    B(m,x,y,z,w,d,2.4)
    for yy in np.arange(y-d*.5+4,y+d*.5,step):B('rail',x,yy,z+1.44,w-3,2.3,.56)
def inspect_box(x,y,z,w=55,h=88,paint='pvcWhite',yaw=0,txt='운전 제어',led='emerald'):
    from field_hardware import enclosure
    enclosure(x,y,z,w,h,paint,yaw,txt,led)

def isolation(x,y,z=108,yaw=90,code='QB-1'):
    from field_hardware import cutoff
    cutoff(x,y,z,yaw,code)

def lock(x,y,z=100,yaw=90,tag=True,shade='signal'):
    with local((x,y,z),yaw):
        arc('nickel',(0,0,2),3.55,.74,0,12,6,0,180)
        for s in [-1,1]:Z('nickel',0,s*3.55,-.2,5.,.72,6)
        B(shade,0,0,-5.3,4.6,9.6,8,1.)
        X('shadow',2.3,.5,-5.,.76,1.3,8)
        if tag:
            with local((0,0,0),-12,0):
                tube('rubber',(0,1,3),(.8,10,-10),.34,6)
                poster('정비 중\n조작 금지',1,11,-19,16,21,0,'red',t=.4)
def machine_mark(x,y,z,caption,theme='cobalt',w=170,hang=True):
    from field_hardware import stud
    h=min(99.,w*.204)
    with local((x,y,z)):
        B('slat',0.,-3.,0.,w+2.,8.,h+3.,1.29)
        B('dark',0.,-7.,0.,w-6.,2.,h-5.)
        poster(caption,0.,2.5,0.,w,h,90,theme,t=3.1)
        for q in [-1.,1.]:
            B('rail',q*w*.405,-10.,0.,6.,6.,h-.5)
            for j in [-1.,1.]:stud(q*(w*.5-6.),4.36,j*(h*.5-6.),1.05,1)
        if not hang:return
        p=cm((0.,0.,0.))
        for hall in world.d['blocks']:
            x0,y0,x1,y1=hall['rect']
            if x0<p[0]<x1 and y0<p[1]<y1 and 'ceiling' in hall:
                height=hall['ceiling']+hall['level']-p[2]-141.
                if height<h*.5+6:break
                d=y1-y0
                bays=np.linspace(y0+44,y1-44,max(3,round(d/737.))+1)
                reach=min(bays,key=lambda k:abs(k-p[1]))-p[1]
                B('rail',0.,0.,height,w*.81+41.,15.,13.)
                for q in [-1.,1.]:
                    a=q*w*.405
                    B('slat',a,reach*.5-4.,height+6.,11.,abs(reach)+36.,12.)
                    Z('steel',a,-10.,height*.5,height,1.32,7)
                    for v in (h*.5+1,height-8.):
                        Z('darkSteel',a,-10.,v,12.,2.1,8)
                break

def bezel(x,y,z,r=15.,yaw=90,val=36,kind='pressure',reach=0.):
    from field_instruments import gauge,adapter
    gauge(x,y,z,r,yaw,val,kind)
    if reach>0:adapter(x,y,z,r,yaw,reach)
def wheel_valve(x,y,z,r=14,yaw=90,m='signal',shaft=24.,spokes=4):
    from field_instruments import handlewheel
    handlewheel(x,y,z,r,yaw,m,shaft,spokes)
def cone(x,y,r=21,h=71):
    B('rubber',x,y,3.,r*2.1,r*2.1,6,1)
    Z('apricot',x,y,h/2+3,h,r*.77,10,r2=r*.13)
    Z('chalk',x,y,h*.573,h*.201,r*.524,10,r2=r*.4,cap=False)
def carriage(x,y,z,w=116,h=15,d=101):
    with local((x,y,z)):
        for k in [-1,0,1]:
            B('wood',.4*k*w,0,h*.5,11,d,h)
            B('wood2',0,.4*k*d,2,w,15,4)
        for q in np.linspace(-d*.427,d*.427,6):B('stock2',0,q,h-1,w,d*.143,3)
def tote(x,y,z,w=112,d=98,h=89,wrapped=False,color='stock2'):
    B(color,x,y,z+h*.5,w,d,h)
    for q in [-1,1]:
        B('rail' if not wrapped else 'tape',x+q*w*.312,y,z+h*.5,3.4,d+1,h+1)
        if wrapped:B('tape',x,y,z+h*.5+q*h*.28,w+1,d+1,3.)
    B('paper',x,y+d/2+.65,z+h*.56,w*.274,1.5,h*.233)
    B('dark',x,y+d/2+1.62,z+h*.57,w*.16,.8,h*.045)
def rack(x,y,z=0,count=3,tier=3,w=276,d=116,h=148,yaw=0,theme='bay',bins=False):
    with local((x,y,z),yaw):
        L=count*w
        for idx in range(count+1):
            xx=-L*.5+idx*w
            for s in (-1,1):B(theme,xx,s*d*.5,h*tier*.5,8,8,h*tier)
            for k in range(2):
                tube_leg((xx,(-1)**k*d*.5,h*tier*k*.5),(xx,-(-1)**k*d*.5,h*tier*(k+1)*.5),3.2,'rail')
        for k in range(tier):
            for s in (-1,1):B('cargo',0,s*d*.5,h*k+5,L+6,10,11)
            B('rail',0,0,h*k+9,L,d,5)
            for j in range(count*2):
                if (j+2*k)%7==0:continue
                tint0=['stock2','wood','fold','sand'][(j+k)%4]
                if bins:tint0=['ocean','teal','crate','darkSteel'][(j+k)%4]
                tote(-L*.5+(j+.5)*w*.5,0,h*k+12,w*.422,d*.866,h*.61,False,tint0)
        hit(0,0,tier*h*.5,L+6,d+10,h*tier,trace=2)
def delim(x,y,z,w=250,h=87,txt='출입 통제',theme='red',yaw=0):
    with local((x,y,z),yaw):
        for e in [-1,1]:
            B('wire',e*w*.458,0,3,30,39,6)
            B('saffron',e*w*.458,0,h/2,6,6,h)
        for q in [.34,.87]:
            B('saffron',0,0,h*q,w,6,12)
            for u in np.arange(-w*.5+12,w*.45,32):
                with local((u,0,q*h),-18,1):B('shadow',0,0,0,13,6.3,12.6)
        poster(txt,0,5,h*.665,min(117,w*.66),25,90,theme)
        hit(0,0,h*.5,w,9,h,trace=3)
def lantern(x,y,z,m='saffron'):
    Z('rail',x,y,z+7.5,15,5.4,8)
    Z(m,x,y,z+23,17,5.6,10)
    Z('rubber',x,y,z+33.,3.,5.9,10)
def station(n,x,y,z=0,yaw=0,zone=None,speaker=None,via=None,meet=None,boss=None,standby=None,step=None,team=None):
    """Put the meeting point and reporting lead in the approach aisle."""
    c=BOOK['cases'][n-1]
    spec=c['facility']
    if not zone:zone=c['area']
    if not speaker:speaker=CREW[n-1]+'  작업자'
    if not team:team='Dock' if spec==5 else 'Plant'
    q='S%02d'%n
    with local((x,y,z),yaw):
        worker=meet or (-155-(n*11)%29,-(n*17)%31-11,0)
        lead=boss or (147+(n*17)%37,-(n*13)%37-17,0)
        a=standby or (-135,317,0)
        talk=(worker[0],worker[1]+121,worker[2])
        report=(lead[0],lead[1]+124,lead[2])
        address(q,*a,-83.,zone+'  ·  조치 지점','station')
        j=dict(number=n,zone=zone,speaker=speaker,chief=TEAM[spec],start=q,worker=cm(worker),talk=cm(talk),lead=cm(lead),
               report=cm(report),yaw=heading(-90),via=via or [])
        world.d['stations'].append(j)
        # The incident operator is sampled directly from the on-site take.
        # Only the foreman works at this post.
        hit(lead[0],lead[1],lead[2]+83,38,36,166,cond=family(n,256),trace=3)
        person(TEAM[spec],*lead,132,'Lead',n,(n+2)%4,team,1.012)
        viewpoint(q+'-work',(-317,428,211),(1,-135,110),63.)
    return j
