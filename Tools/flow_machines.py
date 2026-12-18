"""Shop-floor geometry. drive_split isolates the annotated rigid groups in the operating line."""
from flow_geo import *
from flow_detail import crown_equipment,hydraulic_equipment,leveler_equipment,reel_equipment
def button(x,y,z,m='emerald',r=1.35):
    X('wire',x-.58,y,z,1.22,1.38*r,12)
    X('steel',x-1.31,y,z,.41,1.19*r)
    X(m,x-1.97,y,z,1.13,r)
def panel(x,y,z,w,h,m='ivory',screen=True,legend='Program'):
    B('frame',x,y,z,18,w+1,h+1,1.)
    B(m,x-9,y,z,3,w,h,1.01)
    X('wire',x-10.22,y-w*.417,z,1.01,1.6,12)
    for j in (-1,1):
        for k in (-1,1):bolt(x-10.55,y+j*(w/2-2),z+k*(h/2-2),.62)
    if screen:
        B('void',x-11,y,z+.19*h,2,.79*w,.427*h,.57)
        ink(legend,x-12.1,y,z+.19*h,.714*w,.35*h)
    for i,c in enumerate(['red','emerald','abs','signal']):
        a=y+w*(i-1.5)*.19
        button(x-10.42,a,z-.265*h,c,1.54 if i!=3 else 2.04)
        B('label',x-10.61,a,z-.137*h,.38,5,1.36)
def tower(x,y,z):
    Z('frame',x,y,z+2,4,5)
    Z('steel',x,y,z+16,26,1.31)
    for i,m in enumerate(['green','amber','signal']):
        Z('abs',x,y,z+29+7*i,1.7,3.83)
        Z(m,x,y,z+32.5+7*i,5.64,3.65,14)
        for j in [-1,1]:Z(m,x,y,z+32.5+7*i+j*1.4,.44,3.85,14)
    Z('abs',x,y,z+50.9,2.7,3.84)
def vents(x,y,z,w,n=6):
    for j in range(n):
        B('void',x,y,z+j*2.86,.38,w,.98)
        B('zinc',x-.6,y,z+j*2.86+.69,1.65,w+.65,.48)
def dial(x,y,z,r):
    X('frame',x-1.15,y,z,3.8,r+1.5,32)
    X('nickel',x-3.4,y,z,1.5,r+.66,40)
    X('void',x-4.6,y,z,1,r,40)
    # Round printed dial. Coordinates are inside a portrait subcell of the atlas.
    idx=cards.index('Dial')
    n=48;theta=np.linspace(.0,2*pi,n+1)
    ky=np.cos(theta);kz=np.sin(theta)
    mid=np.array([x-5.17,y,z])
    rim=np.column_stack((np.zeros(n+1),ky,kz))
    uv0=np.array([(idx%4+.5)/4,1-(idx//4+.5)/12])
    duv=np.column_stack((ky*.31/4,kz*.45/12))
    skin('paper',[mid+rim*r*.001,mid+rim*r*.934],False,[uv0+duv*.001,uv0+duv])
    ring('steel',[x-5.09,y,z],.949*r,1.019*r,.74,0,48)
    for k in range(4):
        ang=pi*(k+.5)/2
        bolt(x-3.1,y+(r+.91)*cos(ang),z+(r+.91)*sin(ang),.53)
    X('zinc',x-5.3,y,z,.59,r*.086)
def handwheel(x,y,z,r,m='signal'):
    X('steel',x,y,z,7,r*.216)
    arc(m,(x-2,y,z),r,1.,0,22)
    for j in range(3):
        t=j*pi*2/3
        tube(m,(x-2,y,z),(x-2,y+r*cos(t),z+r*sin(t)),.83,7)
    X('wire',x-4,y+r,z,5,1.23)
def coil(x,y,z,r,width,stocked=False):
    with local([x,y,z]):
        # Banded cold-rolled strip, wound around an open eye.
        ring('sheet',[0,0,0],17,r,width,0,64)
        for i in range(12):
            rad=17+(r-17)*(i+.59)/12
            ring('zinc' if i%2==0 else 'steel',[0,0,0],rad-.73,rad+.46,width+.22,0,48)
        for s in [-1,1]:
            ring('nickel',[s*width*.5,0,0],r-1.1,r+.047,.81,0,48)
        if stocked:
            for j in [12,103,192,283]:
                with local([0,0,0],j,0):
                    B('frame',0,0,r,width+1.22,3.3,1.12)
                    B('frame',0,0,17,width+1.22,3.3,1.05)
                    for s in [-1,1]:B('frame',s*(width*.5+.42),0,(r+17)/2,.8,3.31,r-16)
                    B('tool',-width*.5-1.,0,r-5,.96,4.7,6.2)
            ink('Steel',-width*.5-1.,-r*.69,3,r*.43,9.17)
def decoiler():
    begin('Reel','코일 전개기','box','auto')
    with local([-30,-984,0]):
        B('frame',17,0,3,155,159,6,1.6)
        B('amber',19,0,12,143,143,14,2.)
        for y in [-56,56]:
            B('frame',14,y,11,146,13,7)
            for x in [-53,84]:bolt(x,y,19,2.32,2,1)
        B('ocean',46,0,60,49,97,82,3,27)
        B('ocean',46,0,110,54,89,39,3.7)
        B('frame',48,46.7,62,34,3.9,45)
        for z in range(45,80,5):B('ocean',48,49.2,z,33,2.5,2.)
        X('tool',53,0,99,63,32,24)
        X('steel',74,0,99,22,25,24)
        actuator('mandrel')
        X('frame',2,0,99,86,9,24)
        coil(-9,0,99,54.5,36)
        for a in [0,90,180,270]:
            with local([-9,0,99],a+22,0):
                B('steel',0,0,12,51,13,9.8,1.3)
                for s in [-1,1]:
                    x=s*22
                    B('amber',x,0,38,5,7,57,1.2)
                    B('orange',x,0,20,8,11,9,.95)
                    for z in [19,24]:bolt(x-4,0,z,1.17)
        X('nickel',-36,0,99,9,13,24);X('frame',-43,0,99,8,7,12)
        X('amber',-49,0,99,6,5.,8)
        actuator()
        B('amber',49,-44,111,18,16,117,2)
        X('steel',26,-44,163,65,7.1,16)
        tube('amber',(19,-44,163),(19,-2,168),5.83,8)
        actuator('holdDown')
        X('wire',-5,-2,160,43,6.4,18)
        X('steel',-25,-2,160,8.7,3.1)
        actuator()
        for t in [-63,63]:
            Z('amber',-45,t,42,49,3.2)
            Z('tool',-45,t,68,9,4.1)
        panel(-46,-70,108,31,37,'gray',legend='Coil')
        Z('tool',-39,-69,53,74,4)
        cord('wire',[(-43,-65,93),(-78,-37,36),(-53,-49,24),(26,-42,31)],1.36)
        ink('Spool',-53.62,0,12,34,10)
        reel_equipment()
    end()
    begin('Strip','코일과 교정기 사이의 강대','none','auto')
    def strip(a,b,dy,z1,z2,n):
        s=np.linspace(0,1,n)
        ys=(1-s)**3*a+3*(1-s)**2*s*(a+dy)+3*(1-s)*s**2*(b-dy)+s**3*b
        zs=z1+(z2-z1)*s*s*(3-2*s)
        p=np.column_stack([s*0-39,ys,zs])
        q=p[:,None,:]+[[-17.9,0,0],[17.9,0,0]]
        skin('steel',q,True);skin('tool',q[:,::-1]-[0,0,.397],True)
        for j in (0,1):skin('nickel',np.stack([q[:,j],q[:,j]-[0,0,.4]],axis=1))
    strip(-984,-798,50,153.62,116.7,28)
    strip(-706,-656,15,116.7,100.2,12)
    strip(-656,-612,14,100.2,116.7,12)
    B('sheet',-39,-504.5,116.61,35.8,215.1,.63)
    end()
    begin('Leveler','강판 교정기와 롤 피더','box','auto')
    with local([-39,-753,0]):
        for x in [-42,42]:
            for y in [-41,41]:foot(x,y,0,6)
        B('frame',0,0,11,111,110,11,1.2)
        B('ice',0,0,52,98,92,78,2.3,26)
        B('slate',-49.4,0,51,2,78,64,.62)
        B('ice',-51.,0,51,2,76,61,.6)
        vents(-52.2,4,34,45,6)
        ink('Electrical',-52.3,-23,71,14,13)
        X('frame',-53,32,60,2.9,2.6)
        B('orange',0,0,93,113,110,10,1.1)
        for j in range(7):
            y=(j-3)*12
            for z in [110,123]:
                actuator('nip%d_%d'%(j,z))
                X('nickel',0,y,z,83,6.13,14)
                X('frame',-42,y,z,4.6,4.08,12)
                X('steel',-45,y,z,4,2.32,6)
        actuator()
        for x in [-34,34]:
            B('orange',x,0,117,12,99,42,1.4)
            for y in [-31,31]:
                Z('tool',x,y,149,23,3.2)
                Z('nickel',x,y,137,8,5.3)
                arc('wire',(x,y,161.5),10.5,1.6,2,18)
                for k in range(3):
                    t=k*pi*2/3
                    tube('tool',(x,y,161.5),(x+10.5*sin(t),y+10.5*cos(t),161.5),1.,6)
        B('amber',0,0,140,85,96,5,.9)
        B('orange',-44,0,136,5,89,9,1.4)
        ink('Caution',-46.6,0,136,53,8.4)
        for y in [-52,52]:
            for x in [-22,22]:
                Z('tool',x,y,117,25,3.21)
                Z('zinc',x,y,117,17,3.72)
        panel(-61,18,106,40,44,'ivory',legend='Gauge')
        cord('hose',[(-52,-24,61),(-90,-18,25),(-78,42,48),(-64,15,85)],1.25)
        Z('steel',-12,-36,154,25,1.12)
        Z('amber',-12,-36,169,10,3.2)
        leveler_equipment()
    end()
def power_press():
    begin('Crown','자동 프레스 P–05','box','auto')
    with local([-16,-444,0]):
        # Raised feet and relief below the base casting.
        for y in [-83,83]:
            B('rubber',0,y,2,186,38,4,1)
            B('tool',0,y,5,180,37,3,.82)
            B('ice',0,y,17,168,34,23,1.62)
            for x in [-76,76]:bolt(x,y,28.6,3,2,1)
        B('ice',8,0,49,155,198,61,3.1,25)
        B('ice',22,0,73,132,198,42,2,25)
        B('ice',52,0,202,84,198,297,3.4,24)
        B('tool',-23,0,88,131,211,16,1.44,26)
        B('steel',-23,0,96,130,210,3)
        for j in range(-4,5):
            y=j*21
            B('wire',-23,y,97.8,129,3.4,.59)
            B('void',-88.64,y,92,.67,4.3,8.6)
        # Side ribs leave a straight path for the coil stock.
        for y in [-88,88]:
            B('ice',29,y,147,32,24,135,2.42)
            B('ice',-7,y,205,69,23.8,73,2.17)
            for z in [187,199,211,223]:bolt(-41.53,y,z,1.72)
            tube('steel',(91,y,108),(91,y,263),3.55)
        B('ice',1,0,275,181,202,148,4.3,26)
        B('ice',-9,0,342,143,201,30,2.1,26)
        B('ice',-74,0,242,30,185,97,2.6,25)
        B('frame',-89.28,0,283,2,175,87,1.2)
        B('ice',-91,0,283,4,172.3,84,1.4,26)
        for y in [-77,77]:
            for z in [252,277,303,317]:bolt(-93.1,y,z,1.5)
        dial(-93.42,0,277,21)
        ink('Stamp05',-93.13,0,312,93,18)
        ink('StampData',-93.18,-56,273,29,17)
        for k in range(5):B('tool',-93.51,55,266+k*5,1.23,27,1.93)
        for y in [-81,81]:
            B('steel',-34,y,177,83,11,76,1.23)
            B('tool',-52,y,164,42,13,81,.85)
            B('nickel',-74,y,167,5.6,8,74,.64)
        # Heavy ribbed die shoe and slide.
        actuator('slide05')
        B('ram',-33,0,170,91,146,61,2.25,20)
        B('ram',-65,0,178,32,129,45,2.7,26)
        B('ram',-36,0,142,105,160,11,1.68)
        B('lemon',-37,0,135.5,105,161,3.2)
        for y in [-61,-31,0,31,61]:bolt(-88.6,y,143,1.17)
        for z,w,h in [(101,123,6),(110,101,10),(124,103,10),(132,125,5)]:
            actuator('slide05' if z>=124 else 'fixed')
            B('steel' if z in [101,132] else 'tool',-26,0,z,66,w,h,.73,25)
        actuator()
        for i in range(-2,3):
            B('void',-59.2,i*19,110,.74,13,5.86)
        for y in [-52,52]:
            for x in [-52,-4]:Z('nickel',x,y,117,26,3.)
        actuator('slide05')
        for y in [-51,51]:
            for z in [162,193]:bolt(-81,y,z,1.7)
        ink('Caution',-81.3,0,175,49,15)
        actuator()
        # Motor cover, thermal fins, swan-neck conduit and flexible conductors.
        for y in [-68,68]:B('steel',18,y,357,84,8,8,.91)
        Y('teal',26,8,370,112,17.1,26)
        for y in range(-46,58,6):Y('teal',26,y,370,2,19.,20)
        Y('frame',26,-63,370,25,12)
        B('ocean',52,-80,329,61,41,109,4,20)
        for s in [-1,1]:
            for t in [0,1]:
                y=s*(96+t*5.2)
                cord('gray',[(-48,y,246),(-105,y,247),(-91,y,203),(-88,y,170)],1.76)
            hose('wire',[(-89,103*s,182),(-92,105*s,155),(-98,110*s,151),(-103,111*s,151),(-117,106*s,121),(-102,100*s,68),(-61,84*s,57)],1.78)
        # Right hand drive cabinet and fixed instrument arm.
        B('green',37,109,138,83,21,120,2.6,24)
        B('green',37,120,138,79,3,116,1)
        B('frame',37,121.7,138,1.3,1,108)
        B('wire',33,123,147,2.03,3.3,16)
        ink('Electrical',55,121.8,169,17,14,'N')
        B('teal',-33,103,202,22,18,49,1.)
        for y in [-80,80]:
            B('green',-89,y,171,17,13,49,1.4)
            for z in [153,188]:bolt(-97.55,y,z,1.01)
        X('tool',-88,89,203,45,3.)
        Z('frame',-109,89,176,56,3.29)
        panel(-109,89,137,45,63,'teal')
        tower(64,69,344)
        for y in [-62,62]:
            X('frame',-85,y,88,14,2.78)
            cord('wire',[(-92,y,88),(-126,y*.83,55),(-99,y*.36,26),(-67,y*.58,47)],1.27)
        # Roll feed box and adjustable front guides.
        B('tool',-24,-126,90,78,45,26,1.75)
        for x in [-57,11]:
            B('ocean',x,-126,115,14,50,38,1.44)
            Z('nickel',x,-126,139,20,3.)
        actuator('feedLower')
        X('nickel',-24,-129,109,79,7,20)
        actuator('feedUpper')
        X('nickel',-24,-129,125,79,7,20)
        actuator()
        handwheel(-70,-125,112,10)
        for y in [-144,-110]:
            for z in [106,129]:bolt(-64.,y,z,1.1)
        for y in [-84,84]:
            X('amber',-72,y,76,57,2.5)
            Z('amber',-100,y,83,16,2.5)
        B('wire',-100,0,81,5,169,5,.54)
        ink('Manual',-103,0,81,36,4.64)
        for y in [-63,63]:
            Z('rubber',-100,y,86,6.1,4.9)
            Z('emerald',-100,y,90,2.1,3.25)
        for y in [-72,72]:B('steel',-69,y,42,4,12,38,1.6)
        B('frame',-70,0,37,2.4,73,28,1.17)
        vents(-71.45,0,29,65)
        crown_equipment()
    end()
def table():
    begin('Transfer','배출 컨베이어와 가공물','box','auto')
    # Table rises to meet the output chute. Steel runners stay either side of the belt.
    with local([-53,-188,0]):
        for x in [-31,31]:
            for y in [-67,67]:
                foot(x,y,r=4.3);B('slate',x,y,47,5,5,84,.52)
            B('slate',x,0,23,4.1,137,5)
            B('ocean',x,0,89,6,205,15,.61)
            for y in range(-94,102,19):bolt(x-3,y,88,1.21)
            B('zinc',x,0,103,1.86,203,8.1)
            for y in [-76,0,76]:B('tool',x,y,97,3,3,20)
        for y in [-92,92]:
            actuator('beltEnd%d'%(y>0))
            X('nickel',0,y,87,69,8,18)
            actuator()
            B('tool',0,y*.75,25,63,6,5)
        B('rubber',0,0,95,54,190,3,1.3)
        B('wire',0,0,79,54,190,1.5)
        actuator('replace')
        for y in range(-84,92,12):B('frame',0,y,96.8,53,.82,1.02)
        for j,y in enumerate([-73,-39,9,55,83]):
            with local([j%3*7-7,y,97.5],j*67):
                bracket(0,0,0)
        actuator()
        X('teal',40,86,83,27,10,14)
        B('slate',46,67,84,22,29,28,1.)
        for x in range(31,54,4):X('teal',x,86,83,1.2,11.,12)
        B('frame',-36,53,88,7,31,14,.82)
        ink('Part',-39.7,53,88,29,11)
        for x in [-26,26]:
            tube('steel',(x,-94,97),(x,-167,115),2.1)
        for k in range(10):
            actuator('slope%d'%k)
            X('zinc',0,-102-k*7,97+k*1.82,53,3.29)
        actuator()
    end()
def bracket(x,y,z):
    B('zinc',x,y,z+.46,17,8,.92)
    for s in [-1,1]:
        B('sheet',x+s*7.97,y,z+2.46,1.1,8,4.9)
        B('nickel',x+s*9.6,y,z+5,4.1,8,.78)
        Z('frame',x+s*4,y,z+.954,.06,1.25,8)
def hydraulic():
    begin('Fixture','2차 성형 프레스 P–06','box','auto')
    with local([-14,531,0]):
        for y in [-70,70]:
            B('wire',0,y,2,137,31,4,1.18)
            B('steel',0,y,6,137,29,5,1)
            for x in [-56,56]:bolt(x,y,9,2,2,1)
        B('ocean',0,0,45,115,161,73,2.2,27)
        B('ocean',0,0,86,130,179,18,1.5)
        B('tool',0,0,96,123,167,5.)
        for t in [-1,1]:
            B('slate',0,t*72,177,98,21,167,1.95,28)
            for x in [-34,34]:
                Z('nickel',x,t*49,172,154,6.1,16)
                for h in [107,201,239]:Z('tool',x,t*49,h,15.9,9.2,14)
            B('red',-56,t*68,151,9.,5.3,102,1.)
            B('void',-61,t*68,151,1.3,3,94)
            B('lemon',-61.81,t*68,151,.4,2,85)
        B('ice',0,0,256,119,173,41,2.3,24)
        actuator('slide06')
        B('orange',0,0,200,97,126,31,1.52,26)
        B('rust',0,0,184,88,120,6,1)
        actuator('rod06')
        Z('steel',0,0,225,44,22,24)
        actuator()
        Z('ocean',0,0,296,48,26,24)
        for z in [277,316]:
            Z('tool',0,0,z,6,32,24)
            for j in range(8):bolt(28*sin(j*pi/4),28*cos(j*pi/4),z+3,1.86,2,1)
        Z('zinc',0,0,328,17,12,18)
        for z in [103,119,129,178,168]:
            actuator('slide06' if z>160 else 'fixed')
            B('steel' if z%2 else 'tool',-4,0,z,80,76,8,.81)
        actuator()
        for s in [-1,1]:
            for x in [-33,23]:Z('nickel',x,s*29,130,54,3.71,10)
        B('frame',-60,0,257,2,115,23,1.)
        ink('Stamp06',-61.25,0,257,104,20.)
        actuator('slide06')
        ink('Caution',-48.7,0,202,54.3,13.8)
        actuator()
        for t in [-1,1]:
            for z in [79,88,247,264]:bolt(-60.1 if z>105 else -65.1,t*69,z,1.76)
        B('ivory',0,94,136,87,26,127,2.4,18)
        panel(-49,98,144,42,61,'ice',legend='Tooling')
        dial(-61.6,98,197,11)
        B('slate',-46,98,195,31,30,33,1)
        tower(1,96,198)
        for y in [-71,-57,61]:
            hose('wire',[(14,0,316),(39,0,317),(59,y*.2,322),(67,y*.65,312),(63,y,281),(61,y,139),(51,y,83)],2.93,9)
        # HPU with finned vertical motor, filter return and level gauge.
        B('green',6,-105,48,91,39,78,2)
        Z('teal',-11,-106,117,52,16.2,20)
        Z('frame',-11,-106,91,8,18,16)
        for i in range(17):
            t=i*pi*2/17
            Z('teal',-11+16.5*cos(t),-106+16.5*sin(t),117,43,1.14,5,cap=False)
        Z('ivory',27,-106,102,28,9)
        B('frame',-40,-107,54,1.91,9,41,.73)
        B('zinc',-41.23,-107,54,.73,5,34)
        cord('wire',[(12,-108,98),(-20,-139,98),(-60,-124,205),(-22,-80,244)],2.03)
        for t in [-1,1]:
            X('lemon',-80,t*61,88,43,2.5)
            B('lemon',-96,t*60,88,14,23,8,.78)
            Z('wire',-96,t*60,94,5,4.8)
            Z('emerald',-96,t*60,97,2,3.7)
        B('tool',-59,0,43,3.38,135,54,1.27)
        for t in [-1,1]:
            B('ocean',-61,t*33.6,43,2.8,65,51,.54)
            vents(-62.5,t*33.7,27,48,4)
            B('wire',-63,t*6,53,3,2,14)
        hydraulic_equipment()
    end()
def machines():
    decoiler();power_press();table();hydraulic()
if __name__=='__main__':
    machines()
    write(cache/'machines.json',report)

