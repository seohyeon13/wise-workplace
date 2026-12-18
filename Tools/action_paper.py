"""One source of truth for ink, tip, clip holder and field of view.
Distances in cm and timestamps in seconds. +Y is down the sheet, +X right.
"""
from film_pose import V, T, bell, mix, rz, ease, steer, writing_frame, frames, serialize
import math
import numpy as np

# A quick monogram in the hand-over box, then a separate underline.
SAMPLES=(
    (1.51, [(-3.68,.17),(-3.19,-.27),(-2.54,-.56),(-2.23,-.32),
            (-2.44,.22),(-2.94,.47),(-3.15,.27),(-2.33,.06),
            (-1.07,-.39),(-1.52,.33),(-1.22,.42),(-.47,-.29),
            (-.53,.28),(.37,-.18),(.19,.37),(1.01,.05),
            (2.17,-.36),(3.45,-.48)],.062),
    (2.91,[(-2.86,.72),(-1.28,.59),(.33,.47),(2.37,.37),(4.02,.3)],.073)
)
def ink():
    for start,pts,step in SAMPLES:
        for j,(first,end) in enumerate(zip(pts,pts[1:])):
            t=start+step*j
            yield t,t+step,first,end

def point(width):
    # First pick up the pen at its weighted socket, then reach the paper.
    first=SAMPLES[0][1][0]
    x=frames(first[0]);y=frames(first[1])
    old=0.
    for t,end,a,b in ink():
        if old and t>old+.02:
            x=mix(x,a[0],ease(old+.055,t-.038))
            y=mix(y,a[1],ease(old+.055,t-.038))
        x+=(b[0]-a[0])*ease(t,end)
        y+=(b[1]-a[1])*ease(t,end)
        old=end
    seat=V(width*.5+4.67,width*.423,2.44)
    onpaper=bell(1.318,1.51,2.568,2.681)+bell(2.79,2.91,3.202,3.351)
    nib=V(3.+x,width*.539+y,1.47+1.32*(1.-onpaper))
    take=bell(.809,1.329,3.386,4.091)
    pen=mix(seat,nib,take)
    pen[:,2]+=3.96*np.sin(math.pi*take)+1.44*bell(.72,.88,4.01,4.19)*(1.-take)
    yaw=-8.1+take*(3.42*np.sin(x*.78)+2.9*y)
    return pen,yaw,onpaper

def target(x,y,h,width):
    pen,yaw,contact=point(width)
    # Player forward is -Y and right is X. Preserve the navigation mark
    # used by earlier saves at X+3, Y+.32W, Z+1.58.
    local=V(x+.32*width-pen[:,1],y+pen[:,0]-3.,h+pen[:,2]-1.58)
    return local,yaw,contact

def annotate(q,token,bit,x,y,z,w):
    from field_items import local,B,Z,world,family
    op=q.items[token]
    assert op['yaw']==-90
    op['pageWidth']=w
    op['keep']=True
    op['operates']=8192
    op['switchAt']=3.22/5.
    def view(a,b,f):
        return dict(fromPt=np.add([x,y,z],a).tolist(),to=np.add([x,y,z],b).tolist(),fov=f)
    q.stage(token,5.,
            (0.,'점검 항목과 설비 번호를 대조합니다.',op['view']),
            (.62,'기록지 옆에서 펜을 집습니다.',view([18,31,47],[9,8,4],54.)),
            (1.28,'인계란에 현장 확인 서명을 남깁니다.',view([-.5,32,32],[3,14,4.9],39.)),
            (3.65,'기록을 확인하고 펜을 제자리에 놓습니다.',view([-2,19,59],[1,2,1.5],61.)))
    origin=(x+w*.5+4.67,y+w*.423,z)
    with q.base('socket '+str(bit)):
        with local(origin):
            Z('wire',0.,0.,.33,.64,2.75,22)
            Z('foundry',0.,0.,1.26,1.27,2.61,20,r2=1.86)
            Z('zinc',0.,0.,2.12,.72,1.49,18)
            Z('rubber',0.,0.,2.51,.11,.76,16)
    nib=(origin[0],origin[1],z+2.44)
    op['mesh']=len(world.d['meshes'])
    with q.base('writing pen '+str(bit),at=nib):
        with local(nib):
            Z('nickel',0.,0.,.86,1.72,.085,12,r2=.55)
            Z('ocean',0.,0.,7.51,11.62,.595,12)
            Z('rubber',0.,0.,3.56,3.85,.63,12)
            for depth in (2.26,3.04,3.86,4.64,5.4):Z('darkSteel',0.,0.,depth,.16,.65,12)
            Z('lemon',0.,0.,11.89,1.92,.627,12)
            Z('nickel',0.,0.,13.87,1.85,.695,11)
            B('chrome',0.,.68,11.59,.48,.236,4.73,.08)
    # Only completed checks are ticked. In S11 the signature precedes the
    # rest of the handling stage, and must persist independently of bit 2.
    credit={23:(1,2,2,16384,8192),11:(8192,)*5,19:(8192,1,1,2,8192)}
    if q.n==23:q.items[token-1]['operates']=16384
    for row,need in enumerate(credit[q.n]):
        with q.base('completed row '+str(row),state=family(q.n,need)):
            for u0,v0,u1,v1 in [(189,9,193,14),(193,14,201,5)]:
                dx=(u1-u0)*w/262.
                dy=(v1-v0)*w*1.42/376.
                p=(x-w*.017+(u0/262.-.5)*w,y+((167+21*row+v0)/376.-.5)*w*1.42,z+1.443)
                with local(p,math.degrees(math.atan2(dy,dx))):
                    length=math.hypot(dx,dy)
                    B('ocean',length*.5,0.,0.,length+.039,.17,.063)
    for i,(t,end,a,b) in enumerate(ink()):
        name='signature %d.%02d'%(bit,i)
        base=(x+3.+a[0],y+w*.539+a[1],z+1.443)
        dx=b[0]-a[0];dy=b[1]-a[1]
        angle=math.degrees(math.atan2(dy,dx))
        span=math.hypot(dx,dy)
        with q.base(name,at=base,state=family(q.n,8192)):
            with local(base,angle):
                B('foundry',span*.5,0.,0.,span+.061,.131,.056)
        # A uniformly scaled stroke grows along its own tangent around the
        # first point. The normal baked placement persists across save/load.
        q.drive(token,q.code+' : '+name,serialize(frames(base),rz(0.),np.maximum(.001,ease(t,end))),t)
