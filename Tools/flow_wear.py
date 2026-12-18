"""A real-scale wear field for the current floor plan. R rubber, G dark fluids, B epoxy losses."""
from flow_layout import *
import numpy as np,cv2
from math import cos,sin,pi
cv2.setNumThreads(3)
rng=np.random.default_rng(911)
w,h=2048,4096
tire=np.zeros((h,w),'uint8');oil=tire.copy();chips=tire.copy()
sc=np.array([w/2400.,h/4000.])
def pnt(p):return (np.asarray(p)*sc+[w/2,h/2]).round().astype('i')
def line(m,p,val,n=1):
    cv2.polylines(m,[pnt(p)],False,int(val),int(n),cv2.LINE_AA)
def tracks(p,stride,width,alpha):
    a,b,c,d=np.array(p)
    s=np.linspace(0,1,220)[:,None]
    path=a*(1-s)**3+3*b*s*(1-s)**2+3*c*s*s*(1-s)+d*s**3
    g=np.gradient(path,axis=0);t=np.column_stack([g[:,1],-g[:,0]])
    t/=np.maximum(.001,np.linalg.norm(t,axis=1,keepdims=True))
    for k in [-1,1]:
        for q in [-1,-.42,.23,.85]:
            pts=path+t*(k*stride+q*width*.5)
            for j in range(0,214,5):
                if rng.random()<.12:continue
                line(tire,pts[j:j+7],rng.uniform(.36,1.)*alpha,rng.choice([1,1,2,3]))
        idx=rng.integers(20,163)
        line(tire,path[idx:idx+24]+k*t[idx:idx+24]*stride,alpha*1.33,2)
for p in [
 [(223,-1950),(206,-1347),(221,-982),(227,-277)],
 [(227,-277),(255,104),(144,863),(280,1582)],
 [(359,-1945),(354,-1091),(354,730),(379,1552)],
 [(266,783),(266,1434),(25,1454),(-536,1454)],
 [(360,278),(344,-963),(595,-1159),(737,-1159)],
 [(277,-1886),(246,-1242),(-350,-1310),(-758,-1326)],
 [(353,-1839),(361,-1214),(166,-1290),(-591,-1243)],
 [(245,1379),(621,1442),(623,1171),(858,1162)]]:
    tracks(p,34,7.1,96)
for y in [1097,151]:
    tracks([(-740,y),(-152,y+7),(298,y-7),(641,y+18)],24,4.5,62)
for x in [-293,591]:
    tracks([(x,-1090),(x-12,-40),(x+35,92),(x,921)],24,4.5,68)
def scratches(x,y,w,d,k):
    for j in range(k):
        o=np.array([x+rng.normal()*w,y+rng.normal()*d])
        a=rng.uniform(0,2*pi);u=np.array([cos(a),sin(a)])
        length=rng.uniform(5,57)
        for i in range(rng.integers(1,5)):
            p=o+np.array([-u[1],u[0]])*rng.normal()*2.2
            line(tire if rng.random()<.6 else chips,[p,p+u*length*rng.uniform(.77,1.14)],rng.integers(49,183))
for x,y in [(-598,y) for y in presses]+[(-73,-432),(-84,523),(-871,-428),(-437,-1466),(-107,-747)]:
    scratches(x,y,87,105,55)
    for j in range(19):
        a=x+rng.normal()*38;b=y+rng.normal()*49
        theta=rng.uniform(-pi,pi)
        for k in range(rng.integers(9,24)):
            step=rng.normal(0,4.)
            r=max(.65,rng.gamma(1,1.8))
            cv2.ellipse(oil,pnt([a+step*cos(theta)+rng.normal(),b+step*sin(theta)+rng.normal()]),(int(r*1.66),int(r)),theta*180/pi,0,360,int(rng.integers(42,162)),-1,cv2.LINE_AA)
    for k in range(232):
        cv2.circle(chips,pnt([x+rng.normal()*87,y+rng.normal()*92]),int(rng.choice([1,1,1,2,3])),int(rng.integers(66,249)),-1,cv2.LINE_AA)
for x,y in [(298,-1665),(292,986),(517,-1262),(-443,1587),(703,-1040),(-541,-1439)]:scratches(x,y,161,209,45)
for _ in range(32):
    p=np.array([rng.uniform(-1065,1078),rng.uniform(-1825,1840)])
    theta=rng.uniform(0,pi*2);q=[p]
    for j in range(rng.integers(8,18)):
        theta+=rng.normal()*.48
        q.append(q[-1]+np.array([cos(theta),sin(theta)])*rng.uniform(1.5,8.7))
    line(tire,q,rng.integers(92,167))
# Discontinuous, paired wheel traces on the feeder walk and where small parts carts turn.
for a,b,c,d in [
    ((-522,905),(-356,912),(-365,756),(-344,504)),
    ((-365,514),(-362,41),(-386,-532),(-317,-1080)),
    ((-282,-1219),(-245,-790),(-205,-325),(-211,55)),
    ((-321,-1088),(-307,-1274),(-630,-1223),(-863,-1265)),
    ((-849,807),(-877,220),(-852,-887),(-928,-1097)),
    ((501,-935),(494,-823),(555,-646),(530,-232)),
    ((611,703),(643,986),(545,1097),(377,1101))]:
    tracks((a,b,c,d),18.6,3.7,79)
for i in range(85):
    x,y=rng.choice([[-431,501],[-397,-535],[-301,632],[-407,60],[-128,-811],[688,190],[753,-735],[234,-1421],[516,1490]])
    center=np.array([x+rng.normal()*143,y+rng.normal()*137])
    angle=rng.random()*6.28
    radius=rng.uniform(7.1,51.)
    t=np.linspace(angle,angle+rng.uniform(.17,1.81),33)
    for s in [-1,1]:
        a=center+(radius+s*.91)*np.column_stack((np.cos(t),np.sin(t)))
        line(tire,a,rng.integers(32,114),rng.integers(1,3))
# Exposed concrete appears in uneven islands at the outer corners of stations.
for x,y in [(-414,553),(-422,-303),(-423,21),(-341,-882),(-277,-790),(-171,493),
            (-682,-1411),(-112,40),(131,837),(196,-706),(522,367),(642,-496),
            (521,-1031),(848,-1367),(-524,1341),(-941,324)]:
    for j in range(54):
        p=np.array([x+rng.normal()*43,y+rng.normal()*66])
        r=rng.uniform(.55,3.2)**1.17
        scale=rng.uniform(.36,1.26)
        for k in range(rng.integers(2,13)):
            a=p+r*rng.standard_normal(2)*[.96,1.57]
            cv2.circle(chips,pnt(a),int(max(1.,r*rng.uniform(.26,.91)*scale)),int(rng.integers(70,221)),-1,cv2.LINE_AA)
tire=cv2.addWeighted(tire,.77,cv2.GaussianBlur(tire,(5,5),1.72),.45,0)
oil=cv2.addWeighted(oil,.65,cv2.GaussianBlur(oil,(19,19),4.02),.55,0)
cv2.imwrite(str(out/'T_FlowTrailsC.png'),cv2.merge((chips,oil,tire)))

