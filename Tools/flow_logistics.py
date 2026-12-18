"""Inbound steel, outbound packing, pedestrian stacker and logistics lanes."""
from flow_fittings import *
def skid(x,y,z=0,w=112,d=107):
    with local([x,y,z]):
        for s in [-1,0,1]:
            B('wood',s*(w/2-7),0,1.21,14,d,2.42)
            for k in [-1,0,1]:B('wood2',s*(w/2-7),k*(d/2-6),6,13,12,8)
            B('wood',0,s*(d/2-6),10.18,w,11,2.22)
        for j in range(8):
            B('wood' if j%3 else 'wood2',w*(j-3.5)/8,0,12.33,w/8-1.17,d,2.63,.29)
def bale(x,y,rows=3):
    with local([x,y,0]):
        skid(0,0)
        for k in range(rows):
            for i in [-1,1]:
                for j in [-1,1]:
                    a,b=i*26,j*25
                    z=28.86+30.54*k
                    B('stock' if i*j>0 else 'stock2',a,b,z,51.7,49.65,30.46,.35)
                    B('tape',a,b,z+15.3,4.4,49.8,.26)
                    B('tape',a,b+j*24.9,z+11,4.4,.26,8.3)
                    if i<0:ink('Shipment',a-25.96,b+10,z,23,10)
                    if j>0:ink('Lot',a-10,b+25.1,z-1,20,9,'N')
        h=14+30.54*rows
        for s in [-1,1]:
            B('frame',s*31,0,h,2.3,102,.73)
            B('teal',0,s*31,h+.11,106,2.64,.78)
            for t in [-1,1]:
                B('teal',s*52.47,t*31,(h+5)/2,.73,2.6,h-5)
                B('frame',s*31,t*50.21,(h+5)/2,2.26,.73,h-5)
                B('paper',s*52.1,t*47.39,(h+14)/2,1.,4.9,h-14)
                B('paper',s*49.8,t*50.1,(h+14)/2,5,.9,h-14)
        B('paper',-53.1,-5,h-22,.46,39,25)
        ink('Release',-53.48,-5,h-22,38,23)
def stacker():
    begin('Lift','전동 스태커 대기 구역','box','store')
    with local([-680,1516,0],-11):
        # Low forks, load rollers, counterbalanced drive block and rounded shoulders.
        for s in [-1,1]:
            x=s*27
            B('slate',x,30,7.4,18,128,8,1.91)
            B('tool',x,26,11.4,18,123,2, .79)
            B('tool',x,91,6.52,17,15,6,2.56)
            B('frame',x,-27,27,17,14,42,2.34)
            for y in [73,81]:X('bronze',x,y,4,13,4,12)
            Z('frame',s*30,-59,10,12,7)
        Z('rubber',0,-75,9,16,13)
        B('frame',0,-58,20,89,91,27,9,25)
        B('slate',0,-63,36,87,79,16,7.21)
        B('amber',0,-60,57,85,83,42,8,24)
        B('orange',0,-29,60,86,34,51,3.9)
        B('frame',0,-60,79,84,69,9.25,4.13)
        B('gray',0,-64,82,75,54,6,2.41)
        B('wire',0,-86,83,41,14,6.71,2.2)
        ink('Stack',0,-101.81,58,59,17,'S')
        ink('Lift',-42.67,-56,56,44,19)
        for s in [-1,1]:
            B('tool',s*35,-13,117,11,15,216,1.)
            B('frame',s*35,-19,119,14,5.2,214,.93)
            B('zinc',s*28,-8,121,4.6,6,192)
            B('frame',s*20,-6,121,5.4,6,191)
            B('steel',s*21,-6,93,2,7,118)
            for h in [42,74,191,215]:bolt(s*35,-22,h,1.31,1)
            X('tool',s*17,-6,197,6,9,12)
            X('zinc',s*17,-6,197,7,4.3,8)
            # Visible chain links above the drive unit.
            B('wire',s*14,-15,147,2.3,2.4,114)
            for j in range(17):B('tool',s*14,-16,94+6.35*j,2.81,2,2.93)
        B('frame',0,-14,222,83,21,13,1.13)
        Z('slate',0,-10,85,141,7.1)
        Z('chrome',0,-10,163,66,4.5)
        B('wire',0,1,54,72,7,12)
        B('tool',0,1,18,72,7,10)
        for x in range(-24,25,8):B('tool',x,0,35,2.2,4,42)
        ink('Caution',0,-24.76,222,57,10,'S')
        ink('Lift',-42.2,-13,128,15,31)
        Z('signal',21,-68,88,7,4.2)
        Y('tool',-19,-86,75,24,9.8)
        hose('frame',[(-19,-91,62),(-19,-93,106),(-19,-101,130)],5.4)
        B('abs',-19,-101,135,29,14,21,5.9)
        for s in [-1,1]:
            hose('rubber',[(-19+s*10,-101,129),(-19+s*23,-101,128),(-19+s*25,-101,132),(-19+s*23,-101,148),(-19+s*12,-101,148),(-19+s*9,-101,138)],2.27,9)
            X('emerald',-19+s*13,-102,135,5.2,5.01)
        B('signal',-19,-109,135,17.72,6.2,12.9,2)
        cord('wire',[(-20,-98,128),(-13,-109,73),(-12,-70,89),(-19,-86,82)],1.23)
    end()
def receiving():
    begin('Coils','받침대와 입고 코일','box','inbound')
    with local([-574,-1563,0],90):
        for i in range(3):
            y=(i-1)*128
            for s in [-1,1]:
                B('wood2',0,y+s*34,7,119,22,14,1.3)
                B('wood',0,y+s*34,15,122,19,5,1)
                B('frame',0,y+s*34,3,117,23,1)
            for s in [-1,1]:
                B('slate',s*39,y,8,12,103,13,1.)
                B('amber',s*39,y+50,9,11,5,14)
            r=[49,52,46][i]
            coil(0,y,17.5+math.sqrt(r*r-25*25),r,[61,66,77][i],True)
        for s in [-1,1]:B('wood',s*48,0,4,12,363,8)
    end()
    begin('Blanks','입고 강판 적치대','box','inbound')
    with local([-231,-1612,0]):
        for y in [-74,74]:
            skid(0,y,0,175,118)
            for i in range(14 if y>0 else 25):
                B('sheet' if i%3==0 else 'steel',0,y,14.47+i*1.67,166.2,110,1.62)
            h=36.99 if y>0 else 55.36
            for t in [-1,1]:
                B('slate',t*46,y,h,3.8,111,1.)
                for s in [-1,1]:B('slate',t*46,y+s*55.34,(h+4)/2,3.8,1.,h-4)
            ink('Steel',0,y+55.36,25,39,16,'N')
    end()
    begin('Bins','금속 스크랩 수거함','box','inbound')
    with local([-984,-1265,0]):
        for s in [-1,1]:
            B('tool',30*s,0,6,24,105,12)
            B('void',30*s,52.7,6,19,.62,8)
            B('teal',62*s,0,49,4,98,76)
            B('teal',0,47*s,49,122,4,76)
            for x in [-51,-25,25,51]:B('green',x,49*s,52,5,5,73)
            for y in [-42,0,42]:B('green',64*s,y,52,4,6,74)
        B('frame',0,0,13,126,98,6)
        B('frame',0,0,42,117,88,5)
        for j in range(14):
            with local([(j%5-2)*21,(j%4-1.5)*15,46+1.1*j],j*25):
                B('zinc' if j%3 else 'tool',0,0,0,14,41,1.32)
                for t in [-12,0,12]:Z('frame',0,t,.78,.34,4.63,8)
        ink('Return',0,52.1,49,48,23,'N')
        ink('Return',66.18,20,55,31,21,'E')
    end()
def dispatch():
    begin('Packed','출하 팔레트','box','shipping')
    for x,y,n in [(777,-1690,3),(917,-1690,3),(777,-1551,2),(917,-1551,2)]:
        bale(x,y,n)
    end()
    begin('Packing','포장용 밴딩기와 롤러대','box','shipping')
    with local([823,-1013,0]):
        B('frame',0,0,8,111,151,8,1.58)
        B('ivory',0,0,43,106,147,64,2.1,24)
        B('tool',0,0,78,122,169,9,1.3)
        for x in [-1,1]:
            B('red',x*54,0,61,2,147,6)
            for y in [-37,37]:
                B('slate',x*53.5,y,39,2,67,45)
                B('ivory',x*54.2,y,39,2,64,42)
                B('frame',x*55.5,y*1.42,39,3.3,3,14)
        vents(-55.5,-34,26,26,7)
        for j in [-1,1]:
            B('ivory',56*j,0,131,13,25,102,1.8)
            B('frame',48*j,0,131,3,5,98)
            B('rust',46*j,0,132,1.65,2,94)
        B('ivory',0,0,183,126,27,17,2.13)
        actuator('strapHead')
        B('tool',0,0,173,99,6,2)
        B('amber',0,0,171,94,2,2)
        actuator()
        B('slate',-54,47,88,15,29,14,1.23)
        B('tool',-57,47,98,14,12,16,1.)
        panel(-64,47,111,39,45,'gray',legend='Wrap')
        ink('Packing',0,13.76,183,87,14,'N')
        ink('Caution',-41,-13.76,184,31,11,'S')
        for y in range(-77,229,9):
            actuator('bandRoll%d'%((y+77)//9))
            X('nickel',0,y,84,92,4.04,10)
        actuator()
        for x in [-1,1]:
            B('ocean',x*48,151,82,5,153,15)
            for y in [88,211]:
                foot(x*48,y,r=5.2)
                B('tool',x*48,y,43,6,6,78)
            B('steel',x*48,152,23,4,126,3)
            for y in range(92,216,21):bolt(x*48-2.6,y,82,1.04)
        actuator('replace')
        for j in [-1,1]:
            Y('wire',0,-90,87+j*7,24,3.43)
            B('red',0,-98,87+j*7,15,8,11,1.16)
        B('slate',0,-90,78,23,18,24,.77)
        X('zinc',-12,-90,78,3.7,4.36)
        actuator()
        for t in [-1,1]:
            Z('zinc',t*54,-61,88,13,4.1)
            B('tool',t*55,-51,86,12,49,8,1.)
            for y in [-29,-73]:bolt(t*55,y,90.2,1.7,2,1)
        actuator('replace')
        for y in [-31,88,159]:
            B('stock2' if y>0 else 'stock',0,y,107,65,50,38,.49)
            B('tape',0,y,126.18,65,5.8,.37)
            ink('Lot',-32.64,y,111,31,13)
            for t in [-1,1]:
                B('teal',0,y+t*14,126.36,66,2.43,.42)
                B('teal',-32.76,y+t*14,107,.48,2.53,39)
                B('teal',32.76,y+t*14,107,.48,2.53,39)
        actuator()
        B('tool',65,-61,106,7,17,61,.92)
        B('tool',58,-61,82,20,23,6,.74)
        tube('steel',(65,-26,83),(65,-61,126),2.46)
        actuator('strapReel')
        X('tool',55,-61,133,13,29,28)
        X('steel',63,-61,133,14,7,12)
        X('teal',54,-61,133,9,30,28)
        X('tool',47,-61,133,2,29,28)
        arc('zinc',(45,-61,133),27,1.54,0,28)
        X('nickel',44.31,-61,133,5,7,18)
        X('orange',41,-61,133,5,4.66,8)
        for j in range(6):
            a=j*pi/3
            bolt(45.81,-61+19*cos(a),133+19*sin(a),1.05)
        actuator()
        # The band path is visible from the roller end.
        tube('teal',(55,-34,146),(55,-14,118),1.34,6)
        B('steel',55,-18,124,7,9,16,.57)
        for j in [-1,1]:
            for z in [96,126,156,172]:
                bolt(56*j,-12.65,z,1.06,1,-1)
            B('tool',56*j,-12.77,127,2,.75,42)
        ink('Electrical',0,-73.67,47,16,13,'S')
        for x in [-40,40]:
            B('slate',x,-73.51,41,17,1.44,43,.49)
            for i in range(8):B('gray',x,-74.43,28+3.3*i,14,1.31,1.02)
    end()
    begin('Weight','출하 저울과 라벨 프린터','box','shipping')
    with local([783,-1280,0]):
        B('slate',0,0,5,134,129,10,1.82)
        B('steel',0,0,11,131,126,4,.85)
        for j in range(-6,7):B('tool',j*10,0,13,1,119,.31)
        Z('nickel',63,57,72,127,4)
        B('ivory',63,57,137,16,34,29,2.2)
        ink('Scale',54.88,57,139,29,18)
        for j in range(5):X('emerald' if j==4 else 'frame',54.65,48+4.41*j,127.7,1.25,1.14,9)
        cord('wire',[(66,53,143),(49,79,91),(96,57,54),(63,57,7)],.91)
        tote(-10,-15,13.2,65,74,48,'crate',True)
    end()
    begin('ShippingDesk','송장 출력대 및 포장 자재','box','shipping')
    with local([1021,-1226,0]):
        B('slate',0,0,87,83,166,7,1)
        for t in [-1,1]:
            for j in [-1,1]:
                B('frame',35*t,76*j,43,6,6,86)
            B('gray',34,74*t,129,4,4,98)
        B('zinc',0,0,28,72,158,4)
        B('ivory',35,0,135,3,146,68,1)
        ink('Board',33.31,19,135,44,55)
        ink('Dispatch',33.28,-40,143,61,18)
        B('wire',0,-46,106,47,50,31,4)
        B('ivory',-4,-46,114,42,50.25,21,4)
        B('void',-25.5,-46,107,6,41,4)
        B('label',-35,-46,106,14,30,.36)
        ink('Lot',-35,-46,106.31,12,29,'U')
        for j in range(7):
            with local([-4,37,92+j*1.03],j%2*4):B('stock2',0,0,0,59,61,.84)
        for j in range(3):
            ring('ivory',[j*17-21,55,119],3.2,7.71,41,2,14)
        tote(0,33,30,62,81,46,'drum')
    end()
def logistics():receiving();dispatch();stacker()
if __name__=='__main__':
    logistics()
    write(cache/'logistics.json',report)

