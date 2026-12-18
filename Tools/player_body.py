"""Fit the supplied site's worker mesh to the linked player rig without changing NPCs."""
import numpy as np
from scipy.spatial.transform import Rotation
import crew_skin as skin
from crew_skin import (Zhip,Zknee,Zank,Zshoulder,Zelbow,Zwrist,Arm,Leg,side,avatar,fade,
                       begin_rig,link,local,web,B,Y,bulb,stack,discs,collect,tint)
from player_source import Rig

def joint(key):
    if key=='Hips':return 'belt'
    if key.startswith('Head'):return 'head'
    if key.startswith(('Spine','Neck')):return 'vest'
    for who,suffix in [('Right','R'),('Left','L')]:
        if not key.startswith(who):continue
        part=key[len(who):]
        if part=='Shoulder':return 'vest'
        if part.startswith('Hand') and len(part)>4:
            return part[4:-1].replace('Pinky','Little')+str(min(3,int(part[-1])))+suffix
        return {'Arm':'arm','ForeArm':'sleeve','Hand':'glove','UpLeg':'thigh',
                'Leg':'shin','Foot':'boot','ToeBase':'boot','Toe_End':'boot'}[part]+suffix
    return 'root'

def elbow_bind():
    # Keep the wide arm span in the original skinned reference pose. This
    # avoids baking collapsed shoulder caps into the mesh at the armpit.
    target=avatar()
    align={}
    for s in (-1,1):
        suffix=side(s)
        shoulder=np.array(target['arm'+suffix])
        rotate=Rotation.from_euler('X',s*90,degrees=True).as_matrix()
        for k,p in target.items():
            if k.endswith(suffix) and not k.startswith(('thigh','shin','boot','shade')):
                target[k]=shoulder+rotate@(np.array(p)-shoulder)
                align[k]=rotate.T
    return target,align

def leg_fit(p,source):
    out=p.copy()
    for s,prefix in [(-1,'Left'),(1,'Right')]:
        mask=p[:,1]*s>=0
        a,b,c=[source[prefix+k] for k in ('Foot','Leg','UpLeg')]
        v=p[mask]
        z=v[:,2]
        heights=[-.164,a[2],b[2],c[2],105.]
        scale=np.interp(z,heights,[.886,.888,.967,1.,1.])
        x=np.interp(z,heights,[a[0],a[0],b[0],c[0],0.])
        y=np.interp(z,heights,[a[1],a[1],b[1],c[1],s*Leg])
        leg=1.-fade(z,70.,93.)
        xoffset=(v[:,0]-x)*scale
        yoffset=(v[:,1]-y)*scale+s*Leg
        out[mask,0]=v[:,0]+leg*(xoffset-v[:,0])
        out[mask,1]=v[:,1]+leg*(yoffset-v[:,1])
        out[mask,2]=np.interp(z,heights,[0.,Zank,Zknee,Zhip-3.,105.])
    return out

def arm_fit(p,source):
    out=p.copy()
    for s,prefix in [(-1,'Left'),(1,'Right')]:
        mask=p[:,1]*s>10
        arm,elbow,hand=[source[prefix+k] for k in ('Arm','ForeArm','Hand')]
        y=p[mask,1]*s
        xs=[10.,s*arm[1],s*elbow[1],s*hand[1],s*hand[1]+22.]
        length=Arm+Zshoulder-Zwrist
        out[mask,1]=s*np.interp(y,xs,[10.,Arm,Arm+Zshoulder-Zelbow,length,length+22])
        out[mask,0]-=np.interp(y,xs,[0.,arm[0],elbow[0],hand[0],hand[0]])
        out[mask,2]+=np.interp(y,xs,[0.,Zshoulder-arm[2],Zshoulder-elbow[2],Zshoulder-hand[2],Zshoulder-hand[2]])
    return out

def worker_body():
    model=Rig('ch17')
    original={k:v[0] for k,v in model.joints().items()}
    target,correction=elbow_bind()
    begin_rig(target)
    discs()
    equipment()
    extras=collect()
    names=extras['bones'].tolist()
    world=extras['rest']
    order=[names.index(joint(k)) for k in model.names]
    parts=[]
    # Group all opaque surfaces into one draw. The material identifies
    # canvas, canvas tape, rubber, leather and shell by the first packed UV.
    for label,p,n,f,uv,j,w in model.meshes():
        slot=1 if label in ('Eyelashes','Hair') else 0
        group={'Body':0,'Boots':1,'Helmet':2,'Vest':3,'Shirt':4,'Pants':5}.get(label,0)
        attrs=np.zeros((len(p),6),'f')
        attrs[:,0]=group
        attrs[:,2:5]=p*.01
        ws=np.zeros((len(p),len(names)),'f')
        for k in range(4):
            ws[np.arange(len(p)),np.take(order,j[:,k])]+=w[:,k]
        if label in ('Hair','Eyelashes','Helmet'):
            ws[:]=0
            ws[:,names.index('head')]=1.
        if label in ('Boots','Pants'):
            p=leg_fit(p,original)
            if label=='Boots':
                # The sole must follow the foot rigidly even at toe off.
                for sign in (-1,1):
                    idx=(p[:,1]*sign>0)
                    ws[idx]=0.
                    ws[idx,names.index('boot'+side(sign))]=1.
        if label in ('Shirt','Vest'):
            # No collar or jacket geometry can be attached to the hidden head in 1P.
            ws[:,names.index('vest')]+=ws[:,names.index('head')]
            ws[:,names.index('head')]=0
            if label=='Shirt':
                p=arm_fit(p,original)
                sidewall=fade(abs(p[:,1]),10.,16.)*(1.-fade(abs(p[:,1]),19.,26.))
                p[:,0]-=np.sign(p[:,0])*sidewall*.65
            else:
                shoulder=fade(p[:,2],114.,131.)
                p+=(arm_fit(p,original)-p)*shoulder[:,None]
                ease=fade(abs(p[:,1]),11.,17.)*shoulder
                p[:,0]+=np.clip(p[:,0]/4.,-1,1)*ease*.61
                p[:,2]+=.33*fade(p[:,2],138.,146.)
                chest=fade(p[:,2],95.,116.)
                sleeve=ws[:,names.index('armL')]+ws[:,names.index('armR')]
                ws[:,names.index('belt')]=1.-chest
                for limb in ('thighL','thighR'):ws[:,names.index(limb)]=0.
                ws[:,names.index('vest')]=chest-sleeve
        if label=='Body':
            hand=np.abs(p[:,1])>45.
            face=~hand
            attrs[hand,0]=6.
            attrs[hand,1]=np.abs(p[hand,1])*.01
            # Align each phalanx with the user's grip rig, retaining the
            # source knuckle weights. Keep the cuff continuous at the wrist.
            moved=arm_fit(p,original)
            for sign,who in ((-1,'Left'),(1,'Right')):
                keep=hand & (p[:,1]*sign>0)
                glove=who+'Hand'
                a=p[keep]
                bias=np.zeros_like(a)
                for bone,loc in original.items():
                    if not bone.startswith(glove) or bone==glove or bone.endswith('4'):continue
                    key=joint(bone)
                    index=names.index(key)
                    end=original[bone[:-1]+str(int(bone[-1])+1)]
                    axis=(end-loc)/np.linalg.norm(end-loc)
                    goal=np.array([0.,sign,0.])
                    rv=np.cross(axis,goal)
                    angle=np.arccos(np.clip(axis@goal,-1.,1.))
                    turn=Rotation.from_rotvec(rv*angle/max(np.linalg.norm(rv),.00001))
                    digit=turn.apply(a-loc)
                    if not bone.endswith('3'):
                        size=np.linalg.norm(target[key[:-2]+str(int(bone[-1])+1)+key[-1]]-target[key])
                        digit[:,1]*=np.clip(size/np.linalg.norm(end-loc),.74,1.15)
                    bias+=ws[keep,index,None]*(target[key]+digit-moved[keep])
                moved[keep]+=bias
                attrs[keep,5]=np.clip((Zshoulder-moved[keep,2]+2.)*.27,0,1)
            p=moved
            ws[face]=0.
            head=fade(p[face,2],150.1,155.8)
            ws[face,names.index('vest')]=1.-head
            ws[face,names.index('head')]=head
        q=f[:,[2,1,0,0]]
        parts.append(dict(p=p,q=q,a=attrs,weights=ws,ids=np.full(len(q),slot),
                     sm=np.ones(len(q),bool),source_uv=uv,source_normals=n))
    # Extra materials reuse the contact shadow, dark soles and clear lens shaders.
    uv=extras['uv'].copy()
    idx=extras['ids']
    mask=np.zeros(len(uv),bool)
    mask[extras['q'][idx==0].ravel()]=True
    uv[mask]=extras['p'][mask][:,[0,2]]*.022
    extras.update(source_uv=uv,source_normals=np.zeros_like(extras['p']),
                  ids=np.take([3,3,2,4],idx))
    parts.append(extras)
    offset=0
    for item in parts:
        item['q']+=offset
        offset+=len(item['p'])
    body={k:np.concatenate([part[k] for part in parts]).astype('i' if k in ('ids','q') else bool if k=='sm' else 'f')
          for k in parts[0]}
    body.update(rest=world,bones=extras['bones'],alignment=np.array([correction.get(k,np.eye(3)) for k in names]),
                slots=np.array(['OperatorFabric','OperatorHair','SFShadow','SFCloth','SFLens']))
    assert np.isfinite(body['p']).all() and np.allclose(body['weights'].sum(axis=1),1.,atol=.0001)
    return body

def equipment():
    # Thin wraparound safety glasses, helmet adapters and compact ear cups.
    for s in (-1,1):
        with link('head'):
            web('protector',[[13.89,.2*s,165.64],[13.32,3.1*s,166.05],[12.68,5.4*s,166.00],
                 [10.48,7.67*s,165.51],[6.7,8.13*s,165.23],[2.77,8.64*s,164.94],[.25,9.15*s,163.19]],.25,7)
            web('gasket',[[14.35,.43*s,164.46],[14.01,1.49*s,163.41],[13.49,2.73*s,162.94],
                 [12.62,5.18*s,162.82],[10.35,7.67*s,163.42],[10.48,7.67*s,165.51]],.081,5)
            web('protector',[[14.19,.76*s,164.21],[14.42,.025*s,164.96]],.2,7)
            with local([-.89,9.25*s,161.73],-14,1):
                bulb('rubberized',[0,0,0],[3.39,1.43,4.53],18,10)
                bulb('protector',[0.,s*1.09,.1],[3.22,1.37,4.14],18,10)
                bulb(tint('safety',.9),[.1,1.87*s,.08],[2.73,1.17,3.47],18,10)
                bulb('midnight',[.14,2.37*s,.02],[2.46,1.05,3.06],18,10)
                Y('rubberized',0,s*3.366,.09,.36,1.28,15)
                Y('slate',0,s*3.547,.09,.14,.815,13)
                for j in (-1,1):
                    web('protector',[[j*2.81,1.91*s,.61],[j*2.91,1.93*s,2.13],
                         [j*1.68,1.38*s,5.15],[.36*j,1.36*s,6.4]],.302,7)
            with local([-.81,s*9.85,168.09],3.,1):
                B('protector',0,0,0.,3.16,1.78,2.3,.251)
                B('stitch',-.14,s*.93,.1,1.98,.23,.372,.082)
        with link('head',3):
            grid=[]
            for z in np.linspace(0.,1.,6):
                a=np.linspace(0.,1.,17)
                yy=(.39+a*7.31)*s
                xx=14.44-.61*z-4.03*a**2.45+.49*a*z
                zz=162.82+3.08*z+1.75*np.maximum(0.,1.-3.5*a)*(1.-z)+.56*a**3
                grid.append(np.stack([xx,yy,zz],1)[::s])
            skin.skin('lens',grid,True)
        # Ribbing and a contrasting size mark at the wrist, below the shirt cuff.
        with link('sleeve'+side(s)):
            with local([-.42,s*76.82,142.97],-90*s,0):
                stack('dipped',[(-7.4,3.1,2.94),(-5.48,3.27,3.08),(-4.85,3.59,3.18),
                      (-3.56,3.74,3.22),(-1.97,3.72,3.17),(1.11,3.58,2.98),
                      (2.61,3.56,2.89),(2.83,3.44,2.78)],20,.94,.061,s*.8,False)
                for z in np.linspace(-3.97,1.96,12):
                    r=3.72-z*.036
                    stack('safety' if z>1.7 else tint('dipped',1.42),[(z,r,r-.57),(z+.148,r,r-.574)],20,.94,cap=False)
                stack('denim',[(-6.77,4.04,4.01),(-6.37,4.29,4.21),(-4.86,4.23,4.18),(-4.56,3.78,3.66)],26,.95,cap=False)
                stack('stitch',[(-5.26,4.27,4.22),(-5.17,4.26,4.21)],26,.95,cap=False)
    # Fit both the coat and the vest. The inner end of the clip overlaps the
    # waistband even when a forward bend pulls the shirt above the holster.
    with link('belt'):
        with local([-8.41,-13.31,96.34],-131.):
            B('midnight',-4.59,0,1.46,5.16,5.77,6.15,.416)
            B('protector',-2.67,0,1.34,1.04,6.63,9.28,.273)
            B('protector',0,0,0,5.01,7.4,13.1,.708)
            B('rubberized',1.8,0,-2.31,2.81,8.15,9.27,.491)
            B('hem',3.21,0,-.35,.41,8.3,3.57,.146)
            B('stitch',3.48,0,-.47,.21,4.39,.46,.074)
            for k in range(4):B('protector',2.52,0,5.26-k*.77,.412,5.39,.319,.095)
            skin.Z('protector',-.11,1.7,7.2,2.36,.78,12)
            skin.Z('gasket',-.49,-2.49,7.82,3.61,.72,10)
            skin.Z('rubberized',-.49,-2.49,12.43,7.06,.389,8)
            B('safety',.95,3.61,3.96,2.11,.56,1.81,.162)
