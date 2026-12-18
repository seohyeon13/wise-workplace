"""One inspection hatch for the reenactment, the active job and the repair.
SC04 deck elevation 210 cm. Roller guides are part of the floor, not the
lift-out grid. The right-side carrier remains in place in every phase."""
from field_units import *
from field_hardware import stud
from film_pose import *
PIVOT=np.array([307.,148.,201.])
SPAN=131.
TRAVEL=151.

def grid():
    # Folded section on two edge runners, low loops at the inspection end.
    for y in [-85.,0.,85.]:
        B('steel',-64.,y,-1.1,127.,4.,14.,.52)
    for x in [-126.,-63.,-2.5]:
        B('iron',x,0.,-1.,5.,171.,15.,.62)
    for xx in np.linspace(-125.,-3.,21):
        B('zinc',xx,0.,3.9,2.02,169.,10.1,.18)
    for yy in np.arange(-77.,80.,14.):
        B('tool',-64.,yy,3.,123.,1.33,9.)
    for y in (-81.,81.):
        B('stripe',-64.,y,9.,128.,7.,1.67,.31)
        for x in range(-119,0,15):
            with local((x,y,9.9),-29.):B('wire',0,0,0,6.,7.,.38)
        for x in (-123.,-5.):stud(x,y,10.,1.22)
    for y in [-23.,23.]:
        for x in [-126.,-105.]:
            Z('zinc',x,y,18.,19.,1.86,12)
            Z('dark',x,y,9.5,2.2,3.8,10)
        X('wire',-115.5,y,27.37,24.,2.34,14)
        for x in (-124.,-107.):X('stripe',x,y,27.37,1.33,2.48,13)
    for s in [-1,1]:
        for x in (-118.,-12.):
            Y('iron',x,s*90.,-.31,8.,6.78,16)
            Y('nickel',x,s*94.,-.31,3.,4.7,15)
            Y('rail',x,s*96.,-.31,3.,2.13,6)

def fixed():
    for x,y,w,d in [(425.,148.,233.,275.),(243.,29.,129.,37.),(243.,267.,129.,37.)]:
        B('slat',x,y,201.,w,d,17.49,.76)
        for t in np.arange(x-w*.5+3.,x+w*.5,10.):
            B('zinc',t,y,210.,3.44,d-2.,1.7)
        for s in [-1.,1.]:
            B('rail',x,y+s*(d*.5-6.),185.,w,12.,18.)
    for y in [57.,239.]:
        B('tool',319.,y,190.,282.,11.,9.,1.)
        B('darkSteel',381.,y,193.,141.,15.,22.,.41)
        B('rail',386.,y,211.,149.,9.,5.,.71)
        B('lemon',463.,y,217.,7.,12.,25.,.56)
        for x in range(191,460,31):
            Y('zinc',x,y+6.,190.,2.2,2.76,6)
        Y('iron',463.,y,222.,14.,4.46,11)
    for x in [176.,302.]:
        B('iron',x,148.,191.,5.,189.,19.,.7)

def travel(lift,slid,down):
    pos=PIVOT+V(TRAVEL*slid,0.,21.34*lift-2.76*down)
    return pos,ry(5.33*(lift-down))
