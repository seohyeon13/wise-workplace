"""Two wheel sizes, steering knuckles, polished twelve-spoke rims and a fixed brake on each hub."""
from .geometry import *

def monogram(at,h,v,size,mat='Polished',radius=.064):
    # Interlocking EB bars with the E facing backwards on the hubs and tail.
    for path in ([(-.58,.40),(.18,.40),(.18,-.4),(-.58,-.4)],[(-.57,0.),(.46,0.)],
                 [(-.17,.4),(-.17,-.4)],[(0.,.4),(.42,.4),(.56,.34),(.61,.23),(.59,.11),(.45,0.),
                                         (.59,-.08),(.62,-.22),(.57,-.34),(.43,-.4),(.0,-.4)]):
        p=at+np.array(path)[:,:1]*h*size+np.array(path)[:,1:]*v*size
        pipe(mat,p,radius*size,5,axis=unit(np.cross(h,v)))

def wheel(front,sgn):
    s,y,r,w=AXLES[int(not front)]
    hub=V(s,y*sgn,r)
    a=sgn*Y
    flare=w/2
    outer=hub+a*(flare-1.55)
    rw=25. if front else 26.65
    face='Front' if front else 'Rear'
    group=face+side(sgn)
    with part(face+' • tyre',group):
        # A rounded, slightly proud sidewall and a broad, cambered contact band.
        tread=[(-.945,-2.88),(-.88,-1.22),(-.79,-.44),(-.68,-.11),(0.,0.),(.68,-.11),(.79,-.44),(.88,-1.22),(.945,-2.88)]
        axis_profile('Tyre',hub,a,[(u*flare,r+d) for u,d in tread],64,uvtype='tread')
        for k in SIDE:
            axis_profile('Sidewall',hub,k*a,[(flare*.945,r-2.88),(flare-.19,r-4.38),(flare,r-6.03),
                  (flare-.28,r-7.),(flare-1.,rw+.52),(flare-2.32,rw-.09)],64,uvtype='wall')
        for rr,b in [(rw+1.16,flare-.725),(rw+1.65,flare-.44)]:
            torus('Rubber',hub+a*b,a,rr,.105,48,4)
        # The valve travels with the rim.
        barrel('Rubber',outer-X*(rw-1.3),outer-X*(rw-3.2)+a*.46,.36,6,False)
    with part(face+' • polished rim',group):
        axis_profile('Dark alloy',outer,a,[(-w*.86,rw-1.2),(-.9,rw-1.2)],48,reverse=True)
        axis_profile('Polished',outer,a,[(-1.35,rw+.75),(-.24,rw+1.),(.27,rw+.89),(.63,rw+.58),
             (.66,rw-.40),(.34,rw-.92),(-.47,rw-1.18),(-1.42,rw-1.2)],64)
        torus('Mirror',outer+a*.59,a,rw+.3,.157,64,4)
        for angle in circle(12)+pi/12:
            d=X*cos(angle)+Z*sin(angle)
            t=Z*cos(angle)-X*sin(angle)
            rings=[]
            for dist,axis,half in [(8.04,.58,2.69),(9.85,1.14,1.79),(12.,1.03,1.62),
                                   (17.5,.89,1.64),(rw-2.,.51,1.82),(rw-.1,.31,2.65)]:
                sections=np.array([[1.,-1.8],[1.,-.44],[.93,-.13],[.81,-.012],[0.,.068],
                                   [-.81,-.012],[-.93,-.13],[-1.,-.44],[-1.,-1.8]])
                rings.append(outer+d*dist+sections[:,:1]*half*t+(axis+sections[:,1:2])*a)
            skin('Polished',np.stack(rings),hint=a)
        axis_profile('Polished',outer,a,[(-4.,9.2),(-.32,9.32),(.48,9.01),(.76,8.32),
                                        (.26,7.31),(.34,7.01),(.40,5.08),(1.0,4.93),(1.12,.01)],36)
        torus('Dark alloy',outer+.48*a,a,7.23,.112,36,4)
        torus('Mirror',outer+1.0*a,a,4.94,.14,28,4)
        disk('Machined',outer+1.13*a,a,4.83)
        monogram(outer+1.22*a,-sgn*X,Z,5.25,'Mirror',.04)
        for angle in circle(6)+pi/6:
            center=outer+6.14*(X*cos(angle)+Z*sin(angle))
            disk('Gunmetal',center+a*.49,a,.46,8)
            barrel('Machined',center+a*.5,center+a*.69,.31,6,False)
            disk('Mirror',center+.69*a,a,.30,6)
    with part(face+' • fixed four-pot caliper','Brake'+group):
        back=outer-4.45*a
        rr=20. if front else 19.
        # The UVs encode the radial braking track. The micro-perforations are filtered in the shader.
        axis_profile('Ceramic',back,a,[(-2.95,rr-.42),(-2.7,rr),(-.3,rr),(0.,rr-.32),(.025,10.1)],48,uvtype='disc')
        barrel('Gunmetal',back-a*3.4,back+a*.35,10.6,24)
        d=unit(np.array([1. if front else -1.,0.,.34]))
        orient=turn(Y,-np.arctan2(d[2],d[0]))
        block('Black inlay',back+17.1*d-a, (8.,6.1,16.),1.8,orient)
        block('Gunmetal',back+16.55*d+a*2.1,(4.3,.52,10.1),.25,orient)
        monogram(back+16.55*d+a*2.44,-sgn*orient[:,0],orient[:,2],2.88,'White enamel',.047)

def running_gear():
    for sgn in SIDE:
        for front in (True,False):wheel(front,sgn)
