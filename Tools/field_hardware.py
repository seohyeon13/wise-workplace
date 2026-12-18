"""Mechanical details in centimetres for the mainland factories and shipyard.
Bodies, mating surfaces and anchor hardware are real, independent meshes.
The nameplates describe fictional scene props, never actual machine ratings.
"""
from field_mesh import *
from field_instruments import legend,head,data_plate,gauge,stem,handlewheel

def stud(x,y,z,r=1.,axis=2,sign=1,full=False):
    # Flanged washer, hex body and the last turn of the male thread.
    p=np.array((x,y,z))
    d=np.eye(3)[axis]*(sign*r)
    if full:
        tube('darkSteel',p-.04*d,p+d*.22,r*1.37,11)
        tube('zinc',p+.22*d,p+d*.38,r*1.29,12)
    tube('nickel',p+d*(.35 if full else -.088),p+1.04*d,r,6)
    if full:
        tube('steel',p+1.02*d,p+1.22*d,r*.926,6,r2=r*.81)
        tube('tool',p+1.22*d,p+1.53*d,r*.579,9)
        tube('zinc',p+1.51*d,p+1.62*d,r*.57,9,r2=r*.497)
def hold_down(x,y,z,w,d,thick=2.8,m='rail',r=1.65,grout=False,hero=False):
    foot=thick
    if grout:
        foot+=7.4
        B('cement',x,y,z+3.7,w+6.7,d+6.7,7.4,1.31)
    B('rubber',x,y,z+foot-thick+.095,w-.2,d-.2,.55)
    B(m,x,y,z+foot-.5*thick, w,d,thick,.49)
    for i in (-1,1):
        for j in (-1,1):
            stud(x+i*w*.372,y+j*d*.356,z+foot,r,full=hero)
    return z+foot

def joint(x,y,z,r=12.,axis=0,m='iron',count=8,hero=False,ratio=None,phase=None,skip=-1):
    f=(X,Y,Z)[axis]
    center=np.array([x,y,z],float)
    v,p,q=np.roll(np.eye(3),-axis,axis=0)
    outer=ratio*r if ratio else r+min(14.8,max(3.71,5.+.335*r))
    rr=(r+outer)*.5
    s=min(4.87,max(1.16,r*.198))
    gasket=max(.27,min(.947,s*.25))
    n=40 if hero else (22 if r>10 else 16)
    f('rubber',x,y,z,gasket+.102,outer-.22,n,cap=False)
    for side in (-1.,1.):
        offset=v*side
        pos=center+offset*(gasket*.5+.5*s)
        f(m,*pos,s,outer,n)
        f('steel',*(pos+offset*s*.295),s*.12,outer+.048,n,cap=False)
        if hero:
            b=center+offset*(gasket*.5+s)
            tube(m,b,b+offset*2.48,r*1.22,n,r2=r*1.037,cap=False)
            arc('iron',b+offset*2.57,r,.34,axis,n,5)
    # Leave one position clear where the mechanic's own fastener is animated.
    for j in range(count):
        if j==skip:continue
        a=(math.pi/count if phase is None else phase)+j*math.tau/count
        b=center+(p*math.cos(a)+q*math.sin(a))*rr
        radius=(outer-r)*(.202 if hero else .18)
        stud(*(b+v*(s+.5*gasket)),radius,axis,1,hero)
        if hero:stud(*(b-v*(s+.5*gasket)),radius,axis,-1,False)
def bend(col,points,radius,fillet,n=20,k=7):
    path=np.asarray(points,float)
    pts=[path[0]]
    for a,b,c in zip(path,path[1:],path[2:]):
        u=float(np.linalg.norm(b-a));v=float(np.linalg.norm(c-b))
        if u<1e-4 or v<1e-4:raise ValueError(('pipe segment',a,b,c))
        r=min(.492*u,.492*v,fillet)
        p=b+r*(a-b)/u;q=b+r*(c-b)/v
        for t in np.linspace(0.,1.,k+1):
            pts.append(p*(1-t)**2+2*(1-t)*t*b+t**2*q)
    hose(col,pts+[path[-1]],radius,n)
def socket_end(x,y,z,r=2.5,axis=2,sign=-1):
    center=np.asarray((x,y,z),float)
    d=np.eye(3)[axis]*r*sign
    for a,b,m,w,n in ((0.,.39,'darkSteel',1.24,13),(.39,.96,'nickel',1.12,6),
                     (.96,1.58,'iron',.97,10),(1.54,2.,'zinc',1.08,6),(2.,2.32,'wire',.87,12)):
        tube(m,center+d*a,center+d*b,r*w,n)
def bearing(x,y,z,r,axis=0,col='rail',n=20):
    f=(X,Y,Z)[axis]
    f(col,x,y,z,r*.62,r,n)
    f('iron',x,y,z,r*.773,r*.84,n)
    f('zinc',x,y,z,r*.8,r*.706,n)
    f('rubber',x,y,z,r*.88,r*.62,n)
    f('nickel',x,y,z,r*1.19,r*.474,n)
    f('iron',x,y,z,r*1.23,r*.381,n)
    f('steel',x,y,z,r*1.36,r*.256,6)
def operator(x,y,z,r,colour='emerald',style='round',tag='',tagZ=0.,front=0):
    # Door normal is +X. The black seat separates the plated rim from the
    # lens. The exposed face is just proud of the polished metal ring.
    with local((x,y,z),front):
        if tag:legend(tag,.11,0.,tagZ or 2.21*r,4.05*r,1.23*r,0,'paper',raised=.11)
        X('wire',.103*r,0.,0.,.25*r,1.09*r,15)
        X('zinc',.289*r,0.,0.,.196*r,1.029*r,16)
        X('chrome2',.477*r,0.,0.,.32*r,r,18,r2=.898*r)
        X('darkSteel',.623*r,0.,0.,.156*r,r*.793,16)
        if style=='selector':
            X('rubber',.975*r,0.,0.,.582*r,.753*r,16)
            with local((0.,0.,0.),-27.,0):
                B('wire',1.456*r,0.,-.051*r,.784*r,.615*r,1.998*r,.096*r)
                B('paper',1.864*r,0.,.551*r,.035*r,.14*r,.584*r)
        elif style=='mushroom':
            X('lemon',.11*r,0.,0.,.24*r,r*1.79,22)
            X('wire',.891*r,0.,0.,.7*r,.785*r,16)
            X('merlot',1.207*r,0.,0.,.626*r,1.13*r,20,r2=1.289*r)
            X('signal',1.598*r,0.,0.,.493*r,1.294*r,20,r2=1.234*r)
            X('stemRed',1.924*r,0.,0.,.184*r,1.222*r,20,r2=1.067*r)
        else:
            X(colour,.782*r,0.,0.,.344*r,.696*r,18,r2=r*.655)
            X(colour,.977*r,0.,0.,.087*r,r*.65,18,r2=r*.52)
            if style=='on':B('paper',1.03*r,0.,0.,.035*r,.104*r,.566*r,.015*r)
            if style=='off':ring('paper',(1.032*r,0.,0.),.246*r,.328*r,.03*r,0,16)

def enclosure(x,y,z,w,h,m,yaw,code,light='emerald',display=True,tag=True):
    # A folded door and a dark gasket overlap the body instead of sharing a
    # planar face. Mounted units share centrelines with the original sensors.
    with local((x,y,z),yaw):
        B(m,-12.42,0,0,19.8,w-1.,h-1.05,1.11)
        B('rubber',-2.49,0,0,1.39,w-.82,h-.82,.45)
        B(m,-.849,0,0,1.879,w,h,.65)
        for side in [-1,1]:
            Z('iron',-2.26,-w*.493,side*.297*h,10.7,1.57,10)
            Z('nickel',-2.26,-w*.493,side*.297*h,5.67,1.648,10)
            for s in [-1,1]:
                B('steel',-1.637,-w*.481,side*.297*h+4.03*s,3.96,3.71,2.46,.39)
            head(.16,side*.442*w,-.453*h,.541,0.,cross=True)
        for q in (-.273,.074,.275):
            socket_end(-10.,q*w,-.485*h,1.54)
        X('nickel',.26,w*.434,-.12*h,1.63,1.96,14)
        X('wire',1.27,w*.434,-.12*h,.5,1.39,15)
        X('nickel',1.43,w*.434,-.12*h,.49,1.029,9)
        B('rubber',1.706,w*.434,-.12*h,.17,.34,1.12)
        # The site monitor occupies the upper recess. A separate layer may
        # replace it with an animated readout during a scenario.
        hh=min(.341*h,w*.438)
        B('rubber',.689,0,.139*h,1.84,.811*w,hh+2.,.86)
        B('iron',1.54,0,.139*h,1.2,.789*w,hh+1.48,.49)
        B('wire',2.16,0,.139*h,.41,.728*w,hh-.74,.14)
        if display:
            legend(code,2.42,0,.139*h,.673*w,hh-3.6,0,'black','CONTROL     /     LOCAL',.041)
        for q in (-1,1):
            for v in (-1,1):head(2.21,.38*w*q,.139*h+v*hh*.463,.418,0.)
        if tag:legend('현장 제어반',.13,.124*w,.397*h,.493*w,min(.098*h,.13*w),0,'metal')
        for i in range(5):B('darkSteel',.309,-.29*w,h*(.352+i*.019),.209,.18*w,.607)
        # The legend and centre distances leave the thumb clear of the next switch.
        radius=min(w*.043,h*.038,3.28)
        for j,(col,k,t) in enumerate([(light,'on','기동'),('stemRed','off','정지'),('wire','selector','선택'),('amber','round','확인')]):
            operator(.147,(1.5-j)*.194*w,-.224*h,radius,col,k,t,min(h*.083,7.8))
        for v in range(6):
            span=.077*w
            B('rubber',.169,(v-2.5)*.093*w,-.391*h,.245,span,2.44)
            B('iron',.487,(v-2.5)*.093*w,-.39*h,.51,span-.59,1.82,.185)
        for v,c in enumerate(('wire','emerald','amber')):
            X('iron',.437,-w*.337,-(.32+v*.038)*h,.86,1.16,11)
            X(c,.954,-w*.337,-(.32+v*.038)*h,.44,.871,11,r2=.79)
def cutoff(x,y,z,yaw,code):
    # Isolator base keeps the existing player-operated disc and lock points.
    with local((x,y,z),yaw):
        B('light',-.542,0,0,20.05,35.88,47.8,1.16)
        B('rubber',9.671,0,0,1.15,35.02,47.2,.48)
        B('ivory',10.58,0,0,1.39,36.02,47.88,.56)
        for p in (-1.,1.):
            socket_end(-2.,6.3*p,-23.7,2.1)
            for v in (-1.,1.):head(11.34,p*15.11,v*20.7,.767,0.,cross=True)
        legend(code,11.34,0,-18.6,21.,5.37,0,'metal')
        X('darkSteel',11.46,0,-2.68,.67,11.85,24)
        X('lemon',12.44,0,-2.68,1.49,11.54,24)
        X('iron',13.92,0,-3.,2.25,7.041,21,r2=6.84)
        X('merlot',15.,0,-3.,2.88,6.37,22)
        X('signal',17.,0,-3.,3.2,5.65,20,r2=5.26)
        X('iron',18.57,0,-2.5,1.3,1.29,10)
        for a in range(-90,91,15):
            with local((13.35,0,-2.68),a,0):
                B('iron',0,0,9.36,.154,.362 if a%45 else .635,1.11)
def airflow(x,y,z,axis,d,r,col='alu',gap=149):
    f=(X,Y,Z)[axis]
    cnt=32 if r>=34 else 20
    f(col,x,y,z,d,r,cnt)
    rim=min(2.3,.079*r)
    for i,t in enumerate(np.linspace(-d*.5+3.7,d*.5-3.7,max(2,1+round(d/gap)))):
        v=[x,y,z];v[axis]+=t
        f('iron',*v,3.92,r+.75*rim,cnt,cap=False)
        for s in [-1.,1.]:
            q=v.copy();q[axis]+=s*1.49
            f('zinc' if col in ('alu','zinc','slat') else col,*q,1.71,r+rim,cnt,cap=False)
    # The longitudinal seam follows the duct, with radial offsets at collars.
    delta=np.eye(3)[axis]*(d*.496)
    p=np.array([x,y,z],float)+np.eye(3)[(axis+1)%3]*r
    tube('zinc',p-delta,p+delta,.422,6,cap=False)

def induction(x,y,z,yaw=0,m='ocean',s=1.,plate=True):
    # Axial cooling fins, fan shroud on the non-drive end, opposed feet,
    # cast front bearing shield, keyway and the separate terminal compartment.
    with local((x,y,z),yaw):
        g.basis*=s
        X(m,0.,0.,0.,66.,21.1,24)
        X('darkSteel',-35.82,0,0,15.,21.5,24)
        X(m,-39.82,0.,0.,16.9,23.97,24,cap=False)
        X(m,-47.81,0.,0.,3.2,23.97,24,r2=21.34)
        X('wire',-49.51,0.,0.,.68,19.2,24)
        for q in np.arange(-16.,17.,2.88):
            w=math.sqrt(19**2-q**2)*2.
            B('rail',-50.,q,0.,.82,.825,w)
            B(m,-50.61,0.,q,.774,w,.91)
        X(m,-51.3,0.,0.,.88,5.42,16)
        for k in range(28):
            a=360.*k/28.
            with local((0.,0.,0.),a,0):
                if a<=120. or a>=240.:
                    B(m,0.,0.,22.73,61.,.97,4.86)
                    B(m,34.,0.,16.3,4.72,.96,10.4)
        for d in (-1.,1.):
            with local((0.,d*18.7,-22.8)):
                B(m,1.,d*4.83,-1.22,60.,13.82,5.64,.734)
                B(m,1.,d*.85,4.28,56.,4.72,10.5)
                for j in (-1.,1.):stud(j*22.,7.21*d,1.61,1.974)
        # A thick annular joint and a raised front bearing face.
        X(m,31.,0.,0.,4.09,23.79,24)
        X(m,33.5,0.,0.,2.88,22.38,24,r2=20.92)
        X(m,35.98,0.,0.,3.21,13.94,22,r2=12.61)
        for angle in [45.,135.,225.,315.]:
            with local((0.,0.,0.),angle,0):
                X(m,31.,0.,20.98,9.,3.41,10)
                stud(35.3,0.,20.98,1.76,0)
        X('iron',37.26,0.,0.,1.05,9.85,18)
        X('nickel',38.26,0.,0.,2.08,8.58,16)
        X('rubber',39.68,0.,0.,1.26,6.74,16)
        X('steel',52.8,0,0,26.72,5.42,17)
        B('nickel',55.,0.,5.71,17.2,2.05,1.31)
        X('iron',66.36,0.,0.,.82,1.54,10)
        B(m,4.,0.,26.38,30.58,28.,13.73,1.36)
        B('wire',4.,0.,32.55,31.46,28.63,.92)
        B(m,4.,0.,34.26,32.46,29.74,2.97,.71)
        B(m,4.,0.,35.85,25.,22.,1.2,.49)
        for j in (-1.,1.):
            for k in (-1.,1.):stud(4.+13.3*j,11.81*k,35.73,1.29)
            Y(m,4.+6.4*j,14.31,27.,2.71,3.53,6)
            Y('iron',4.+6.4*j,15.9,27.,1.17,2.28,10)
        ring(m,(-20.,0.,27.),2.76,4.74,3.8,1,15)
        B(m,-20.,0.,22.48,8.21,4.34,4.83)
        if plate:
            B('iron',0.,23.96,4.3,23.,2.49,11.71,.394)
            data_plate('M-4P','INDUCTION MOTOR',[('형식','3 PH   /   TEFC'),('프레임','SF  180 M'),('제조번호','4208  0967'),('모델','IM-B3')],0.,25.27,4.3,20.3)
def access_rungs(x,y,z,to,yaw,protection=True):
    with local((x,y,z),yaw):
        h=to-z
        for j in (-1.,1.):
            B('zinc',21.,23.45*j,.5*h,6.45,1.61,h+1.5)
            for k in np.arange(9.,h-8.,143.):
                B('rail',10.,23.45*j,k,21.75,3.21,5.85)
                B('steel',.35,23.45*j,k,2.51,8.37,12.74)
        for u in np.arange(4.,h-10.,29.):Y('steel',21.,0.,u,47.,1.37,10,cap=False)
        if h>312 and protection:
            for u in np.linspace(205.,h-7.,max(2,round((h-204.)/117.))):
                ring('zinc',(46.,0.,u),34.4,35.69,4.38,2,18,259.,-129.5)
            for angle in [-111.,-63.,0.,63.,111.]:
                with local((46.,0.,0.),angle):
                    B('zinc',35.,0.,.5*(205.+h-7.),1.12,4.06,h-212.)
def silo(x,y,z,r,h,m,label,code):
    with local((x,y,z)):
        grain=label=='원곡'
        n=60 if grain else 42
        # The plinth is a separate casting; narrow bands throw shadows onto
        # the skin. Only the grain silos use a rolled corrugated wall.
        Z('cement',0,0,8.,16.,r*1.067,n)
        Z('slat',0,0,18.3,6.,r*1.042,n)
        Z('iron',0,0,22.,3.,r*1.025,n,cap=False)
        if grain:
            Z('zinc',0.,0.,h*.5,h,r-2.23,n)
            # Low flange resists distortion at the transition to the roof.
            Z('iron',0,0,h-5.,12.,r+3.39,n)
            Z('alu',0,0,h+57.,116.,r+2.12,n,r2=r*.175)
            Z('steel',0,0,h+118.,13.,r*.181,28)
            for t in np.arange(0.,360.,15.):
                with local((0.,0.,0.),t):
                    tube('steel',(r,0.,h+2.),(.17*r,0.,h+115.8),2.72,6,cap=False)
                    if int(t)%45==0:
                        with local((.692*r,0.,h+50.),26.7,1):
                            B('iron',0.,0.,0.,53.,31.,23.,2.2)
                            B('slat',0.,0.,11.34,57.,36.,5.,1.54)
            with surface('Silo shells '+code,6832,True):
                a=np.linspace(0.,math.tau,45)
                u=np.linspace(21.,h-6.,1+4*round((h-26.)/17.2))
                rad=r-.612+1.589*np.sin(np.arange(len(u))*math.pi/2.)
                # Sampled curve shares normal directions on both flanks.
                pts=np.stack((rad[:,None]*np.cos(a),rad[:,None]*np.sin(a),u[:,None]*np.ones_like(a)),axis=-1)
                g.skin('zinc',pts,True)
                for t in np.arange(0.,360.,30.):
                    with local((0.,0.,0.),t):
                        B('steel',r+1.,0.,(h+19.)*.5,6.65,9.77,h-22.)
                        B('alu',r+4.,0.,(h+19.)*.5,2.13,11.52,h-22.)
                        B('darkSteel',r+4.39,0.,32.,5.36,17.39,21.)
                        stud(r+11.42,0.,16.,2.44)
                for zz in np.linspace(34.,h-22.,10):
                    Z('steel',0.,0.,zz,3.1,r+1.61,n,cap=False)
                for side in (-1.,1.):
                    with local((0.,0.,0.),90.):
                        B('iron',r,side*75,h*.672,28.,6.,41.)
                poster(code+'   '+label,0,r+13.9,h*.67,r*.642,44,90,'navy')
                Y('iron',0.,r+2.,108.,12.,49.,32)
                Y('alu',0.,r+9.,108.,4.,46.,32)
                Y('steel',0.,r+11.,108.,3.,39.,30)
                for j in range(12):
                    a=j*math.pi/6
                    stud(42*math.sin(a),r+11.25,108.+42*math.cos(a),1.8,1)
                Y('iron',0.,r+15.,108.,6.,14.,18)
                legend('GRAIN',0.,r+18.2,108.,22.,7.,90,'metal')
                if code in ['G01','G04']:
                    with local((0.,0.,0.),114.):access_rungs(r+2.,0.,62.,h+84.,0.,True)
        else:
            Z(m,0.,0.,.5*(h+20.),h-20.,r,n)
            for u in [.085,.31,.587,.908,.986]:
                Z('slat',0,0,u*h,4.11,r+2.24,n,cap=False)
                Z('nickel',0,0,u*h+1.83,1.,r+2.61,n,cap=False)
            Z(m,0,0,h+13.5,27.,r,n,r2=r*.39)
            Z('iron',0,0,h+28.7,6.3,r*.397,27)
            Z('zinc',0,0,h+33.7,6.,r*.406,27)
            for i in range(16):
                a=math.tau*i/16.
                stud(.363*r*math.cos(a),.363*r*math.sin(a),h+36.7,1.8)
                stud(1.029*r*math.cos(a),1.029*r*math.sin(a),21.3,2.63)
            bend('slat',[(.567*r,0.,h+7.),(.567*r,0.,h+68.),(.876*r,0.,h+68.),(.876*r,0.,h+52.)],r*.058,12.,15)
            Z('iron',.876*r,0.,h+51.,5.,r*.081,15)
            # Level glass: isolation fittings, a bottom rail and a backing strip.
            with local((0.,0.,0.),49.):
                B('steel',r+1.65,0.,.51*h,4.5,14.9,h*.749)
                for v in [.141,.878]:
                    X('darkSteel',r+4.57,0.,h*v,12.5,7.45,15)
                    X('nickel',r+10.86,0.,h*v,2.53,5.69,14)
                    Z('iron',r+9.,0.,h*v,11.,4.,6)
                Z('rubber',r+8.,0.,h*.509,h*.735,2.83,14)
                Z('teal',r+8.,0.,h*.349,h*.411,2.963,14)
                for i in range(31):
                    B('ivory',r+4.1,4.54,h*(.171+i*.0222),.79,4.61 if i%5==0 else 2.31,.69)
            for p in (-1.,1.):Y('iron',p*r*.358,r-3.2,h*.659,r*.156,3.68,9)
            if label:poster(code+'   '+label,0,r+4.2,h*.66,r*1.03,min(43,r*.32),90,'navy')
            data_plate(code,'공정 저장조',[('공정',label),('기기','STORAGE VESSEL'),('자산번호','04 - '+code),('제작','SF  PROCESS')],0.,r+.88,h*.363,32.)
        hit(0,0,h*.5,r*1.82,r*1.82,h,trace=2)
        chart('round',0,0,2*r,2*r,0,'','tank')

def canister(x,y,z,h=154.,r=12.,m='teal',fill='brass',cap=False,low=True):
    # A spun shoulder is a succession of tangent radii. Body size is the
    # diameter of the vessel, not a bounding box around valve and shroud.
    with local((x,y,z)):
        n=27 if low else 36
        curve=[(.0,.82),(.08,.937),(.19,.987),(.32,1.)]
        for j,(v,q) in enumerate(curve[:-1]):
            b,w=curve[j+1]
            Z(m,0,0,.5*(v+b)*r,(b-v)*r,q*r,n,r2=w*r,cap=j==0)
        Z(m,0.,0.,.5*(h-r*.79),h-r*1.43,r,n,cap=False)
        for j,(t,t2,a,b) in enumerate(((0,.19,1.,.981),(.19,.37,.981,.91),(.37,.54,.91,.766),(.54,.89,.766,.319),(.89,.93,.319,.282))):
            Z(m,0.,0.,h+(t*.5+t2*.5-1.11)*r,(t2-t)*r,a*r,n,r2=b*r,cap=j==4)
        Z('iron',0.,0.,h-.096*r,.21*r,.341*r,n)
        Z('steel',0.,0.,h+.018*r,.071*r,.268*r,n)
        if cap:
            Z(fill,0.,0.,h+.51*r,1.06*r,.501*r,16)
            Z(fill,0,0,h+1.19*r,.3*r,.504*r,16,r2=.27*r)
            for v in [-1.,1.]:Y('wire',0.,v*.436*r,h+.54*r,.106*r,.206*r,16)
            return
        Z(fill,0.,0.,h+.15*r,.33*r,.241*r,6)
        B(fill,0.,0.,h+.474*r,.433*r,.492*r,.597*r,.072*r)
        Y(fill,0.,.366*r,h+.49*r,.51*r,.191*r,12)
        Y(fill,0.,.69*r,h+.49*r,.215*r,.213*r,6)

def drypowder(x,y,z=0.,yaw=90.,sign=True,s=1.):
    with local((x,y,z),yaw):
        g.basis*=s
        if sign:
            B('signal',0.,0.,2.13,28.,33.,4.23,1.2)
            Z('signal',-11.,0.,49.,97.,1.41,9)
            legend('소화기',-10.,0,86.,34.,15.,0,'red',raised=.68)
        with local((0.,0.,4.2 if sign else 0.),-90):
            canister(0.,0.,0.,46.8,8.24,'red')
            Z('signal',0.,0.,2.36,3.52,8.5,23,cap=False)
            Z('wire',0.,0.,9.36,1.34,8.48,26,cap=False)
            B('merlot',0.,8.15,25.,10.74,.81,22.5,.47)
            legend('ABC',0.,8.65,32.,9.6,4.,90,'red')
            for i,k in enumerate(('paper','lemon','paper','paper','lemon','paper')):
                B(k,0.,8.62,28-i*2.,9.2-(i%2)*1.82,.286,.73)
            B('wire',0.,0.,50.4,5.,3.91,2.74,.49)
            X('nickel',-3.4,0.,50.6,5.,1.52,12)
            Y('steel',0.,2.74,49.6,3.,2.1,16)
            gauge(0.,5.28,49.6,1.74,90,13.)
            arc('nickel',(1.3,4.4,52.),1.32,.167,1,15,5)
            for a,m in [(-18.,'red'),(17.,'wire')]:
                with local((1.,0.,52.3),a,1):
                    B(m,5.31,0,0,13.71,2.68,1.2,.56)
                    Y('steel',0.,0.,0.,3.65,1.,12)
            cord('wire',[(-4.,0,50.6),(-26.,0,49.8),(-20.,0,39.),(-15.,0,25.),(-12.1,0,15.)],.96,8)
            tube('steel',(-12.1,0,15.),(-11.,0,11.),1.11,9)
            tube('wire',(-11.,0,11.),(-10.,0,7.),1.14,11,r2=1.53)
            B('wire',-9.1,0.,9.,4.27,2.48,1.4,.32)
