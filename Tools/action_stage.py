"""Shared actor-space blocking for the interventions with several contacts.
Each deal uses absolute site coordinates. Bake after solving the two hand rigs.
The pawn is anchored once at the actual workface, even for a tracking shot."""
from film_pose import *
from contextlib import contextmanager
from field_tasks import family,world,local,show

def xy(p):
    a=np.array(p,dtype=float)
    return a if a.ndim==1 else a[-1]
def cam(eye,to,fov=57.):
    return dict(fromPt=show(eye),to=show(to),fov=float(fov))
def relative(base):
    return lambda eye,to,fov=57.:cam(np.array(base)+eye,np.array(base)+to,fov)
def pull(q,token):
    return q.items[token]['bit']
def actor(op,**opts):
    return Human('Operator',op['stand'],op['yaw'],**opts)
def grasp(w,side,point,strength,pose='driver',**kw):
    target=frames(point)
    contact=frames(strength)
    actual=w.hand(side,target,contact,pose,**kw)
    ix=(contact>.9999)
    if np.any(ix):
        err=norm(target-actual)*ix
        w.contacts=getattr(w,'contacts',[])+[(side,round(float(T[err.argmax()]),3),round(float(err.max()),4),int(ix.sum()))]
    return actual
def held(p,rotation=0.):
    return serialize(p,ang(rotation) if np.ndim(rotation)<2 else rotation,1.)
def deliver(q,k,w,held_track=None,partner=None,limit=1.24):
    op=q.items[k]
    if partner is not None:
        q.advisor(k,partner.finish())
    w.finish()
    data=[]
    for person in (w,partner):
        if person:
            data.extend((person.role,*a) for a in getattr(person,'contacts',[]))
    if not data:raise AssertionError((q.n,k,'Missing hand contact'))
    error=max(a[-2] for a in data)
    assert error<=limit,(q.n,k,'grip slip',data)
    op['contacts']=data
    op['staged']=True
    # PoseOperator roots the operator at 'stand', the other actor at site origin.
    keys,pose=w.transform((0.,0.,0.),ang(),-np.asarray(op['stand'])).export()
    count=1+round(op['seconds']*FPS)
    assert (op['mesh']<0)==(held_track is None) or op.get('transfer',1.)==0.
    q.fitted[k]=(keys,pose[:count],held_track[:count] if held_track is not None else None,error)

@contextmanager
def rig(q,k,name,p,rot=None,*,start=0.,end=99.,state=None,keep=True,pivot=None):
    """A moving part is authored once at rest, then driven about its own pivot.
    It may stay in the finished site, or be temporary, or be present beforehand.
    Surface state and transient tracks always own the same mesh index."""
    loc=frames(p)
    base=loc[-1] if pivot is None else np.array(pivot)
    mask=state if state is not None else family(q.n,pull(q,k)) if keep else family(q.n,256,256)
    orient=ang() if rot is None else rot
    with q.base(name,base,mask):
        with local(base):yield
    q.drive(k,q.code+' : '+name,held(loc,orient),start,end)

def dormant(q,k,name):
    q.drive(k,name,held(V()),0.,0.)
def joins(q,k,name,p,rot=None,start=0.,end=99.):
    q.drive(k,name,held(p,ang() if rot is None else rot),start,end)

def move_existing(q,k,name,shift=None,turn=None,pivot=None,start=0.,end=99.):
    part=next(x for x in world.d['meshes'] if x['key']==name)
    base=frames(part['at'])
    r=ang() if turn is None else turn
    if pivot is not None:base=rotate_about(base,pivot,r)
    if shift is not None:base=base+frames(shift)
    joins(q,k,name,base,r,start,end)
