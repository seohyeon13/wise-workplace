"""Deterministic 3D branch architecture and terrain plant meshes (cm).

Geometry and shoot orientation share a seed across the four mesh resolutions.
Normals are biased outward on photosynthetic surfaces. Wind weights are
attached to vertices rather than to material transparency.
"""
from pathlib import Path
import os,random,math,sys
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from math import cos,sin,pi
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'Saved'/'Grove'
CACHE.mkdir(exist_ok=True,parents=True)
Z=np.array([0.,0.,1.])
PROFILES=['Plane','Lime','Elm','Fir','Hazel','Holly','Fescue']
def flat(a,up=0.):return np.array([cos(a),sin(a),up])
def unit(a):
    return a/np.maximum(1.e-8,np.linalg.norm(a,axis=-1,keepdims=True))
def perpendicular(a):
    return unit(np.cross(a,Z if abs(a[2])<.93 else np.array([0.,1.,0.])))
@lru_cache(None)
def grid(h,w):
    x=np.arange(h*w,dtype='i').reshape(h,w)
    return np.stack([x[:-1,:-1],x[:-1,1:],x[1:,1:],x[1:,:-1]],axis=-1).reshape(-1,4)

class Builder:
    def __init__(self,kind,level):
        self.species=PROFILES.index(kind)
        self.height=[636.,593.,654.,693.,117.,82.,42.][self.species]
        self.seed=7447+417*self.species
        self.lod=level
        self.groups=[]
        self.size=0
    def put(self,p,uv,normals,mat,light,phase,bend=0.,tips=0.,hue=.5):
        n=p.shape[0]*p.shape[1]
        q=grid(*p.shape[:2])
        pos=p.reshape(-1,3)
        extra=np.empty((n,6),dtype='f')
        # Smooth root-to-shoot weighting keeps adjoining branch tips
        # coherent, and distributes the smaller leaf flutter separately.
        lean=np.clip(pos[:,2]/self.height,0.,1.)
        extra[:,0]=lean**1.4*min(1.,self.height/403.)+np.asarray(bend).reshape(-1)
        extra[:,1]=np.asarray(tips).reshape(-1)
        extra[:,2]=np.asarray(light).reshape(-1)
        extra[:,3]=phase
        extra[:,4]=hue
        extra[:,5]=self.species/7.
        self.groups.append((pos.astype('f'),q+self.size,uv.reshape(-1,2).astype('f'),
                            normals.reshape(-1,3).astype('f'),extra,np.full(len(q),mat,'i')))
        self.size+=n

    def branch(self,path,radii,sides,bark,texture,offset,phase,crinkle=.0):
        # Parallel-transport a ridged section, preserving the seam and
        # axial grain as it crosses the outward bend of the fork.
        path=np.asarray(path)
        r=np.asarray(radii)
        if self.lod==2 and len(path)>4:
            keep=sorted(set(range(0,len(path),2))|{len(path)-1})
            path=path[keep];r=r[keep]
        d=np.diff(path,axis=0)
        length=np.r_[0.,np.linalg.norm(d,axis=-1).cumsum()]
        tangent=unit(np.gradient(path,axis=0))
        side=perpendicular(tangent[0])
        co=[]
        for t in tangent:
            side=unit(side-t*np.dot(side,t))
            co.append(side)
        co=np.asarray(co)
        z=np.linspace(0.,1.,sides+1)[None,:]
        angle=-np.pi+z*2.*np.pi+.27*np.sin(length[:,None]*.012+phase)
        longitudinal=(length[:,None]/texture)
        t=longitudinal+np.zeros_like(z)+offset
        # Cork and willow bark each occupy half of the atlas. The other
        # direction is continuously tiled along the actual branch length.
        span=np.clip(2.*pi*r.max()/texture,.038,.988)
        u0=.5*bark+.003+(.494-span*.5)*(.5+.38*sin(phase*6.73))
        u=u0+z*span*.5+.0*t
        uv=np.stack((u,t),axis=-1)
        lateral=np.cross(tangent,co)
        rad=np.cos(angle)[:,:,None]*co[:,None]+np.sin(angle)[:,:,None]*lateral[:,None]
        ridges=.044*np.cos(5.*angle+.53*phase)+.031*np.cos(8.*angle+1.9*longitudinal)
        buttress=np.clip(1.-length[:,None]/45.,0.,1.)**2.23
        lobes=buttress*(.33+.328*np.cos(7.*angle+1.384*phase))
        factor=1.+ridges+crinkle*(lobes+.023*np.cos(13.*angle+t*4.8))
        pp=path[:,None]+rad*r[:,None,None]*factor[:,:,None]
        normals=unit(rad-.91*np.gradient(r,length)[:,None,None]*tangent[:,None])
        brightness=.739+.083*np.sin(angle*4.01+phase)+.071*longitudinal-.086*buttress
        self.put(pp,uv,normals,0,brightness,phase,hue=bark)
    def spray(self,anchor,heading,side,height,width,tile,lum,phase,hue,curved=True):
        forward=unit(heading)
        side=unit(side-forward*np.dot(side,forward))
        face=np.cross(side,forward)
        if face[2]<-.02:
            face=-face
            side=-side
        sx,sy=(2,3) if self.lod==0 and curved else (1,2) if self.lod==1 and curved else (1,1)
        x=np.linspace(-.5,.5,sx+1)[None,:]
        h=np.linspace(0.,1.,sy+1)[:,None]
        # Sweep the axis and camber across it. A shoot is attached to
        # the joint at its stem, and remains independent of the camera.
        drop=-height*(.13+.096*cos(phase))*(h*h)
        arc=.068*height*np.sin(h*pi)-width*.179*x*x
        drift=.083*width*np.sin(pi*h)*sin(phase*4.57)
        at=anchor+(h[:,:,None]*height)*forward+(width*x+drift)[:,:,None]*side
        at+=arc[:,:,None]*face+drop[:,:,None]*Z
        nx=(tile%4)+4*(tile//16)
        ny=(tile%16)//4
        uv=np.stack([(nx+.5+x*.993+0.*h)/8.,(ny+.996-.992*h+0.*x)*.25],axis=-1)
        normal=unit(face[None,None]+.31*Z+.34*forward+.64*x[:,:,None]*side-.29*h[:,:,None]*Z)
        tips=(h+.0*x)*min(1.,height*.015)
        self.put(at,uv,normal,1,lum*(.84+.211*h+.0*x),phase,tips=tips,hue=hue)
    def cluster(self,point,direction,span,seed,illum,near=6,fir=False,under=False):
        rng=random.Random(seed);u=rng.uniform
        direction=unit(direction)
        axis=perpendicular(direction)
        over=np.cross(direction,axis)
        count=[near,max(3,near//2),2,1][self.lod]
        for j in range(count):
            theta=rng.random()*6.28+2.399*j
            radius=(j/max(1,count-1))**.49
            radial=axis*cos(theta)+over*sin(theta)
            taper=sin(1.21*radius+.07)
            start=point-direction*span*(u(.029,.34) if self.lod<2 else .23)
            aim=unit(direction*(1.-.73*taper)+radial*taper+Z*(.22 if under else .169))
            roll=u(-.714,.714)
            across=perpendicular(aim)
            across=across*cos(roll)+np.cross(aim,across)*sin(roll)
            height=span*u(.817,1.343)*[1.,1.19,1.47,1.68][self.lod]
            width=height*u(.774,1.147)
            tile=rng.randrange(12,16) if fir else rng.randrange(9)
            if self.lod==1 and not fir:tile=rng.randrange(16,24)
            if self.lod>=2:tile=rng.randrange(28,32) if fir else rng.randrange(24,28)
            tone=illum*u(.78,1.14)
            self.spray(start,aim,across,height,width,tile,tone,u(.01,6.28),u(.19,.97))
            if j<2 and self.lod==0 and not fir:
                # Individual, doubly curved leaves at exposed twig ends.
                for sign in (-1,1):
                    origin=start+aim*height*.39
                    self.spray(origin,unit(sign*across+.57*aim),np.cross(aim,across),
                               height*.22,height*.195,rng.randrange(9,12),tone*1.08,u(0.,6.28),u(.3,.91))
    def root(self,n,trunk):
        tree=self.species
        rng=random.Random(self.seed*119);u=rng.uniform
        if self.lod>1:return
        for i in range(n):
            a=6.28*(i+.16*u(-1.,1.))/n
            lateral=flat(a+pi/2.)
            reach=u(31.,65.)
            path=np.array([trunk+flat(a)*8.+Z*21.,trunk+flat(a)*13.+Z*11.,
                           trunk+flat(a)*21.+Z*3.,trunk+flat(a)*reach*.79+lateral*u(-7.,7.)-Z*1.,
                           trunk+flat(a)*reach+lateral*u(-7.,7.)-Z*6.4])
            self.branch(path,[6.6,7.25,6.82,3.27,.42],9 if self.lod==0 else 5,
                        tree%2,84.,u(0,1),a)

    def shade_tree(self):
        # The scaffold is grown once and downsampled at render time.
        # Species vary in leader height, elevation distribution, ovality,
        # branch angle, width, bark relief and internode spacing.
        style=self.species
        rng=random.Random(self.seed);u=rng.uniform
        H=self.height
        first=[203.,156.,176.][style]
        width=[224.,171.,214.][style]
        h=np.array([-11.,0.,6.,16.,29.,61.,113.,157.,201.,251.,322.,392.,456.,514.,H-67.])
        trunk=np.stack([(4.*np.sin(h/56.+self.seed)+h*.038)*np.minimum(1.,np.abs(h/165.)),
                        (5.*np.sin(h/85.)-h*.018)*np.minimum(1.,np.abs(h/149.)),h],axis=1)
        trunk[:,0]+=np.maximum(0.,h-181.)*.078
        trunk[:,1]-=np.maximum(0.,h-281.)*.097
        r=np.array([23.,20.36,17.84,16.14,14.47,13.63,13.17,12.39,11.88,10.08,7.89,5.61,3.84,1.82,.29])
        self.root(8,trunk[1])
        self.branch(trunk,r,[27,15,9,6][self.lod],style%2,133.,.073,.572,1.)
        primary_count=[10,14,10][style]
        def at(z):
            return np.array([np.interp(z,h,q)for q in trunk.T])
        for i in range(primary_count):
            q=i/primary_count
            a=i*2.399963+.11*style+u(-.24,.24)
            z=first+(H-first-114.)*q**[1.67,.915,2.18][style]+u(-6.,8.)
            reach=width*(1.-.62*q**2.126)*u(.77,1.084)
            end=H-134.+u(14.,75.)-max(0.,.89-q)*[71.,186.,81.][style]
            rise=max(36.,end-z)
            t=np.linspace(0,1,9)
            rad=reach*(t*.86+.14*t*t)
            side=flat(a+pi/2.)
            arc=t*(1.-t)*(u(-.71,.71)*reach)
            join=at(z)
            elev=(t+.21*t**3)/1.21*rise
            if style==1:elev+=(t-t*t)*56.
            arc+=np.sin(5.*t+u(0.,6.28))*t*6.
            path=join+rad[:,None]*flat(a)+arc[:,None]*side+elev[:,None]*Z
            path[1:-1]+=np.array([[u(-3.4,3.4),u(-2.43,2.43),u(-3.1,3.3)]for _ in range(7)])
            thick=u(6.21,9.89)*(1.-.531*q)
            mask=2 if self.lod>=2 else 1
            if self.lod==3:mask=4
            if self.lod<3 or i%2==0:
                self.branch(path[::mask],(.63+thick*(1.-t)**.89)[::mask],
                            [11,7,4,3][self.lod],style%2,119.,u(.01,.9),a*.323)
            # Terminal shoot groups break the spherical silhouette.
            self.cluster(path[-1],path[-1]-path[-2],u(52.,79.),self.seed+i*152,1.04,7)
            branches=6 if style!=1 else 5
            for j in range(branches):
                f=2+j
                angle=a+(-1 if j%2 else 1)*u(.47,1.611)
                span=u(46.,107.)*(1.-.43*q)
                ups=u(-.04,.87)+.113
                if style==1:ups-=.186
                st=path[f]
                hop=flat(angle,ups)*span
                hop[2]=min(hop[2],H-st[2]-87.)
                sideVec=flat(angle+pi/2.)
                bend=u(-.16,.16)
                lift=u(-16.,13.)
                limb=np.array([st+hop*b+sideVec*span*bend*sin(b*pi)+Z*(lift*sin(b*pi)+13.*b*b) for b in (0.,.21,.53,.78,1.)])
                if self.lod<2:
                    self.branch(limb,[2.91,2.33,1.67,1.09,.36],6 if not self.lod else 4,
                                style%2,97.,u(.0,1.),a*.29+.645*j)
                for k in range(4):
                    off=(-1)**k
                    length=u(27.,51.)
                    base=limb[1+k]
                    heading=unit(flat(angle+off*u(.22,1.31),u(-.57,1.42)))
                    tip=base+heading*length
                    mid=.5*(base+tip)+Z*u(-9.,3.)+sideVec*u(-5.,5.)
                    if not self.lod:
                        self.branch([base,mid,tip],[1.04,.654,.216],4,
                                    style%2,64.,u(.0,1.),a*.31+.27*j)
                    m=u(43.,77.)
                    lum=.5+.34*np.clip((tip[2]-211.)/335.,0.,1.)+.2*np.clip(np.linalg.norm(tip[:2])/212.,0.,1.)
                    if self.lod==2 and k%2:continue
                    if self.lod==3 and (k not in (1,3) or j%2):continue
                    anchor=tip if not self.lod else tip*.611+base*.389 if self.lod==1 else base
                    self.cluster(anchor,heading,m*[1.,1.07,1.43,1.97][self.lod],
                                 self.seed+375*i+29*j+k,lum,6)
    def fir(self):
        rng=random.Random(self.seed);u=rng.uniform
        def stem(z):return np.array([4.*sin(z*.012),3.*sin(z*.01),z])
        h=np.array([-12.,0.,5.,19.,52.,85.,118.,177.,236.,295.,354.,413.,472.,531.,590.,642.,675.])
        trunk=np.asarray([stem(x) for x in h])
        r=12.79*(1.-h/690.)**.764+.34+np.maximum(0.,19.-h)*.21
        self.root(6,trunk[1])
        self.branch(trunk,r,[24,14,7,5][self.lod],1,121.,.74,.23,1.)
        # Whorls climb the central leader. Each branch bends first under
        # its own weight, then turns up under this year's shoots.
        for i in range(13):
            z=139.+41.*i
            for j in range(7):
                az=2.39282*i+j*6.28/7.+u(-.17,.17)
                reach=176.*(1.-i*.072)*u(.81,1.21)
                start=stem(z+u(-13.,11.))
                drop=u(-49.,3.)*(reach/174.)+i*1.61
                curve=u(-.152,.152)
                perp=flat(az+pi/2.)
                side=flat(az)
                limb=np.array([start+side*reach*t+perp*(reach*curve*sin(pi*t))+Z*(drop*t+34.*t**3) for t in np.linspace(0,1,7)])
                if self.lod<2:self.branch(limb[::1+self.lod],np.linspace(3.06-i*.091,.22,7)[::1+self.lod],
                                          6 if not self.lod else 4,1,94.,u(0,1),az)
                for k in range(6):
                    d=(-1)**k
                    u0=u(17.,53.)*(1.-i*.036)
                    aim=unit(side*u(.2,1.)+perp*d+.1*Z)
                    end=limb[k+1]+u0*aim+u(-.41,.24)*Z*u0
                    if not self.lod:self.branch([limb[k+1],end],[1.01,.21],4,1,56.,.21,az)
                    length=u(51.,76.)*(1.-i*.038)
                    if (self.lod==1 and k%3==2) or (self.lod==2 and k not in (1,4)) or (self.lod>=3 and (k!=3 or j%2==1)):continue
                    base=end*.75+limb[k+1]*.25 if self.lod==0 else limb[k+1]
                    self.cluster(base,aim,length*[1.,1.42,1.691,1.88][self.lod],3647+i*161+j*17+k,
                                 .666+.0477*k+.022*i,4,True)
        self.cluster(stem(645.),Z,43.,8157,1.07,6,True)
    def shrub(self):
        rng=random.Random(self.seed);u=rng.uniform
        grass=self.species==6
        h=self.height
        count=12 if grass else 19
        for i in range(count):
            a=i*2.39996
            base=flat(a)*u(3.,18.)-Z*3.1
            degree=(i/count)**.535
            end=base+flat(a)*(.56*h*degree)+Z*(1.-degree*.7)*h*.7
            mid=.6*base+.4*end+Z*h*.113
            if not grass and self.lod<2 or i==0:
                self.branch([base,mid,end],[2.03,.93,.13] if not grass else [.27,.21,.079],
                            4,self.species%2,88.,u(0,1),a)
            if self.lod==2 and i%2 or self.lod==3 and i%4:continue
            if grass:
                for j in range([4,2,1,1][self.lod]):
                    lean=flat(a+u(-.27,.27),u(.29,2.41))
                    self.spray(base,lean,perpendicular(lean),u(23.,49.),u(2.48,4.18)*(self.lod+1)**.64,
                               rng.randrange(9,12),u(.57,.94),u(0.,6.28),u(.35,.95))
            else:
                self.cluster(end,unit(end-base),h*[.357,.381,.464,.631][self.lod],9940+i,
                             .916-.174*degree,5,False,True)

    def save(self,kind):
        if self.species<3:self.shade_tree()
        elif self.species==3:self.fir()
        else:self.shrub()
        p,q,uv,norm,attrs,ids=[np.concatenate(x,axis=0)for x in zip(*self.groups)]
        a=np.cross(p[q[:,1]]-p[q[:,0]],p[q[:,3]]-p[q[:,0]])
        ok=np.linalg.norm(a,axis=1)>.0005
        assert ok.mean()>.998 and np.isfinite(attrs).all() and np.isfinite(norm).all(),kind
        assert np.min(np.linalg.norm(norm,axis=1))>.98 and np.isfinite(uv).all()
        np.savez(CACHE/('SM_Park_Grove'+kind+'_L'+str(self.lod)+'.npz'),p=p,q=q[ok],ids=ids[ok],
                 source_uv=uv,source_normals=norm,a=attrs,sm=np.ones(ok.sum(),'u1'),slots=np.array(['Bark','Sprays']))
        return [int(ok.sum()*2),p[:,:3].min(axis=0).round().tolist(),p[:,:3].max(axis=0).round().tolist()]

if __name__=='__main__':
    for kind in (sys.argv[1:] or PROFILES):
        stats=[Builder(kind,k).save(kind)for k in range(4)]
        print(kind,[r[0] for r in stats],stats[0][1:],flush=True)
