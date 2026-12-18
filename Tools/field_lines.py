"""Fair lines and developed coordinates of a fictional 169 m geared bulker.
X is measured at the sheer. Developed S runs from the centre of the transom
to the stem along each gunwale. It is shared by the loft and sign painter."""
import numpy as np
from math import sqrt
BOAT=-10850.
WATER=-246.
DECK=642.
# x, half breadth, remaining fraction at the design waterline, sheer rise.
SPANS=np.array([
 (-285,756,.28,0),(-277,851,.33,0),(-223,965,.443,0),(-107,1098,.56,0),
 (52,1182,.654,0),(263,1263,.742,0),(486,1324,.818,0),(945,1403,.908,0),
 (1390,1462,.966,0),(2155,1480,1.,0),(3675,1480,1.,0),(10530,1480,1.,0),
 (12716,1480,1.,0),(13642,1452,.985,0),(14171,1406,.962,0),(14726,1293,.92,0),
 (15008,1210,.868,0),(15268,1114,.835,9),(15737,848,.717,21),(16116,559,.556,48),
 (16413,289,.486,92),(16575,124,.418,134),(16605,57,.398,148),(16618,24,.395,153),
 (16621,3,.392,154)],float)
def loft():
    # Shape-preserving cubic between station dimensions, with zero tangent
    # at a turning point. Long flat runs stay perfectly flat.
    x=SPANS[:,0]
    y=SPANS[:,1:]
    slopes=np.diff(y,axis=0)/np.diff(x)[:,None]
    tan=np.vstack((slopes[0],.5*(slopes[1:]+slopes[:-1]),slopes[-1]))
    lo,hi=slopes[:-1],slopes[1:]
    tan[1:-1]=np.where(lo*hi<=0.,0.,2.*lo*hi/np.where(abs(lo+hi)<.000001,1.,lo+hi))
    out=[]
    for i,h in enumerate(np.diff(x)):
        k=max(2,int(np.ceil(h/(395. if 2155<=x[i]<=10530 else 112.))))
        for t in np.arange(k)/k:
            p=y[i]*(1.-t)**2*(1.+2.*t)+y[i+1]*t*t*(3.-2.*t)+h*t*(1.-t)*((1.-t)*tan[i]-t*tan[i+1])
            out.append([x[i]+t*h,*p])
    return np.array([*out,SPANS[-1]])
FRAMES=loft()
LENGTHS=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(FRAMES[:,:2],axis=0),axis=1))]+FRAMES[0,1]
RUN=float(LENGTHS[-1])
def dims(x):
    return [float(np.interp(x,FRAMES[:,0],row)) for row in FRAMES.T[1:]]
def hull_s(x):
    return float(np.interp(x,FRAMES[:,0],LENGTHS))
def outward(x,z,s=1):
    b,w,k=dims(x)
    trim=max(0.,1.-(x+285.)/2690.)
    stern=trim**1.86
    bow=max(0.,(x-14300.)/2321.)
    upper=DECK+k
    low=min(1.,max(0.,(upper-z)/upper))
    under=min(1.,max(0.,-z/1120.))
    blend=low**1.31*(1.+.6*under)
    end=min(1.,max(0.,(.73-z/650.)*.845))
    aft=stern*(end*end*(3.-2.*end)*587.+under*208.)
    forward=bow**1.34*(168.*low+102.*under-91.*under**3)
    width=b*max(.047,1.-(1.-w)*blend)
    if z<-730.:
        foot=min(1.,(-730.-z)/420.)
        width*=sqrt(max(.0000001,1.-foot**2))
    return (x+aft-forward,width*s,z)
def deckline(x,s=1,above=0.,inset=0.):
    b,_,rise=dims(x)
    return (x,(b-inset)*s,DECK+rise+above)
# U runs in the direction of legible lettering on the corresponding side.
# The very bottom is compressed, the boot top uses nearly all the pixels.
ZMAX=1040.
ZMIN=-470.
def cloth(t,z,s=1):
    u=(t+31.)/(RUN+62.)
    v=min(1.,max(0.,(ZMAX-z)/(ZMAX-ZMIN)))
    return ((1.-u if s<0 else u),(.009+.482*v)+(.5 if s<0 else 0.))
DRAINS=[(625,402),(1721,276),(2681,309),(5385,326),(9328,317),(11294,366),(12485,325),(14441,405)]
