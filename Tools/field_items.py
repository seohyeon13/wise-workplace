"""Props for the practical assessment. Origins sit on their individual supports.
All sizes in centimetres. The same geometry is used in the world and the belt."""
from field_units import *
# id / label / surface height of grip / footprint width / depth / two hand spacing
SPEC={
 'lock':('자물쇠',9.,6.,4.,0.),'tag':('조작금지 표지',17.,14.,2.,0.),
 'can':('희석제 통',37.,24.,24.,0.),'rag':('오염된 천',3.,27.,22.,0.),
 'cloth':('불티 차단막',120.,56.,47.,44.),
 'guard':('방호덮개',25.,65.,17.,44.),'tape':('라인 테이프',7.5,15.,7.,0.),
 'fence':('접이식 펜스',93.,96.,41.,34.),
 'deck':('발판 모듈',16.,118.,36.,30.),'cover':('개구부 덮개',16.,118.,36.,30.),
 'roof':('통로 발판',16.,118.,36.,30.),'line':('안전대',21.47,22.,13.,0.),
 'fall':('추락주의 표지',20.,34.,6.,0.),'danger':('출입금지 표지',20.,34.,6.,0.),
 'stage':('이동식 발판',92.,81.,95.,50.),'rail':('작업대 난간',36.,68.,29.,47.),
 'shield':('차폐문',27.,65.,15.,43.),'seal':('새 연결부',7.,27.,15.,0.),
 'mop':('흡수 패드',6.,31.,23.,0.),'clamp':('고정구',13.,25.,16.,0.),
 'trestle':('코일 지지대',18.,146.,40.,32.),
 'hose':('처리 호스',25.,44.,22.,22.),'gas':('가스측정기',10.,9.,6.,0.),
 'air':('복합측정기',10.,9.,6.,0.),'co2':('산소·CO₂계',10.,9.,6.,0.),
 'test':('검전기',8.,8.,5.,0.),'therm':('표면 온도계',6.,8.,15.,0.),
 'breaker':('누전차단기',8.,11.,8.,0.),'cable':('교체 전선',23.,38.,15.,0.),
 'fan':('송풍기',51.,46.,36.,24.),'tool':('연마 지그',13.,37.,19.,23.),
 'sling':('정격 줄걸이',27.,36.,12.,0.),'pin':('안전핀',9.,9.,6.,0.),
 'dust':('방폭 집진기',91.,66.,58.,42.),'permit':('작업허가서',15.,24.,8.,0.),
 'check':('점검표',15.,24.,8.,0.),'mitt':('회수통',34.,30.,30.,0.),
 'strap':('하역용 슬링',26.,37.,19.,0.),'access':('출입 잠금쇠',10.,9.,4.,0.),
 'plug':('차단 커버',10.,19.,14.,0.),
 'marker':('안전콘',32.,35.,27.,0.),'gauge':('잔압계',3.8,12.,10.,0.),
}
def handrail(x,y,z,span,col='wire'):
    X(col,x,y,z,span,1.27,12)
    for k in (-1,1):
        Z('zinc',x+k*(span/2-1),y,z-2.26,5.3,1.03,9)
        Z('iron',x+k*(span/2-1),y,z-4.18,1.5,2.22,9)
def studs(x,y,z,r=1.25):
    Y('dark',x,y,z,.57,r*1.24,14)
    Y('zinc',x,y+.83,z,1.45,r,6)
    B('wire',x,y+1.56,z,r*1.22,.07,.28)
def pads(z,w,d):
    for i in (-1,1):
        for j in (-1,1):
            B('wire',i*(w/2-2),j*(d/2-2),z+.43,3.15,2.9,.91,.16)
def lock_shell(access=False):
    m='signal' if not access else 'amber'
    B(m,0.,0.,3.7,6.6,3.8,7.4,.62)
    B('iron',0.,0.,.36,5.65,3.78,.66,.19)
    for y in (-1,1):
        B('paper',0.,1.91*y,3.82,5.27,.17,4.26,.13)
        B('signal',0.,2.03*y,5.02,4.75,.12,.85)
        for j in range(3):B('wire',-.17,2.037*y,2.67+j*.62,4.12-j%2*1.25,.099,.22)
        Y('nickel',0.,2.01*y,1.14,.38,.62,11)
        B('dark',0.,2.21*y,1.09,.28,.09,.71)
    for x in (-2.15,2.15):
        Z('wire',x,0.,7.38,.31,.82,12)
        Z('iron',x,0.,7.59,.16,.6,12)
    for x in (-3.26,3.26):
        for j in range(5):B('oxide',x,0.,2.5+j*.66,.31,2.6,.32,.085)
def lock_hoop(lift=0.):
    # The non-removable leg remains engaged at all times.
    points=[(-2.15,0.,2.8),(-2.15,0.,10.)]
    for a in np.linspace(math.pi,0.,18):
        points.append((2.15*math.cos(a),0.,10.+math.sin(a)*2.15))
    points.append((2.15,0.,6.93))
    with local((0.,0.,lift),0.):cord('nickel',points,.52,10)
def lock_body(access=False):
    lock_shell(access)
    lock_hoop(3.26)
def latched_lock(x,y,z,tag=True):
    # The same casting is used after control returns to the player's camera.
    with local((x,y,z-5.4),0.):
        lock_shell()
        lock_hoop()
        if tag:lock_notice()

def lock_notice():
    cord('nickel',[(0.,0.,11.),(-8.1,.31,6.),(-11.,.77,3.)],.27,7)
    with local((-11.,1.,-6.1),-8.,1):
        B('paper',0.,0.,0.,13.51,.71,19.2,.29)
        poster('정비 중\n조작 금지',0.,.48,2.,12.47,11.32,90,'red',t=.24)
        for j in range(3):B('iron',-.5,.53,-4.2-j*1.38,9.2-j%2,.16,.328)
        Y('dark',0.,0.,8.17,1.07,.57,9)
def thinner(opening=False):
    B('alu',0,0,16.2,23.8,23.8,32.4,1.04)
    for z in (.72,32.):B('nickel',0,0,z,24.51,24.51,1.42,.48)
    B('pvcWhite',0,12.11,16.2,21,.4,24)
    poster('희석제',0,12.52,22.2,19.,6.5,90,'red',t=.12,offset=.07)
    for k,w in enumerate((15,9,15,14,16,13)):B('darkSteel',-8+w*.5,12.51,15.2-k*1.3,w,.29,.51)
    if opening:
        with local((12.1,0.,0.),-90.):
            B('pvcWhite',0,0,16.2,21,.36,24)
            poster('희석제',0,.46,22.2,19.,6.5,90,'red',t=.12,offset=.07)
            for k,w in enumerate((15,9,15,14,16,13)):B('darkSteel',-8+w*.5,.36,15.2-k*1.3,w,.29,.51)
        Z('void',6.,6.,32.83,.39,3.19,20)
        ring('nickel',(6.,6.,34.49),2.83,3.47,3.67,2,23)
        for z in (33.53,34.46,35.37,36.11):ring('zinc',(6.,6.,z),3.41,3.66,.4,2,23)
    else:
        Z('rail',6,6,33.8,2.7,3.42,16)
        Z('stemRed',6,6,35.5,2.85,3.87,20)
    handrail(0,-4,37.,13,'darkSteel')
    with local((5.77,12.49,8.93),45.,1):B('signal',0,0,0,5,.22,5,.14)
# The mobile screen enters as a concertina on a short transfer trolley.
# Each leaf is 15 cm across both when parked and deployed. A carrier runs
# along the top track at every other seam. The game animates the hinges.
CURTAIN_PAIRS=10
PARKED=1.62
TENSIONED=14.05
LEAF=15.
LEAD_IN=13.
def screen_post():
    B('rail',0.,-12.,11.,56.,27.,4.,.63)
    for x in (-22.,22.):
        for y in (-21.,-3.):
            X('rubber',x,y,4.5,4.,4.5,14)
            X('zinc',x,y,4.5,4.5,2.16,12)
            B('slat',x,y,9.,3.,5.,2.)
        for z in (108.,132.):
            B('iron',x*.5,-5.2,z,24.,4.1,2.2,.45)
            Y('chrome',x,-2.51,z,6.,1.33,9)
        Z('wire',x,0,120,26.,1.37,12)
        Z('rubber',x,0,120,16.4,1.76,11)
        for z in (111.,129.):Z('stripe',x,0,z,1.15,1.88,11)
    B('foundry',0.,-6.,114.,5.2,6.7,204.,.6)
    B('slat',0.,-25.,217.,6.,45.,2.,.6)
    B('rail',0.,-7.,201.,7.73,7.75,11.7,.65)
    B('dark',0.,-4.,90.,42.,5.,16.,1.)
    poster('불티 차단막',0.,-1.,90.,38.1,11.,90,'gold',t=.63)
    for i in (-1,1):
        studs(18.7*i,-.86,96.1,.6)
        studs(18.7*i,-.86,83.9,.6)
    B('iron',0.,-4.,119.,12.41,7.,10.,.82)
    B('saffron',0.,-.21,119.,10.,2.,4.,.68)
def screen_leaf(j):
    # The stitch, hem and top tab share one local hinge axis. All edges
    # overlap slightly, leaving no slits when viewed down the aisle.
    m=LEAF*.5
    B('merlot',0.,-m,113.1,.59,LEAF+.14,194.)
    B('dark',0.,-m,24.,.72,LEAF+.21,18.4)
    B('oxide',0.,-m,121.,.64,LEAF+.13,129.2)
    for z in (33.,55.8,185.6,205.4):
        B('merlot' if z>40 else 'rubber',0.,-m,z,.92,LEAF+.15,1.4)
    for z in (34.25,204.):
        B('sand',0.,-m,z,.74,LEAF+.18,.29)
    Y('rubber',0.,-m,15.1,LEAF+.14,.83,8)
    Z('merlot' if j%2 else 'oxide',0.,0.,112.4,195.9,.56,8)
    if not j%2:
        # Brass eyelet, hook, paired nylon wheels inside the channel.
        ring('brass',(0,0,205.),.68,1.43,1.33,0,12)
        Z('zinc',0.,0.,212.,11.6,.39,8)
        X('zinc',0.,0.,217.9,4.01,.38,7)
        for d in (-1,1):X('paper',d*1.5,0.,217.9,.82,1.24,9)
def screen_handle():
    Z('foundry',0.,0.,113.65,201.,1.74,11)
    for z in (23.,50.,132.,206.):
        Z('dark',0.,0.,z,4.,2.07,10)
    for z in (106.,128.):
        X('zinc',-5.,0.,z,11.,1.17,9)
    Z('wire',-10.,0.,117.,24.,1.34,11)
    Z('rubber',-10.,0.,117.,16.,1.7,11)
    B('saffron',0.,-.65,85.,4.6,6.7,12.,.38)
    B('iron',0.,0.,215.,5.4,4.77,5.21,.4)
    for d in (-1,1):X('paper',d*1.5,0.,217.9,.82,1.24,9)
def leaf_hinge(j,spacing):
    a=math.acos(spacing/LEAF)
    return ((j%2)*LEAF*math.sin(a),-LEAD_IN-spacing*j,0.),math.degrees(a)*(-1)**j
def folded_curtain():
    screen_post()
    for j in range(CURTAIN_PAIRS*2):
        pos,angle=leaf_hinge(j,PARKED)
        with local(pos,angle):screen_leaf(j)
    with local(leaf_hinge(CURTAIN_PAIRS*2,PARKED)[0],0.):screen_handle()
def fabric():
    for k in range(3):
        with local((2*k,k*1.65,.78+k*1.63),k*12-13):
            def sample(i,j):
                u,v=(i-11.)/11.,(j-8.)/8.
                return (14.32*u+.57*math.sin(v*3+k)+.49*math.sin(u*5+v*7),
                        11.9*v+.84*math.cos(u*3-v*3.5+k),
                        .21+1.29*(1.-.4*u*u-.6*v*v)+.81*math.sin(u*6.+v*4.7+k)+.48*math.cos(13*u-6*v)+.53*math.cos(v*8.11-u*2.87))
            for j in range(16):
                for i in range(22):
                    pt=[sample(a,b) for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]]
                    m=('ivory','pvcWhite','ivory')[k]
                    if (i-8.+k)**2*1.3+(j-11)**2<19+5*math.sin(i*j):m='sand'
                    if i in (0,21) or j in (0,15):m='ash'
                    face(m,pt)
                    for edge,ok in enumerate((j==0,i==21,j==15,i==0)):
                        if ok:
                            a=pt[edge];b=pt[(edge+1)%4]
                            face('paper',[a,np.array(a)-[0,0,1.15],np.array(b)-[0,0,1.15],b])

def plaque(kind):
    txt={'tag':'정비 중\n조작 금지','fall':'개구부 주의','danger':'출입 금지','permit':'작업 허가서','check':'점 검 표'}[kind]
    w={'tag':13,'fall':32,'danger':32}.get(kind,22)
    h=23 if kind in ('tag','danger','fall') else 31
    if kind in ('tag','danger','fall'):
        B('paper',0,0,h/2,w,1.,h,.32)
        B('signal' if kind!='fall' else 'lemon',0,.53,h*.77,w-.72,.16,h*.39)
        poster(txt,0,.61,h*.62,w-.84,h*.52,90,'gold' if kind=='fall' else 'red',t=.2,offset=.046)
        for j,a in enumerate((.75,.87,.57)):B('darkSteel',0,.61,2.2+1.44*j,w*a,.18,.42)
        for i in (-1,1):
            Y('zinc',i*(w*.5-1.37),.64,h-1.5,.36,.71,13)
            Y('wire',i*(w*.5-1.37),.89,h-1.5,.17,.33,11)
        if kind=='tag':
            cord('nickel',[(-4.8,.42,h-1.3),(-2.,.61,h+4.),(.3,0,h+6.),(4.9,.55,h-1.)],.28,7)
        else:
            for i in (-1,1):B('iron',i*13,-1.25,1.4,2.1,6,2.55,.61)
    else:
        B('darkSteel',0,0,h/2,23.5,1.4,31,.31)
        B('paper',0,1.,h/2,21.6,.29,29.6)
        B('nickel',0,1.51,29.,10,1.1,2,.26)
        poster(txt,0,1.3,26.45,18.3,3.22,90,'ice',t=.17,offset=.05)
        for j in range(11):
            z=23.4-1.84*j
            B('rail',0,1.24,z,19,.22,.072)
            B('slat',-4.,1.24,z-.88,8.+1.9*math.sin(j*1.762),.22,.38)
            B('teal' if j<4 else 'ash',7.45,1.26,z-.8,1.54,.23,.82)
        for x in [-9.51,1.,5.,9.51]:B('iron',x,1.29,14.15,.11,.17,18.56)
        Z('ocean',10.73,1.66,14.,15.,.48,9)
        Z('nickel',10.73,1.66,21.6,1.8,.5,9)
def compact_panel(shape):
    _,h,w,d,span=SPEC[shape]
    primary={'guard':'saffron','cover':'darkSteel','deck':'slat','roof':'ash','shield':'skyblue','rail':'saffron','trestle':'cargo'}.get(shape,'ocean')
    if shape in ('guard','shield','cover'):
        height=h+9.
        B(primary,0,0,1.,w,d,2.,.56)
        for i in [-1,1]:
            B(primary,i*(w/2-2),0,height/2,4,d,height,.71)
            B(primary,0,0,height/2+i*(height/2-2),w,d,4,.87)
            for j in (-1,1):
                studs(i*(w*.5-2),d/2,4.2 if j==-1 else height-4.2)
        if shape=='guard':
            for j in range(14):B('iron',-w/2+5.25+j*(w-10.5)/13,0.,h*.72,1.,1.,h*1.07)
            for j in range(7):B('darkSteel',0,.33,5.+j*3.65,w-5,1.,.67)
        else:
            B('coolGlass' if shape=='shield' else 'slat',0,0,height/2,w-5.,d*.26,height-4.)
            for i in (-1,1):B('nickel',i*w*.29,d*.16,height/2,2.3,1.87,height-6)
        for s in (-1,1):
            Z('rubber',s*span*.5,d/2,h,11,1.56,10)
            for i in (-1,1):Y('alu',s*span*.5,d/4,h+i*5.1,d/2+1,1.22,9)
    else:
        for i in [-1,1]:
            B(primary,0,i*(d*.5-2.),h*.38,w,4.26,h*.76,.7)
            B('stripe',0,i*(d*.5-.37),h*.52,w,.93,2.2)
            Y('iron',i*span*.5,0,h*.83,d-6.,3.1,10)
        for k in range(12):B('alu',-w/2+4.+k*(w-8)/11,0,h*.64,4.1,d-.36,2.,.26)
        for i in [-1,1]:handrail(i*span/2,0,h,14.)
def coiled(shape):
    if shape=='cable':
        from field_regrind import service_coil
        return service_coil()
    _,h,w,d,span=SPEC[shape]
    c={'hose':'turquoise','cable':'wire','sling':'teal','line':'apricot','strap':'amber'}[shape]
    r=w*.365
    for j in range(4):
        with local((0,0,0),7*j-11):
            ring(c,(j-1.6,2.05*j-3.11,r+1.6),r-1.7,r+1.82,2.2,1,22)
    for i in (-1,1):
        B('rubber',i*r*.98,0.,r,6,16,6.,.95)
        if shape in ('strap','sling','line'):
            ring('zinc',(i*7.,6.,7.),3.,4.6,1.7,1,16)
            B('signal',i*7,6.,13.61,3.3,3.6,6.1,.66)
    if shape=='line':
        for i in (-1,1):
            cord('apricot',[(9*i,0,8),(i*11,2,24),(i*7.,0,32),(0,1,26.),(-8*i,0,4)],2.43,7)
            B('rubber',i*9,3,23.,6.,6.,9.,.85)
    if shape in ('cable','hose'):
        cord(c,[(r,2,18),(r+4,2,12),(r+2,3,3),(6,6,2.)],1.71,9)
        X('nickel',7.,6.,2.9,6,2.74,10)
        X('wire',2.,6.,2.9,5,2.87,8)
    B('paper',0,7.71,h*.73,10.,.72,6.3,.17)
    B('rail',.3,8.17,h*.78,8.,.1,1.26)
    for j in range(4):B('slat',.37,8.17,h*.73-1.-j*.54,7.,.13,.21)
def handheld(shape):
    if shape=='breaker':
        B('wire',0,0,7.,11.,9.,14.,.8)
        B('pvcWhite',0,2,7.4,10.1,8,10.4,.56)
        for j in (-1,1):
            for s in (-1,1):studs(j*3,4.57,7.+s*5.85,.77)
            B('slate',3*j,6.28,8.,1.98,.42,5.2)
        B('iron',0,7.2,7.,8.,2.,2.89,.38)
        B('amber',3.12,6.57,3.8,1.6,.9,1.7,.16)
        B('teal',-.8,6.26,3.82,4.4,.46,.78)
        return
    col={'air':'teal','gas':'amber','co2':'emerald','test':'saffron'}.get(shape,'saffron')
    B('rubber',0,0,8.,9.,5.5,16.,1.12)
    B(col,0,1.47,8.1,8.8,4.1,14.4,.82)
    B('wire',0,3.37,10.1,7.63,.89,7.33,.43)
    B('coolGlass',0,3.76,10.3,6.66,.22,4.42)
    for i in (-1,0,1):
        Y('wire',i*2.43,3.38,4.2,1.13,.94,11)
        Y('zinc' if i else 'emerald',i*2.43,3.98,4.2,.17,.52,9)
    for j in (-1,1):Z('silver' if 'silver' in palette else 'nickel',j*1.99,-.4,16.5,1.77,1.41,11)
    for i in range(5):B('rail',0,3.56,14.+i*.27,5.-.7*(i%2),.17,.14)
    if shape in ('air','co2','gas','test'):
        cord('rubber',[(-2.,-.6,17.),(-2.,-.6,20.),(-6.,1.,19.),(-6.,1.,7.),(-4.,1.,4.)],.52,7)

def stage_center():
    # Compact centre of a folding podium and two telescopic extensions.
    for side in (-1,1):
        for edge in (-1,1):
            x=side*31.
            y=edge*37.
            Y('wire',x,y,5.6,4.4,5.6,14)
            Y('nickel',x,y,5.6,5.,3.18,14)
            B('alu',x,y,22.5,6.,5.,29.)
            B('saffron',x,y,11.,14.,3.4,3.)
        B('iron',0.,side*36.,21.,74.,6.,5.)
        B('slat',side*37.,0,33.,5.,90.,6.)
        Z('alu',side*32.,47.5,61.,61.,2.77,11)
        Y('wire',side*32.,47.,34.,7.,5.4,11)
        Y('stemRed',side*32.,51.,34.,2.,3.1,11)
    B('teal',0,0,36.5,81.,95.,6.,.71)
    grille(0.,0.,39.5,76.,90.,5.)
    X('wire',0.,47.5,92.,70.,2.25,12)
    B('lemon',0,48.,35.,41.,1.5,8.)
def stage_outer(side,width):
    # At rest the wing is fully deployed. Action takes move whole leaves,
    # including each foot and edge strip, about their slide guides.
    center=side*(40.+width*.5)
    B('alu',center,0,36.,width,95.,6.,.46)
    grille(center,0,39.5,width-3.,90.,5.)
    x=side*(40.+width-5.)
    B('saffron',x,0,39.,10,97,3.)
    for edge in (-1,1):
        y=edge*38.
        B('slat',center,y,30.,width+22.,5.,6.)
        tube_leg((x-side*13.,y,34.),(x+side*8.,y+edge*7.,6.),6.2,'zinc')
        B('wire',x+side*8.,y+edge*7.,4.,18.,13.,8.)
        Y('lemon',x,y,30.,17.,3.6,10)
        Y('iron',x,y+9.,30.,2.,1.61,9)
def unit_on_wheels(shape):
    if shape=='stage':
        stage_center()
        return
    _,h,w,d,span=SPEC[shape]
    for s in (-1,1):
        for t in (-1,1):
            x=s*(w*.5-8);y=t*(d*.5-8)
            Y('wire',x,y,5.6,4.4,5.6,14)
            Y('nickel',x,y,5.6,5.,3.18,14)
            B('alu',x,y,10.,5.,4.,9.)
    B('slat',0,0,15.,w,d,4.,.71)
    if shape=='dust':
        Z('alu',0,-2.,44.,53.,22.,22)
        for z in (20.,51.,67.):ring('iron',(0,-2,z),20.7,23.8,2.28,2,24)
        Z('ocean',0,-2.,74.,15.,23.,20,r2=21.)
        for s in (-1,1):Z('rail',22.*s,25.,53.,76.,1.81,10)
        X('rubber',0,25.,91.,47.,2.,12)
        Y('wire',0,21.,54.,9.,8.,12)
        cord('rubber',[(0,25,54),(-14,24,39),(-23,17,24),(-27,0,37),(-26,-15,71)],4.87,10)
        poster('EX',0,19.7,73.,14,9,90,'gold',t=.8,offset=.11)
    else:
        raise ValueError(shape)
def build(kind,number=0):
    if kind in ('lock','access'):lock_body(kind=='access')
    elif kind=='can':thinner()
    elif kind=='rag':fabric()
    elif kind=='cloth':folded_curtain()
    elif kind in ('tag','danger','fall','permit','check'):plaque(kind)
    elif kind=='trestle':
        from action_coil import brace
        brace()
    elif kind in ('deck','roof','cover'):
        from action_decks import insert
        insert(kind)
    elif kind in ('guard','shield','rail'):compact_panel(kind)
    elif kind=='line':
        from action_snap import snap
        snap()
    elif kind in ('sling','hose','cable','strap'):coiled(kind)
    elif kind in ('gas','air','co2','test','breaker'):handheld(kind)
    elif kind in ('stage','dust'):unit_on_wheels(kind)
    elif kind=='fence':
        from action_barrier import folded
        folded(number==3,short=number==20)
    elif kind=='fan':ventilator()
    elif kind=='marker':
        B('wire',0,0,2.,34.,27.,4.,.5)
        Z('apricot',0,0,18.,31.,13,16,r2=3.)
        Z('pvcWhite',0,0,22.,5.5,7.8,16,r2=6.1)
    elif kind=='tape':
        from action_lane import roll
        with local((0.,0.,7.5)):roll()
    elif kind=='pin':
        ring('signal',(0.,0.,11.41),2.83,3.64,1.,1,16)
        Z('nickel',0.,0.,4.6,9.2,.67,9)
        B('oxide',2.3,.12,4.1,4.,.47,6.74,.21)
        B('chalk',2.14,.43,4.31,1.54,.22,3.69)
    elif kind=='mitt':
        Z('stemRed',0.,0.,15.,30.,15,19)
        for z in (1.,26.,30.):Z('iron',0,0,z,1.87,15.6,19)
        handrail(0.,0.,34.,14.)
        poster('폐기물',0,15.4,16.,20.,9.,90,'gold',t=.5)
    elif kind=='mop':
        for i in range(4):
            B('skyblue' if i%2 else 'pvcWhite',0.,0.,1.+1.68*i,31.-i*.77,23.-i*.81,2.,.91)
        for i in (-1,1):B('ash',i*9.,0.,4.,3.,23.3,8.,.62)
    elif kind=='seal':
        X('nickel',0.,0.,7.,24.,5.,15)
        for s in (-1.,1.):
            X('alu',s*8.,0.,7.,5.,7.,8)
            X('dark',s*12.,0.,7.,.72,3.81,16)
            X('wire',s*4.,0.,7.,1.72,5.4,14)
    elif kind in ('gauge','therm'):
        from action_return import portable,therm
        (portable if kind=='gauge' else therm)()
    elif kind in ('plug','tool','clamp'):
        _,h,w,d,_=SPEC[kind]
        B('signal' if kind=='plug' else 'iron',0,0,3.,w,d,6.,.68)
        for q in (-1,1):
            B('nickel',q*(w/2-3.),0.,6.8,5.33,d,8.,.47)
            Y('wire',q*(w/2-3.),0.,6.8,d+2,2.1,9)
        handrail(0,0,h,w-5,'slat')
    else:raise KeyError(kind)
