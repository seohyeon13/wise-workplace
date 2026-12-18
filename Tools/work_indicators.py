"""Small live diagrams for instruments and the eight shipyard field sheets.
All graphics are part of the existing UI atlas, with no new mesh or draw call.
"""
import math

def diagram(draw,x,y,code,phase,label,value):
    raw=x+178,y+42
    # A stable 104 x 90 region to the right of the readout. Nothing is drawn
    # behind the Korean label or engineering unit. All coordinates are pixels.
    def p(a,b):return raw[0]+a,raw[1]+b
    ink='#d4e7eb';dim='#567782';mid='#355566';dark='#081927';active='#5ae6bd'
    gold='#efba55';cyan='#59bde3'
    def box(a,b,c,d,col,edge=None):draw.rectangle((*p(a,b),*p(c,d)),fill=col,outline=edge)
    def circle(a,b,r,col,edge=None,w=1):draw.ellipse((*p(a-r,b-r),*p(a+r,b+r)),fill=col,outline=edge,width=w)
    def line(points,col,w=2):draw.line([p(*z) for z in points],fill=col,width=w,joint='curve')
    def poly(points,col,edge):draw.polygon([p(*z) for z in points],fill=col,outline=edge)
    def status(a,b,lit):
        circle(a,b,7,active if lit else mid)
        if lit:line([(a-3,b),(a-1,b+3),(a+4,b-3)],dark,2)
    def cross(a,b):
        for i in (-1,1):
            line([(a+6*i,b),(a+16*i,b)],gold)
            line([(a,b+6*i),(a,b+16*i)],gold)
        circle(a,b,11,None,gold)
        circle(a,b,2,ink)
    box(0,0,103,89,dark,mid)
    for a in range(10,102,16):
        for b in range(9,87,16):box(a,b,a,b,'#345063')
    t=min(1.,phase*.125)
    if code in ('ST-41','BA-56','BK-03','DK-15','DK-16','PS-06','DL-11','HY-24'):
        if code=='HY-24':
            # Gangway manifest. The two card marks tally with the head count.
            for i in [0,1]:
                a=8+46*i
                box(a,9,a+39,78,mid,dim)
                circle(a+19,26,10,ink)
                poly([(a+4,58),(a+6,43),(a+13,38),(a+24,38),(a+32,43),(a+34,58)],ink,ink)
                box(a+5,63,a+26,65,dim)
                status(a+27,69,phase>1+i*3)
        elif code=='DL-11':
            box(9,28,65,56,mid,ink)
            for u in range(14,63,6):line([(u,32),(u,53)],dim,1)
            poly([(70,32),(84,32),(94,46),(94,59),(70,59)],cyan,ink)
            box(74,36,83,45,dark)
            for a in [19,32,81]:circle(a,60,7,dark,ink,2)
            for i in [0,1]:status(14+i*20,15,phase>=i*4+2)
            line([(6,69),(97,69)],dim)
        elif code=='PS-06':
            for i in range(4):
                a=20+i*19
                box(a-7,23,a+7,62,mid,dim)
                circle(a,23,7,dark,cyan,2)
                circle(a,62,7,dark,active if phase>=2+i else dim,2)
            line([(8,72),(94,72)],ink,3)
        elif code=='ST-41':
            for i in range(8):
                b=56-i*6
                poly([(7,b+9),(44,b-2),(94,b+3),(54,b+14)],mid,active if i<phase else dim)
            line([(25,18),(25,70)],gold,3)
            line([(77,20),(77,72)],gold,3)
        else:
            # Hull plan, numbered from the stern, with the surveyed block lit.
            poly([(7,19),(62,19),(80,23),(97,43),(80,64),(62,69),(7,69)],mid,ink)
            chosen={'BA-56':2,'BK-03':3,'DK-15':1,'DK-16':4}[code]
            if phase>=4 and code=='BK-03':chosen+=1
            for i in range(5):
                a=12+i*13
                for b in [24,46]:
                    box(a,b,a+10,b+17,active if phase and i==chosen and (phase>=6 or b==24) else dark,dim)
            line([(8,44),(91,44)],ink,1)
            if phase<8:cross(17+13*chosen,32 if phase<4 else 54)
            else:status(85,72,True)
    elif code in ('IN-18','IN-06','WS-21','BJ-03','PV-16','LB-03'):
        box(11,15,91,52,ink)
        for i in range(19):
            a=16+i*4;w=1+(i*17%5)%3
            box(a,19,a+w-1,46,dark)
        if 1<phase<6:line([(5,14+phase*6),(97,14+phase*6)],gold,3)
        for i in range(2):status(37+i*27,69,phase>=(4 if not i else 6))
    elif code in ('QC-14','WD-20','QC-18'):
        circle(50,43,36,mid,ink)
        circle(50,43,30,dark)
        for i in range(17):
            ang=math.radians(230.-i*17.5)
            line([(50+q*math.cos(ang),43-q*math.sin(ang)) for q in [24,29]],ink,1+(i%4==0))
        ang=math.radians(184 if phase<3 else 123 if phase<5 else 63 if phase<7 else 96)
        line([(50,43),(50+26*math.cos(ang),43-26*math.sin(ang))],gold,3)
        circle(50,43,4,active)
        if phase>5:status(84,71,True)
    elif code=='AS-07':
        box(7,31,96,69,mid,ink)
        for j in range(2):
            a=31+40*j
            circle(a,50,15,dark,dim,2)
            poly([(a+10*math.cos(i*math.pi/3),50+10*math.sin(i*math.pi/3)) for i in range(6)],
                active if phase>=4+2*j else gold if phase==3+2*j else dim,ink)
            circle(a,50,4,dark)
            status(a,17,phase>=4+2*j)
    elif code=='PK-22':
        circle(48,43,34,mid,ink)
        for i in range(8):
            a=48-26*math.cos(i*math.pi/4);b=43+26*math.sin(i*math.pi/4)
            circle(a,b,7,gold if phase==i+1 else active if phase>i+1 else dark,ink)
        line([(77,41),(98,41)],cyan,3)
    elif code in ('FL-12','QS-02','RC-10','PB-19'):
        box(10,60,94,65,mid,ink)
        box(24,67,79,77,mid,dim)
        if 2<=phase<=7:
            box(34,19,69,58,mid,ink)
            box(32,15,71,23,cyan)
            box(38,30,65,50,active if phase>=4 else dim)
        for i in range(11):
            a=31+4*i
            box(a,70,a+1,74,active if i<phase*1.4 else dark)
    elif code in ('UT-04','FL-72','SP-12'):
        circle(49,43,35,mid,ink)
        circle(49,43,23,dark,dim)
        for i in range(8):
            a=49+29*math.cos(i*math.pi/4);b=43+29*math.sin(i*math.pi/4)
            circle(a,b,4,active if i<phase else dim)
        a=49+26*math.cos(t*math.tau);b=43+26*math.sin(t*math.tau)
        cross(a,b)
    elif code in ('MK-31','BJ-19'):
        poly([(12,12),(91,12),(91,74),(12,74)],mid,ink)
        for i in range(3):
            a=25+26*i
            line([(a,17),(a,69)],active if i<t*3 else dim,3)
        line([(15,43),(89,43)],ink)
        cross(25+26*min(2,phase//3),43)
    elif code in ('KQ-22','RM-15'):
        box(16,21,87,74,dark,ink)
        for i in range(8):
            box(20+i*8,54-i%3*3,26+i*8,70,gold)
        if code=='KQ-22':
            box(42,6,60,21,mid,ink)
            line([(51,22),(51,60)],cyan,4)
            q=math.cos(t*math.tau)*21
            line([(51-q,62),(51+q,56)],active,4)
        else:
            for a in [36,67]:
                circle(a,38,14,mid,ink)
                for j in range(4):
                    q=math.pi*(j*.5+t*(1 if a==36 else -1))
                    line([(a,38),(a+11*math.cos(q),38+11*math.sin(q))],active)
    elif code in ('PC-05','PL-08'):
        line([(4,50),(95,50)],dim,7)
        for a in [30,76]:
            circle(a,50,17,dark,cyan,2)
            poly([(a-8,39),(a+11,50),(a-8,61)],active if phase>=3 else mid,ink)
            status(a,16,phase>=3)
    elif code in ('AC-23','AH-02'):
        circle(50,44,36,mid,ink)
        for i in range(5):
            t0=i*math.tau/5+t*math.pi
            poly([(50+r*math.cos(t0+dt),44+r*math.sin(t0+dt)) for r,dt in [(4,0),(29,.25),(33,.54),(27,.88),(12,.72)]],cyan,ink)
        circle(50,44,7,dark,active,2)
    else:
        # Oscilloscope display for SC-04 vibration readings.
        for a in range(10,100,11):line([(a,9),(a,78)],mid,1)
        for b in range(10,79,11):line([(9,b),(94,b)],mid,1)
        line([(9+a,43+math.sin(a*.37+phase)*(7+13*math.sin(.17*a)**2)) for a in range(86)],active)
