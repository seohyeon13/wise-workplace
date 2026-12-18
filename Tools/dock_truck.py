"""Counterbalanced FL-01 with a moving carriage, hydraulics, wheels and controls."""
import math
import numpy as np
from dock_parts import *
import dock_motion as M
import dock_driver as D
t=M.t

def tire(radius,side,front):
    r=radius
    w=9.42 if front else 7.58
    n=44
    with local([0,0,0],-90,0):
        # Stepped sidewall and two shoulder courses of tread. The bevels
        # between the lugs stay clear of the maximum rolling radius.
        stack('tire',[(-w,.57*r,.57*r),(-w,.69*r,.69*r),(-w+.65,.85*r,.85*r),
                      (-w+1.97,r-1.56,r-1.56),(-w+2.47,r-.85,r-.85),(w-2.47,r-.85,r-.85),
                      (w-1.97,r-1.56,r-1.56),(w-.65,.85*r,.85*r),(w,.69*r,.69*r),
                      (w,.57*r,.57*r)],n,cap=False)
        for direction in (-1,1):
            Z('darkRim',0,0,direction*(w-1.12),3.11,.62*r,32)
            arc('tread',[0,0,direction*(w+.04)],r*.74,.275,2,40,5)
            for i in range(24):
                with local([0,0,0],i*15.+1.75*direction):
                    with local([r-.69,0,direction*(w/2-1.)],direction*21.,0):
                        B('tread',0,0,0,1.04,r*.157,w-1.)
        ring('gun',np.array([0.,0.,side*(w+.28)]),.46*r,.575*r,2.1,2,32)
        arc('hub',[0.,0.,side*(w+1.25)],r*.544,.573,2,34)
        Z('hub',0,0,side*(w-.1),1.01,r*.48,30)
        Z('gun',0,0,side*(w+.58),2.2,.254*r,24)
        Z('darkRim',0,0,side*(w+1.7),1.4,.18*r,20)
        Z('steel',0,0,side*(w+2.39),.337,.139*r,20)
        for i in range(6):
            with local([0,0,0],i*60.):
                Z('gun',.385*r,0,side*(w+.529),.36,1.95,10)
                Z('zinc',.385*r,0,side*(w+1.12),1.07,1.35,6)
        B('capGold',0.,.367*r,side*(w+.51),1.68,.185*r,.119)


def hood():
    # Deep rounded rear counterweight and the upright battery door.
    stack('stripe',[(13.,10.,42.,-173.,0.),(18.,11.,49.,-173.,0.),
          (38.,11.4,52.7,-174.,0.),(45.,11.4,51.6,-174.,0.)],36,.52)
    stack('sun',[(46.3,37.,49.,-145.,0.),(51.,40.,53.,-145.,0.),
        (62.,39.,53.,-145.,0.),(82.,36.6,52.,-145.,0.),
        (89.,32.,50.2,-145.,0.),(91.,31.,47.8,-145.,0.)],48,.57)
    stack('stripe',[(86.,29.,47.,-144.,0.),(90.,29.6,47.,-144.,0.),
        (94.,24.,42.,-144.,0.)],38,.56)
    B('stripe',-89.,0.,44.,49.,99.,69.,4.85)
    B('stripe',-148.,0.,45.,66.,39.,8.,2.46)
    B('sun',-91.,0.,45.,46.,104.,64.,4.02)
    B('charcoal',-97.,0.,77.,58.,101.,7.61,1.66)
    B('charcoal',-133.,0.,94.,42.,64.,2.,.42)
    for x in np.arange(-148.,-119.,3.87):
        B('void',x,0.,95.12,1.62,46.,.36)
        B('gun',x-.7,0.,95.39,.33,45.9,.22)
    for side in (-1,1):
        y=side*52.35
        B('heat',-93.,y,46.,37.,1.1,47.,.52)
        B('sun',-93.,y+side*.72,46.,36.,.94,46.,.34)
        B('stripe',-94.,y+side*1.34,43.5,30.7,.426,20.6,.18)
        sign(5,-94.,y+side*1.65,43.5,29.44,18.96,side*90.)
        for x in (-82.,-104.):
            Y('gun',x,y+side*1.10,65.,.82,1.46,8)
        B('stripe',-134.5,side*52.96,67.,36.,1.5,9.,.68)
        B('rubber',-135.,side*52.26,80.6,17.4,2.4,3.41,1.)
        sign(6,-134.5,side*53.87,67.,34.5,7.9,side*90.)
        B('capGold',-122.8,side*52.78,55.,9.,1.62,2.12,.58)
        B('stripe',-180.,side*30.,63.,5.4,20.,13.,2.03)
        B('red',-183.1,side*32.,64.,1.88,10.22,8.32,.85)
        B('cold',-183.1,side*23.99,64.,1.78,5.86,8.15,.78)
        B('orange',-180.16,side*32.,75.,4.3,8.9,4.2,.87)
    placard(7,-184.12,0.,68.,36.,13.6,180.,'darkRim',3.3)
    B('rubber',-184.,0.,36.,4.,32.,14.,1.)
    B('void',-186.13,0.,36.,1.,20.,10.)
    Z('zinc',-187.06,0.,36.,12.71,1.82,9)
    for y in (-31.,31.):B('red',-183.8,y,28.,2.1,13.,2.83,.48)
    B('stripe',-136.,0.,28.,51.,39.,29.,4.16)
    Y('gun',-138.,0.,M.REAR_R,72.,6.16)
    Y('gun',0.,0.,M.FRONT_R,88.,9.5)


def cockpit():
    # Two steps, non-slip floor and rounded fenders over the driving wheels.
    B('gun',-38.,0.,25.,92.,65.,25.,2.9)
    B('stripe',-43.,0.,37.,72.,98.,8.,1.64)
    B('rubber',-42.,0.,41.55,57.,81.,1.1,.33)
    for side in (-1,1):
        B('stripe',-51.,side*47.,18.,33.,18.,9.,1.72)
        B('tool',-51.,side*49.,22.6,31.8,17.,1.15,.29)
        for i in range(8):B('rubber',-63.+3.49*i,side*49.3,23.34,1.13,15.,.64)
        for i in range(9):B('tool',-64.+3.64*i,side*46.,41.1,1.12,9.3,.43)
        B('gun',-4.,side*43.8,61.,56.,25.,7.5,2.17)
        B('sun',-4.,side*44.9,64.,57.,24.,4.68,1.6)
        B('sun',-31.,side*44.,53.,5.,23.,23.,1.59)
        B('stripe',-8.,side*57.1,62.,28.,.74,2.1,.28)
        B('capGold',-8.,side*57.65,62.,13.6,.36,1.8)
        X('steel',12.,side*20.,31.,43.,8.1)
    B('stripe',-78.,-2.,61.,39.,46.,36.,3.7)
    # Suspension, seat rails and back cushion.
    for i in range(4):
        B('rubber',-79.,-2.,72.+i*2.,45.-i*.62,46.,1.74,.76)
    for y in (-18.,14.):B('steel',-78.,y,79.,46.,4.21,3.13,.77)
    B('pad',-73.,-2.,81.,49.,49.,6.22,2.91)
    B('charcoal',-73.,-2.,84.35,45.,42.,5.4,2.42)
    with local([-94.,-2.,107.],-9.,1):
        B('stripe',-1,0.,0.,8.5,47.,52.,3.86)
        B('pad',2.2,0.,0.,8.52,43.,46.,3.87)
        for z in (-14.,-6.,2.,10.):B('charcoal',6.04,0.,z,1.24,37.,5.4,.58)
    for side in (-1,1):
        B('pad',-80.,-2.+side*21.,86.,36.,6.,8.,2.88)
        Y('gun',-93.,-2.+side*24.4,88.,3.,4.4)
        B('capGold',-81.,-2.+side*21.4,95.,6.,4.41,6.12,1.24)
    # Wide lap belt with bright contrasting stitching and a real buckle.
    pts=[[-81.,-24.,94.],[-71.,-23.,101.],[-64.,-19.6,104.],[-59.,-14.,106.],
         [-56.6,-7.,106.7],[-56.1,-1.,106.7],[-56.8,6.,106.7],[-59.7,12.,106.2],
         [-64.,16.5,103.8],[-70.,19.8,101.],[-81.,20.,94.]]
    for i,p in enumerate(pts[:-1]):
        q=pts[i+1];v=np.array(q)-p
        with local(np.mean([p,q],axis=0),math.degrees(math.atan2(v[1],v[0]))):
            with local([0,0,0],-math.degrees(math.atan2(v[2],np.hypot(*v[:2]))),1):
                B('belt',0,0,0,np.linalg.norm(v)+.64,.76,4.92)
                for u in (-1,1):B('gun',0,-.41,u*1.93,np.linalg.norm(v),.13,.16)
    B('gun',-56.,-.16,106.81,2.23,7.4,6.14,.66)
    B('signal',-54.87,-.21,106.8,.3,4.26,2.56,.16)
    # Column and multi-function display.
    B('stripe',6.,0.,68.,29.,62.,45.,6.)
    B('stripe',-.5,-5.,91.,24.,48.,19.,3.)
    tube('charcoal',(-15.,-10.,61.),tuple(D.STEER),6.32)
    tube('gun',(-27.,-10.,102.),tuple(D.STEER),4.62)
    with local([-7.,-10.,109.],-33.,1):
        B('rubber',0.,0.,0.,4.12,24.6,16.21,1.32)
        B('void',-2.18,0.,0.,.63,22.,13.97)
        sign(8,-2.6,0.,0.,21.,12.47,180.)
    B('stripe',-46.,26.,76.,21.,18.6,37.,3.18)
    B('gun',-46.,26.,95.,16.3,13.,2.,.64)
    for i in range(4):Z('rubber',-46.,26.,96.+i*1.52,1.7,5.1-i*.86,14)
    for i,y in enumerate((32.,38.)):
        tube('steel',(-44.,y,92.),(-39.,y,102.-i),1.13)
        bulb('stripe',[-39.,y,103.-i],[1.9,1.9,3.18])
    Z('stoplight',-53.,30.1,96.82,1.76,1.62,10)


def guard():
    # The right glove braces against the canted grab bar while reversing.
    hrot=rot(D.RAIL_YAW)@rot(D.RAIL_TILT,1)
    for side in (-1,1):
        p=D.HANDRAIL+hrot@np.array([0.,0.,side*10.81])
        q=[-109.,48.,p[2]]
        tube('gun',p,q,2.16,14)
        bulb('gun',p,[2.24,2.17,2.17])
        X('darkRim',-107.,48.,p[2],2.,3.36,12)
    with local(D.HANDRAIL,D.RAIL_YAW):
        with local([0.,0.,0.],D.RAIL_TILT,1):
            Z('gun',0.,0.,0.,21.73,2.04,15)
            Z('rubber',0.,0.,0.,16.2,2.65,16)
            for h in (-8.,8.):Z('capGold',0.,0.,h,1.5,2.74,14)
    for side in (-1,1):
        y=48.*side
        for x,x1,z in ((9.,-8.,64.),(-110.,-111.5,81.)):
            # Uprights support the roof, handles, mirrors and work lights.
            with local([.5*(x+x1),y,(z+207.)*.5],math.degrees(math.atan2(x1-x,207.-z)),1):
                B('stripe',0.,0.,0.,6.7,5.18,math.hypot(x1-x,207.-z)+2.3,1.)
        B('stripe',-59.,y,206.,121.,7.,7.,1.5)
        B('gun',-59.,y+side*3.6,206.,91.,.42,1.9)
        hose('gun',[(.17,y,102.),(-10.,y,103.),(-14.,y,139.),(-4.,y,140.)],1.61)
        B('sun',-109.68,y,102.,9.,7.1,23.,1.23)
        for z in (95.,110.):Y('gun',-110.,y+side*4.,z,1.12,1.54,6)
        B('stripe',-109.64,y,165.,11.,6.5,26.,.66)
        sign(9,-109.64,y+side*3.39,165.,10.1,24.,90.*side)
        tube('gun',(-4.,y,174.),(-9.,side*39.,176.),1.1)
        with local([-10.,side*38.,175.],side*14.):
            B('stripe',0.,0.,0.,3.6,11.,16.4,1.38)
            B('glass',-1.79,0.,0.,.786,9.83,15.,.37)
        B('charcoal',-2.,y,195.,12.,11.,9.,1.78)
        B('oyster',4.3,y,195.,2.2,9.,6.72,.74)
        B('lamp',5.66,y,195.,.68,7.6,5.21,.2)
        B('stripe',-114.2,y,199.,9.,9.6,10.6,1.14)
        B('red',-119.,y,200.4,1.57,7.86,5.51,.64)
    for x in [-112.,-6.5]:
        B('stripe',x,0.,206.,9.,96.,6.7,1.26)
    for x in np.linspace(-97.,-22.,6):B('gun',x,0.,206.,5.9,94.,3.62,.48)
    placard(11,-117.,0.,205.,41.,10.,180.,'gun',2.75)
    X('gun',-111.5,-32.1,212.,13.,2.57)
    Z('gun',-110.,-32.,214.,6.45,4.78)
    Z('rubber',-110.,-32.,216.7,2.12,6.15,16)
    Z('orange',-110.,-32.,222.,9.,5.176,24,r2=4.58)
    Z('capGold',-110.,-32.,226.79,.76,4.66,21)
    for z in (220.,223.):arc('heat',[-110.,-32.,z],5.13,.17,2,22,4)
    cord('wire',[(-110.,-32.,215.),(-115.,-23.,214.),(-115.,6.,210.),(-113.,7.,209.)],.58)


def controls(rig,v,c):
    def machinery(name,point,mat):
        return rig.body(name, v.pos+mult(v.rot,point),v.rot@mat,rest=point)
    with machinery('steering',D.STEER,c.steer):
        Z('pad',0,0,-2.64,7.1,3.28)
        Z('charcoal',0.,0.,.0,3.3,5.3,16)
        Z('gun',0.,0.,1.69,.776,3.96,16)
        Z('capGold',0.,0.,2.12,.42,2.04,12)
        for th in (0.,120.,240.):
            with local([0,0,0],th):
                B('stripe',9.,0.,0.,10.,3.06,1.54,.63)
        arc('rubber',[0.,0.,.2],13.81,1.53,2,38,10)
        Z('gun',0,-12.85,3.25,5.8,1.52)
        Z('stripe',0,-12.85,8.05,9.88,2.65,18)
        Z('gun',0,-12.85,13.,.43,2.38,18)
        Z('capGold',0,-12.85,13.27,.317,1.27,12)
    with machinery('lever',D.STICK,c.lever):
        Z('steel',0.,0.,11.,20.,1.32)
        Z('rubber',0.,0.,D.LEVER,11.3,2.63,18)
        Z('gun',0.,0.,D.LEVER+5.73,.62,2.7,18)
        Z('capGold',0.,0.,D.LEVER+6.11,.61,1.89,14)
    for s in (-1,1):
        with machinery('pedal'+('L' if s<0 else 'R'),D.PAD[s],c.pedal[s]):
            B('rubber',5.5,0.,-.64,28.,12.1,1.83,.52)
            for x in np.linspace(1.,18.,9):B('tread',x,0.,.41,.961,11.41,.23)
    for (axle,s),tiredata in v.tires.items():
        name=axle+('L' if s<0 else 'R')
        spin=mat3(tiredata.steer,tiredata.roll)
        with machinery(name,tiredata.center,spin):
            tire(tiredata.radius,s,axle=='front')
    with machinery('beacon',[-110.,-32.,222.],mat3(ts*420.)):
        for j in (-1,1):
            B('rotor',j*5.11,0.,0.,1.48,5.71,7.72,.315)
            B('lamp',j*5.93,0.,0.,.53,3.21,6.8)
    # Reverse lamps retract behind the opaque reflector when switched off.
    reverse=M.window(t,10.28,10.41,17.96,18.09)+M.window(t,36.27,36.4,43.09,43.21)
    braking=1.-np.clip(np.abs(v.speed)/31.,0.,1.)+np.clip(-np.sign(v.speed)*v.accel/68.,0.,1.)
    for name,dy,light,on in [('reverse',24.,'lamp',reverse),('brake',32.,'stoplight',braking.clip(0.,1.))]:
        point=[-181.2,0.,64.]
        with rig.body(name,v.pos+mult(v.rot,vec(-181.2-on*3.12,0.,64.)),v.rot,rest=point):
            for j in (-1,1):B(light,0.,dy*j,0.,.81,5.2 if name=='reverse' else 9.,6.9,.32)


def main(rig,v):
    with rig.body('truck',v.pos,v.rot,rest=[0,0,0]):
        hood()
        cockpit()
        guard()
        shadow(-73.,0.,.62,177.,91.)
        shadow(-78.,0.,.64,124.,73.)
        shadow(14.,0.,.65,62.,72.)
        for s in (-1,1):shadow(87.,s*26.5,.66,72.,16.)
        for (axle,s),tiredata in v.tires.items():
            x,y,r=tiredata.center
            shadow(x,y,.67,30.,16.66)
            shadow(x,y,.68,21.,13.)
    controls(rig,v,D.controls(v))
