"""Moving control components and padlock subassemblies on the production floor."""
import numpy as np
from scipy.spatial.transform import Rotation
from field_tasks import *
from film_pose import ang,ease,apply,serialize,T,V

def original_dial():
    # All vertices are in the CP-02 local coordinates of lesson_model.py.
    # Only the knob turns about its own axis. Keep the lamp lens stationary.
    origin=np.array([-584.24,-290.,128.])
    pivot=origin+[0.,0.,-.28]
    with np.load(ROOT/'SourceArt/Press/Lesson/Rotary.npz') as model:
        points=model['p']+pivot.astype('<f4')
        quads,color,sm=model['q'],model['a'],model['sm']
    curve=motor(1,[7,0,90.,0.,1.,0.,0.],brake=1,seconds=.64)
    with surface('S01 · CP02 rotary grip',2910,True,family(1,256),motion=curve,pivot=pivot):
        for smooth in [False,True]:
            faces=quads[sm==smooth]
            if len(faces):
                used,ids=np.unique(faces,return_inverse=True)
                g.parts.append((points[used],ids.reshape(-1,4),color[used],None,smooth))
    with local(origin,0.):
        for state in (0,1):
            with surface('S01 · control lens '+str(state),2910,True,
                         family(1,256+state,1-state)):
                hue='dark' if state else 'greenGlow'
                X(hue,1.34,-8.35,13.98,.82,1.567,28)
                X(hue,1.84,-8.35,13.98,.32,1.4,28,r2=.71)
                if state:B('shadow',-5.42,-44.,.11,.124,14.194,4.421,.045)

def follow_latch(q,op,original):
    # Use the recorded right-hand track for the lock body. The independent
    # bow remains in the clasp while the palm presses the body up to it.
    key=op['token']
    n=len(original)
    cut=op['switchAt']
    length=(n-1)/30.
    detach=length*cut
    body=original.copy()
    factor=op.get('fitScale',1.)
    quat=Rotation.from_quat(body[:,3:7])
    if factor!=1.:
        # Match the inspection lock mounted on the original small CP-02 dial.
        base=np.asarray(mount('lock'))
        body[:,:3]+=quat.apply(base*(1.-factor))
        body[:,7:10]=factor
    hoop=body.copy()
    lead=op.get('leadIn',0.)
    lift=(1.-ease(lead+1.23,lead+1.61)[:n])*3.26*factor
    up=np.zeros((n,3))
    up[:,2]=lift
    hoop[:,:3]+=quat.apply(up)
    for label,tr,make in [('housing',body,lock_shell),('bow',hoop,lock_hoop)]:
        anchor=show(body[-1,:3])
        name='personal lock '+str(key)+' '+label
        # Transient fittings are visible only under the action controller.
        with q.base(name,anchor,family(q.n,256,256)):
            with local(anchor,0.):make()
        q.drive(key,q.code+' : '+name,tr,0.,detach)
    if q.n==1:
        # The small CP-02 shackle keeps the same dimensions, holes and
        # facing as the moving one. The legacy panel actor is only used
        # when the station is a background prop.
        with q.base('captive lock',anchor,family(1,256|op['bit'])):
            with local(anchor,op['orientation']):
                g.basis=g.basis*factor
                lock_shell()
                lock_hoop()
    elif q.n!=21:
        # A pre-tagged lock brings its notice along, attached to the same bow.
        # Keep the silhouette continuous when handing it back to the site.
        notice=hoop.copy()
        alpha=np.radians(9.2*np.sin(T[:n]*10.7)*(1.-ease(lead+.64,lead+1.54)[:n]))
        local_r=Rotation.from_euler('y',alpha[:,None])
        tether=np.array([0.,0.,11.])
        notice[:,:3]+=quat.apply(tether-local_r.apply(tether))
        notice[:,3:7]=(quat*local_r).as_quat()
        name='tied notice '+str(key)
        with q.base(name,anchor,family(q.n,256,256)):
            with local(anchor):lock_notice()
        q.drive(key,q.code+' : '+name,notice,0.,detach)
    op['transfer']=0.
    op['claspAt']=cut
    # Look across the clasp so neither shoulder conceals the hoop.
    focus=np.asarray(op['at'])+np.array([0.,0.,2.8*factor])
    heading=face_unit(op['yaw'])
    other=right(op['yaw'])
    depth,side,height=(29.,-23.,13.) if q.n==1 else (39.,-25.,17.)
    eye=focus-heading*depth+other*side+np.array([0.,0.,height])
    if lead:
        focus[2]-=2.43
        eye[2]-=2.43
    op.setdefault('cuts',[]).extend([dict(begin=lead+.83,caption='걸쇠에 잠금 고리를 맞춥니다.',
                 fromPt=show(eye),to=show(focus),fov=44.),
                dict(begin=lead+1.89,caption='잠금장치가 고정됐는지 확인합니다.')])
