"""Worn epoxy, vehicle tracks and yellow/white markings for the new bay."""
import math
import numpy as np
from dock_parts import *
from bake_cast import geom,query,cv2
from dock_hall import LIGHTS
import dock_motion as M
from crew_skin import begin_rig,link,collect


def slab(rev):
    begin_rig({'root':np.zeros(3)})
    with link('root',0):
        B('dock',0.,10.,-5.,2400.,1500.,10.,0.,220.)
    with link('root',1):
        def line(x,y,w,d,z=.176):B('marker',x,y,z,w,d,.062)
        for y in (-481.,-120.):
            if y<-310.:line(0.,y,2190.,7.)
            else:
                for x,lenX in [(-923.,349.),(59.,738.),(978.,237.)]:
                    line(x,y,lenX,6.8)
        for s in (-1,1):
            line(1092.*s,-252.,7.,464.)
        for x in (M.PICK,M.DROP):
            for s in (-1,1):
                line(x+s*194.,69.,6.82,382.)
                line(x+s*133.,197.,112.,6.)
            line(x,409.,368.,6.)
        for x,w in ((-742.,663.),(0.,392.),(817.,561.)):
            line(x,482.,w,7.)
        line(0.,546.,2280.,7.7)
        line(-529.,705.,1192.,7.7)
        line(812.,705.,613.,7.7)
        for x in (78.,521.):line(x,732.,6.28,56.)
        for x in (-947.,0.,929.):
            for i in range(7):
                with local([x+(i-3)*35.8,436.,0.],-35.):
                    line(0.,0.,13.,77.)
        for i in range(17):
            x=(i-8)*110.
            line(x,-298.,56.,3.1)
    with link('root',2):
        # Each arrow is a small set of separate top-facing triangles.
        def arrow(x,y,yaw=0.,size=1.):
            with local([x,y,.254],yaw):
                def surf(q):
                    face('light',[(a*size,b*size,.0) for a,b in q])
                surf([(-57,-5),(10,-5),(10,5),(-57,5)])
                surf([(9,-21),(31,-10.5),(53,0),(9,0)])
                surf([(9,0),(53,0),(31,10.5),(9,21)])
        for x in (-154.,140.):
            arrow(x,-392.,180.,.88)
            arrow(x,-213.,0.,.88)
        for x in (M.PICK,M.DROP):
            arrow(x,79.,90.,.83)
            for s in (-1,1):
                B('light',x+70.*s,156.,.245,3.51,54.,.07)
                B('light',x+56.*s,181.,.245,32.,3.87,.07)
                B('light',x+70.*s,378.,.245,3.51,32.,.07)
                B('light',x+56.*s,392.,.245,32.,3.87,.07)
        for x in (-926.,-398.,82.,627.,987.):
            arrow(x,626.,180. if x<250. else 0.,.69)
        arrow(300.,696.,-90.,.78)
    data=collect(False)
    data['slots']=np.array(['DockGround','DockAmber','DockWhite'])
    data.pop('uv')
    name='SM_StationDockSlab'+rev
    np.savez(cache/(name+'_ue.npz'),**data)
    return dict(mesh=name,slots=data['slots'].tolist(),origin=M.BASE.tolist())


def bake(rev,mesh):
    # Ambient occlusion belongs only to stationary geometry. Wheel impressions
    # are integrated along the path of each contact patch on the front/rear axle.
    d=np.load(cache/(mesh+'_ue.npz'))
    q=d['q'][d['ids']==0]
    q=q[d['p'][q][:,:,2].min(1)<510.]
    triangles=d['p'][np.vstack((q[:,[0,1,2]],q[:,[0,2,3]]))]
    scene=geom(triangles)
    w,h=1536,960
    x,y=np.meshgrid((np.arange(w,dtype='f')+.5)*(2400./w)-1200.,(np.arange(h,dtype='f')+.5)*(1500./h)-740.)
    occ=x*0.
    lamp=occ.copy()
    contact=occ.copy()
    for k in range(14):
        d=np.array([math.cos(k*2.4),math.sin(k*2.4),.174+(k%7)*.16],'f')
        for j in range(0,h,192):
            m=slice(j,j+192)
            pts=np.stack((x[m],y[m],x[m]*0.+.3),-1).reshape(-1,3)
            ret=query(scene,pts,np.broadcast_to(d,pts.shape))
            occ[m]+=np.where(ret['primID']<0,0.,np.exp(-ret['tfar'].clip(0,1000)/49.)).reshape(-1,w)/14.
    for loc in LIGHTS:
        m=((x-loc[0])**2+(y-loc[1])**2)<700.**2
        pts=np.stack((x[m],y[m],x[m]*0.+.4),1)
        ray=np.array(loc,'f')-pts
        ans=query(scene,pts,ray)
        wgt=np.maximum(0.,1.-(np.linalg.norm(ray,axis=1)/862.)**4)**2
        lamp[m]+=wgt
        contact[m]+=wgt*((ans['primID']>=0)&(ans['tfar']<1.))
    def blur(a,b):return cv2.GaussianBlur(a,(0,0),b)
    shade=contact/np.maximum(lamp,.0001)
    border=np.minimum(1190.-np.abs(x),y+736.).clip(0.)
    fade=np.minimum(1.,np.maximum(0.,(np.abs(x-300.)-185.)/34.))
    border=np.minimum(border,np.maximum(0.,750.-y)+240.*(1.-fade))
    seams=np.minimum(np.abs((x+6.)%400.-200.),np.abs((y-2710.)%500.-250.))
    ao=(1.-.77*blur(occ,1.1))*(1.-.38*blur(shade,2.)-.31*blur(shade,7.))
    ao*=(1.-.52*np.exp(-border/35.))*(1.-.36*np.exp(-seams/1.1))
    rng=np.random.default_rng(507)
    def noise(n):
        return cv2.resize(rng.standard_normal((int(n*.625),n)).astype('f'),(w,h),interpolation=cv2.INTER_CUBIC)
    wear=.325+noise(30)*.066+noise(145)*.069+noise(540)*.06+noise(1270)*.061
    v=M.route()
    tyre=np.zeros_like(occ)
    for wheel in v.tires.values():
        pts=(v.pos+mult(v.rot,wheel.center))[:1441,:2]
        for k in range(9):
            trail=np.zeros_like(occ)
            q=(pts+[1200.,740.]+rng.normal(0,6,(1,2)))*(w/2400.)
            cv2.polylines(trail,[q.round().astype('i')],False,.107,int(rng.integers(4,12)))
            tyre+=trail
    tyre=blur(tyre,1.27)*(.92+noise(190)*.16)
    dust=tyre*(.248+.046*noise(360))
    scuff=tyre*(.14+.054*noise(90))
    scratch=np.zeros_like(tyre)
    for i in range(85):
        a,b=rng.integers(133,1400),rng.integers(190,764)
        cv2.ellipse(scratch,(a,b),(int(rng.integers(9,63)),int(rng.integers(17,73))),
                    int(rng.integers(-38,80)),0,int(rng.integers(44,90)),float(rng.uniform(.2,.55)),1)
    fields={'T_DockSlab':(.49+noise(23)*.116+noise(132)*.071,wear+.119*tyre,ao),
            'T_DockTracks':(scratch,dust,scuff)}
    for tag,arrays in fields.items():
        path=art/'Crew'/(tag+rev+'.png')
        assert cv2.imwrite(str(path),(255.*np.dstack(arrays).clip(0.,1.)).astype(np.uint8))
        print(path.name,float(np.mean(arrays[2])),flush=True)
