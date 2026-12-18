"""Exterior architectural kit. In local space the outside face points along +X."""
from campus_mesh import *

def sheet(width,z0,z1,x=0.,thick=14.,m='cladding',pitch=98.,seam='slat',profile=1.6):
    if width<.1 or z1<=z0:return
    h=z1-z0
    B(m,x-thick*.5,0,(z0+z1)*.5,thick,width,h)
    if pitch>0:
        n=max(1,round(width/pitch))
        for j in range(n):
            t=(j+.5)*width/n-width*.5
            B(seam,x+profile*.5,t,(z0+z1)*.5,profile,2.4,h)
def beam(y,z,w=25,h=515):
    B('rail',1.,y,z+h*.5,9.,w,h)
    for k in (-1,1):B('ash',5.,y+k*w*.44,z+h*.5,4.,3.,h)
    B('cement',8.,y,z+27.,22.,w+9.,54.,.86)
def flash(w,z,x=3.,m='dark',depth=11,h=12):
    B(m,x,0,z,depth,w,h)
def glass(y,z,width,h,n=3,rows=1,x=4.,m='blueGlass',ledge=True):
    B('dark',x,y,z,5.7,width,h)
    for i in range(n):
        cell=width/n
        py=y-width*.5+(i+.5)*cell
        for j in range(rows):
            ht=h/rows
            color=tint(m,.84+.22*(.5+.5*math.sin(i*1.18+j*.92+y)))
            B(color,x+3.4,py,z-h*.5+ht*(.5+j),2.4,cell-4.7,ht-5.7)
    for j in range(rows+1):
        B('rail',x+5.9,y,z+h*(j/rows-.5),5.,width+4.9,4.)
    for i in range(n+1):B('rail',x+5.4,y+width*(i/n-.5),z,5.8,4.2,h+4.)
    if ledge:
        B('ash',x+8.,y,z-h*.5-3.,23.,width+17.,6.)
        B('slat',x+4,y,z+h*.5+4.,17.,width+12.,4.3)
def flue(y,z,w=132.,h=96.,x=7.,dark=False):
    B('shadow',x,y,z,10.,w,h)
    B('dark' if dark else 'alu',x+6.,y,z,4.,w+7.,h+6.)
    B('void',x+8.6,y,z,1.9,w,h)
    r=max(3,int(h/8))
    for j in range(r):
        B('rail' if dark else 'ash',x+11.,y,z-h*.5+(j+.5)*h/r,6.,w,4.)
    for s in (-1,1):B('slat',x+13.,y+s*w/2,z,5.,3.7,h+6.)
def downpipe(y,h=572.,x=19.,z=0.,r=5.6):
    Z('zinc',x,y,z+h*.5+5.,h,r,9)
    for h2 in (38.,h*.48,h-38.):
        Z('dark',x,y,z+h2,6.,r+1.1,9)
        B('rail',x*.5,y,z+h2,x,4.,4.)
    Z('ash',x,y,z+h-2.,17.,r+3.,10)
    Z('dark',x,y,z+26.,52.,r+1.5,9)
    X('rail',x+9.,y,z+9.,21.,r+2,10)
def shade(width,length,z=311.,m='bay',x=0.,legs=False):
    B('rail',x+length*.5,0,z,length,width,11.)
    B('ash',x+length*.5,0,z+6.,length+3.,width+4.,5.)
    B(m,x+length-1.,0,z,6.,width+7.,22.)
    for s in (-1,1):
        B(m,x+length*.5,s*(width*.5-1.),z,length,6.,22.)
        v=s*(width*.5-32.)
        B('dark',x+length*.5,v,z-10.,length,7.,9.)
        if legs:
            B('rail',x+length-26.,v,z*.5,11.,11.,z)
            B(m,x+length-26.,v,24.,20.,20.,48.)
        else:
            tube('alu',(x,v,z+65.),(x+length*.84,v,z+5.),2.05,8)
            X('steel',x+4.,v,z+65.,11.,6.,9)
    B('day',x+length*.54,0,z-6.4,8.,width*.48,2.5)
def opening(width=165.,depth=57.,inside=0.,code='East',m='bay',canopy=352.,head=251.,leaves=False):
    # The sill stays below step height. The sliding leaves are spawned separately
    # in campus_doors so their collision moves with the panels.
    w=width*.5
    for s in (-1,1):
        B('rail',-depth*.5,s*(w-3.),head*.5,depth+10.,8.,head)
        B('alu',-depth-.5,s*(w-2.),head*.5,7.,12.,head)
        B('dark',9.,s*(w-2.),head*.5,15.,17.,head)
        B(m,12.,s*(w+8.),head*.5,13.,6.,head)
        if leaves:
            y=s*(w+1.4)
            le=w-6.
            with local([15,y,0.],s*6.):
                B(m,le*.5,0.,head*.47,le,5.,head*.91,.95)
                B('rail',le*.5,0.,head*.693,le-17.,6.1,79.)
                B('coolGlass',le*.5,0.,head*.693,le-24.,7.4,72.)
                B('alu',le*.5,0.,26.,le-3.,5.7,28.)
                B('dark',le*.53,-s*4.4,101.,le*.81,5.,9.)
                X('zinc',le*.53,-s*8.,102.,le*.71,2.2,9)
                for h in [22.,120.,217.]:Z('steel',1.,s*2.9,h,10.,1.8,8)
                Z('steel',le-8.,s*6.3,106.,33.,1.8,9)
        B('saffron',-depth-3.3,s*(w-3.),143.,7.,11.,7.)
    B('dark',-depth*.5,0,head-1.1,depth+20.,width+16.,12.)
    B('alu',-depth*.5,0,2.,depth+18.,width+1.,3.3)
    for i in range(6):B('shadow',-depth+i*depth/6+6.,0.,3.78,2.,width-6.,.44)
    if code in ('East','West'):
        # The moving door's top rail ends 13 cm above the opening.
        badge(code,15.,0,head+35.,width+17.,34.,0,m,8.)
    elif code:
        badge(code,15.,0,head+26.,width+35.,42.,0,m,8.)
    if inside:badge('Way',-depth-12.,0,head+17.,width-14.,32.,180,'dark',5.)
    if canopy:shade(canopy,164.,head+67.,m,9.)
    for x in (128.,):
        for y in (-w-31.,w+31.):bollard(x,y,79.,5.5)
def loading(w=341.,h=354.,plate='D11',accent='mint',pad=True):
    B('shadow',11.,0.,h*.5,21.,w+26.,h)
    B('shutter',23.,0.,h*.5,7.,w,h)
    for i in range(1,int(h/16)):B('slat',27.,0.,16.*i,2.7,w,2.7)
    B('dark',26.,0,9.,9.,w+12.,15.)
    for s in (-1,1):
        y=s*(w*.5+15.)
        B('rail',22.,y,h*.5,37.,27.,h+14.)
        B(accent,43.,y,h*.5,9.,18.,h+14.)
        if pad:
            B('shadow',47.,y,99.,22.,31.,193.,2.)
            for j in (38,113,148):B('dark',58.,y,j,1.6,30.,14.)
        bollard(78.,y+34.*s,h=105.,r=9.)
    for j in range(4):
        y=(j-1.5)*w*.219
        B('rail',30.,y,h*.61,8.,w*.18,43.,2.)
        B('nightGlass',35.,y,h*.61,4.,w*.165,34.,1.)
    B(accent,31.,0.,h+25.,39.,w+55.,47.)
    badge(plate,53.,0.,h+25.,119.,40.,0.,'dark',3.)
    B('dark',39.,w*.5+43.,146.,30.,16.,35.)
    for i,c in enumerate(('tail','emerald')):X(c,56.,w*.5+43.,154.-i*15.,3.6,5.2)
def roofvent(x,y,z,w=120.,h=89.,yaw=0.):
    with local([x,y,z],yaw):
        B('rail',0,0,9.,w+18.,w*.75,18.)
        B('slat',0,0,h*.5+14.,w,w*.7,h)
        B('cladding',0,0,h+16.,w+6.,w*.71,7.)
        for s in (-1,1):
            B('dark',0,s*w*.355,h*.5+14.,w*.83,3.,h*.74)
            for i in range(6):
                B('alu',0,s*(w*.36+1.5),h*(.19+.121*i)+14.,w*.81,3.,h*.045)
        Z('rail',0.,0.,h+24.,12.,w*.266,12)
        Z('shadow',0.,0.,h+31.,4.,w*.22,12)
        for i in range(3):
            with local([0.,0.,h+33.6],i*60.):B('steel',0.,0.,0.,w*.45,3.,2.)
def gable(sx,sy,sz,rise,depth,accent,cap='ash',step=185.):
    # Gable in the YZ plane, eaves at Z=sz. The ridge runs along X.
    for s in (-1,1):
        angle=math.degrees(math.atan2(rise,sy))
        with local([0.,s*sy*.5,sz+rise*.5+4.],-s*angle,0):
            w=math.hypot(sy,rise)+36
            B(cap,0.,0.,0.,2*sx+42.,w,depth)
            for j in range(int((2*sx-16.)/step)+1):
                B('slat',-sx+21.+step*j,0.,depth*.5+2.,3.7,w-5.,5.7)
            for t in (-1,1):B(accent,t*(sx+20),0.,-3.,16.,w,31.)
        B('rail',0,s*(sy+18.),sz-9.,2*sx+33.,21.,25.)
        B(accent,0,s*(sy+28.),sz-18.,2*sx+53.,8.,29.)
    B('slat',0,0,sz+rise+13.,2*sx+47.,45.,18.)

def south_end(x,y,z,angle,width,h,rise,code,accent):
    with local([x,y,z],angle):
        half=width*.5
        sheet(width,2.,h,7.,7.,'cladding',112.)
        with local([7.,0.,0.]):
            for s in (-1.,1.):
                face('cladding',[(0.,b*s,c) for b,c in [(0.,h-2.),(half,h-2.),(half,h),(0.,h+rise)]][::int(s)])
                with local([7.,s*half*.5,h+rise*.5],-s*math.degrees(math.atan2(rise,half)),0):
                    B(accent,0.,0.,0.,15.,math.hypot(half,rise)+20.,25.)
        sheet(width,0.,82.,15.,9.,'ash',0.)
        sheet(width,370.,416.,16.,11.,accent,0.)
        flash(width+6,561.,14.,'rail',17,13)
        for i in (-1.,1.):
            for y0 in (338.,865.):
                glass(i*y0,478.,421.,101.,4,x=14.)
                flue(i*y0,237.,146.,104.,14.)
            downpipe(i*(half-61.),h+16,35.)
            beam(i*618.,0.,32.,h)
        badge(code,42.,0.,646.,590.,159.,0.,'dark',17.)
        badge('Logo',39.,-765.,331.,291.,61.,0.,'dark',7.)
        loading(382.,304.,'D11' if code=='D1' else 'Stock',accent,False)
        shade(547.,141.,364.,accent,34.)

def press_envelope(s):
    """Cook and field rendering share the same facade and door cutouts."""
    name='East' if s>0 else 'West'
    angle=0 if s>0 else 180
    # Exterior panels avoid the two original personnel doors. Existing
    # inside windows keep their finish. New outside panes have sky reflections.
    with local([1200.*s,0,0],angle):
        for lo,hi in [(-1998.,1012.),(1186.,1999.)]:
            with local([0.,s*(lo+hi)*.5,0]):
                sheet(hi-lo,0.,602.,7.,6.85,'cladding',97.)
                sheet(hi-lo,0.,96.,15.,9.,'baydark',0.)
                flash(hi-lo,100.,13.,'alu',9.,8.)
        with local([0.,s*1099.,0]):
            sheet(180.,250.,600.,9.,9.,'cladding',85.)
        flash(4001.,568.,13.,'bay',17.,66.)
        flash(4004.,606.,21.,'rail',24.,15.)
        flash(4001.,347.,12.,'bay',7.,12.)
        for u in range(-1500,1700,600):
            glass(s*u,192.,215.,147.,3,2,x=14.)
            glass(s*u,453.,475.,86.,5,1,x=13.)
        for u in [-1945,-1200,0,1200,1950]:
            if u!=1200:downpipe(s*u,601.,36.)
        for u in (-1800.,-600.,600.,1800.):flue(u,193.,129.,81.,11.)
        with local([0.,s*1100.,0.]):
            opening(165.,55.,0.,name,'bay',354.)
            badge('Safety',14.,-s*191.,168.,104.,41.,0.,'rail',5.)
        badge('A1',24.,s*(-500.),469.,455.,117.,0.,'dark',12.)

def original_hall():
    for s in (-1,1):
        name='East' if s>0 else 'West'
        angle=0 if s>0 else 180
        with layer('A1'+name,'solid',True,'A1'):
            press_envelope(s)
        with layer('D1'+name,'solid',True,'D1'):
            with local([s*1200.,-2760.,0],angle):
                runs=((-738.,531.),(669.,758.)) if s>0 else ((-738.,758.),)
                for lo,hi in runs:
                    with local([0.,(lo+hi)*.5,0]):
                        sheet(hi-lo,0.,605.,9.,8.,'cladding',101.)
                        sheet(hi-lo,0.,95.,11.,6.,'mint',0.)
                if s>0:
                    with local([0.,600.,0]):
                        sheet(143.,247.,605.,11.,9.,'cladding',71.)
                        opening(126.,43.,1.,'D1','mint',228.,246.)
                for z0 in (588.,545.):flash(1490.,z0,18.,'mint',17.,38.)
                for u in (-490.,-68.,388.):glass(u,399.,335.,129.,4,x=9.)
                downpipe(-677.,586.,32.)
                badge('D1',21.,-48.,236.,329.,98.,0.,'dark',9.)
                # Side enclosures around the two live internal pallet buffers.
                with local([0.,s*290.,0.]):
                    B('ash',55.,0.,139.,112.,286.,278.)
                    B('rail',59.,0.,285.,119.,301.,15.)
                    flue(0.,203.,212.,75.,112.)
                    flue(0.,87.,212.,75.,112.)
                    for k in (-1,1):bollard(153.,k*159.)
    with layer('A1Front','solid',True,'A1'):
        south_end(0.,2001.,0.,90.,2400.,601.,251.,'A1','bay')
    with layer('D1North','solid',True,'D1'):
        south_end(0.,-3501.,0.,-90.,2400.,604.,247.,'D1','mint')
    with layer('ProductionRoof','none',True,'A1'):
        with local([0.,-750.,0.],90.):
            gable(2754.,1204.,611.,252.,15.,'bay','ash',106.)
            for x in (-2180.,-1410.,-611.,220.,1060.,1930.):
                for side in (-1.,1.):
                    roofvent(x,side*238.,820.,149.,71.)
                    with local([x,side*732.,722.],-side*11.83,0):
                        B('dark',0,0,0,442.,306.,15.)
                        for j in range(4):
                            B('coolGlass',(j-1.5)*107.,0,10.,102.,295.,11.)
    db['doors']={'East':[1200.,1100.,82.5],'West':[-1200.,1100.,82.5],'Shipping':[1200.,-2160.,63.]}
