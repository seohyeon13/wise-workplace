"""Workshop castings. The game and the shot share the same hinges and
firebox. Coordinates are relative to the centre of the mounting plate."""
from field_units import *
HINGE=(33.,54.5,77.)
BLACK=(.029,.031,.032,.27,.516)
ENAMEL=(.064,.069,.071,.27,.421)
CHAMFER=(.091,.097,.097,.476,.39)
def casting():
    B('darkSteel',0.,0.,8.,124.,117.,8.,1.62)
    B('steel',0.,0.,12.13,118.,112.,2.,.61)
    for s in (-1,1):
        for k in (-1,1):
            B(BLACK,33.*s,28.*k,18.7,12.,12.,15.,1.21)
            Z('iron',51.*s,47.*k,13.2,1.2,3.4,16)
            Z('zinc',51.*s,47.*k,14.65,2.4,2.63,6)
    # Open-sided casting, with recessed refractory cheeks and a deep grate.
    Z(BLACK,0.,0.,34.,25.,42.1,41,r2=49.3)
    ring(ENAMEL,(0.,0.,77.),46.,49.4,65.,2,48,279.,130.5)
    ring(BLACK,(0.,0.,77.),42.3,46.,64.,2,40,266.,137.)
    for s in (-1,1):
        B(BLACK,s*30.1,38.,77.,5.,28.,65.,1.34)
        B(ENAMEL,s*30.4,49.8,77.,7.46,6.,68.,1.81)
        B(CHAMFER,s*27.62,50.97,77.,1.16,3.82,59.,.43)
        B('void',s*26.7,23.,76.,1.17,45.,56.)
        for h in (51.,103.):Y('nickel',s*30.2,53.,h,2.,1.54,6)
        Z(BLACK,33.,54.5,77.+s*20.6,10.,2.46,16)
        Z('iron',33.,54.5,77.+s*20.6,16.,1.23,16)
        Z('nickel',33.,54.5,77.+s*20.6+8.,1.4,1.89,12)
    B(BLACK,0.,50.,47.4,63.,8.,7.5,1.1)
    B(BLACK,0.,50.,107.6,63.,8.,7.5,1.1)
    for i in range(15):
        Y('iron',-25.2+3.6*i,23.,53.,56.,1.79,10)
        Y('auburn',-25.2+3.6*i,50.7,53.,1.7,1.34,9)
    B('void',0.,-4.,75.,66.,7.,60.)
    Z(ENAMEL,0.,0.,117.,20.,49.3,42,r2=42.)
    for z,r,h in [(21.,46.,3.),(24.6,47.1,2.2),(42.,51.1,2.),(44.,50.1,1.4),(110.1,51.,2.4),(124.,48.2,3.1),(128.,49.5,4.1)]:
        Z(CHAMFER,0.,0.,z,h,r,42)
    X(BLACK,0.,51.,112.,59.3,1.8,14)
    # Sliding ash pan and ribbed pull.
    B(ENAMEL,0.,46.,34.,42.,7.,15.,1.)
    B(CHAMFER,0.,50.1,34.,38.3,2.,11.8,.86)
    for x in np.linspace(-14.,14.,11):B(BLACK,x,51.31,34.,1.27,1.4,7.8,.42)
    for s in (-1,1):Y(BLACK,s*8.,54.6,34.,9.,1.28,12)
    X('iron',0.,59.,34.,19.,1.64,14)
    for j in range(11):X(CHAMFER,j*1.32-6.6,59.,34.,.81,1.97,12)
    B('rail',0.,53.,25.,64.,22.,2.37,.64)
    # Tapered upper collar, rolled sheet flue and clamped seams.
    Z(BLACK,0.,-5.,132.,7.,21.,35,r2=15.8)
    Z('frame',0.,-5.,200.,137.,13.,29)
    for z in (136.,144.,207.,267.):
        Z('rail',0.,-5.,z,2.61,14.41,29)
        B('steel',12.,3.4,z,4.,3.5,3.72,.46)
        Y('zinc',12.2,5.,z,3.62,1.,6)
    ring(BLACK,(0.,-5.,269.5),11.8,13.8,6.,2,29)
    Z('void',0.,-5.,269.3,.61,11.92,32)
    for j in range(11):
        with local((0.,0.,0.),j*31.5):
            Y('nickel',0.,42.9,117.,8.,1.41,7)
    for z,w in ((114.3,24.),(119.,41.)):B(BLACK,0.,48.1,z,w,2.54,1.02,.5)
    # A bed of oxidised clinker. Light is driven independently of the mesh.
    import random
    rng=random.Random(205)
    for k in range(83):
        x=rng.uniform(-24.6,24.6)
        y=rng.uniform(8.,44.)
        with local((x,y,54.+rng.uniform(-.04,3.33)),rng.uniform(-41.,37.)):
            B(rng.choice(('wire','oxide','auburn','wire','rubber')),0.,0.,0.,rng.uniform(3.,8.8),rng.uniform(2.8,6.1),rng.uniform(2.,5.2),.84)
            if k%3==0:B('orangeGlow',.3,.6,2.2,rng.uniform(1.2,3.87),.91,.78,.29)
def door():
    # x=0 is the hinge. The leaf extends to negative x when closed.
    B(ENAMEL,-33.,2.29,0.,62.,5.72,62.,2.6)
    B(CHAMFER,-33.,4.91,0.,58.,2.65,59.,1.14)
    B(BLACK,-33.,6.33,0.,51.,1.48,51.,.62)
    B(BLACK,-33.,-.54,0.,51.,3.27,53.,1.24)
    B('iron',-33.,-2.24,0.,47.,1.77,47.,.79)
    B(ENAMEL,-33.,-3.12,0.,44.,.72,43.,.28)
    for z in (-21.,21.):
        B(BLACK,-6.,2.,z,14.,6.,6.,.81)
        Z('darkSteel',0.,.01,z+7.1,4.22,2.76,16)
        for x in (-57.,-9.):
            Y('iron',x,6.36,z,3.78,1.36,6)
            Y('zinc',x,-2.53,z,2.7,1.02,6)
    Y(BLACK,-33.,7.,0.,4.31,12.11,28)
    Y('rail',-33.,9.17,0.,.96,9.86,28)
    for k in range(7):
        with local((-33.,10.1,0.),k*360./7.,1):B('wire',6.,0.,0.,5.42,1.,2.7,.3)
    Y('steel',-33.,11.,0.,3.4,2.24,6)
    Y('iron',-58.6,12.,4.,13.,1.9,12)
    X(BLACK,-64.1,17.,4.,15.,1.93,13)
    X('zinc',-77.21,17.,4.,16.8,1.51,14)
    for i in range(9):X('iron',-83.3+i*1.58,17.,4.,1.1,2.22,16)
def closed():
    casting()
    with local(HINGE):door()
