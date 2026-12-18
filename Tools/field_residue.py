"""Pressed grain residue in the tangent plane of the actual rolls.
x = across the roller, s = travel along its circumference. All in cm.
"""
import random
import numpy as np
from field_kit import g,local,B,X,lerp,tint

GRAIN=(.69,.493,.232,.011,.623)
PASTE=(.794,.626,.372,.012,.512)
FLOUR=(.841,.782,.642,.009,.774)
HUSK=(.454,.291,.108,.016,.597)
R=31.
SPEED=96.
def wrap(x,s,height):
    r=R+height
    return np.stack([x,r*np.cos(s/R),r*np.sin(s/R)],axis=-1)
def smear(rng,mat,x0,s0,rx,rs,thick,base=0.,slope=.0,fine=False):
    # Stretched footprint with a little material gathered on the trailing
    # side. The edge fades under the cylinder surface instead of standing off it.
    sides,levels=(11,4) if fine else (48,10)
    u=np.linspace(0.,np.pi*2.,sides+1)
    v=np.linspace(.001,1.,levels)[:,None]
    grain=rng.random()*6.28
    irregular=1.+.126*np.sin(u*4+grain)+.068*np.sin(u*9-1.6*grain)+.038*np.cos(16*u+.83*grain)
    dx=np.cos(u)*v*irregular
    ds=np.sin(u)*v*irregular
    x=rx*(dx+.076*np.sin(4.*ds+grain)+.107*ds)
    s=rs*(ds+.086*np.sin(5.*dx-.3*grain))+slope*x
    folds=.78+.14*np.sin(9.*dx+2.*ds+grain)+.073*np.sin(22.*dx-grain+ds)
    folds+=.082*np.sin(11.*ds+grain+6.*dx)+.11*np.cos(18.*ds+3.*grain)
    lip=.38*np.exp(-((ds+.48-.23*np.sin(4.*dx))/.233)**2)
    profile=np.clip(1.-v*v,0.,1.)**.54
    height=base+thick*profile*(folds+lip)-.11*v**5
    g.skin(mat,wrap(x0+x,s0+s,height),True)

def flakes(rng,n,x0,s0,wx,ws,dry=.86):
    # Hundreds of different tiny pieces are combined per material and share
    # one mesh section. Slight taper gives them pinched, torn ends.
    theta=np.linspace(0.,2*np.pi,8)
    groups=[[],[],[],[]]
    for _ in range(n):
        f=rng.random()
        x=x0+rng.gauss(0.,wx*.565)
        if abs(x)>143.:continue
        s=s0+rng.gauss(0.,ws*.62)
        size=.119+f**3*dry
        u=np.cos(theta)*size*rng.uniform(.43,1.4)
        v=np.sin(theta)*size*rng.uniform(.43,2.31)
        skew=rng.uniform(-.6,.6)
        ring=np.array([.03,.76,1.])[:,None]
        u=u*ring
        v=v*ring+skew*u+.15*u**2
        h=size*rng.uniform(.21,.84)*np.clip(1.-ring**2,0.,1.)**.473-.122*ring**5
        vtx=wrap(x+u,s+v,h)
        groups[rng.choices(range(4),[6,5,4,1])[0]].append(vtx)
    for mat,grid in zip((FLOUR,PASTE,GRAIN,HUSK),groups):
        if not grid:continue
        rows=np.stack(grid)
        quad=g.grids(*rows.shape[1:3])
        q=quad[None,:,:]+np.arange(len(grid))[:,None,None]*rows.shape[1]*rows.shape[2]
        g.add(mat,rows,q,smooth=True)

def roller(which):
    rng=random.Random(53513+which*385)
    chrome=(.192,.207,.221,.718,1.277)
    X(chrome,0.,0.,0.,296.,R,128)
    # The polished contact surface is continuous. Only the journals have
    # shoulders. Faint turning lines break up the specular reflection.
    for side in [-1.,1.]:
        X('steel',side*145.,0.,0.,6.,31.31,56,cap=False)
        X('tool',side*139.6,0.,0.,1.53,31.12,56,cap=False)
        with local((side*144.,0.,0.),41.+114.*which,0):
            B('wheat',0.,31.36,0.,4.89,.21,2.87,.079)
    for j in range(19):
        d=rng.uniform(-137.,137.)
        X(tint(chrome,rng.uniform(.86,.96)),d,0.,0.,rng.uniform(.09,.44),31.024,128,cap=False)
    # Most paste is on the lower drum. A few faint transfers make the
    # top drum recognisable when it counter-rotates past the same point.
    patches=[(-53.,2.,1.),(-23.,-8.,.73),(-83.,9.,.53),(74.,79.,.48),(-49.,-102.,.6)] if not which else [
             (-51.,-67.,.31),(75.,-9.,.26),(-22.,36.,.19)]
    for i,(x,s,k) in enumerate(patches):
        mass=.785 if not which else .37
        if i==0 and not which:
            smear(rng,tint(PASTE,.83),x+3.,s-1.,21.6,10.6,.419)
        for j in range(9 if not which else 4):
            u=x+rng.uniform(-21.,18.)*k
            v=s+rng.uniform(-12.,16.)*k
            rx=rng.uniform(2.,9.9)*k
            rs=rng.uniform(1.3,6.7)*k
            h=rng.uniform(.251,1.354)*k*mass
            pale=lerp(PASTE,FLOUR,rng.uniform(.06,.67))
            smear(rng,pale,u,v,rx,rs,h,slope=rng.uniform(-.48,.42))
            # Thin traces dragged under individual lumps on the contact arc.
            smear(rng,lerp(GRAIN,PASTE,.71),u-rx*.61,v-rs-.38,rx*.48,rs*1.53,h*.29,slope=.36,fine=True)
        for j in range(16):
            u=x+rng.uniform(-28.,24.)*k
            smear(rng,tint(FLOUR,rng.uniform(.76,1.07)),u,s+rng.uniform(-17.,12.)*k,
                  rng.uniform(.14,.66),rng.uniform(2.,8.)*k,rng.uniform(.081,.262),fine=True)
        flakes(rng,int(196*k),x,s,29.,26.,dry=.872*k)
    flakes(rng,211,-14.,6.,142.,69.,dry=.43 if which else .69)
