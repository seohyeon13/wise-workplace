"""Portal frame, loading dock and eave hardware in centimetres."""
from field_kit import *
from field_hardware import stud,hold_down,bend
from field_instruments import legend

def sidelights(x0,x1,mid,pane,accent):
    width=x1-x0
    c=(x1+x0)/2
    # Mullions pass through the core to lock both rebates to the same rhythm.
    n=max(1,math.ceil((width-50)/194.))
    stride=(width-50)/n
    left=x0+25.
    z=mid+.5*pane
    B('darkSteel',c,0.,z,width-36,30.,pane+8.)
    for i in range(n):
        x=left+(i+.5)*stride
        # Glass varies by bay and by angle of the top-hung upper vent.
        glass=tint('blueGlass',1.33+.35*sin(x*.064))
        B(glass,x,0,z-.146*pane,stride-5.,35.,pane*.63)
        B(tint('coolGlass',.93+.16*cos(x*.042)),x,0,z+.325*pane,stride-6.,34.,pane*.275)
    for e in (mid-2.,mid+.192*pane+.5*pane,mid+pane):
        B('darkSteel',c,0,e,width-37.,41.,11.)
        B('ice',c,0,e,width-32.,45.,5.1)
    for i in range(n+1):
        x=left+i*stride
        B('ash',x,0.,z,7.6,43.,pane+9.)
        if i%3==0:B('light',x,0.,z,3.91,47.,pane+11.)
    # White folded sill and the thin strip of shadow below it.
    B('shadow',c,0,mid-9.2,width-31.,33.,4.)
    B('slat',c,0,mid-5.,width-23.,60.,5.)
    B('ice',c,0,mid+pane+6.,width-22.,53.,4.)
    B(accent,c,0,mid-17.,width-33.,27.,6.13)

def eaves(w,d,h,ridge,m):
    with local((0.,0.,0.)):
        for k in [-1,1]:
            x=k*(w*.5+21.)
            B('alu',x,0,h-11,44,d+143,6.)
            for s in [-1,1]:B(m,x+s*20.,0,h+2.,4.,d+143.,25.)
            B('nickel',x+20*k,0,h+14.,6.,d+147.,4.)
            for t in np.arange(-d*.5+43.,d*.5,246.):
                B('rail',x,t,h-17.,49.,7.6,7.2)
            for y in (-d/2-36.,d/2+36.):
                a=(0,y,h+ridge+21)
                b=(k*(w*.5+22),y,h+17)
                tube_leg(a,b,21.,m)
                tube_leg((0.,y,h+ridge+33.),(b[0],y,h+28.),6.,'slat')
                B(m,x,y,h+1.,43.,21.,26.)

def drain(x,h,complete):
    # Slip couplings and two elbows, including a short shoe over the apron.
    if not complete:
        B('ash',x,21.,h*.5,12.,17.,h-25.)
        return
    B('darkSteel',x,20.,h-32.,32.,31.,17.)
    Z('alu',x,27.,h-47.,22.,7.23,14,r2=18.7,cap=False)
    Z('slat',x,27.,(h-36.)*.5,h-76.,7.3,13,cap=False)
    for z in np.arange(84.,h-57.,233.):
        Z('alu',x,27.,z,11.,7.83,13,cap=False)
        Z('darkSteel',x,27.,z+2.1,4.38,8.21,13,cap=False)
        B('rail',x,17.,z+2.1,6.,14.,4.38)
    Z('darkSteel',x,27.,54.,49.,8.2,14,cap=False)
    bend('slate',[(x,27.,38.),(x,27.,24.),(x,53.,10.)],8.18,13.,11,4)
    B('iron',x,54.,.67,38.,64.,.73)
    for q in range(8):B('rail',x,26.+q*7.,1.12,32.,3.9,.51)

def skin_steel(spans,holes,length,light,h,a,mid,rise,window):
    # Ribs stop at the window rebate. Short return panels use the full
    # height. Each full sheet has an overlap, fixing rail and base flashing.
    for x0,x1 in spans:
        w=x1-x0
        if w<18:continue
        c=(x0+x1)*.5
        top=mid-11 if window and w>194 and mid>190 else h-52.
        start=a+40.
        if top<=start+22.:continue
        B('iron',c,0,41,w,31.,4.1)
        B('slat',c,0,start-.84,w,31.,3.21)
        for j,x in enumerate(np.arange(x0+26,x1-8,34.)):
            seam=j%3==0
            B(tint(light,.76 if seam else .906),x,0,(start+top)*.5,5.91 if seam else 3.48,26.4 if seam else 24.,top-start)
            if seam:
                B('darkSteel',x,0,98.,2.96,25.,114.)
        # Expansion joints to separate successive insulation panels.
        if w>284 and top-start>300.:
            for z in np.arange(43.,a+40.,59.):
                B('rail',c,0,z,w,23.,1.4)
        if w>940 and (not window or mid<408. or rise>.01):
            # Each air intake has a slatted outer face, shadowed throat and
            # a mirrored inner grille. Mount on a blank panel away from doors.
            xpos=x0+min(.327*w,352.)
            z=start+(top-start)*.46
            if top-z>95 and z-start>95:
                B('ice',xpos,0,z,149.,33.,139.)
                B('void',xpos,0,z,137.,35.,127.)
                for k in range(9):
                    B('slat',xpos,0,z-56.+k*14.,136.,46.,6.63)
                B('light',xpos,0,z-67.,156.,51.,6.)
    for i,x in enumerate(np.linspace(-length*.5+57,length*.5-57,max(2,int(length//891)+1))):
        if any(abs(x-c)<w*.5+136 for c,w,*_ in holes):continue
        if rise>0.:
            B('ash',x,16.,h*.5,9.,13.,h)
        else:
            drain(x,h,True)
    for c,w,head,_ in holes:
        z=head+116 if w>174 else head+109
        if z<h-76.:
            for x in np.arange(c-.5*w+14,c+.5*w-1,34.):
                B(tint(light,.86),x,0,(z+h-52)*.5,4.4,23.8,h-52-z)
    B('dark',0,13,h-59,length,11,7)
    B('ice',0,15.,h-53.,length,17.,5.3)

def floodlight(x,y,z,width,angle=-15):
    with local((x,y,z),angle,0):
        B('rail',0.,0.,0.,width,17.,11.,.92)
        B('shadow',0.,.28,-5.25,width-2.,15.,1.84)
        B('day',0.,.34,-6.27,width-4.,12.,1.01)
        for t in (-1.,1.):B('steel',t*(width*.5-1.5),0.,0.,3.5,17.,13.)
    B('rail',x,y-8.,z+7.,5.,22.,7.)

def head_cover(w,hd,m,out):
    k=hd+(117. if w>174 else 108.)
    projection=104. if w>174 else 132.
    width=w+(141. if w>174 else 203.)
    for sign in [-1,1]:
        x=sign*(width*.5-33)
        B('iron',x,17.,k-43.,11.,12.,89.)
        B('rail',x,projection*.53,k-9.,11.,projection-13.,12.)
        tube_leg((x,21.,k-74.),(x,projection-15.,k-13.),8.,'rail')
        for zz in (k-81,k-25):stud(x,23.,zz,1.67,1)
    with local((0,projection*.5+11.,k),-3.46,0):
        B('cladding',0,0,0,width,projection,8.)
        B(m,0,projection*.5,-2.,width+4.,7.,14.)
        for s in [-1,1]:B(m,s*width*.5,0,-2.,7.,projection,14.)
        for x in np.arange(-width/2+19,width*.5,38):B('slat',x,0.,4.52,4.3,projection-3.,2.81)
    for s in ([-1.,1.] if w>330 else [0.]):
        floodlight(s*w*.34,projection*.761,k-16.,52.)
    if out:
        B('slat',0.,42.,hd+17.,w+46.,17.,4.)
        B('dark',0.,49.,hd+2.,w+38.,5.,6.)

def wicket(cx,w,h,m):
    with local((cx,0,0)):
        head_cover(w,h,m,False)
        for sign in [-1.,1.]:
            x=sign*(w*.5+11.)
            B('iron',x,25.,h*.5,21.,6.,h)
            B('slat',x,28.,h*.5,17.,4.,h)
            B('darkSteel',x,-22.,h*.5,20.,7.,h)
            B('alu',x,31.,20.,19.,3.,39.)
            for v in (22.,h*.44,h-18.):stud(x,30.9,v,1.14,1)
            B('rail',sign*98.,0.,h+57.,8.,64.,35.)
        # Door number plate and lamp power conduit follow the fixed jamb.
        x=w*.5+41.
        B('dark',x,16.,141.,22.,12.,39.,1.17)
        B('pvcWhite',x,22.2,141.,21.,2.5,37.,1.01)
        B('shadow',x,24.,144.,16.,1.57,16.,.99)
        B('greenGlow',x,25.,148.,12.,.55,1.34)
        for i in range(4):B('abs',x,24.,132.+i*1.91,11.,.8,.82)
        Z('steel',x,17.,(h+261.)*.5,h-57.,1.75,9)
        for z in (173.,247.,h+16.):B('rail',x,16.,z,9.,9.,3.)
        B('dark',0,0,1.6,w,51.,2.61)
        B('steel',0,1.,3.1,w-1.,44.,1.24)
        for y in (-11.,-6.,11.,6.):B('rail',0,y,3.8,w-4.,1.59,.56)
        for sign in [-1.,1.]:
            B('rail',sign*78.,1.,h+67.,9.,76.,8.)

def dock(c,w,h,m,closed=False):
    with local((c,0.,0.)):
        if not closed:head_cover(w,h,m,True)
        else:
            for q in [-1,1]:
                x=q*(w*.5+5.)
                B('wire',x,31.,h*.5,51.,57.,h)
                B('dark',x,54.,h*.5,48.,24.,h-7.)
                B('light',x,66.4,h*.5,5.,1.,h-12.)
                B('wire',x,54.,31.,51.,43.,62.,1.53)
                for dx in (-14.,14.):
                    for z in [12.,51.]:stud(x+dx,75.73,z,1.89,1)
            B('wire',0,47.,h-11.,w+45.,27.,33.)
            for s in [-1.,1.]:
                B('rail',s*w*.21,21.,h*.524,w*.348,6.,47.)
                B('blueGlass',s*w*.21,24.3,h*.524,w*.342,2.,39.)
                B('iron',s*w*.21,26.2,h*.524,6.,4.,42.)
        for q in [-1,1]:
            x=q*(w*.5+12.)
            if not closed:
                B('darkSteel',x,16.,h*.5,13.,26.,h)
                B('slate',x,-19.,h*.5,19.,9.,h)
                B('iron',x,19.,h*.5,18.,15.,h)
                for y in [-53.,53.]:
                    bx=q*(w*.5+50.)
                    hold_down(bx,y,0.,32.,32.,3.7,'iron',1.68)
                    Z('saffron',bx,y,62.,119.,8.56,14)
                    Z('shadow',bx,y,116.,16.,8.77,14)
                    Z('shadow',bx,y,89.,17.,8.77,14)
                    Z('iron',bx,y,123.,3.,8.53,14,r2=7.23)
                for z in np.arange(54.,h-21.,113.):stud(x,-23.6,z,1.68,1,-1)
            B('slate',x,33.,h-21.,19.,7.,14.)
        # Dock signal, both lens shades and the rectangular conduit path.
        x=w*.5+67.
        z=min(294.,h-52.)
        bend('rail',[(x,16.,z-19.),(x,16.,38.),(x+65.,16.,38.),(x+65.,16.,111.)],1.81,9.,9,5)
        B('iron',x+65.,18.,113.,21.,14.,26.,.77)
        B('slat',x+65.,25.,113.,21.,3.,26.,.33)
        B('dark',x,20.,z,26.,19.,56.,1.14)
        for i,j in enumerate([12.,-12.]):
            Y('wire',x,31.,z+j,6.,10.6,19)
            Y('rail',x,34.,z+j,1.28,9.75,23)
            Y(('tail' if closed else 'merlot','green' if closed else 'greenGlow')[i],x,35.,z+j,2.61,8.94,24,r2=8.34)
            ring('slate',(x,38.,z+j),10.83,11.41,15.,1,13,163.,-81.5)
        if not closed:
            Z('tool',-w*.5-29.,-21.,h*.5+71.,h-44.,2.37,10)
            B('iron',-w*.5-29.,-23.,97.,23.,8.,49.,1.)
            for i,col in enumerate(('emerald','wire','red')):
                Y('darkSteel',-w*.5-29.,-27.,111.-i*14.,3.44,5.37,16)
                Y(col,-w*.5-29.,-29.,111.-i*14.,4.76,4.17,15)
            for p in (-1,1):B('rail',p*min(w*.32,131.),0.,h+49.,8.,117.,37.)
        # Flush channel drain across the outside apron.
        B('iron',0.,105.,.479,w-29.,24.,.56)
        for xx in np.arange(-w*.5+17.,w*.5-15.,9.):
            B('slate',xx,105.,.81,4.,20.,.51)

def column(p,x,y,h,width=54):
    # A rolled section with a slight setback for the front impact guard.
    with local((x,y,0),180. if p>0 else 0.):
        for k in [-1.,1.]:
            B('rail',k*(width*.5-2.4),0,h*.5,5.21,41.,h)
            B('ash',k*(width*.5+.12),0,h*.5,1.21,40.,h)
        B('darkSteel',0,0,h*.5,width,5.37,h)
        hold_down(0.,0.,0.,68.,59.,5.,'rail',2.27,True)
        B('dark',0,0,72.,width+2.,43.,115.)
        B('stripe',width*.5+1.,0.,78.,6.,53.,126.)
        for s in (-1.,1.):
            B('saffron',7.,s*24.,78.,44.,6.,126.)
            B('shadow',26.,s*21.,78.,6.,2.21,121.)
            for v in (29.,126.):stud(9.,s*26.,v,2.37,1,int(s))
        B('iron',width*.5+4.,0.,32.,1.71,53.,14.)
        B('light',width*.5+4.,0.,131.,2.,49.,5.)
        for v in (83.,114.):stud(31.,0.,v,2.32,0)
        for t in (h-.34*h,h-81.):
            B('iron',0,0,t,64.,48.,4.)
            B('rail',7.,0,t-17.,32.,14.,33.)
        hit(0,0,h/2,54,39,h)

def highbay(x,y,h,variant):
    with local((x,y,h-116.)):
        # A yoke, power cord, centre supply and two rows of diffusers.
        for q in [-1.,1.]:
            B('steel',q*66.,0.,-27.,2.,3.,35.)
        B('darkSteel',0.,0.,-39.,157.,26.,8.)
        B('iron',0.,0.,-35.,64.,24.,4.)
        B('slat',0.,0.,-46.,189.,49.,8.)
        B('shadow',0.,0.,-49.,179.,45.,5.)
        for s in (-1.,1.):
            B('day',0.,s*11.6,-52.,173.,18.,3.)
            B('ice',s*92.,0.,-49.,7.,50.,14.)
        for k in (-49.,0.,49.):B('slat',k,0,-53.,1.98,44.,3.)
        if variant:
            cord('wire',[(36.,0.,-8.),(56.,-7.,-31.),(34.,-7.,-33.),(24.,0,-38.)],1.16,5,6)

def roof_steel(k,bays,w,d,h,ridge,hoist):
    spans=max(6,round(w/798.)*2)
    half=w*.5
    # Braces in the first and last bays prevent an otherwise perfectly
    # parallel stack of frames. Roof ties connect to the top chord.
    for idx,yy in enumerate(bays):
        x=half-42.
        for s in [-1,1]:
            i_beam((s*x,yy,h-45.),(0.,yy,h+ridge-33.),31.,46.,'rail')
            i_beam((s*x,yy,h-319.),(s*(half-286),yy,h-116.),21.,31.,'rail')
            B('ash',s*x,yy,h-72.,68.,54.,6.)
            B('steel',s*(x-238.),yy,h-128.,54.,36.,5.)
        i_beam((-x,yy,h-116.),(x,yy,h-116.),34.,31.,'rail')
        for i in range(spans):
            t=w*(i/spans-.5)
            u=w*((i+1)/spans-.5)
            ch=t if i%2 else u
            a=(t if not i%2 else u,yy,h-116.)
            b=(ch,yy,h-39.+ridge*(1.-abs(ch)/half))
            tube_leg(a,b,10.2,'slat')
            if not i%2:
                B('rail',*a,43.,18.,52.)
                B('rail',*b,43.,18.,42.)
        if idx==0 or idx==len(bays)-1:continue
        lamp_count=max(2,round(w/1550.))
        for li,px in enumerate(np.linspace(-w*.5+w/(2*lamp_count),w*.5-w/(2*lamp_count),lamp_count)):
            highbay(px,yy,h,(idx+li)%2)
        if idx in [1,len(bays)-2] and idx<len(bays)-1:
            for s in (-1.,1.):
                for a in (-1.,1.):
                    u=s*(.5+.29*a)*half
                    v=s*(.5-.29*a)*half
                    tube('iron',(u,yy,h+ridge*(1.-abs(u)/half)-37.),
                         (v,bays[idx+1],h+ridge*(1.-abs(v)/half)-37.),2.8,6)
    for xx in np.linspace(-half+128.,half-128.,max(9,round(w/353.))):
        B('slat',xx,0,h+ridge*(1.-abs(xx)/half)-21.,22,d,22)
    # Ladder tray and paired service mains, carried clear of overhead cranes.
    tray=-.197*w
    for x in [-21.,21.]:
        B('slat',tray+x,0,h-152.,3.,d-111.,17.)
    B('dark',tray,0,h-155.,38.,d-111.,4.)
    for y in np.arange(-d*.5+81.,d*.5-39.,83.):
        B('rail',tray,y,h-161.,47.,6.,3.5)
    for s in (-1.,1.):
        x=(half-167.)*s
        for dx,m,rad in [(-12.,'oxide' if s<0 else 'teal',7.41),(13.,'alu',5.)]:
            Y(m,x+dx,0.,h-184.,d-57.,rad,9)
        if hoist:
            B('amber',s*(half-104.),0,h-275,39.,d,76.)
            for dz in (-34.,34.):
                B('stripe',s*(half-104.),0,h-275+dz,105.,d,9.)
            B('steel',s*(half-104.),0,h-231,18.,d,9.)
            B('iron',s*(half-104.),0,h-224,22.,d,6.)
        for yy in bays:
            B('darkSteel',x,yy,h-192.,57.,6.,4.)
            for dx in (-24.,24.):B('alu',x+dx,yy,h-158.,2.39,4.,70.)
            Y('iron',x-12.,yy,h-184.,13.,8.91,10)
            Y('iron',x+13.,yy,h-184.,13.,6.64,10)
            if hoist:B('darkSteel',s*(half-91.),yy,h-324.,132.,37.,25.)
    for yy in bays:
        B('iron',tray,yy,h-160,65.,9.,6.)
        for x in (-26.,26.):B('steel',tray+x,yy,h-141.,2.,5.,47.)
