"""The same punched blank and folded bracket in centimetres, including the hole walls.
Layout dimensions are a visual design for this game, not tooling instructions.
"""
from flow_geo import *
T=.20
R=.30
K=.42
BA=.5*pi*(R+K*T)
W=16.
D=10.
L=24.
BASE=W-2*(R+T)
LEG=(L-BASE-2*BA)/2
H=LEG+R+T
# The hole field stays out of the bend arc. They are through holes on both faces.
bottom=[(-4.5,0,.60),(4.5,0,.60)]
flank=((-2.48,.515),(2.48,.515))
palette.update(galv=(.385,.398,.401,.764,.356), cut=(.357,.341,.315,.722,.457),
  linecut=(.255,.26,.27,.693,.459),bruise=(.208,.216,.21,.464,.496),
  roll=(.411,.416,.413,.756,.357), darkgalv=(.236,.245,.245,.733,.391))
def plane(m,x0,x1,y0,y1,hole,z0=0,z1=T,detail=3):
    # Join a circular edge loop to the rectangle around it. Exact corners
    # prevent cracks on the transition to the straight flanges.
    x,y,r=hole
    corners=np.array([(x1,y1),(x0,y1),(x0,y0),(x1,y0)],float)
    theta=np.unwrap(np.arctan2(corners[:,1]-y,corners[:,0]-x))
    angles=np.concatenate([np.linspace(a,b,detail+1)[:-1] for a,b in zip(theta,list(theta[1:])+[theta[0]+2*pi])])
    angles=np.append(angles,angles[0])
    c=np.cos(angles);s=np.sin(angles)
    radius=np.minimum(np.where(c>=0,x1-x,x-x0)/np.maximum(abs(c),1.e-10),
                      np.where(s>=0,y1-y,y-y0)/np.maximum(abs(s),1.e-10))
    def rim(d,z):return np.stack((x+c*d,y+s*d,np.full(len(c),z)),1)
    outer=rim(radius,z1)
    inside=rim(r,z1)
    if detail>=4:
        skin(m,[outer,rim(r+.088,z1)])
        skin('nickel',[rim(r+.088,z1),rim(r,z1-.035)],True)
        inside=rim(r,z1-.035)
    else:skin(m,[outer,inside])
    skin('linecut',[inside,rim(r,z0)],True)
    skin(m,[rim(r,z0),rim(radius,z0)])
def edge(x0,x1,y0,y1,z0=0,z1=T):
    if y0==y1:return
    face('cut',[(x0,y0,z0),(x0,y1,z0),(x1,y1,z1),(x1,y0,z1)])
def border(x0,x1,z0=0,z1=T):
    for n in [-1,1]:
        y=n*D/2
        a,b=(x0,x1) if n<0 else (x1,x0)
        face('cut',[(a,y,z0),(b,y,z0),(b,y,z1),(a,y,z1)])
def middle(m,z0,z1,q):
    for i,h in enumerate(bottom):plane(m,-BASE/2 if i==0 else 0,0 if i==0 else BASE/2,-5,5,h,z0,z1,q)
    border(-BASE/2,BASE/2,z0,z1)
def wall(m,side,x0,x1,hx,z0,z1,q):
    for j,(cy,r) in enumerate(flank):
        plane(m,x0,x1,-5 if j==0 else 0,0 if j==0 else 5,(hx,cy,r),z0,z1,q)
    border(x0,x1,z0,z1)
    edge(x1,x1,-5,5,z0,z1) if side>0 else edge(x0,x0,5,-5,z0,z1)
def blank(m='galv',q=4,thick=T):
    middle(m,0,thick,q)
    for k in (-1,1):
        x0,x1=sorted((k*BASE/2,k*L/2))
        wall(m,k,x0,x1,k*(L/2-LEG*.5),0,thick,q)
def bracket(m='galv',q=4):
    middle(m,0,T,q)
    for side in [-1,1]:
        # A rounded inside and outside surface, linked at the two exposed edges.
        pts=np.linspace(0,pi*.5,7 if q>=4 else 5)
        def arcface(s,r):
            return np.array([[side*(BASE*.5+r*sin(a)),s*D*.5,R+T-r*cos(a)] for a in pts])
        a,b=[arcface(j,R+T) for j in (-1,1)]
        c,d=[arcface(j,R) for j in (-1,1)]
        skin(m,[b,a] if side>0 else [a,b],True)
        skin('roll',[c,d] if side>0 else [d,c],True)
        skin('cut',[a,c] if side>0 else [c,a])
        skin('cut',[d,b] if side>0 else [b,d])
        with local([side*W/2,0,R+T],-90*side,1):
            x0,x1=sorted((0,side*LEG))
            wall(m,side,x0,x1,side*LEG*.5,0,T,q)
def spec():
    area=L*D-sum(pi*r*r for x,y,r in bottom)-4*pi*flank[0][1]**2
    assert abs(BASE+2*(BA+LEG)-L)<1.e-7
    return dict(id='UB-2410',blank_mm=[L*10,D*10,T*10],part_mm=[W*10,D*10,round(H*10,3)],
       assumed_k=K,inside_radius_mm=R*10,bend_allowance_each_mm=round(BA*10,5),
       straight_between_bends_mm=BASE*10,leg_straight_mm=round(LEG*10,5),
       unfolded_mm=round(10*(2*LEG+BASE+2*BA),6),holes={'bottom':2,'left':2,'right':2},
       unit_mass_g_estimate=round(area*T*7.85,1),unit_ratio=[1,1])
if __name__=='__main__':print(spec())

