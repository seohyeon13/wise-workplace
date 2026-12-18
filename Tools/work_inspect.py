"""Production instruments with mechanical feedback and genuine contact points."""
from work_bench import *

def scan_head(tone='teal'):
    with local((0,1,0),-16,0):
        B('rubber',0.,0.,0.,4.8,5.41,16.4,1.35)
        B('iron',0.,0.,-9.,6.1,7.25,3.,.83)
        B('lemon',0.,-2.97,1.9,4.5,1.78,5.45,.56)
        B(tone,0.,-4.51,8.33,8.1,16.,7.15,1.42)
        B('shadow',0.,-12.42,8.33,7.03,1.12,5.69,.58)
        B('oxide',0.,-13.05,8.33,5.41,.4,3.74)
        B('greenGlow',0.,3.565,8.52,4.69,.42,1.63)
def cable(c,name,first,end,r=.85,m='wire',freeze=True):
    a,b=frames(first),frames(end)
    x=unit(b-a)
    y=unit(np.cross(V(.217,.119,1.),x))
    mat=np.stack([x,y,unit(np.cross(x,y))],axis=-1)
    with c.part(name,(a+b)/2,mat,V(norm(b-a),r,r),freeze=freeze):X(m,0,0,0,1.,1.,8)
def tray_load(x,y,z,size=1.):
    with local((x,y,z),0):
        carriage(0,0,0,97,14,81)
        B('skyblue',0,0,21,92,75,12,1.55)
        B('baydark',0,0,50,87,68,59,1.46)
        for s in [-1,1]:
            for t in [-1,1]:B('ocean',44*s,34*t,54,6,7,74,1.)
            for i in range(9):
                B('skyblue',s*44.,i*7.8-30.56,54,4.,2.7,53)
                B('skyblue',i*9.85-39.14,s*34.,54,2.83,4.5,55)
        for t in [38,78,88]:B('ocean',0,0,t,94,75,6.,.84)
        for dx in [-25.,0.,25.]:
            for yy in [-18.,12.]:
                with local((dx,yy,95),2*dx):
                    ring('iron',(0,0,0),3.7,10.94,11,2,20)
                    ring('zinc',(0,0,6),4.2,9.,2.41,2,20)
        barcode(3.,37.,54.,28.,17.,'A 12')
def scan(c,mode=0):
    c.set([(0.,'입고 대기','···',''),(1.68,'라벨 확인','24-01','LOT'),(3.17,'첫 번째 대조','01','OK'),
           (5.51,'번호 대조','24-02','LOT'),(6.41,'두 번째 대조','02','OK'),(8.48,'수량 입력','02','EA'),
           (10.75,'작업표 전송','완료','')])
    with c.block('입고 품목',3670):
        if mode==0:
            workbench(6,-90,0,148,110,84,'rail','iron')
            for x,z,angle in [(12,106,0),(42,117,-2.4)]:
                with local((x,-66.,84),angle):
                    B('stock',0,0,z-84.,30.,41,2*(z-84),1.)
                    B('tape',0,0,2*(z-84),6.,41.5,1.22)
                    B('wood2',0,21.,z-84.,7.,.76,2*(z-84))
                    barcode(0,21.74,z-83.,18.,11.,'R '+str(z))
            for i in range(4):
                B('stock2',-37,-109.,98.+23.*i,58.,57.,22.,1.3)
                B('wood',-37,-108.,109.+23*i,9.,58.,.72)
            bin_box(-23,-63,84,37,28,17,'ocean')
        elif mode==1:
            B('darkSteel',16.,-77.,8.,135.,82.,14.,1.23)
            B('iron',16,-78.,22,125.,82,19.)
            for i in range(9):Y('tool',16+i*14-56,-78,32.,76.,6.68,16)
            tray_load(16,-80.,39.)
            B('slat',19,-41,109,59,3,24,1.28)
            for i in range(2):barcode(6+i*27,-39.4,109.,22.,13.,'QA 10'+str(i))
            hit(16,-79,72,132,84,144,trace=2)
        else:
            workbench(6,-90.,0,148,104,83,'teal','alu')
            for j in range(2):
                x=3+j*37
                Z('white' if 'white' in palette else 'ice',x,-64,106,46,15.9,36)
                for z in [84.,125.]:Z('zinc',x,-64,z,3.,16.7,26,cap=False)
                Z('teal',x,-64,131.,6,16.82,28)
                barcode(x,-47.9,109.,21.,12.,'IN 0'+str(j+1))
        instruction_hook(-53,-101,129,c.code,c.job,['품목 식별','라벨 대조','입고 수량','상태 기록'])
        rubber_mat(0,18.,129,83.)
        c.mark_body(z=2.4)
        # Run the base post underneath the screen, then return to the
        # rear VESA plate. A straight mast used to obscure the lot digits.
        B('rail',-42.,-38.,64.,5.,5.,118.)
        B('rail',-42.,-47.,124.,5.,23.,5.)
        B('rail',-38.,-58.,124.,13.,5.,5.)
        B('rail',-32.,-58.,136.,5.,5.,25.)
        B('zinc',-32.,-60.,147.,17.,4.,16.,.68)
        B('steel',-42.,-38.,4.,22.,23.,5.,1.)
        B('slat',-31.,-28.,116.,28.,10.,19.,1.3)
        paddle(-24.,-23.,118.)
        hit(-38.,-34.,74.,22.,19.,148.,trace=3)
    c.monitor(-36.,-49.,148.,48.,112.,pole=False)
    sweep=bell(.74,1.92,7.48,8.58)
    first=bell(1.77,2.69,3.31,3.95)
    second=bell(5.1,5.7,6.78,7.43)
    select=ease(3.9,5.48)
    go=bell(7.45,8.31,10.5,11.63)
    pressed=bell(8.3,8.71,8.88,9.07)+bell(9.45,9.69,9.86,10.27)
    point=V(21.+(select-.5)*23.*sweep,-12.7-9.39*sweep,90.+(10.+9.4*select)*sweep)
    w=Human('Runner',(0.,0.,2.38),-90.,lean=5.6+sweep*5.8+3.18*go,low=1.6*sweep,
        twist=6.4*sweep*select-8.72*go,turn=8.26*select-14.*go,tilt=17.+4.7*sweep,
        gaze=mix(point+V(0,-17,9),V(-26.,-44,144),go+.761*bell(11.74,12.,12.1,12.6)))
    p=w.hand(1,point,1.,'driver',normal=(1.,0,0),aim=(0,-.89,-.37))
    w.hand(-1,(-20.4,-17.66,118.),.76*go+.24*pressed,'buttons',aim=(0.,-1.,.06))
    with c.part('스캐너',p,ang(sweep*(select*18.-9.),3.1*select,2.1*sweep)):scan_head()
    checker_lamp(c,(-44,-22.,129.),first+second+pressed,'대조 램프')
    c.cast(w,'입고')
    c.view((134.,109.,169.),(-4.,-39.,120.),58.)
    c.view((96.,-15.,126.),(15.,-32.,106.),48.,c.code+'-l')
    c.view((-129.,45.,167.),(-34.,-37.,136.),59.,c.code+'-read')

def process_panel(c,stages,tag='설비',counter=0,theme='skyblue',period=0.):
    # An industrial panel with three physical inputs, linked stacklight,
    # analog readback and two-handed intervention. Button crowns depress
    # under the corresponding index fingertip, never during the reach.
    c.set(stages)
    with c.block('현장 제어함',4230):
        solid('iron',0,-71,8.,137.,51.,16.,1.21,trace=2)
        B('zinc',0,-72,16,126,44,4)
        solid(theme,0,-71.,97.,126,41,164,1.4,trace=2)
        B('dark',0,-50.6,98,121,2.75,158,.31)
        B('pvcWhite',0,-49.4,98,117,3.01,154,.58)
        for u in [-52.,52.]:
            for z in [26,88.,163.]:
                Y('steel',u,-47.7,z,2.,1.5,6)
                B('shadow',u,-46.6,z,1.7,.35,.36)
        for j in range(9):
            B('dark',0,-47.6,33.+j*3.8,78,.81,1.91)
            B('alu',0,-46.9,34.+j*3.8,79,.94,.87)
        for x0 in [-44.,37.]:
            Z('red' if x0<0 else 'iron',x0,-76,19,37,4.21,11)
            Z('dark',x0,-76,21,8,5.6,12)
        B('foundry',-8,-42.,99.,93.,15.,36.,1.03)
        B('slat',-8,-34.,99.,91.,3.,32.,.58)
        for i,col in enumerate(['amber','emerald','ocean']):
            u=-21+i*21
            Y('rubber',u,-31.6,105,2.35,5.1,20)
            Y('nickel',u,-30.46,105,1.82,4.47,20)
            B('label',u,-32.,92.37,14,1.,5.)
            B('wire',u,-31.4,92.37,9.,.4,1.1)
        Y('lemon',-43,-30.9,99,4.,8.,22)
        Y('signal',-43,-28.8,99,6.6,4.66,20)
        Y('signal',-43,-25,99,3,6.9,23)
        paddle(43,-44.,113)
        B('rubber',41,-46.,77,17.,4.,15.,1.2)
        Y('steel',41,-43.,77,4,6.42,16)
        B('wire',41,-38.,77,3.,9.,15.,1.)
        B('slat',0,-73,180.,134.,52,6.,.8)
        poster(c.code,36.,-47.,123.,33.,8.,90,'navy',t=.57)
        barcode(-38,-47.,77,21.,9.,c.code)
        for q in [-1,1]:fastener(q*60,-53.,16.3,1.52)
        rubber_mat(0.,18.,128.,73.)
        c.mark_body(z=2.45)
    with c.block('작업 지시판',2800):
        B('slat',-75.,-69.,109.,47.,6.,44.,.85)
        B('iron',-74.,-71.,63.,6,7.,86.)
        checklist(-75.,-65,109.,c.code,c.job,'설비 점검표',['설비 번호 대조','표시값 확인','외관 확인','운전 일지'])
    c.monitor(-16,-32.,142.,60.,90.,'iron',pole=False)
    press1=bell(1.95,2.25,2.51,2.79)
    press2=bell(5.28,5.59,5.83,6.17)
    press3=bell(8.74,9.07,9.37,9.72)
    up=bell(1.18,2.12,3.16,4.21)
    cross=bell(4.35,5.43,9.76,10.98)
    select=ease(6.49,8.06)
    shift=bell(1.97,3.5,7.31,8.59)
    view=mix(V(-13.,-42.,139.),V(36.,-49.,151.),bell(2.87,3.9,4.56,5.12)+bell(9.93,10.75,11.46,12.26))
    w=Human(['Line','Quality','Press','Assembly'][counter%4],(0.,0.,2.48),-90.,
             lean=4.+5.61*(cross+up),low=1.32*(cross+up),twist=-5.32*up+5.6*cross,
             sway=1.03*sin(T*1.69),gaze=mix(view,V(-21.*up+21.*cross*select,-28.,105.),.84*(press1+press2+press3)))
    w.hand(-1,V(-21,-19.3-8.23*press1,105.+2.3*(1.-press1)),up,'buttons',aim=(0.,-1.,-.17))
    w.hand(1,V(21.*select,-19.3-8.23*(press2+press3),105.+4.91*(1.-press2-press3)),cross,'buttons',aim=(0.,-1.,-.17))
    for i,power0 in enumerate([press1,press2,press3]):
        with c.part('선택 '+str(i),V(-21.+i*21.,-28.31-1.24*power0,105.)):
            Y(['amber','emerald','skyblue'][i],0,0,0,3.95,3.76,17)
    value=-63.+53.*bell(2.41,4.17,9.46,11.74)+74.*bell(5.8,6.82,8.92,10.07)+4.5*sin(5.67*T)
    dial(c,36.,-47.,149.,16.8,value,'계측기')
    yellow_tower(c,46.,-71.,181.,bell(2.41,2.49,10.79,10.87))
    checker_lamp(c,(42.,-44.,96.),press1+press2+press3,'입력 확인등')
    c.cast(w,tag)
    c.view((115.,141.,161.),(7.,-48.,114.),57.)
    c.view((-133.,48.,159.),(-22.,-35.,129.),62.,c.code+'-close')
    c.view((244.,332.,203.),(-27.,-50.,121.),72.,c.code+'-wide')
    return shift
