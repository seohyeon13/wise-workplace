"""Small attached covers, manifolds and service panels in local equipment coordinates.
Dimensions in cm. Each component is merged back into its parent batch.
"""
from flow_geo import *

def louver(x,y,z,w,n=6,col='gray',pitch=3.1):
    # A stamped louver has a dark recess and a folded upper lip.
    for i in range(n):
        h=z+pitch*i
        B('void',x,y,h,.46,w,1.4)
        with local([x-.63,y,h+.56],-24,1):
            B(col,0,0,0,1.54,w+.44,.63)
        for t in [-1,1]:
            B(col,x-.32,y+t*w*.492,h+.31,1.08,.71,1.08)

def latch(x,y,z):
    B('tool',x,y,z,1.4,4.7,11,.49)
    X('nickel',x-.76,y,z+3.6,1.8,1.53)
    B('abs',x-1.9,y,z-.6,2.1,2.3,9,.43)
    X('steel',x-2.95,y,z+2.9,.33,.56)

def docket(x,y,z,s=1,tilt=0):
    with local([x,y,z],tilt,0):
        # Fibre backing, two offset pages and a sprung stainless clip.
        B('tool',0,0,0,1.1,24*s,33*s,.42)
        B('paper',-.66,.54,-.45,.36,21.3*s,29.7*s)
        B('label',-.94,-.18,.5,.22,21*s,29.7*s)
        ink('Board',-1.19,-.18,.5,20.49*s,28.6*s)
        B('frame',-1.57,0,14*s,1.05,9*s,4*s,.41)
        Y('zinc',-2.13,0,13.1*s,10*s,.86)
        for t in [-1,1]:X('chrome',-2.16,t*3*s,15*s,.37,.64,8)

def access(x,y,z,w,h,color,kind='vent',hinge=True):
    B('frame',x,y,z,2.2,w+1.64,h+1.64,.4,26)
    B(color,x-1.22,y,z,2.13,w,h,.83,23)
    for t in [-1,1]:
        for j in [-1,1]:bolt(x-2.32,y+t*(w/2-3),z+j*(h/2-3),.77)
        if hinge:
            Z('tool',x-1.87,y+w/2,z+t*h*.296,10,1.59,9)
            Z('zinc',x-1.87,y+w/2,z+t*h*.296,1,1.82,9)
            B(color,x-2.14,y+w/2-2,z+t*h*.296,1.8,5.3,5.8)
    if hinge:latch(x-2.8,y-w*.4,z+4)
    if kind=='vent':
        louver(x-2.47,y,z-h*.33,.63*w,6,color)
    elif kind=='bus':
        for t in [-1,1]:louver(x-2.48,y+t*.183*w,z-h*.337,.301*w,6,color)
        ink('Electrical',x-2.51,y,z+h*.266,16,14)
    elif kind=='lubricator':
        B('frame',x-2.4,y,z,2,w*.52,h*.667,1.2)
        B('amber',x-3.61,y,z,.72,w*.26,h*.583)
        B('paper',x-4,y,z+h*.158,.31,w*.249,h*.267)
        for j in range(6):B('abs',x-4.25,y-w*.11,z+h*(.101*j-.25),.37,w*.087,.63)

def cable_clip(x,y,z,axis=2):
    with local([x,y,z],90 if axis==1 else 0,0):
        B('tool',0,0,0,2,9.4,3)
        B('zinc',-1.86,0,0,3.96,4,2.23,.63)
        for j in [-3.39,3.39]:bolt(-1.12,j,0,.71)

def hinge_lugs():
    for x in [-29,51]:
        for y in [-76,76]:
            B('tool',x,y,356,14,14,5,1.2)
            ring('tool',[x,y,366],4.55,7.54,4.2,1,16)
            Z('steel',x,y,360,5.9,3.97,8)

def crown_equipment():
    hinge_lugs()
    # Infeed side, positive local horizontal points to shop -X.
    with local([0,-101,0],90):
        # Distinctive blue shroud bolts through a recessed black flange.
        B('frame',-.59,-52,310,3,69,74,1.31)
        B('ocean',-3.9,-52,326,10,61,115,3.41,20)
        for y in [-76,-28]:
            for z in [277,304,332,371]:bolt(-8.98,y,z,1.38)
        louver(-9.04,-52,285,36,9,'ocean',3.74)
        ink('Socket',-9.17,-52,338,17,6)
        B('tool',-.3,38,327,1,84,18, .43)
        ink('Stamp05',-.973,38,327,82.9,16.99)
        access(-.2,8,264,33,66,'teal','lubricator',False)
        Z('zinc',-3.1,8,307,19,1.38)
        Z('tool',-3.1,8,305,6,2.31,6)
        # Mounts and cable glands reach the casing.
        for j in (0,1):
            Z('tool',-3,1+9*j,227,7,2.08,8)
            cord('wire',[(-3,1+9*j,224),(-8-j*3,1+9*j,189),(-8-j*3,-34+j*3,208),(-3,-49+7*j,189)],1.2)
            Z('tool',-3,-49+7*j,186,7,1.87,6)
        for y in [-5,71]:
            for z in [217,294]:bolt(-.05,y,z,1.65)
        for j in range(3):bolt(-.06,59,230+j*20,1.71)
        # Service enclosure on the side of the column above the feed motor.
        access(1.04,-53,146,58,76,'ice','vent',True)
        ink('Electrical',-1.41,-54,163,14.4,12.6)
        B('tool',.58,-13,145,4.9,17,33,1.71)
        Y('tool',-3.1,-12,144,22,5.35,14)
        for t in [-1,1]:Y('zinc',-3.1,-12+t*10,144,2,6.2,9)
        cord('wire',[(-4,-15,144),(-7,-12,151),(-7,4,148),(-11,-11,129)],1.75)
        # Separate rating plate is visible below the feed shelf.
        access(1.4,-17,49,63,41,'ice','flat',False)
        ink('StampData',-1.2,-17,52,32,16,'W')
    # Rear column facing the main handling lane. Two doors with a structural seam.
    with local([94,0,0],180):
        for y in [-42,42]:
            access(-.35,y,170,81,147,'ice','vent',True)
        docket(-3.6,-32,185,1.03,-4)
        ink('Oil',-2.9,51,211,30,11)
        B('tool',-.23,0,292,1.25,156,66,.36)
        B('ice',-1.1,0,292,1.64,153,63,.7,21)
        for y in [-49,0,49]:
            louver(-2.16,y,276,39,9,'ice',3.84)
        for y in [-71,-25,25,71]:
            for z in [265,318]:bolt(-2.05,y,z,1.37)
        for y in [-91,91]:
            Z('tool',-3,y,208,245,2.41)
            for z in [91,195,325]:
                cable_clip(-1.46,y,z)
                Z('zinc',-3,y,z-4,2.77,3.01,10)
            cord('wire',[(-3,y,328),(-3,y,357),(24,y,358),(28,y,321)],1.82)
            cord('wire',[(-3,y,87),(-9,y,33),(17,y,63),(32,y,59)],1.98)
    # Outfeed side and lower conduits.
    with local([0,101,0],-90):
        access(-.22,-21,266,64,77,'ice','vent',False)
        B('tool',-.1,47,282,1.86,48,46,.66)
        B('green',-6.31,47,279,13,39,39,1.3)
        B('teal',-13.4,47,279,2.2,37,36,.77)
        ink('Oil',-14.77,47,280,30,11)
        for y in [37,49,58]:
            Z('tool',-10,y,258,6,2.34,6)
            cord('wire',[(-10,y,257),(-8,y,213),(-11,y-8,235),(-10,y-8,193)],1.66)
            Z('zinc',-10,y-8,200,7.67,2.,6)
        for y in [3,71]:
            for z in [98,178]:bolt(-20.75,y,z,.91)
        louver(-20.71,56,97,29,5,'green')
        docket(-21.65,14,156,.96,5)
        for j in range(2):
            y=48+j*11
            Z('tool',-10,y,78,8,2.75,8)
            hose('wire',[(-10,y,77),(-10,y,62),(-10,y-6,54-j*7),(-10,-8,54-j*7),(6,-30,54-j*7)],1.67)
    for y in [-90,90]:
        B('frame',-73,y,278,39,15,4,.94)
        for z in [218,257,290,318]:bolt(-89.52,y,z,1.72)

def hydraulic_equipment():
    with local([0,107,0],-90):
        access(0,0,138,80,113,'ivory','bus')
        docket(-3.08,16,142,.98,-2)
        B('red',-2.58,-15,149,.9,15.5,17,.28)
        X('tool',-3.63,-15,149,1.76,6,20)
        X('lemon',-4.78,-15,149,1.04,4.33,16)
        with local([-5.6,-15,149],23,0):
            B('red',0,0,0,3.61,2.4,9.04,.72)
        ink('Room',-2.6,25,182,17,8)
        # Cabling to a removable lower terminal box, clipped to the underside.
        for j,y in enumerate([13,22,31]):
            Z('tool',8,y,72,7,2.4,8)
            cord('wire',[(8,y,72),(8,y+6,34-j*5),(6,-35,28-j*4),(30,-31,45)],1.28)
        B('tool',22,-31,44,12,24,25,.84)
        B('ocean',16,-31,44,2,22,23,.65)
        ink('Oil',14.77,-31,44,18,7)
        for y in [-43,43]:
            for z in [246,265]:bolt(20.23,y,z,1.46)
        B('tool',20.11,0,256,1.07,58,16,.52)
        ink('Stamp06',19.31,0,256,56.7,14.64)
    with local([49,0,0],180):
        for y in [-72,72]:
            for z in [112,137,162,187,212,232]:bolt(0,y,z,1.66)
        # A rear perforated service screen and a bolted surrounding rail.
        B('frame',-1,0,165,2.62,135,131,.74)
        B('slate',-2.5,0,166,1.4,126,121,.55)
        for y in [-61,61]:
            B('ice',-3.83,y,166,3.11,3.3,123)
        for z in [106,167,226]:B('ice',-3.89,0,z,3.61,121,3.2)
        for z in [118,174]:
            for y in [-32,32]:louver(-3.45,y,z,48,10,'slate',4.18)
        ink('Caution',-4.2,0,159,36,10.4)
        access(-9,0,42,85,51,'ocean','vent',False)
        for y in [-46,46]:
            for z in [91,260]:bolt(-16.18 if z==91 else -10.53,y,z,1.37)
    with local([0,-124.5,0],90):
        access(-.14,-6,48,77,62,'green','flat',False)
        ink('Oil',-2.62,7,62,31,11)
        B('tool',-3,-28,48,2.4,12,41,.76)
        B('amber',-4.46,-28,48,1.1,6.72,32,.42)
        for j in range(9):B('wire',-5.27,-29,36+3*j,.61,3,.81)
    # Additional return filter, threaded fittings and return line.
    for x in [18,36]:
        Z('tool',x,-115,91,7,4.15,6)
        Z('zinc',x,-115,94,2,4.72,12)
    for y in [-39,39]:
        B('ocean',-53,y,216,16,11,21,.86)
        for z in [212,219]:bolt(-61.1,y,z,.96)
    actuator('slide06')
    B('slate',-52,0,187,12,85,5.71,.72)
    for y in range(-38,40,10):bolt(-58.14,y,187,1.44)
    actuator()
    for y in [-72,72]:
        for z in [113,132,151,170,189,208,227]:bolt(-49.2,y,z,1.49)
    for y in [-41,41]:
        for z in [113,122,132,169,178]:
            actuator('slide06' if z>160 else 'fixed')
            bolt(-44.16,y*.74,z,1.25)
    actuator()
    for t in [-1,1]:
        Z('tool',-3.9,t*68,281,10,5.12,6)
        ring('steel',[-3.9,t*68,289],4.15,7.37,5.01,0,20)
    for i,z in enumerate([278,310]):
        X('tool',30,0,z,25,5,6)
        X('zinc',41,0,z,5,5.82,12)
        hose('wire',[(41,0,z),(52,0,z),(59,-7,z),(62,-37,z),(63,-84,z-35),(61,-113,z-103),(50,-115,111),(36,-115,95)],2.08,9)

def leveler_equipment():
    with local([0,-46,0],90):
        access(-.03,0,53,86,61,'ice','vent')
        ink('Oil',-2.53,18,67,28,10.9)
        for t in (-1,1):
            Y('tool',-5.8,34*t,109,6,1.95,8)
            for k in (112,126):bolt(-4.12,34*t,k,1.64)
    with local([49,0,0],180):
        access(-.11,0,51,78,59,'ice','bus')
    for t in [-1,1]:
        for y in [-44,44]:
            X('nickel',t*42.65,y,118,6,3.22,8)
            bolt(t*45.7,y,118,1.89,0,t)
        for y in [-47,47]:
            bolt(t*47,y,98.08,1.98,2,1)
    # Adjustable guide rule and readout bracket.
    B('tool',-49,19,100,18,22,8,1)
    B('steel',-45.1,-1,142.27,7,86,3.18,.32)
    for i in range(25):B('frame',-48.77,-39+i*3.2,142.27,.54,.32,1.29 if i%4 else 2.51)
    for y in [-31,31]:
        for z in range(146,159,2):Z('tool',-34,y,z,.77,3.58,10)
    X('nickel',-48,33,136,5,2.69,10)
    B('tool',-49,-24,61,8,8,8,1.5)

def reel_equipment():
    with local([70,0,0],180):
        access(-1,0,49,66,43,'ocean','vent',False)
        for j in range(8):bolt(-15.2,20*cos(j*pi*.25),99+20*sin(j*pi*.25),1.31)
        X('tool',-16,0,99,4,16,28)
        X('ocean',-19,0,99,7,12,24)
        for z in [44,81,110]:bolt(0,-39,z,1.21)
    with local([0,-48.5,0],90):
        access(-.12,-40,52,29,46,'ocean','flat',False)
        ink('Oil',-2.59,-40,62,22,8)
        louver(-2.62,-40,35,21,5,'ocean')
    for y in [-58,58]:
        for x in (-41,73):
            B('slate',x,y,21,17,9,5,.64)
            bolt(x,y,23.55,1.76,2,1)
