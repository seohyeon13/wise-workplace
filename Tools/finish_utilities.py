"""Centimetre details of panel doors, bench hardware and extinguisher tags."""
from math import sin,cos,pi
def finish(d,flow=None,retool=False):
    box,tube=d.box,d.tube
    N,J,F,O,P,Y='TrimNickel','TrimJoint','TrimFrame','TrimOrange','TrimPipe','TrimOchre'
    W,B,S='TrimPaper','TrimBlue','TrimSteel'
    for i,y in enumerate([y+96 for y in flow["press_y"]] if flow else [-1004,-304,396,1096]):
        x=-764.25
        for t in [-1,1]:
            box(J,(x,y+25*t,160),(.42,.68,96))
            box(J,(x,y,160+48*t),(.42,50,.66))
            z=160+34*t
            tube(F,(x+1,y-25,z-4),(x+1,y-25,z+4),1.34)
            tube(N,(x+1,y-25,z-1),(x+1,y-25,z+1),1.52)
            for v in [-21,21]:tube(S,(x,y+v,z),(x+.7,y+v,z),.67,6)
        box(F,(x+.28,y+21,166),(1.4,4.3,18))
        box(J,(x+1.3,y+21,165),(2.6,2.3,14))
        tube(N,(x+2,y+21,170),(x+3,y+21,170),1.13)
        box(J,(x+.33,y,199),(1,29,5))
        for t in range(11):
            box(W,(x+.89,y-11+t*1.25,199),(.19,.62 if t%3 else 1,2 if t%5 else 2.9))
        for t in range(i+1):box(Y,(x+.9,y+10-2*t,199),(.19,1.31,2.6))
        for j,m in enumerate([P,O,'TrimSignal']):
            p=y-12+j*12
            tube(J,(x,p,188),(x+1.1,p,188),2.63,16)
            tube(m,(x+1.1,p,188),(x+2.5,p,188),1.95,16)
            box(W,(x+.43,p,193),(.42,7,1.42))
        for m,off,r in [(J,.38,9.2),(Y,.82,8.1)]:
            tube(m,(x,y,176),(x+off,y,176),r,3)
        box(J,(x+1,y,176),(1,1.16,5))
        box(J,(x+1,y,171.9),(1,1.16,1.16))
        box(W,(x+.23,y-4,126),(.54,29,13))
        for j in range(5):
            box(F,(x+.56,y-5,122+j*1.8),(.12,22 if j!=2 else 18,.62))
        for t in [-13,0,13]:
            tube(F,(-782,y+t,104),(-782,y+t,110),2.89,8)
    for k,y in enumerate([-1000,-300,400]):
        if flow:
            # Reorient bolts and instruments in the same local frame as each original bench.
            row=next(r for r in flow['actors'] if r['key']=='Prop_%03d'%(39+3*k))
            assert row['yaw']==90
            cx,cy,_=row['xyz']
            def at(x,b,z):return (cx-b,cy+x-650,z)
            def box(m,pos,dims):d.box(m,pos,(dims[1],dims[0],dims[2]))
        else:
            def at(x,b,z):return (x,y+b,z)
        def rod(m,x,b,z,x2,b2,z2,r,n=12):tube(m,at(x,b,z),at(x2,b2,z2),r,n)
        if not retool:
            # Form a chromed ratchet at one grip and a steel cross peen on the other.
            for a in [-11,-8,-5,-2,1,4,7]:
                rod(F,595+a*.866,6+a*.5,92,595+(a+.36)*.866,6+(a+.36)*.5,92,2.04)
            rod(N,603.66,11,92.1,614,17,92.1,1.36)
            rod(N,614,17,90.5,614,17,94.5,3.45,18)
            rod(J,614,17,94.5,614,17,95,2.15)
            rod(N,614,17,95,614,17,96.6,1.32,6)
            rod(J,632.4,8.2,92.8,635.3,7.1,92.8,2.83)
            rod(N,635.3,7.1,92.8,643,4.35,92.8,1.95)
            rod(S,640, -3.8,93.4,645.8,12,93.4,2.9)
            rod(N,645.4,11,93.4,646,12.7,93.4,3.05)
        # Wood edge band, corner protection and vice mounting bolts.
        box(F,at(650,37.62,86.3),(180,.65,1.6))
        for a in [563,580,624,668,710,737]:
            rod(N,a,37.9,86.3,a,38.4,86.3,.52,6)
        for t in [-1,1]:
            for j in [-1,1]:
                rod(N,705+9*t,26+6*j,95.9,705+9*t,26+6*j,97.35,1.14,6)
        if not retool:
            # Graduated socket rail.
            box(J,at(593,-15,91.4),(48,8,1.8))
            for j in range(9):
                x=573+5*j;r=1.15+j*.113;z=96+j*.37
                rod(N,x,-15,92,x,-15,z,r)
                rod(S,x,-15,z-.86,x,-15,z-.4,r+.09)
                rod(J,x,-15,z,x,-15,z+.05,r*.74,6)
            # Driver standing on its battery. Nylon overmould, battery catch, belt clip and chuck.
            x=668+k*6;b=-6+k*5
            box(J,at(x,b,93.1),(14,9.6,5.2))
            box(O,at(x,b,95.6),(14.2,9.8,1.37))
            box(W,at(x,b+4.85,93),(8,.24,2.5))
            box(F,at(x,b+5,93), (6,.15,1.3))
            rod(J,x,b,96,x-2.6,b,108,3.26)
            rod(O,x-1,b,96,x-3.5,b,108,2.83)
            box(J,at(x+1.2,b,105),(3,4,3.75))
            for a,e,r,m in [(-10,-8,4.03,J),(-8,1,4.43,O),(1,3,4.28,J),(3,5,3.82,N),(5,8,3.36,F),(8,11,2.43,J),(11,12,1.7,N),(12,16,.5,S)]:
                rod(m,x+a,b,110,x+e,b,110,r,18)
            for j in range(4):box(J,at(x-7+j,b+4.22,110),(.49,.48,3.28))
            for j in range(15):
                t=2*pi*j/15
                rod(N,x+5,b+3.34*cos(t),110+3.34*sin(t),x+7.9,b+3.34*cos(t),110+3.34*sin(t),.155,6)
            for j in range(4+k):
                a=645+(j*7)%15;b=19+(j//2)*5
                rod(S,a,b,90.5,a,b,92.2,1.53,6)
                rod(J,a,b,92.2,a,b,92.3,.8)
        # Orange air hose hooked to the left of the bench, with a brass coupling.
        rod(F,561,5,71,550,5,71,1.49)
        pts=[]
        for j in range(81):
            t=j*2*pi/20
            pts.append(at(558-j*.074,5+17*sin(t),55+17*cos(t)))
        pts.extend([at(551,18,65),at(551,24,53),at(551,25,32)])
        for a,b in zip(pts,pts[1:]):tube(O,a,b,.97,8)
        rod(Y,551,25,32,551,25,27,1.47,8)
        rod(N,551,25,27,551,25,25,.93)
    box=d.box
    for x in [-1030,1030]:
        for j in [-11,11]:
            a=x+j
            tube(Y,(a+2,-1585,45),(a+6,-1576,29),.14,6)
            box(W,(a+6,-1575.8,24), (6.25,.27,10.45))
            box(P,(a+6,-1575.58,27.5),(5.9,.22,1.6))
            for n in range(5):box(F,(a+6,-1575.56,20.4+n*1.2),(5.4,.22,.33))
            for n in [-1,1]:box(F,(a+6+n*1.2,-1575.56,23),(.18,.22,5.8))

