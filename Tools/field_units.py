"""Bench utilities. Each guard, telltale, source and control is addressable on its own."""
from field_arch import *
def info_window(n,bit,x,y,z,before,after,yaw=90,width=112,height=26,kind='kelp',bad='gold',far=2760):
    key='S%02d · %s (%s)'%(n,after,bit)
    for ready in [0,1]:
        with surface(key+str(ready),far,False,family(n,bit*ready,bit*(1-ready))):
            poster(after if ready else before,x,y,z,width,height,yaw,kind if ready else bad)
def line_loto(n,x,y,z=125,yaw=90,cut=1,secured=2,label=0,code='QC'):
    with local((x,y,z),yaw):
        isolation(0,0,0,0,code+'-%02d'%n)
        if n==8:cut=4096
        if cut==secured:
            cut=4096
            if n in (9,12,22):secured=8192
        move=motor(n,[7,0,90.,0.,*np.round(g.basis[:,0],4).tolist()],brake=cut,seconds=.54)
        with surface('S%02d · rotary disconnect'%n,3030,True,motion=move,pivot=(18,0,-3)):
            B('red',18.6,0,-3,5.1,5.6,20,1.)
            B('stemRed',21.2,0,-3,1.3,3.65,19,.52)
            B('paper',22.,0,3.,.52,1.4,5.)
            X('iron',21.24,0,-3.,2.,1.72,8)
            X('zinc',22.3,0,-3.,.5,1.28,6)
        for k in [0,1]:
            with surface('S%02d · electrical state %d'%(n,k),3030,True,family(n,k*cut,(1-k)*cut)):
                from field_instruments import legend
                B('iron',12.5,0,14.2,2.32,19.,7.38,.72)
                legend('OFF' if k else 'ON',13.73,0,14.2,18.5,6.94,0,'green' if k else 'gold')
                X('greenGlow' if k else 'tail',12.3,13,18,2.,1.6,8)
        if secured and n!=8:
            from field_items import latched_lock
            base=25. if n==14 or n==19 else 24.
            h=-13. if n==14 else -11.
            with surface('S%02d · latch plate'%n,2600,True):
                X('zinc',base-5.2,-1.,h+3.81,11.63,.94,9)
                B('iron',base-9.,-1.,h+2.,4.,7.,9.,.82)
            with surface('S%02d · key custody'%n,2600,True,family(n,secured)):
                with local((base,-1.,h),-90.):latched_lock(0.,0.,0.,not label)
        if label:
            with surface('S%02d · status tag'%n,2610,True,family(n,label,256)):
                poster('정비 중\n조작 금지',22.4,14.,-21.,18,23,0,'red',t=.8)
def drum(x,y,z=0,col='ram',capped=True,r=31,h=91):
    with local((x,y,z)):
        Z(col,0,0,h*.5,h,r,14)
        for t in [1,h*.333,h*.666,h-1]:Z('zinc',0,0,t,2.,r+1,14,cap=False)
        B('chalk',0,r-.6,h*.47,r*.79,3,h*.21)
        B('cargo',0,r+1.3,h*.527,r*.68,.88,h*.05)
        if capped:Z('nickel',.55*r,0,h+1,2.,r*.136,9)
        else:Z('shadow',0,0,h+.15,1.2,.934*r,14)
def power(x,y,z,yaw=0,m='ocean',s=1.):
    from field_hardware import induction
    induction(x,y,z,yaw,m,s)

def ventilator(rotor=True):
    # The hand-carried housing and the ventilator on the floor are the same model.
    B('slat',0,0,3.35,46.,39.,6.7,1.21)
    for dx in (-19.,19.):
        for dy in (-14.,14.):B('wire',dx,dy,1.53,8.3,6.,3.08,.61)
    Y('saffron',0,0,25.,35.,21.,30)
    Y('shadow',0,17.,25.,2.,20.8,28)
    Y('darkSteel',0,18.3,25.,1.55,19.25,28)
    for j in [-1,1]:
        ring('wire',(0,j*17.,25.),20.1,22.47,4.,1,28)
        B('rail',j*12.,0,46.,3.,4.2,9.,.48)
        Y('zinc',j*12.,2.,48.,1.35,1.16,6)
        for x in range(0 if j<0 else 180,180 if j<0 else 360,30):
            with local((0,21.,25.),x,1):
                B('rail',0,.68,12.,.53,.62,17.5)
                if x%60==0:Y('zinc',0,.83,20.6,2.5,1.,6)
    X('wire',0,0,51.,29.,1.75,13)
    for y0 in (-10.,-6,8):ring('amber',(0,y0,25.),20.4,21.82,1.5,1,28)
    for r in (4.,10.,15.,19.,21.):ring('darkSteel',(0,22.12,25.),r-.33,r+.32,.68,1,29)
    Y('signal',0,22.18,25.,1.65,4.42,16)
    if rotor:fan_vanes()
def fan_vanes():
    for angle in range(0,360,72):
        with local((0,20.,25.),angle,1):
            B('nickel',0,0,11.,6.33,1.36,15.12,.67)
            B('alu',2.38,.66,13.5,3.16,.56,9.,.27)
            B('stripe',0,.81,16.75,6.56,.44,2.2,.12)
def blower(n,bit,x,y,z=0,angle=0,tip=(59,-160,62)):
    with local((x,y,z),angle):
        with surface('S%02d · extraction'%n,3490,True,family(n,bit)):
            ventilator(False)
            c=np.array([0,-17,25])
            f=np.array(tip)
            m=(c+f)*.5+np.array([0,-15,12])
            g0=(f-c)*.5
            path=[np.array(c)*(1-u)**2 + 2*u*(1-u)*m + u*u*f for u in np.linspace(0,1,11)]
            hose('cargo',path,20.5,15)
            for i in range(1,10):
                tube('dark',path[i],path[i]+(path[i]-path[i-1])*.104,21.5,15,cap=False)
            hit(0,0,26,46,41,52,trace=3)
            poster('환기 유지',0,20.3,3.4,29,5.8,90,'kelp',t=.6)
        with surface('S%02d · forced ventilation'%n,3380,True,family(n,bit),motor(n,spin(1,433,(0,20,25)),0,bit,1.49)):
            fan_vanes()
def workbench(x,y,z=0,w=263,d=114,h=91,m='rail',cap='sand',shelf=True):
    with local((x,y,z)):
        for q in [-1,1]:
            for t in [-1,1]:
                B(m,q*(w/2-8),t*(d/2-8),h*.5,8,8,h)
                B('iron',q*(w/2-8),t*(d/2-8),3.5,13,13,6)
        B(m,0,0,h-12,w-9,d-8,12)
        B(cap,0,0,h-3,w,d,6,1.)
        if shelf:B(m,0,0,24,w-10,d-11,4)
        hit(0,0,h/2,w,d,h,trace=2)
def duct(x,y,z,axis=0,d=239,r=21,col='alu',gap=149):
    from field_hardware import airflow
    airflow(x,y,z,axis,d,r,col,gap)

def storage(x,y,z,r=116,h=434,m='ice',label='',code='A'):
    from field_hardware import silo
    silo(x,y,z,r,h,m,label,code)

def cart(x,y,z=0,w=154,d=98,color='teal'):
    with local((x,y,z)):
        B(color,0,0,24,w,d,12,1)
        for k in [-1,1]:
            Y('wire',-w*.36,k*d*.381,11,9.,11.,11)
            Y('wire',w*.36,k*d*.381,11,9.,11.,11)
            B('slat',-w*.45,k*d*.41,56,4,4,88)
        B('slat',-w*.45,0,99,5,d*.835,6)
        hit(0,0,44,w,d,88,trace=3)
def locker(x,y,z=0,w=109,m='skyblue',caption='보호구'):
    with local((x,y,z)):
        solid(m,0,0,93,w,76,186,2.)
        for s in [-1,1]:
            B('rail',s*w*.245,39,96,w*.46,2,168)
            B('ice',s*w*.245,41,96,w*.44,2,164)
            B('darkSteel',s*9.,45,91,3,4,24)
            for k in range(4):B('rail',s*w*.245,42.55,144+k*5,w*.27,2,2.6)
        poster(caption,0,47,121,w*.81,21,90,'kelp')
def lane_stop(x,y,z=0,w=221,yaw=0):
    with local((x,y,z),yaw):
        for s in [-1,1]:B('saffron',s*(w*.5-8),0,39,12,12,78)
        B('saffron',0,0,72,w,14,14)
        for xx in np.arange(-w*.46,w*.48,43):B('shadow',xx,0,72,18,14.5,14.5)
        hit(0,0,38,w,14,76,trace=3)
def led(n,xx,yy,zz,mask=1):
    for i in range(2):
        with surface('S%02d · status %d'%(n,i),2490,True,family(n,i*mask,(1-i)*mask)):
            lantern(xx,yy,zz,'greenGlow' if i else 'tail')
def work_cells(n,x,y,w,d):
    c=BOOK['cases'][n-1]
    rim(x,y,w,d,'street',.652,9)
    for a in (-1,1):
        for b in (-1,1):surface_xy('chalk',x+a*(w*.5-24),y+b*(d*.5-5),.767,45,11.)
    chart('machine',x,y,w-57,d-31)
