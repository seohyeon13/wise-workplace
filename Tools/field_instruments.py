"""Shared workshop hardware, real dimensions in cm.
The local normal of an instrument is +X. Positive pointer angles are clockwise
from 12 o'clock when looking at the front. The origin is on the dial print.
"""
from field_mesh import *
from field_graphics import PrintStock, dial_paper, dataplate,strip_print,sweep,SCALES

def stock(key,factory):
    if world.prints is None:world.prints=PrintStock()
    return world.prints.token(key,factory)

def plate_patch(box,x,w,h,metal=False):
    u,v,a,b=box
    material=(.71,.73,.69,.41,15.319) if metal else 'faceInk'
    patch(material,[(x,w*.5,-h*.5),(x,w*.5,h*.5),(x,-w*.5,h*.5),(x,-w*.5,-h*.5)],
          [(u,b),(u,v),(a,v),(a,b)])
def legend(text,x,y,z,w,h,yaw=90,tone='paper',sub='',raised=.15):
    with local((x,y,z),yaw):
        if raised>0:B('iron',raised*.5,0.,0.,raised,w+.28,h+.26,.05)
        rect=stock(('id',text,sub,tone),lambda:strip_print(text,sub,tone))
        plate_patch(rect,raised+.037,w,h,tone=='metal')
def data_plate(code,unit,rows,x,y,z,w=28.,yaw=90.):
    rows=tuple(tuple(v) for v in rows)
    h=w*175/322.
    with local((x,y,z),yaw):
        B('zinc',.16,0.,0.,.36,w+.35,h+.35,.116)
        rect=stock(('id',code,unit,rows),lambda:dataplate(code,unit,rows))
        plate_patch(rect,.39,w,h,True)
        for a in (-1,1):
            for b in (-1,1):
                X('nickel',.47,w*.473*a,h*.448*b,.17,.291,9)
                B('iron',.581,w*.473*a,h*.448*b,.071,.29,.066)
def circle(material,x,r,uv=(0.,0.,1.,1.),depth=0.,sides=56):
    theta=np.linspace(0.,math.tau,sides+1)
    arc0=np.stack([-np.sin(theta),np.cos(theta)],axis=1)
    level=[.001,.68,1.] if depth else [.001,1.]
    outer=np.stack([arc0*h for h in level],axis=0).reshape(-1,2)
    xx=x+depth*(1.-np.sum(outer**2,axis=1))
    positions=np.column_stack((xx,outer*r))
    u,v,a,b=uv
    tex=np.array([(u+a)*.5,(v+b)*.5])-outer*np.array([a-u,b-v])*.5
    faces=[]
    for j in range(1,len(level)):
        k=j*(sides+1)
        faces.extend((k+i,k+i+1,k+i-sides,k+i-sides-1) for i in range(sides))
    g.add(material,positions,faces,bool(depth),uv=tex)
def head(x,y,z,r,angle=0.,tone='zinc',cross=False):
    # Button-head machine screw with a recessed driver line.
    X('darkSteel',x,y,z,r*.29,r*1.12,12)
    X(tone,x+.227*r,y,z,r*.471,r,14,r2=r*.83)
    with local((x+r*.487,y,z),angle,0):
        B('wire',0,0,0,.091*r,1.36*r,.184*r)
        if cross:B('wire',0,0,0,.095*r,.184*r,1.27*r)
def needle(radius,colour='wire',thin=1.):
    # Counterweight and raised hub are independent of the scale. The small
    # soft mark beneath the hand moves with it and reads at grazing angles.
    r=radius
    with local((r*.061,0.,0.)):
        X('shadow',0.,0.,0.,.069*r,.095*r,24)
        B(colour,0.,0.,-.13*r,r*.041,r*.105,r*.251,r*.018)
        X(colour,0.,0.,-.22*r,r*.046,r*.08,18)
        B(colour,0.,0.,r*.34,r*.042,r*.033*thin,r*.75,r*.012)
        B(colour,.002*r,0.,.707*r,r*.038,.021*r*thin,r*.24,r*.006)
        X('nickel',r*.043,0.,0.,r*.069,r*.077,19,r2=.069*r)
        X('iron',r*.089,0.,0.,r*.025,r*.026,13)
def dial_case(r,kind,back=.52,slim=False):
    n=40 if slim else 56
    # Pressed metal cup, flange, narrow brushed lip and a blue-black seal.
    X('darkSteel',-r*back*.57,0.,0.,r*back*.91,r*.912,n)
    X('zinc',-r*back*.87,0.,0.,r*.113,r*.961,n,r2=r*.996)
    X('nickel',-r*back*.386,0.,0.,r*back*.769,r*.987,n)
    X('iron',-r*.046,0.,0.,r*.084,r*1.027,n)
    ring('chrome2',(r*.013,0.,0.),r*.906,r*1.029,r*.166,0,n)
    ring('darkSteel',(r*.046,0.,0.),r*.875,r*.914,r*.168,0,n)
    ring('foundry',(r*.083,0.,0.),r*.87,r*.889,r*.092,0,n)
    arc('chrome',(r*.119,0.,0.),r*.972,r*.064,0,n,8)
    arc('steel',(r*.131,0.,0.),r*.91,r*.014,0,n,6)
    rect=stock(('dial',kind),lambda:dial_paper(kind))
    circle('faceInk',0.,r*.883,rect,sides=n)
    for s in (-1.,1.):head(.013*r,.114*r*s,-.221*r,.029*r,25.+48.*s)
    # The lens has a shallow crown. Looking across it changes the reflection.
    circle('faceLens',r*.159,r*.898,depth=r*.048,sides=n)
    if kind not in ('indicator','load','stage'):
        Z('rubber',-.278*r,0.,r*.991,r*.074,r*.106,11)
        Z('wire',-.278*r,0.,r*1.046,r*.063,r*.076,11)
    if kind=='indicator':
        for a in [-44.,44.]:
            with local((0.,0.,0.),a,0):
                B('merlot',r*.158,0.,r*.91,r*.068,r*.061,r*.18,r*.019)

def gauge(x,y,z,r=8.,yaw=90.,value=0.,kind='pressure',back=.52,dynamic=False):
    with local((x,y,z),yaw):
        dial_case(r,kind,back,r<=6.)
        if not dynamic:
            with local((0.,0.,0.),value,0):needle(r)
def stem(x,y,lower,center,r,base='steel',thread=5):
    # An actual welded boss, ferrules and a shank meeting the bottom of the
    # case. The stem length varies with the underlying branch.
    end=center-r*.925
    assert end>lower+1.,(lower,center,r)
    rad=min(2.85,max(1.19,r*.192))
    Z(base,x,y,(lower+end)*.5,end-lower,rad,16)
    Z('iron',x,y,lower+.48*rad,rad*1.46,rad*2.17,16)
    arc('zinc',(x,y,lower+.081*rad),rad*2.13,rad*.22,2,25,6)
    Z('nickel',x,y,lower+1.62*rad,rad*1.29,rad*1.83,6)
    Z('nickel',x,y,end-1.58*rad,rad*1.94,rad*1.49,6)
    Z('steel',x,y,end-.45*rad,rad*1.11,rad*1.33,12)
    Z('wire',x,y,end-2.59*rad,rad*.185,rad*1.36,16)
    for k in range(thread):
        zz=end-(2.88+k*.29)*rad
        if zz>lower+2.27*rad:Z('zinc',x,y,zz,rad*.15,rad*1.104,15)
def adapter(x,y,z,r,yaw=90,reach=25.):
    with local((x,y,z),yaw):
        X('nickel',-reach*.5,0.,0.,reach,r*.147,12)
        for dist,mat in [(.518*r,'iron'),(.683*r,'nickel'),(reach*.82,'zinc')]:
            X(mat,-dist,0.,0.,.147*r,r*.238,6)
        X('steel',-reach,0,0,r*.21,.44*r,18)
def live(key,no,brake,x,y,z,r,angle,phase,decay,kind):
    # Both the spindle and needle decelerate with the machine on power loss.
    # Each indicator has its own units, sweep and supporting panel.
    r=min(r,15.8)
    with local((x,y,z),90.):
        B('darkSteel',-13.,0.,0.,13.,r*2.47,r*2.47,.92)
        B('slat',-6.62,0.,0.,1.75,r*2.46,r*2.45,.65)
        for p in [-1.,1.]:
            for v in [-1.,1.]:head(-5.71,1.076*r*p,1.078*r*v,.51,31.*p*v)
        dial_case(r,kind,back=.68)
        degree=angle/156.*(sweep(kind,100)-sweep(kind,0))
        rotation=[8,0,degree,phase,*np.round(g.basis[:,0],4).tolist()]
        with surface(key,3460,False,motion=motor(no,rotation,brake,0,decay),pivot=(0.,0.,0.)):
            with local((0.,0.,0.),sweep(kind,0),0):needle(r)

def handlewheel(x,y,z,r=14.,yaw=90.,m='signal',shaft=24.,spokes=4):
    with local((x,y,z),yaw):
        gage=min(2.47,max(1.15,r*.096))
        # Slight dish in the cast spokes. A plated central nut and boss
        # follow the shaft. The wheel can still be mounted as a moving part.
        X('steel',-shaft*.5,0.,0.,shaft+3.,gage*1.21,14)
        X('iron',-4.41,0.,0.,6.66,gage*2.61,17,r2=gage*1.92)
        X(m,-.67,0.,0.,4.79,gage*2.26,17)
        for i in range(spokes):
            a=i*360./spokes
            with local((0.,0.,0.),a,0):
                tube(m,(-1.51,0.,r*.076),(.11,0.,r),gage*1.13,10,r2=gage*.728)
                Z(m,.14,0.,r-.81,2.72,gage*.991,10)
        arc(m,(0.,0.,0.),r,gage,0,42 if r<18 else 60,8)
        X('darkSteel',1.79,0.,0.,.73,gage*1.98,22)
        X('zinc',2.47,0.,0.,1.22,gage*1.953,22)
        X('nickel',3.73,0.,0.,2.56,gage*1.499,6)
        X('steel',5.11,0.,0.,.84,gage*1.06,14)
        B('iron',5.632,0.,0.,.22,gage*1.13,.49)
