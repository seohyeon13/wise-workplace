"""Door hardware, portable welding source and return clamp, in centimetres."""
from field_hardware import *
from field_finishline import glazing

def leaf(number):
    for s in (-1.,1.):
        dx=35.3*s
        B('dark',dx,0.,150.,5.4,7.6,287.,.56)
        B('wire',dx*.899,2.15,149.,1.62,2.65,279.)
        B('darkSteel',dx-1.68*s,3.848,148.,.536,.31,272.)
        B('iron',dx+s*2.42,-.1,149.,.96,8.17,285.,.36)
        B('rubber',dx-s*3.63,1.19,149.,.79,1.1,264.)
        for h in (15.,285.):Y('steel',dx,3.45,h,1.05,.58,9)
    for z,h in [(11.,14.),(285.,13.)]:
        B('dark',0,0,z,70,7,h,.5)
        B('tool',0,3.57,z+.24*h,64.,.56,.91)
        B('wire',0,3.58,z-.38*h,64.,.54,1.2)
    for side in (False,True):glazing(0.,-1.03 if side else 1.03,148.,65.,261.,side)
    for y in (-1.11,1.11):
        for z in (17.91,278.24):B('rubber',0.,y,z,64.,.66,1.8)
    # Ceramic dots on the lower edge and the visual band are printed on
    # the front pane instead of a full sheet of opaque blue glass.
    for x in range(-29,30,4):
        Y('ice',x,1.128,93.,.12,.394,8)
    B('slat',0.,1.104,91.,65.,.156,.83)
    if number in (2,5,8):
        legend('EG  08',-20.,1.18,25.,12.,3.71,90,'metal',raised=.023)
    for z in (23.,111.,193.,268.):
        B('darkSteel',34.6,4.31,z,5.83,1.18,15.1,.34)
        Z('iron',37.2,5.83,z,13.6,1.69,15)
        for dh in (-5.2,5.2):
            Z('rubber',37.2,5.83,z+dh,1.6,1.73,11)
            Y('nickel',34.3,4.96,z+dh,1.19,.76,8)
        for dh in (-2.,2.):Z('steel',37.2,5.83,z+dh,.72,1.72,14)
    if number in (1,3,5,7):
        B('wire',34.,4.53,132.,5.81,2.85,37.,.69)
        bend('darkSteel',[(34.,3.67,117.),(34.,11.,117.),(34.,11.,147.),(34.,3.67,147.)],1.47,3.06,12,5)
        for z in (117.,147.):Y('zinc',34,6.52,z,2.7,1.74,11)
    if number==8:
        B('iron',33.,4.31,112.,5.7,2.25,33.16,.69)
        Z('steel',26,14,122,51,1.74,16)
        for z in (102.,142.):
            Y('steel',26,8.,z,14,1.75,14)
            B('darkSteel',29.5,5.2,z,11.,2.41,6.32,1.1)
        Y('chrome2',33.,6.6,110.,2.,2.23,16)
        B('wire',33.,7.62,110.,.6,.55,2.61)
    # The wipe at leaf 3 follows a shared plane in film_auto.repair().
    if number in (1,2,4):poster('SF   보양 필름',0,1.23,149,38,9,90,'ice',t=.1,offset=.03)

def stile_details():
    for x in (-600.,-527.,-452.,-373.,-299.,-213.,-128.,-59.,17.):
        for z in (7.,294.):Y('zinc',x,-269.,z,4.2,1.36,10)
        B('zinc',x,-276.,295.,8.,16.,5.,.68)
        for s in (-1.,1.):X('rubber',x+s*4.,-282.,296.,3.,3.9,10)
    for x in (-636.,57.):
        B('rail',x,-274.,152.,11.,18.,305.,.82)
        B('iron',x,-265.,152.,10.,3.16,303.,.84)
        for z in (23.,92.,173.,266.):stud(x,-263.4,z,1.21,1,1)
        B('zinc',x,-279.,7.,14.,32.,6.,1.)
    for x in (-521.,-322.,-121.):
        B('iron',x,-275.,325.,26.,53.,28.,1.)
        B('rail',x,-248.,325.,23.,8.,22.,.78)
        for s in (-1.,1.):stud(x+s*7.1,-244.,327.,1.41,1,1)
    B('slat',-288.,-267.,310.,693.,38.,13.,1.5)
    for x in (-526.,-187.):
        B('rail',x,-262.,423.,8.,117.,5.,.7)
        B('shadow',x,-208.,412.,128.,19.,16.,1.)
        B('day',x,-209.,403.,116.,16.,2.12)
        for q in (-1,1):B('iron',x+61*q,-209.,411.,5.,20.,12.)
        B('rail',x,-262.,417.,7.,7.,13.)

def rotary(x,y,z,angle,r):
    Y('zinc',x,y+.21,z,1.03,r*1.33,24)
    Y('wire',x,y+.75,z,.63,r*1.25,24)
    for t in range(-132,140,22):
        with local((x,y+1.15,z),t,1):
            B('paper',0.,0.,1.103*r,.24,.19,.19*r)
    with local((x,y+2.45,z),angle,1):
        Y('rubber',0.,0.,0.,3.74,r*.944,25)
        Y('iron',0.,1.98,0.,1.53,.857*r,24,r2=.76*r)
        Y('wire',0.,2.78,0.,.316,.73*r,22)
        for j in range(16):
            with local((0.,0.,0.),22.5*j,1):B('tool',0.,.23,.94*r,.57,3.18,.372,.095)
        B('paper',0.,2.974,.517*r,.082*r,.18,.473*r)

def return_lug(x,y,z):
    Y('wire',x,y,z,1.81,5.84,19)
    Y('bronze',x,y+1.63,z,2.43,4.48,6)
    Y('brass',x,y+3.178,z,1.91,3.81,12)
    Y('rubber',x,y+6.26,z,6.12,3.54,14,r2=2.6)
    for t in range(4):Y('darkSteel',x,y+5.47+1.19*t,z,.475,3.57-.24*t,14)
    Y('wire',x,y+10.,z,3.,2.4,14,r2=1.63)

def power_source(code='MW-07',paint='red'):
    # Front panel at y=0, chassis foot at z=0. The two cable connectors
    # and the hands in the films share their 3-D positions with the unit.
    B('rail',0.,-38.,2.7,71.,72.,5.29,1.)
    B('wire',0.,-38.,27.7,69.,67.,48.,2.1)
    B(paint,0.,-38.,52.7,72.,73.,5.,1.2)
    for sx in (-1.,1.):
        x=35.11*sx
        B(paint,x,-38.,29.5,3.66,72.,46.,1.09)
        B('iron',x,-38.,6.,3.97,71.,2.)
        for k in range(10):
            y=-63.+k*4.67
            B('iron',x+1.947*sx,y,21.,.37,2.89,19.,.121)
            B('merlot',x+2.28*sx,y-.953,21.,.6,.94,19.1,.16)
        for y in (-68.9,-8.):
            for z in (12.,48.):stud(x+sx*1.7,y,z,.712,0,int(sx))
        B('rubber',x*.89,-1.,28.,6.87,6.,53.,2.23)
        for z in (6.,49.):Y('tool',x*.89,2.,z,.94,.88,6)
        bend('iron',[(sx*25.,-63.,53.),(sx*25.,-63.,64.),(sx*25.,-12.,64.),(sx*25.,-12.,53.)],1.67,5.,11,4)
        Y('rubber',sx*25.,-36.,64.,32.,2.19,13)
        for y in (-63.,-12.):Z('wire',sx*25.,y,55.2,2.43,2.64,13)
    B('darkSteel',0.,-3.1,29.,61.,5.9,51.,1.)
    B(paint,0.,-.25,42.,59.,1.,20.,.54)
    B('rail',-14.,-.7,41.,29.,2.1,14.4,.47)
    for x,kind in [(-21.,'load'),(-7.,'voltage')]:
        gauge(x,2.2,41.,5.73,90.,-108.,kind,.598,dynamic=True)
    for x,label,ang in ((8.,'전류',-36.),(22.,'전압',19.)):
        rotary(x,.41,40.5,ang,4.12)
        legend(label,x,.28,48.,9.3,3.05,90,'paper')
    for j in range(3):
        for h in range(6):
            x=-23.+9.75*j
            z=7.+2.88*h
            B('void',x,.12,z,8.,.69,1.98)
            with local((x,.69,z+.796),-22.,0):B('rail',0.,0.,0.,8.2,1.15,.93)
    for dx,polarity in ((8.,'+'),(24.,'−')):
        return_lug(dx,0.,14.5)
        legend(polarity,dx,.03,23.12,5.,4.7,90,'black')
    B('rubber',0.,.09,31.,57.,1.6,.96)
    legend(code+'   |   MIG',-14.4,.08,27.,24.,5.44,90,'metal')
    for dx,col in ((4.,'emerald'),(10.,'dark')):
        operator(dx,-.13,27.5,1.3,col,front=90.)
    operator(21.,-.092,28.,1.66,style='selector',front=90.)
    data_plate(code,'용접 전원',[('MODEL','SC-350'),('MODE','MIG'),('COOL','FAN'),('SERIAL','23-182')],37.,-41.,41.,28.6,0.)
    for z in [11.,37.]:
        for x in [-28.,28.]:stud(x,.2,z,.481,1)

def welding_cart():
    B('iron',149,-108,21.5,87,83,6,1.52)
    for s in (-1.,1.):
        x=149+s*39.8
        B('slat',x,-108.,25.,3.,82.,8.,.67)
        for y in [-138.,-78.]:
            xx=149.+30.*s
            Y('rubber',xx,y,9.44,7.,9.44,23)
            Y('steel',xx,y,9.44,7.7,6.06,19)
            Y('rail',xx,y,9.44,8.16,4.84,16)
            Y('nickel',xx,y,9.44,10.17,2.76,13)
            for sign in (-1.,1.):
                B('steel',xx,y+5.2*sign,14.,7.81,1.9,13.7,.52)
                stud(xx,y+6.07*sign,9.44,1.53,1,int(sign))
            Z('tool',xx,y,19.,5.68,5.72,12)
        bend('darkSteel',[(x,-148.,20.),(x,-148.,79.),(x,-166.,94.),(149.,-166.,94.)],2.06,7.31,11,5)
    X('rubber',149.,-166.,94.,49.,2.61,15)
    with local((149.,-70.,24.5)):power_source()
    # Flexible return is clamped to the rear corner rather than hanging
    # over an edge. The other cable continues in the animated shot.
    bend('rubber',[(173.,-59.,39.),(173.,-45.,34.),(151.,3.,4.),(113.,18.,1.75),
                   (91.,10.,2.1),(99.,-95.,28.),(101.,-127.,62.),(93.,-127.,87.)],1.59,18.,11)
    for zz in (83.01,98.19):
        B('bronze',90.,-127.,zz,22.,6.,3.1,.53)
        B('brass',83.,-127.,zz-1.76 if zz>90 else zz+1.76,7.,5.62,2.24)
    B('bronze',99.,-127.,91.,4.,6.,15.)
    Y('steel',98.,-127.,91.5,7.7,3.71,14)
    Y('tool',98.,-127.,91.5,8.9,2.27,6)
    bend('wire',[(157.,-59.,39.),(157.,-48.,39.),(162.,-35.,5.),(119.,1.,1.83),(32.,19.,2.),(18.,9.,32.)],1.45,11.,10)
    hit(146.,-113.,45.,92.,96.,90.,trace=2)
    from field_instruments import needle
    with surface('C07 · idle meters',2400.,False):
        for x in (128.,142.):
            with local((x,-67.8,65.5),90.):
                with local((0.,0.,0.),-108.,0):needle(5.73)
    with surface('C07 · stowed lead',2880.,True,family(7,128)):
        bend('wire',[(18.,9.,32.),(15.,-8.,65.),(19.,-46.,92.),(22.,-75.,97.8)],1.46,15.82,11)
        with local((20.,-78.,98.),14.):
            Y('wire',5.,0.,0.,21.,2.67,14)
            Y('steel',5.,-11.,0.,4.,2.58,12)
            bend('iron',[(5.,-13.,0.),(5.,-22.,0.),(15.,-27.,0.)],1.33,6.,11)
            X('copper',16.,-27.,0.,5.6,1.74,15)
