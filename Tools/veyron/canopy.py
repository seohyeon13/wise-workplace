"""Windshield, curved door glazing, roof, side mirrors, buttresses and mid-engine bay."""
from .shell import *
from .running_gear import monogram

def roof(u,r,k):
    s=mix(175.7-1.34*r*r,252.4-6.37*r**2,u)
    y=(61.4+.85*sin(pi*u)-1.81*u)*r
    h=117.9+2.45*sin(pi*u)-.30*u
    return V(s,k*y,h-3.15*r*r-2.4*r**8)
def windshield(r,t,k):
    a=screenbase(r,k)
    b=roof(0.,r,k)
    p=across(a,b,t)
    p[...,2]+=(5.12-2.4*r*r)*sin(pi*t)
    p[...,1]+=1.06*k*r*sin(pi*t)
    return p
def glazing(u,t,k):
    a=windshield(1.,t,k)
    b=rail(263.6,k)
    c=roof(1.,1.,k)
    back=across(b,c,t)
    back[...,1]+=k*1.22*sin(t*pi)
    back[...,0]+=1.22*sin(t*pi)
    f=across(a,back,u)
    f[...,1]+=.21*k*sin(pi*t)*sin(pi*u)
    f[...,2]+=1.06*sin(pi*u)*t+1.1*sin(pi*u)*(1.-t)
    # Both straight edges agree with the roof and the door waist at the corners.
    r=roof(u,1.,k)
    btm=rail(mix(139.1,263.6,u),k)
    f+=across(btm-across(screenbase(1.,k),b,u),r-across(roof(0.,1.,k),c,u),t)
    f[...,2]-=(1.+.06*t)*sin(pi*u)
    return f

def curve_frame(pos,delta=0.):
    return np.vstack([pos[:,0],pos[-1,1:],pos[-2::-1,-1],pos[0,-2:0:-1]])
def canopy(k):
    with part('Windshield and surround'):
        r,t=grid(19,14)
        a=windshield(r,t,k)
        skin('Glass',a,hint=Z-X)
        pipe('Black inlay',a[:,0],1.02,7)
        pipe('Seam',a[:,0]+.68*Z,.32,6)
        pipe('Seam',a[:,-1],.96,8)
        pipe(PAINT,a[:,-1]+X*.53,.59,7)
        pipe(PAINT,a[-1],2.04,10)
        pipe('Rubber',a[-1]+V(-.91,.6*k,.77),.76,6)
        pipe('Leather',a[-1]-Z*1.85-k*Y*1.4,2.16,8)
        base=windshield(line(22),.035,k)
        pipe('Rubber',base,.54,5)
        # Two overlapping wipers, with their own pivots.
        a=line(14,.07,.856)
        wiper=windshield(a,.061+.013*(k+1.)+.013*sin(a*pi),k)
        pipe('Black inlay',wiper+Z*.4,.54,5)
        pipe('Gunmetal',curve([wiper[5]-Z*1.52,wiper[4]+Z,wiper[10]+Z*.42],9),.52,6)
    with part('Roof'):
        u,r=grid(15,22)
        cover=roof(u,r,k)
        skin(PAINT,cover,hint=Z)
        skin('Suede',cover-Z*2.29,hint=-Z,bright=.46)
        pipe(PAINT,cover[:,-1]+Z*.22,1.24,9)
        pipe('Rubber',cover[:,-1]-Z*1.24,.81,7)
        strip('Black inlay',cover[-1],cover[-1]-Z*2.3,X)
    with part('Side glass and belt trim '+side(k),'Door'+side(k)):
        u,t=grid(19,11)
        pos=glazing(u,t,k)
        skin('Glass',pos,hint=k*Y+.45*Z)
        pipe('Black inlay',pos[:,0],.76,7)
        pipe('Rubber',pos[-1],.73,6)
        pipe('Black inlay',pos[:,-1]-.56*Z,.85,6)
        pipe('Black inlay',pos[1],1.4,7)
        # Cast mirror foot blended into the window sill. Glossy housing and a reflective insert.
        foot=V(154.8,k*79.,87.8)
        center=V(158.,k*89.8,95.2)
        stem=curve([foot-Z*2.9,foot,foot+Y*k*3.+Z*2.1,center-.6*Z-Y*k*3.],10)
        pipe('Black inlay',stem,np.linspace(3.4,1.66,len(stem)),9)
        ball(PAINT,center,[7.75,10.3,5.52],28,12,turn(Z,k*.09))
        ring=superoval(8.31,3.81,.84,28)
        inset=center+[6.15,0.,-.27]+V(-.18*ring[:,0],ring[:,0]*k,ring[:,1])
        plate('Mirror',inset,unit(X+.18*k*Y),.77)
        pipe('Black inlay',inset,.64,6,True,axis=X)
        a=line(15,-1.,.98)
        pipe('Black chrome',center+V(-7.51*sqrt(1.-a*a),10.17*k*a,-1.28),.22,5)

def buttress(k):
    with part('Air bridge'):
        # Roll the painted C pillars down past the twin aluminium intakes.
        u,t=grid(26,14)
        first=glazing(1.,t,k)
        start=first[...,0]
        s=mix(start,TAIL,u)
        bottom_rail=rail(s,k)
        border=rail(start,k)
        end=V(TAIL,edge(TAIL)*k,top(TAIL))
        inset=1.-ease((s-311.)/98.)
        # Side skin meets the window and falls to the trailing shoulder.
        p=bottom_rail+(first-border)*inset[...,None]
        p[...,2]+=np.minimum(1.,u*1.7)*t*2.7*inset
        p[...,1]+=k*.92*sin(pi*u)*sin(t*pi)
        skin(PAINT,p,hint=k*Y+Z)
        pipe('Black inlay',p[0],.8,6)
        pipe(PAINT,p[0]+X*1.03,.88,6)
        # W16 cavity is bounded by a real recessed tray between the shoulders.
        side=p[:,-1]
        mid0=roof(1.,0.,k)
        tail=V(np.full(len(side),TAIL),np.linspace(60.,62.,len(side))*k,top(TAIL))
        deck=V(np.linspace(mid0[0],TAIL,len(side)),np.full(len(side),29.27*k),
               np.linspace(85.8,top(TAIL),len(side)))
        # Rear glass terminates at the engine fire wall.
        u,r=grid(8,15)
        side2=side[:9]
        a=roof(1.,r,k)
        cap=V(mix(282.,side2[-1,0],r),r*side2[-1,1],mix(91.,side2[-1,2],r**2))
        curtain=across(a,cap,u)
        curtain+=(side2[:,None,:]-curtain[:,-1:,:])*r[...,None]**3
        skin('Glass',curtain,hint=X+Z,bright=.58)
        pipe('Black inlay',curtain[-1],1.,6)
        strip('Black inlay',curtain[-1],curtain[-1]-Z*26.,X)
        floor=V(side[:,0],k*29.27,np.interp(side[:,0],[246.,296.,365.,394.,407.],[101.,87.,79.6,78.5,78.5]))
        u,v=grid(np.arange(len(side)),10)
        shelf=across(floor[u],side[u],v)
        shelf[...,2]+=1.75*sin(pi*v)*(1.-u/26.)
        skin(PAINT,shelf,hint=Z)
        strip('Carbon',floor,floor-Z*25.,-Y*k)
        # Enameled oil / fuel filler set into the C pillar.
        center=V(286.25,k*73.48,95.05)
        normal=unit(V(.081,k*.844,.568))
        # Evaluate the local surface to avoid any hovering ring.
        x,z=grid(line(86,.161,.248),line(100,.40,.71))
        first=glazing(1.,z,k)
        s=mix(first[...,0],TAIL,x)
        edge_p=rail(s,k)+(first-rail(first[...,0],k))*(1.-ease((s-311.)/98.))[...,None]
        edge_p[...,2]+=np.minimum(1.,x*1.7)*z*2.7*(1.-ease((s-311.)/98.))
        edge_p[...,1]+=k*.92*sin(pi*x)*sin(z*pi)
        ij=np.unravel_index(np.argmin((s-286.25)**2+(edge_p[...,2]-95.5)**2),x.shape)
        center=edge_p[ij]
        normal=unit(np.cross(tangent(edge_p,1,False)[ij],tangent(edge_p,0,False)[ij]))*k
        if normal[1]*k<0:normal*=-1
        barrel('Black inlay',center-normal*1.45,center+normal*.56,7.32,32)
        disk('Brushed alloy',center+.66*normal,normal,6.84,32)
        torus('Mirror',center+.62*normal,normal,6.79,.29,32,5)
        for theta in circle(6):
            p=center+.75*normal+5.55*(cos(theta)*X+sin(theta)*unit(np.cross(normal,X)))
            disk('Dark alloy',p,normal,.4,7)
        monogram(center+.81*normal,-k*X,unit(np.cross(normal,-k*X)),4.4,'Dark alloy',.047)
    with part('Polished ram air scoop'):
        # Squat rounded inlet at the roof and a tapered, domed shell above the engine.
        x=cubic([(278.,41.97,106.6,10.65,10.98),(282.,42.,107.24,13.7,13.1),
                 (292.,42.3,106.1,14.55,13.24),(315.,42.4,102.6,14.82,12.6),
                 (338.,42.2,98.2,14.15,11.03),(362.,42.,92.33,13.24,9.26),
                 (372.,42.47,89.26,10.61,7.06),(378.,43.,85.17,5.27,4.1),
                 (379.9,43.,83.9,.17,.19)],False)
        s,a=grid(np.r_[278.,279.,281.,line(18,284.,369.),373.,376.,378.,379.3,379.9],circle(23))
        y,z,w,h=np.moveaxis(x(s),-1,0)
        lo=sin(a)<0
        p=V(s-2.38*spow(sin(a),.8),k*(y+w*spow(cos(a),.8)),z+np.where(lo,h*1.62,h)*spow(sin(a),.73))
        skin('Machined',p,wrap=(False,True),hint=p-V(s,k*y,z))
        pipe('Polished',p[0],.81,7,True,axis=X)
        inset=V(s[0]+6.,k*(y[0]+w[0]*.935*spow(cos(a[0]),.8)),z[0]+h[0]*.925*spow(sin(a[0]),.73))
        strip('Gunmetal',p[0],inset,closed=True)
        plate('Honeycomb',inset,-X,.54)
        strip('Liner',p[-1],p[-1]-Z*4.,X,True)
        pipe('Rubber',p[:,0]-Z*(h[:,0,None]*.54),.91,6)
    with part('Engine cover'):
        block('Liner',(327.,0.,62.6),(114.,62.,18.),1.47)
        block('Dark alloy',(321.5,k*17.4,81.2),(75.,22.61,15.2),3.3)
        barrel('Dark alloy',(286.,k*17.,88.6),(360.,k*17.,84.4),9.26,22)
        barrel('Machined',(285.,k*18.,90.),(353.,k*18.,85.36),9.25,26)
        block('Carbon',(319.,k*18.,97.15),(43.,13.7,1.58),.76,turn(Y,.068))
        for i in (-1,0,1):
            barrel('Dark alloy',V(299.,k*18.+i*4.12,98.7),V(341.,k*18.+i*4.12,95.9),1.77,10)
        barrel('Dark alloy',(282.,k*4.61,96.22),(365.,k*4.61,91.81),4.26,14)
        for s in np.arange(295.,354.,9.3):
            disk('Polished',V(s,k*1.46,99.46-.05*(s-295.)),Z,.91,8)
        block('Gunmetal',(348.,k*18.,95.3),(6.3,10.76,1.73),.44,turn(Y,.071))
        monogram(V(348.,k*18.,96.3),-Y,-X,4.97,'Machined',.037)
        for i in (0,1,2):
            block('Dark alloy',(371.+i*6.41,k*14.,85.-i*2.),(6.84,30.,2.82),1.,turn(Y,.31))
        block('Black inlay',(393.,k*15.,73.),(28.,31.,10.2),1.7)
