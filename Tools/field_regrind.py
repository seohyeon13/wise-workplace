"""Hollow sheet, fluted cuts and regrind in the PP wash line. Centimetres."""
import random
from field_kit import *

PALE=(.683,.727,.744,.012,.323)
AZURE=(.055,.238,.471,.018,.293)
JADE=(.033,.285,.235,.016,.314)
HAZE=(.432,.554,.561,.013,.315)
GRADE=(PALE,PALE,PALE,HAZE,PALE,AZURE,JADE)
def shift(m,k):
    return tuple(min(.94,c*k) for c in m[:3])+m[3:]

def reclaimed_skin(m,back,lip,tone,variant,seed):
    """Scores and worn flexographic ink on actual vertices of the top skin.
    No extra decal plane. Both cut edges keep their original positions.
    """
    rng=np.random.default_rng(9356+seed)
    width=np.ptp(back[:,0])
    depth=float(np.max(lip[:,1]-back[:,1]))
    printed=variant in (12,33)
    # Place finer samples across the print and the narrow pressure crease.
    # Row positions are measured along the sheet rather than the world axis.
    mark=.245 if variant==12 else .298
    rows=np.linspace(0.,1.,17)
    if printed:
        rows=np.r_[rows,np.linspace(mark-.091,mark+.092,27)]
    rows=np.unique(np.r_[rows,.595,.604,.612,.621,.637,.669,.716,.818])
    rows=rows[np.r_[True,np.diff(rows)>.00135]]
    pts=(1.-rows[:,None,None])*back+rows[:,None,None]*lip
    u=(pts[:,:,0]-back[0,0])/width
    v=(pts[:,:,1]-back[0,1])/depth
    def spot(x,y,w,h):
        return np.exp(-((u-x)/w)**2-((v-y)/h)**2)
    # A light compression crease relaxes at the edges of a sheet. Maintain
    # positive wall thickness and leave the gloved side of the offcut flat.
    dent=np.exp(-((v-.613-.011*np.sin(4.*u))/.015)**2)*spot(.294,.614,.288,.131)
    if variant==33:dent*=np.clip((.57-u)*6.,0.,1.)
    pts[:,:,2]-=dent*.023
    shade=(.956+rows[:,None]*.039)*tone
    shade*=1.-.108*dent-.13*spot(.082,.67,.149,.14)-.079*spot(.75,.81,.19,.14)
    shade*=1.-.061*np.exp(-((u-.488+.21*v)/.005)**2)*np.clip(1.7-2.*v,0.,1.)
    shade*=1.-.069*np.exp(-((u-.495+.21*v)/.0037)**2)*np.clip(1.7-2.*v,0.,1.)
    shade*=rng.uniform(.965,1.022,u.shape)
    attr=np.broadcast_to(np.array(m,'f'),(*u.shape,5)).copy()
    attr[:,:,:3]*=shade[:,:,None]
    attr[:,:,4]+=.041*dent
    if printed:
        # A small partial PP mark from a previous use. The faded strip only
        # occupies one end of the remnant and runs across the hollow webs.
        a=u-.148
        b=(mark-v)*depth/width
        def letter(x):
            dx=a-x
            upright=np.maximum(np.abs(dx)-.0061,np.abs(b)-.041)
            eye=np.abs(np.hypot(dx-.021,b-.019)-.0165)-.0056
            cross=np.maximum(np.abs(dx-.010)-.011,np.abs(np.abs(b-.019)-.0165)-.0056)
            return np.minimum(upright,np.minimum(np.maximum(eye,.018-dx),cross))
        d=np.minimum(letter(0.),letter(.059))
        stripe=np.maximum(np.abs(a+.059)-.024,np.abs(b)-.039)
        cuts=np.abs((a+.0042)%.014-.007)-.0044
        d=np.minimum(d,np.maximum(stripe,cuts))
        ink=np.clip(.5-d*170.,0.,1.)*rng.uniform(.61,.95,u.shape)
        ink*=1.-spot(.191,mark+.021,.046,.012)*.84
        pigment=np.array([.027,.109,.145] if variant==12 else [.68,.765,.799])
        attr[:,:,:3]=attr[:,:,:3]*(1.-ink[:,:,None])+pigment*ink[:,:,None]
    assert np.max(np.abs(pts[0]-back))<.0001 and np.max(np.abs(pts[-1]-lip))<.0001
    g.add(attr.reshape(-1,5),pts,g.grids(*u.shape),True)

def panel(m,x,y,z,w,d,h=.84,torn=False,variant=0):
    """Model the real twin-wall blank: two skins joined by a continuous web.
    The leading cut can run across a cell or follow it. The corrugation and
    the channel walls share the same pitch, including at broken corners.
    """
    index=int(w*2011+d*572+h*250.+variant*193)+int(m[1]*997)
    rng=np.random.default_rng(index)
    count=max(5,round(w/max(.478,min(1.081,h*.911))))
    pitch=w/count
    steps=4
    t=np.arange(count*steps+1,dtype='f')/steps
    u=t/count
    xx=x+(u-.5)*w
    # Fine concave lines over the webs, rolling slightly toward the centre.
    ridge=np.cos(t*2.*np.pi)
    joint=(1.+ridge)*.5
    tilt=rng.uniform(-.011,.011)*np.sin(u*6.283+rng.uniform(-3.,3.))
    gauge=h*.5-h*.043*joint**1.431
    skin=min(.079,h*.0701)
    # Vary the silhouette per layer. Short cuts terminate at real ribs.
    free=y+d*.5
    loss=rng.uniform(0.,.025,len(t))
    if torn:
        loss+=.031+.027*np.sin(2.51*t)
        # Teeth leave narrow bites; keep at least the last two ribs intact
        # under the gloves. Strips on the stack may have a missing corner.
        for j in range(max(2,min(6,round(w/15.)))):
            near=rng.integers(1+int(variant==33),max(4,count-3))
            span=rng.uniform(1.61,5.33)
            reach=min(3.98,d*.281)*rng.uniform(.27,.996)
            diff=np.clip(1.-np.abs(t-near)/span,0.,1.)
            loss=np.maximum(loss,reach*(diff**.453)*rng.uniform(.84,1.,len(t)))
        if variant%3==1:
            loss+=min(4.,d*.211)*np.maximum(0.,1.-u*w/4.86)
        loss=np.minimum(.343*d,loss)
    lip=free-loss
    back=np.full_like(t,y-d*.5)
    rear=min(d*.313,3.24*h)
    light=.962-.123*joint+.059*np.sin(t*.312)
    tone=np.interp(t,np.arange(count+1),rng.uniform(.96,1.031,count+1))
    light*=tone
    def surf(xs,ys,zs):
        out=np.empty((len(t),3),'f')
        out[:,0]=xs;out[:,1]=ys;out[:,2]=zs
        return out
    def strip(a,b,s1,s2=None,reverse=False,smooth=False):
        if s2 is None:s2=s1
        mat=np.tile(np.array(m,'f'),(len(t)*2,1))
        mat[:len(t),:3]=mat[:len(t),:3]*np.broadcast_to(s1,(len(t),))[:,None]
        mat[len(t):,:3]=mat[len(t):,:3]*np.broadcast_to(s2,(len(t),))[:,None]
        order=g.grids(2,len(t))
        g.add(mat,np.stack((a,b)),order[:,::-1] if reverse else order,smooth)
    def skin_section(s):
        front=surf(xx,lip,z+tilt+s*gauge)
        tail=surf(xx,back,z+tilt+s*gauge)
        inside=surf(xx,lip,z+tilt+s*(gauge-skin))
        occluded=surf(xx,lip-rear,z+tilt+s*(gauge-skin))
        # Smooth under the light, with a sharply cut outer face.
        if s>0 and variant in (12,18,33):
            reclaimed_skin(m,tail,front,light,variant,index)
        else:
            strip(tail,front,light*.963,light,s<0,True)
        strip(front,inside,1.166,1.047,s<0)
        strip(inside,occluded,.698,.107,s<0)
        return front,tail,inside,occluded
    upper,top,a,inner=skin_section(1)
    lower,bottom,b,outer=skin_section(-1)
    strip(inner,outer,.129)
    strip(bottom,top,.753)
    # Radius at each skin-to-web junction. Render open holes to a depth
    # of several cell widths, with slight variation in edge whitening.
    A,B=a[::steps],b[::steps]
    D,E=inner[::steps],outer[::steps]
    r=np.c_[np.full(len(A),min(pitch*.042,.051)),np.zeros((len(A),2))]
    corners=np.stack([B-r,B+r,A+r,A-r,E-r,E+r,D+r,D-r],axis=1)
    # Truncated neighbours must not leave a sliver between the two sides.
    vtx=corners.reshape(-1,3)
    mat=np.tile(np.array(m,'f'),(len(vtx),1))
    glow=rng.uniform(1.04,1.18,(len(A),1))
    mat[:,:3]*=(glow*np.array([1.,1.,1.,1.,.113,.113,.113,.113])).reshape(-1,1)
    idx=np.array([[3,2,1,0],[3,0,4,7],[1,2,6,5]])
    g.add(mat,vtx,idx[None,:,:]+np.arange(len(A))[:,None,None]*8,True)
    # Long closed side faces stop at the cut. The screen-facing edge
    # only has thin webs and the two real skins; no solid overlapping cap.
    g.add(shift(m,.819),[bottom[0],top[0],upper[0],lower[0],
                          bottom[-1],lower[-1],upper[-1],top[-1]],[[0,1,2,3],[4,5,6,7]])

def flakes(total,seed,center,sizes,pale=False):
    # Low-sided interlocking chips, broken tips and thin torn skins.
    rng=random.Random(seed)
    for i in range(total):
        x=rng.uniform(-1.,1.)
        y=rng.uniform(-1.,1.)
        z=max(0.,1.-x*x-y*y)
        if z<=0.:continue
        u=center[0]+x*sizes[0];v=center[1]+y*sizes[1]
        h=center[2]+z*sizes[2]+rng.uniform(-.16,.27)
        scale=rng.uniform(.65,2.4)
        length=scale*rng.uniform(.66,1.45)
        width=scale*rng.uniform(.42,.81)
        a=rng.uniform(-np.pi,np.pi)
        rolled= rng.uniform(-.39,.39)
        slope=rng.uniform(-.38,.38)
        xx=np.array([np.cos(a),np.sin(a),rolled])*length
        yy=np.array([-np.sin(a),np.cos(a),slope])*width
        p=np.array((u,v,h+.18))
        mat=shift(PALE if pale else rng.choice(GRADE),rng.uniform(.71,1.14))
        vtx=np.stack((p-xx-.29*yy,p+.64*xx-yy,p+xx+.31*yy,p-.36*xx+yy))
        top=vtx+[0.,0.,rng.uniform(.11,.33)]
        g.add(mat,np.vstack((vtx,top)),[[4,5,6,7],[3,2,1,0],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
        if i%7==0:
            face(shift(mat,1.08),[top[0],top[1],top[1]+.217*yy+[0,0,.35],top[0]+.16*yy+[0,0,.38]])

def regrind(i,x,y,sx,sy,h,wet=False):
    """Uneven drifts of shredded twin-wall PP. Match the chips to the
    same sloped field as the small fractured faces underneath."""
    rng=np.random.default_rng(9716+i)
    amt=round(sx*sy*2.293)
    phase=1.35+i*6.72
    def ground(dx,dy):
        dx=dx/sx
        dy=dy/sy
        if wet:
            # The three streams share a sloping bed. The crests lie
            # under their landing zones and tail off toward the drain.
            def ridge(u,v,w,d):
                return np.exp(-((dx-u)/w)**2-((dy-v)/d)**2)
            rolled=.041*np.sin(23.2*dx+dy*3.)+.037*np.sin(41.*dx-7.*dy)
            side=dy+.072*np.sin(6.3*dx)+.052*np.cos(11.9*dx)+rolled
            edge=np.clip(1.-np.abs(dx)**6-side**2,0.,1.)
            mounds=(.72*ridge(-.63,-.226,.204,.49)+.27*ridge(-.375,.08,.32,.56)+
                    .54*ridge(.04,-.146,.22,.68)+.21*ridge(.28,.154,.32,.52)+
                    .86*ridge(.65,-.092,.206,.646)+.112*ridge(.74,.416,.26,.32))
            folds=.058*np.sin(dx*17.+side*5.)+.033*np.cos(dx*63.+side*4.)+.052*np.sin(dx*35.-side*9.)
            return h*edge*(.239+mounds+folds)
        arg=np.arctan2(dy,dx)
        distance=np.hypot(dx,dy)
        edge=1.+.092*np.sin(5.*arg+phase)+.065*np.cos(3.*arg+.36)+.045*np.sin(14.*arg+.1)
        rim=np.clip(1.-distance/edge,0.,1.)
        bumps=(.075*np.sin(9.1*dx+3.*dy+phase)+.034*np.cos(22.*dy-11.*dx)+.046*np.cos(11.*dy-4.*dx))
        hh=h*np.clip((rim*.71+np.sin(rim*1.32)*.33)+bumps*(.48+.77*rim)*np.minimum(1.,rim*5.),0.,1.19)
        return hh
    # A ragged core. Each shard has its own surface normal, colour and
    # thickness. No smooth dome or straight seam remains visible at the edge.
    dx,dy=np.meshgrid(np.arange(-1.14*sx,1.14*sx,1.93),np.arange(-1.16*sy,1.16*sy,1.87))
    dx+=rng.uniform(-.43,.43,dx.shape)
    dy+=rng.uniform(-.43,.43,dy.shape)
    dz=ground(dx,dy)
    pts=np.stack((x+dx,y+dy,102.19+dz+rng.uniform(-.28,.225,dx.shape)),axis=2)
    faces=g.grids(*dx.shape)
    colors=np.broadcast_to(shift(PALE,.615 if i==0 else .523),(*dx.shape,5)).copy()
    colors[:,:,:3]*=rng.uniform(.612,1.113,(*dx.shape,1))
    g.add(colors.reshape(-1,5),pts,faces[(dz.ravel()[faces].max(1)>.18)])
    # Mix tiny slivers, folded skins, ribs and short trapezoidal chips.
    # Bigger and darker pieces tend to collect towards the toe of the pile.
    a=rng.random(amt)*np.pi*2.
    rad=np.sqrt(rng.random(amt))*1.085
    dx=sx*np.cos(a)*rad
    dy=sy*np.sin(a)*rad
    if wet:
        dx=sx*rng.uniform(-1.04,1.04,amt)
        dy=sy*rng.uniform(-1.03,1.08,amt)
        rad=np.clip(np.hypot(dx/sx,dy/sy),0.,1.)
    height=ground(dx,dy)
    q=(height>.27)|(rng.random(amt)<(.165 if wet else .31))
    dx=dx[q];dy=dy[q];height=height[q];rad=rad[q]
    count=len(dx)
    def choose(lo,hi):return rng.uniform(lo,hi,(count,1))
    def z(u,v):return np.column_stack((u,v,np.zeros(count)))
    mid=np.stack((x+dx,y+dy,102.41+height),axis=1)
    mid[:,2]+=rng.uniform(-.15,.28,count)*np.clip(height,0.,1.)
    theta=choose(-pi,pi)
    slope=np.cos(theta);cross=np.sin(theta)
    wide=choose(.29,.99)
    wide[::7]*=.32
    long=choose(.63,2.09)*(1.06+.06*rad[:,None])
    # Mixed mill sizes and narrow pieces that once joined the faces.
    fine=choose(.274,.643)
    split=choose(0.,1.)<.35
    wide=np.where(split,wide*fine,wide)
    long=np.where(split,long*fine,long)
    xx=z(slope,cross)*long
    yy=z(-cross,slope)*wide
    for amount in (xx,yy):
        u,v=amount[:,:2].T
        amount[:,2]=np.clip((ground(dx+u,dy+v)-ground(dx-u,dy-v))*.461,-.95,.95)
        amount[:,2]+=choose(-.52,.52).ravel()*np.minimum(1.,height+.25)
    outline=np.stack((mid-xx-choose(.24,1.)*yy,mid+choose(.12,1.)*xx-yy,
                      mid+xx+choose(.13,1.)*yy,mid-choose(.11,.94)*xx+yy),1)
    outline[:,:,2]=np.maximum(outline[:,:,2],102.354)
    top=outline.copy()
    top[:,:,2]+=np.where(split,choose(.066,.166),choose(.097,.33))
    top[:,1,2]+=rng.uniform(0.,.133,count)
    chunks=np.concatenate([outline,top],axis=1)
    idx=rng.integers(0,len(GRADE),size=count)
    if i==0:idx[rng.random(count)<.957]=0
    colors=np.array(GRADE)[idx]
    colors[:,:3]*=choose(.742,1.14)
    if wet:
        colors[:,:3]*=.825
        colors[:,4]=.176
    # Consistent winding for caps and sides. One draw for the whole bed.
    order=np.array([[4,5,6,7],[3,2,1,0],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
    grades=np.repeat(colors[:,None,:],8,axis=1)
    grades[:,:4,:3]*=.642
    grades[:,4:,:3]*=rng.uniform(.891,1.06,(count,4,1))
    g.add(grades.reshape(-1,5),chunks,order+8*np.arange(count)[:,None,None])
    for j in range(2):
        f=np.arange(j*4,count,11)
        right=top[f,j+1].copy()
        left=top[f,j].copy()
        a=left+.22*yy[f];b=right+.26*yy[f]
        a[:,2]+=.43;b[:,2]+=.38
        lip=np.stack([left,right,b,a],1)
        g.add(np.repeat(colors[f],4,axis=0),lip,np.arange(len(f)*4))

def skim():
    """PP on the water. One group emerges under the rear hood, crosses
    all four paddles, drains on the weir and settles in the collection bed.
    Axis is the weir run, Y the path to its lip and Z the weir's drop.
    """
    rng=random.Random(15278)
    for j,x in enumerate((-881.,-816.,-751.)):
        waves=13
        for k in range(waves):
            phase=(k+.5*j+rng.uniform(-.34,.33))/waves%1.
            period=rng.uniform(13.27,16.72)
            sway=rng.uniform(7.6,15.6)*rng.choice((-1.,1.))
            move=[12,37,period,phase,sway,935.,-5.34]
            center=(x,-639.,139.55)
            key='S12 · flotation %d-%02d'%(j,k)
            with surface(key,3330,True,motion=motor(12,move,4096,seconds=1.88),pivot=center,ao=False):
                # Broad irregular rafts, denser in the centre. Faces of the
                # wet chips lie flatter than the torn flakes on the dry tray.
                count=rng.randrange(36,81)
                u=rng.uniform(-5.5,5.5)
                r=rng.uniform(14.1,25.1)
                for i in range(count):
                    a=rng.uniform(-pi,pi)
                    kx,ky=math.cos(a),math.sin(a)
                    base=rng.uniform(-1.,1.)
                    t=(1.-base*base)**.5
                    size=rng.uniform(.41,1.86)
                    if i%13==0:size*=1.63
                    sx=size*rng.uniform(.89,1.49)
                    sy=size*rng.uniform(.23,.77)
                    xx=np.array([kx*sx,ky*sx,rng.uniform(-.25,.25)])
                    yy=np.array([-ky*sy,kx*sy,rng.uniform(-.17,.17)])
                    p=np.array([x+u+base*r,-639.+t*rng.uniform(-6.4,6.4),139.54+rng.uniform(-.16,.29)])
                    color=shift(rng.choice(GRADE),rng.uniform(.65,.98))
                    wet=color[:3]+(.017,.173)
                    poly=np.stack((p-xx-.2*yy,p+.42*xx-yy,p+xx+.72*yy,p-.41*xx+yy))
                    top=poly+[0.,0.,rng.uniform(.11,.32)]
                    g.add(wet,np.vstack((poly,top)),[[4,5,6,7],[3,2,1,0],[0,1,5,4],
                          [1,2,6,5],[2,3,7,6],[3,0,4,7]])
                    if i%9==0:
                        fold=.18*yy+[0.,0.,rng.uniform(.28,.58)]
                        face(shift(wet,1.07),[top[1],top[2],top[2]+fold,top[1]+fold])

def wash_surface(rotors):
    # The base is a single continuous surface; broken reflections are
    # concentrated where the paddle tips meet the water.
    x,y=np.meshgrid(np.linspace(-935.5,-696.5,67),np.linspace(-652.,259.,243))
    amp=sum(np.exp(-((y-u-12.)/56.)**2) for u in rotors)
    z=139.46+(.052+.135*amp)*(np.sin(y*.39+x*.106)+.68*np.sin(y*.61-x*.19)+.72*np.sin(x*.49+y*.177))
    colors=np.broadcast_to([.034,.104,.102,.18,1.131],(*x.shape,5)).copy()
    colors[:,:,:3]*=(.86+.16*amp+.06*np.cos(y*.19+x*.2)+.09*np.sin(x*.09+y*.099))[:,:,None]
    g.skin(colors.reshape(-1,5),np.stack([x,y,z],2),True)
    # Three sets of short crests, drifting out of phase at the exit
    # side of each rotating drum. Match coast-down to the same shaft.
    rng=random.Random(14221)
    for j,u in enumerate(rotors):
        for k in range(3):
            phase=(.37*k+.23*j)%1.
            flow=travel([rng.uniform(-2.,2.),rng.uniform(4.,10.),.33],72./74.8,phase,13)
            with surface('S12 · eddies %d.%d'%(j,k),2710,False,
                         motion=motor(12,flow,4096,seconds=1.88),ao=False):
                for i in range(16):
                    cx=-894.+(i*31.+k*27.+j*4.+rng.uniform(-7.,7.))%158.
                    cy=u+34.+rng.uniform(-14.,21.)+k*12.
                    wide=rng.uniform(3.6,17.1)
                    thickness=rng.uniform(1.3,3.3)
                    t=np.linspace(-1.,1.,13)
                    x=cx+wide*t
                    y=cy+.79*np.sin(t*5.1+phase*6.)-2.6*t*t
                    h=(1.-t*t)*rng.uniform(.53,.89)*(.94+.21*np.cos(t*6.+phase*17.))
                    water=(.033,.114,.113,.167,1.114)
                    grid=[np.stack([x,y+scale*thickness,139.08+rise*h],1)
                          for scale,rise in [(-1.,0.),(-.31,.81),(.08,1.),(1.8,0.)]]
                    g.skin(water,grid,True)
                    if i%3!=2:
                        for idx in rng.sample(range(3,9),rng.randrange(2,5)):
                            a=np.array([x[idx],y[idx],139.16+h[idx]])
                            b=np.array([x[idx+1],y[idx+1],139.16+h[idx+1]])
                            offset=np.array([0.,rng.uniform(.11,.61),-.03])
                            face((.28,.418,.415,.032,1.183),[a,b,b+offset,a+.56*offset])

def samples():
    """Keep the inspection surface clear of the reader and its operator."""
    from field_units import workbench
    with surface('F1 · polymer samples',3460):
        workbench(0.,0.,0.,178.,72.,94.,'teal','nickel')
        B('slat',0.,-31.,79.,171.,3.21,19.6,1.)
        poster('원료 검사    /    PP  재생재',0.,-33.,79.,143.,16.,-90,'kelp',t=.48)
        for j,x in enumerate((-62.,-18.)):
            B('nickel',x,0.,94.44,39.,54.,.84,.31)
            for d in (-1.,1.):
                B('zinc',x+18.8*d,0.,97.8,1.1,53.6,7.3,.28)
                B('zinc',x,26.4*d,97.8,37.1,1.1,7.3,.28)
            B('slate',x,-27.24,97.5,24.,.72,5.64,.28)
            poster('PP 12  /  '+('A' if j==0 else 'B'),x,-27.75,97.5,22.,4.62,-90,'navy',t=.196)
            for k in range(3):
                flakes(89,j*130+k,(x,-.2,95.7+.51*k),(14.1,20.,1.99+.34*k),j==0)
        B('slat',43.22,1.,94.32,71.,46.,.65,.26)
        for i,m in enumerate((HAZE,JADE,PALE)):
            with local((43+i*.46,1.-.63*i,95.04+i*.778),178.+4.*i):
                panel(m,0.,0.,0.,53.-2.*i,34.8,.765,i==0,10+i)
        for x in (-59.,-19.,21.,61.):
            B('ocean',x,0.,36.,34.,47.,19.74,1.31)
            B('skyblue',x,0.,45.,35.,48.,3.,.58)
            poster('F1   /   '+str(int((x+99.)/40.)).zfill(2),x,-23.65,36.,22.,6.,-90,'ice',t=.44)

def flights(infeed=False):
    """Ballistic PP fragments from under the cover or out through the lip.
    The two beds and the nip receive individual narrow flights, with no
    reverse pass through the air. Distances and speeds are in cm and cm/s.
    """
    rng=random.Random(2661 if infeed else 7835)
    lanes=4 if infeed else 2
    waves=3 if infeed else 13
    for group in range(waves):
        for k in range(lanes):
            if infeed:
                x=-321.+117.2*k+rng.uniform(-13.,12.)
                center=(x,-1.4,404.2)
                duration=rng.uniform(.442,.58)
                side=rng.uniform(-5.,5.)
                end=1.3
                drop=59.6
            else:
                x=(-280. if k==0 else -179.)+rng.uniform(-17.,17.)
                # The lower discharge slot is below the last transverse bar.
                center=(x,209.2,127.56-.54*k)
                duration=rng.uniform(.267,.425)
                side=rng.uniform(-4.,4.)
                end=rng.uniform(49.,60.)
                drop=21.4+1.3*k
            time=math.sqrt(drop/490.5)
            phase=(group+.5*k+rng.uniform(-.19,.19))/waves%1.
            spin=rng.choice((-1,1))*rng.randrange(284,872)
            move=[11,spin,duration,phase,side/time,end/time,-drop]
            name='intake regrind' if infeed else 'off the drum'
            key='S12 · %s %d-%02d'%(name,k,group)
            with surface(key,2620 if infeed else 2850,True,
                         motion=motor(12,move,4096,seconds=1.88),pivot=center):
                flakes(11,77+group*45+8*k+int(infeed),center,(21. if infeed else 11.2,.82,.37),k==0)

def tray_base():
    """Recessed stainless drip channel, bolted to the wet-line plinth."""
    # The measured arm swing reaches 53 cm and the raised boot 51 cm
    # from the character axis. The 34 cm capsule stops on the outer
    # perimeter. Keep that return edge on all three exposed sides.
    hit(-158.,253.75,54.25,421.,186.5,108.5)
    with surface('S12 · base drain',2730):
        B('slat',-158.,253.75,-1.63,421.,186.5,4.03,.37)
        B('iron',-158.,251.,.415,418.,186.,.214,.092)
        def channel(x,y,length,angle,n):
            with local((x,y,0.),angle):
                B('wire',0.,0.,.593,length,18.63,.135)
                for d in (-1.,1.):
                    B('nickel',0.,9.46*d,.682,length,1.76,.34,.15)
                    B('steel',0.,7.95*d,.648,length,1.53,.33,.135)
                for i in range(n):
                    step=length/n
                    u=(i+.5)*step-.5*length
                    B('slat',u,0.,.667,step-1.4,15.,.32,.145)
                    for s in (-1.,1.):
                        Z('zinc',u,5.89*s,.925,.25,.746,6)
                    for k in range(1,13):
                        t=u+(k-6.5)*step/12.56
                        B('steel',t,0.,.86,1.41,14.6,.15)
                        B('wire',t,0.,.96,.914,9.719,.069)
                for side in [-1.,1.]:
                    B('zinc',side*(length*.5-.55),0.,.744,1.1,17.8,.38,.11)
        channel(-158.,336.5,421.,0.,14)
        for sign in (-1.,1.):
            channel(-158.+200.*sign,246.5,159.,90.,5)
        # The legs are fixed to the plinth inside the grating.
        for x in (-334.,18.):
            for y in (212.,293.):
                B('darkSteel',x,y,1.43,18.,20.,1.81,.71)
                for side in (-1.,1.):
                    Z('zinc',x+7.5*side,y+6.5*side,2.715,1.09,1.182,6)

def tray():
    tray_base()
    B('rail',-158.,242.,94.,373.,161.,16.,2.)
    B('nickel',-158.,242.1,101.71,371.8,160.4,1.18,.41)
    B('darkSteel',73.,167.3,143.,64.,3.,93.,1.28)
    B('steel',73.,169.43,143.,61.5,2.12,89.,.71)
    B('nickel',73.,170.83,143.,57.8,.82,85.,.37)
    for j in (-1.,1.):
        for k in (-1.,1.):Y('zinc',73.+25.*j,171.85,143.+38.*k,1.46,1.16,6)
    for z in range(157,174,4):
        B('wire',71.,171.41,z,43.,.41,1.9,.203)
        B('steel',71.,172.,z+.67,44.,1.42,1.12,.31)
    for y in (168.,322.):
        B('steel',-158.,y,104.,372.,3.04,7.6,.73)
        B('nickel',-158.,y,107.89,372.,3.14,.78,.28)
    for x in (-343.,27.):
        B('steel',x,242.,103.16,3.,158.,6.,.84)
        sign=1. if x>0. else -1.
        foot=x-sign*9.
        for y in (212.,293.):
            B('teal',foot,y,45.,9.,9.,88.,1.15)
            B('rail',foot,y,5.,14.,16.,10.,.72)
            B('teal',foot,y,83.,17.,19.,5.,.78)
            X('zinc',x+sign*1.68,y,92.,1.8,2.03,6)
    for j in range(32):
        x=-326.+j*10.25
        for k in range(4):B('iron',x,235.+20.*k,102.38,1.42,16.4,.18)
    rng=random.Random(4312)
    with surface('S12 · sheet scrap',2370):
        for j in range(6):
            with local((6.27-.51*j,254.1+.22*j,102.82+.87*j),-5.-j*2.8):
                panel((PALE,JADE,HAZE,PALE,JADE,PALE)[j],0.,0.,0.,32.7,21.2,.825,j not in (1,4),13+j)
        for j in range(5):
            with local((-76.+.61*j,280.3-1.36*j,102.87+1.08*j),-5.+j*2.7):
                panel((JADE,HAZE,PALE,AZURE,PALE)[j],0.,0.,0.,60.-2.*j,47.,1.,j%2==0,8+j)
        for i,(x,y,sx,sy,h) in enumerate([(-280.,263.,49.,42.,17.81),(-179.,266.,47.,42.,13.7),(-61.,229.,49.,15.,7.26)]):
            regrind(i,x,y,sx,sy,h)
        for j,(x,y) in enumerate(((-293.,314.),(-247.,314.),(-213.,311.),(-135.,314.),(-105.,236.))):
            with local((x,y,102.77),rng.uniform(-12.,14.)):
                panel(rng.choice(GRADE),0.,0.,0.,rng.uniform(12.,21.),8.31,.73,True,3+j)
    flights()
    for x in (-323.,-108.,-91.,9.):
        B('slat',x,207.,146.,6.3,15.,73.,1.1)
        for z in (128.,164.):
            Y('iron',x,216.,z,5.39,7.7,16)
            Y('zinc',x,219.,z,2.1,3.52,6)

def stock():
    # Protective liners run down from the return lips to the two feed rolls.
    # Sheet offcuts lie on the surface rather than floating above a floor.
    B('void',-145.,0.,342.7,532.,355.,1.28)
    rng=random.Random(217)
    incline=math.degrees(math.atan2(103.,132.))
    for s in (-1,1):
        B('steel',-142.,194.*s,510.,657.,21.,4.46,1.3)
        B('darkSteel',-142.,184.*s,496.,586.,4.3,27.,.91)
        with local((-142.,s*119.,428.5),s*incline,0):
            B('rail',0.,0.,-3.,524.,171.,6.,1.3)
            for j in range(5):
                xx=(j-2)*100.
                B('slat',xx,0.,.34,98.,168.,.88,.241)
                for k in (-1,1):
                    for f in (-1,1):Z('iron',xx+42.*k,74.*f,.89,.67,1.64,7)
                # Front and back. Plates vary in size and angle, and the
                # broken cut ends face the centre of the hopper.
                count=(3,1,0,2,2)[j] if s>0 else (0,2,3,1,0)[j]
                for t in range(count):
                    dz=1.23+t*.96
                    mat=(JADE,HAZE,PALE,AZURE,PALE,PALE,JADE)[(j+2*t+(3 if s<0 else 1))%7]
                    height=rng.uniform(82.,124.)
                    length=rng.uniform(46.,71.)
                    yaw=rng.uniform(-8.9,9.6)+(180. if s==1 else 0.)
                    with local((xx+rng.uniform(-4.,5.),s*(-65.+height*.5+2.51*t),dz),yaw):
                        panel(mat,0.,0.,0.,length,height,.912,t!=1,19+j+3*t)
            for xx in (-255.,255.):
                B('steel',xx,0.,4.1,4.8,165.,8.,.87)
        # Vary both the angular clocking and the spacing of opposing teeth.
        with surface('S12 · intake roll '+str(s),2830,True,
                motion=motor(12,spin(0,71.*s,(-142.,s*24.,364.)),4096,seconds=1.88)):
            with local((-142.,s*24.,364.)):
                X('darkSteel',0.,0.,0.,503.,16.5,22)
                for j in range(34):
                    x=(j-16.5)*14.18+s*3.07
                    X('iron',x,0.,0.,7.44,19.2,16)
                    for t in (0.,120.,240.):
                        with local((x,0.,0.),t+7.4*j+s*14.,0):
                            B('rail',0.,.4,18.,7.42,12.47,9.23,.68)
                            B('zinc',0.,s*4.6,22.33,7.51,3.94,1.13,.47)
        for xx in (-402.,118.):
            B('darkSteel',xx,s*24.,364.,19.,47.,52.,2.1)
            X('iron',xx,s*24.,364.,28.,21.,19)
        for xx in (-404.,120.):
            B('slat',xx,s*40.,390.,18.,41.,3.,1.)
    for xx in (-392.,108.):
        B('rail',xx,0.,381.,13.8,111.,6.,1.11)
    # Narrow debris passes under the cover and into the gap. The feeder
    # starts and coasts down on exactly the same track as the discharge.
    flights(infeed=True)
    B('darkSteel',-142.,0.,410.,506.,23.,14.,2.)
    B('zinc',-142.,0.,417.,502.,25.,1.12,.43)
    for i in range(7):
        for s in (-1,1):Z('iron',-354.+i*71.,7.*s,418.,1.4,1.61,6)
def damage():
    # A maintenance placard is on the supply side of the lead. Its left
    # edge is over a metre to the right of the worker and response path.
    for xx in (199.,256.):
        B('iron',xx,151.,51.,3.2,4.,100.,.55)
        B('rail',xx,150.,2.,14.,19.,4.,.6)
    B('rail',227.,154.,96.,84.,3.,24.,.76)
    poster('피복 손상',227.,156.6,96.,81.,21.,90,'red',t=1.4)
    hit(227.,151.,53.,84.,12.,106.,trace=2)
    from field_pool import pool
    pool(213.,262.,.49,88.,43.,phase=1.4,rot=21.,thickness=.218)
    for i,(x,y,a,b) in enumerate([(146.,232.,6.,3.),(161.,214.,11.,4.3),(192.,207.,7.,6.),(296.,245.,8.,4.1),
                                  (224.,305.,4.7,1.7),(152.,277.,2.8,1.8),(178.,290.,6.,3.),(281.,307.,8.,4.)]):
        pool(x,y,.53,a,b,phase=.4*i,rot=27.*i,thickness=.145)
    # The cable hangs clear of the foot of the junction box, then settles
    # against the wet floor. The damaged run lies tangent to both curves.
    Z('iron',135.,213.,94.,7.6,5.8,12)
    Z('rubber',135.,213.,89.,6.2,4.45,14)
    for z in (87.,89.,91.):Z('wire',135.,213.,z,1.23,4.86,16)
    cable=(.024,.023,.021,.048,.436)
    R=3.225
    h=3.54
    # Keep the loop below and clear of both feet even on the alternate
    # order, when the protective unit is fitted before the lead is replaced.
    cord(cable,[(388.,8.,83.),(388.,49.,83.),(385.,81.,53.),(373.,93.,24.),
                (321.,108.,h),(276.,118.,h),(254.,148.,h),(257.,178.,h),(267.,205.,h),
                (294.,232.,h),(287.,261.,h),(248.,292.,h),(224.,276.,h),(210.,266.,h)],R,19,86)
    cord(cable,[(135.,213.,89.),(135.,213.,69.),(154.,225.,45.),
                (166.,231.,17.),(164.,233.,h),(175.,240.4,h),(180.,244.,h)],R,19,45)
    # Fractured sheath. Non-uniform torn lips, coloured insulation on three
    # cores and a few fine copper wires instead of a pair of solid rods.
    A=np.array([180.,244.,h])
    B0=np.array([210.,266.,h])
    scale=np.linalg.norm(B0-A)
    u=(B0-A)/scale
    v=np.array([-u[1],u[0],0.])
    w=np.array([0.,0.,1.])
    rng=np.random.default_rng(852)
    delta=np.linspace(0.,np.pi*2,31)[:,None]
    for k,(end,axis) in enumerate(((A,u),(B0,-u))):
        warp=np.c_[rng.uniform(-.28,1.68,len(delta))]
        warp[-1]=warp[0]
        rim=v*np.cos(delta)+w*np.sin(delta)
        flip=(-1)**k
        order=slice(None,None,flip)
        grid=[end+rim*R-axis*.651,end+rim*(R+.032)+axis*warp,
              end+rim*2.48+axis*warp,end+rim*2.405-axis*.651]
        g.skin(cable,np.array(grid)[:,order],True)
        tube((.022,.016,.015,.16,.511),end-axis*.651,end+axis*.055,2.57,19)
    copper=(.568,.218,.071,.725,.252)
    for i,(dy,dz) in enumerate([(-1.16,-.683),(1.21,-.731),(.031,1.301)]):
        axis=v*dy+w*dz
        a=A+axis-.83*u
        b=B0+axis+.83*u
        pigment=((.039,.103,.214,.14,.333),(.271,.067,.026,.083,.461),(.057,.154,.041,.071,.356))[i]
        lo,hi=[(12.43,24.5),(8.4,21.33),(15.36,28.51)][i]
        tube(pigment,a,a+lo*u,1.098,12)
        tube(pigment,a+hi*u,b,1.098,12)
        tube(shift(copper,.45),a+(lo-.31)*u,a+(hi+.21)*u,.575,10,cap=False)
        for j in range(11):
            t=np.linspace(0.,1.,14)[:,None]
            angle=j*2.*pi/11.+.6*t+i*.75
            wander=(.55+.052*rng.random())*(v*np.cos(angle)+w*np.sin(angle))
            if j in (2,9):wander+=np.sin(t*pi)**2*(.34+i*.16)*(v*np.cos(angle)+w*np.sin(angle))
            hose(shift(copper,rng.uniform(.81,1.15)),
                 a+(lo-.17+(hi-lo+.34)*t)*u+wander,.168,6)
        if i==2:
            for q in (3.87,7.36,11.26,31.09,34.27):
                tube((.467,.447,.071,.061,.414),a+q*u,a+(q+1.113)*u,1.116,13,cap=False)

def refit():
    # The protected replacement stays above the wet floor. There is only
    # one route and one visible socket after the handover.
    Z('nickel',135.,213.,94.,5.,6.81,16)
    Z('rubber',135.,213.,67.,27.,3.44,18)
    cord('darkSteel',[(135.,213.,56.),(135.,213.,41.),(139.,200.,43.),(146.,136.,53.),(147.,85.,61.)],4.67,16)
    Z('slat',147.,85.,64.,22.,6.48,15)
    X('darkSteel',191.,85.,69.,92.,4.81,16)
    cord('darkSteel',[(235.,85.,69.),(260.,85.,69.),(256.,49.,69.),(258.,-25.,79.),(288.,-25.,79.)],4.81,16)
    X('nickel',283.,-25.,79.,9.,6.44,14)
    for x in (168.,228.):
        B('iron',x,85.,34.,8.,9.,68.,.81)
        B('slat',x,85.,3.,25.,21.,5.,1.)
        X('nickel',x,85.,69.,12.,5.41,14)
    for xx in (199.,256.):
        B('iron',xx,151.,51.,3.2,4.,100.,.55)
        B('rail',xx,150.,2.,14.,19.,4.,.6)
    B('rail',227.,154.,96.,84.,3.,24.,.76)
    poster('절연 복구',227.,156.6,96.,81.,21.,90,'kelp',t=1.4)
    hit(227.,151.,53.,84.,12.,106.,trace=2)
    hit(201.,85.,38.,125.,24.,76.,trace=2)
    hit(264.,39.,38.,24.,93.,76.,trace=2)

def earth():
    # The bonding lead and its identification stay on the service side
    # of the machine, clear of the product and the rotating drum.
    B('rail',-402.,177.,124.,23.,25.,48.,2.)
    Y('brass',-402.,193.,124.,14.,5.61,12)
    Y('zinc',-402.,201.,124.,7.23,4.63,6)
    cord('emerald',[(-402.,197.,124.),(-441.,201.,116.),(-452.,168.,81.),
                    (-453.,151.,31.),(-477.,141.,21.)],2.65,13)
    for z,y,x in [(124.,197.,-407.),(21.,141.,-476.)]:
        X('amber',x,y,z,6.,2.79,15)
        X('brass',x-4.,y,z,2.11,3.43,14)
    Z('brass',-477.,141.,15.,28.,6.1,14)
    B('rail',-477.,141.,3.1,23.,23.,6.2,.85)
    B('rail',-372.,167.5,213.,86.,5.,26.,1.61)
    poster('접지 확인',-372.,171.1,213.,80.,21.,90,'kelp',t=1.5)
    hit(-474.,151.,31.,26.,49.,62.,trace=2)

def service_coil():
    # A continuous rubber-jacketed cable with retaining bands and a paper
    # stock ticket. Every loop has its own centreline and a circular section.
    angle=np.linspace(-pi*.32,pi*7.74,238)
    radius=13.85+.24*np.sin(angle*.58)
    zz=radius*np.sin(angle)+15.4
    coords=np.column_stack((radius*np.cos(angle),np.linspace(-4.82,4.82,len(zz)),zz))
    m=(.022,.025,.028,.02,.331)
    hose(m,coords,1.49,14)
    for q in [0,-1]:
        v=coords[q];d=coords[q]-coords[1 if q==0 else -2]
        d=d/np.linalg.norm(d)
        tube('rubber',v,v+3.46*d,1.57,13)
        tube('rail',v+3.3*d,v+4.2*d,1.62,13)
    for side in (-1,1):
        with local((13.86*side,0.,15.4)):
            B('rubber',0.,0.,0.,4.09,13.59,4.37,.751)
            B('stripe',0.,0.,.61,4.24,13.79,1.02,.46)
            B('wire',.33*side,6.51,-.29,4.77,2.06,3.33,.49)
    with local((0.,4.95,26.4),0,0):
        B('alu',-2.,.26,1.03,3.12,3.72,3.81,.83)
        B('paper',0.,2.12,1.46,10.37,.51,5.81,.13)
        B('teal',.032,2.44,3.24,9.3,.21,.93)
        for i in range(16):B('slat',-3.64+i*.42,2.43,1.11,.15+.11*(i%3==0),.18,1.86)
        B('rubber',3.81,2.51,1.05,.8,.12,1.67)
