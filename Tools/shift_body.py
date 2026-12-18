"""Dress each worker in the operator kit, preserving faces, proportions and tools.

Keep the calibrated glove surfaces and reader/tablet pivots in their measured
space. A T bind keeps a continuous skin across the neck, shoulders and elbows.
"""
import functools
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

import crew_skin as sk
from crew_skin import (hands, avatar, side, Arm, begin_rig, collect, link, local,
                       Z, B, web, skin, label_patch, fade)
from player_body import worker_body, elbow_bind
from player_model import hierarchy, fit_waist
from player_source import Rig

# Head source, shoulder/torso depth, trouser fullness, head width, face length.
# The choice of head is independent of the shirt, vest, trousers, boots and PPE.
cuts={
    'Press':   ('ch18', 1.028,1.033,1.04,1.035),
    'Runner':  ('ch17', .966,.953,.966,.947),
    'Quality': ('ch18', .958,.977,.95,.99),
    'Dispatch':('ch17', 1.095,1.045,1.035,1.03),
    'Packing': ('ch18', .953,.932,.955,.955),
    'Service': ('ch17', 1.063,1.013,1.018,.967),
    'Assembly':('ch18', 1.00,.958,1.033,.976),
    'Line':    ('ch18', 1.081,1.041,1.064,1.022),
    'First':   ('ch17', 1.017,1.024,.976,1.03),
}

@functools.lru_cache(None)
def base():
    body=worker_body()
    fit_waist(body)
    return body

def subset(item,faces):
    """Keep the indexed surface. Leave all skinning and hard edges intact."""
    ids,tri=np.unique(item['q'][faces].ravel(),return_inverse=True)
    b={k:item[k][ids].copy() for k in ('p','weights','source_uv','source_normals','a')}
    b.update(q=tri.reshape((-1,4)),sm=item['sm'][faces],ids=item['ids'][faces])
    return b

@functools.lru_cache(None)
def short_hair():
    """Remove complete beard cards below the cheek, never cut through a card."""
    body=base()
    ids=body['ids']==1
    f=body['q'][ids,:3]
    p=body['p']
    g=coo_matrix((np.ones(f.size),(f.ravel(),f[:,[1,2,0]].ravel())),shape=(len(p),)*2)
    count,groups=connected_components(g,directed=False)
    lo=np.full((count,3),np.inf)
    high=-lo.copy()
    np.minimum.at(lo,groups,p)
    np.maximum.at(high,groups,p)
    # The eyelashes and brow lie above 163 cm. Keep the nape and
    # sideburns under the ear defenders, letting the face wrap lie flat.
    lower=(high[:,2]<163.48)&(high[:,0]>2.69)
    keep=np.ones(len(body['q']),bool)
    keep[ids]=~lower[groups[f[:,0]]]
    return keep

@functools.lru_cache(None)
def alternative():
    # The second source is a single mesh. Identify its stitched shells from
    # the welded topology. Its original peaked cap and earpiece are replaced
    # by the same hardhat and hearing protection worn on the shop floor.
    src=Rig('ch18')
    (label,p,n,f,uv,_,_),=src.meshes()
    _,labels=np.unique(p.round(3),axis=0,return_inverse=True)
    labels=labels.ravel()
    tri=labels[f]
    g=coo_matrix((np.ones(tri.size),(tri.ravel(),tri[:,[1,2,0]].ravel())),shape=(labels.max()+1,)*2)
    count,groups=connected_components(g,directed=False)
    assert count==33 and label=='Ch18'
    shell=groups[labels]
    # Only face, eyes and cap liner. The old zipped jacket and trousers must
    # be excluded even where they would be hidden under the common vest.
    groups={7:0,21:0,22:0,4:7,5:7,6:7}
    use=np.isin(shell[f[:,0]],list(groups))
    key=np.full(len(p),-1)
    for i,k in groups.items():key[shell==i]=k
    assert np.all(key[f[use]]==key[f[use,0],None])
    assert np.count_nonzero(key==0)>5000
    xyz=p.copy()
    head=(key==0)|(key==7)
    xyz[head,0]-=.42
    xyz[head,2]-=.38
    # Extend the cut end of the neck under the lower collar. Lower vertices
    # follow the chest, so a head turn cannot open the join at the throat.
    blend=(1.-fade(xyz[head,2],149.,154.))
    xyz[head,2]-=2.85*blend
    names=base()['bones'].tolist()
    ws=np.zeros((len(p),len(names)),'f')
    amount=fade(xyz[head,2],149.4,155.65)
    ws[head,names.index('head')]=amount
    ws[head,names.index('vest')]=1-amount
    attrs=np.zeros((len(p),6),'f')
    attrs[:,0]=key
    attrs[:,2:5]=p*.01
    return subset(dict(p=xyz,q=f[:,[2,1,0,0]],weights=ws,source_uv=uv,
                source_normals=n,a=attrs,sm=np.ones(len(f),bool),ids=np.zeros(len(f),int)),use)

def patches(st,body):
    # Follow the actual back of the vest, instead of hovering a flat rectangle
    # a few centimetres behind it. Interpolate barycentrically in the YZ plane.
    from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator
    fabric=body['p'][body['a'][:,0]==3]
    mask=(fabric[:,0]<-4)&(np.abs(fabric[:,1])<13)&(fabric[:,2]>113)&(fabric[:,2]<146)
    cloth=fabric[mask]
    yz=cloth[:,1:3]
    left,h=18.8,9.45
    height=135.5
    y,z=np.meshgrid(np.linspace(.5*left,-.5*left,15),np.linspace(height-.5*h,height+.5*h,9))
    x=LinearNDInterpolator(yz,cloth[:,0])(y,z)
    missing=~np.isfinite(x)
    if missing.any():
        x[missing]=NearestNDInterpolator(yz,cloth[:,0])(y[missing],z[missing])
    # Keep stitching taut across small cloth wrinkles.
    from scipy.ndimage import minimum_filter,gaussian_filter
    x=gaussian_filter(minimum_filter(x,(2,2)),.66)-.39
    design=37 if st.id==8 else 8+st.id
    u,v=np.meshgrid((design%4+np.linspace(.984,.016,y.shape[1]))/4,
                   1.-(design//4+np.linspace(.98,.02,z.shape[0]))/4)
    with link('vest',1):skin('label',np.stack([x,y,z],-1),True,np.stack([u,v],-1))

def face_cover(st):
    # A pleated wrap for the handlers at selected stations. Keep the upper
    # binding below the lower rim of the protective glasses.
    with link('head'):
        edge='maskband' if st.id in (0,2,8) else 'maskedge'
        cloth='mask' if st.id in (0,2,8) else 'maskdark'
        beard=cuts[st.code][0]=='ch17'
        def strip(z,front,back,half):
            # A rounded section wraps the cheek before tapering at the ear.
            # Carry the lower binding under the jaw and leave room at the nose.
            theta=np.linspace(-np.pi*.5,np.pi*.5,37)
            arc=np.cos(theta)**.83
            y=np.sin(theta)
            protrusion=1.06 if beard else .09
            x=back+(front-back+protrusion)*arc
            return np.stack([x,y*(half+(.39 if beard else .04)),
                            z+(158.95-z)*.57*y*y],1)
        rows=[strip(*spec) for spec in [(151.3,10.13,2.25,6.8),(152.62,12.63,2.6,7.11),
              (154.67,13.98,3.,7.4),(156.31,14.56,3.35,7.66),(156.57,14.24,3.35,7.66),
              (156.9,14.73,3.43,7.71),(158.44,14.89,3.46,7.88),(158.7,14.52,3.5,7.88),
              (159.08,14.97,3.5,7.91),(160.67,15.02,3.45,7.97),(160.88,14.75,3.4,7.97),
              (161.18,15.07,3.31,8.01),(162.2,14.47,3.3,8.05),(162.66,14.35,3.3,8.08)]]
        skin(cloth,rows,True)
        for a in (rows[0],rows[-1]):web(edge,a,.163,6)
        for s in (-1,1):
            k=-1 if s>0 else 0
            web(edge,[r[k] for r in rows],.167,6)
            web(edge,[rows[0][k],[1.7,s*8.2,156.7],[-.4,s*8.8,161.73],
                      [1.65,s*9.,161.55],rows[-1][k]],.174,6)

def accessories(st,ready,body):
    # Preserve the glove coordinates and the exact tool attachment offsets.
    # Rotate them from the hands-down tool reference into the T bind.
    target=avatar()
    if st.code=='Service':target['tablet']=[0.,0.,0.]
    begin_rig(target)
    for s in (-1,1):
        with local([0,Arm*s,0]):hands.glove(s,st)
    if st.id in (1,3):
        with local([0,-Arm,91.23]):
            with link('sleeveL'):
                Z('gasket',0,0,0,5.15,5.999,14)
                B('protector',5.961,0.,0.,2.613,6.355,8.608,.711)
                B('glass',7.338,0.,.4,.247,5.31,6.129,.088)
                B('emerald',7.517,.16,-3.276,.159,1.733,.386)
            with link('sleeveL',1):label_patch(16 if st.id==1 else 4,[7.479,0.,.38],5.137,6.467)
    if st.id==5:
        with link('tablet'):
            B('protector',0,0,0,18.84,26.11,1.604,.664)
            B('rubberized',0,0,-1.004,12.56,23.033,.759,.354)
            B('abs',0,0,.774,17.601,25.142,.619,.281)
            for s in (-1,1):
                for j in (-1,1):B('gasket',s*8.11,j*11.855,.081,3.894,3.287,2.403,.788)
            Z('emerald' if ready else 'amber',0.,-11.835,1.129,.083,.252,7)
        with link('tablet',1):label_patch(18 if ready else 17,[0.,0.,1.107],22.436,15.317,axis=2)
    if st.id in (0,1,6,8):face_cover(st)
    patches(st,body)
    obj=collect(False)
    # Match the operator's blue-grey knit without moving the fingertip pads.
    dye=obj['a'][:,:3]
    knit=np.all(np.isclose(dye,sk.palette['gloveknit'][:3],atol=.0001),axis=1)
    dye[knit]=(.094,.143,.184)
    axes,correction=elbow_bind()
    for s in (-1,1):
        index=side(s)
        center=axes['arm'+index]
        ref=correction['arm'+index]
        mask=np.zeros(len(obj['p']),bool)
        for k in correction:
            if k.endswith(index):mask|=obj['weights'][:,obj['bones'].tolist().index(k)]>0
        obj['p'][mask]=(obj['p'][mask]-center)@ref+center
    uv=obj['uv'].copy()
    uv[:,1]=(1.-uv[:,1])*.4
    cloth=obj['q'][obj['ids']==0].ravel()
    uv[cloth]=obj['p'][cloth][:,[0,2]]*.022
    obj.update(source_uv=uv,source_normals=np.zeros_like(obj['p']))
    return obj

def make(st,ready=False):
    face_source,depth,fullness,width,jaw=cuts[st.code]
    original=face_source=='ch17'
    shared=base()
    ids=shared['ids']
    groups=shared['a'][shared['q'][:,0],0]
    # Five common garment layers plus the glasses, radio and ear defenders.
    keep=(ids>=2)|((ids==0)&np.isin(groups,[1,2,3,4,5]))
    if original:keep|=(ids==1)|((ids==0)&(groups==0))
    if st.code in ('Runner','First'):keep&=short_hair()
    a=subset(shared,keep)
    names=['SFCloth','SFTrace','SFShadow','SFLens','ShiftFabric']
    names.append('OperatorHair' if original else 'ShiftHead')
    a['ids']=np.take([4,5,2,0,3],a['ids'])
    parts=[a]
    if not original:
        alt={k:v.copy() for k,v in alternative().items()}
        alt['ids'][:]=5
        parts.append(alt)
    for p in parts:
        worn=np.zeros(len(p['p']),bool)
        worn[p['q'][p['ids']>=4].ravel()]=True
        attrs=p['a']
        attrs[worn,1]=st.id+1.
        x,y,z=p['p'].T
        torso=(attrs[:,0]==4)|(attrs[:,0]==3)
        volume=torso*(1.-fade(abs(y),18.,34.))*(1.-fade(z,141.,153.))
        x*=1.+(depth-1.)*volume
        y*=1.+(depth-1.)*volume*.61
        pants=(attrs[:,0]==5)*fade(z,20.,70.)
        x*=1.+(fullness-1.)*pants
        y*=1.+(fullness-1.)*pants*.61
        face=(attrs[:,0]==0)*fade(z,149.,152.)*(1.-fade(z,161.,164.))
        y*=1.+(width-1.)*face
        z+=(z-163.)*(jaw-1)*face
    kit=accessories(st,ready,a)
    parts.append(kit)
    body={}
    offset=0
    for p in parts:
        p['q']+=offset
        offset+=len(p['p'])
        cols=len(kit['bones'])-p['weights'].shape[1]
        if cols:p['weights']=np.pad(p['weights'],((0,0),(0,cols)))
    for k in a:
        body[k]=np.concatenate([p[k] for p in parts]).astype('i' if k in ('ids','q') else bool if k=='sm' else 'f')
    rest=shared['rest'].copy()
    align=shared['alignment'].copy()
    if st.code=='Service':
        rest=np.vstack([rest,np.zeros(3)])
        align=np.concatenate([align,np.eye(3)[None]],0)
    body.update(slots=np.array(names),rest=rest*st.height,bones=kit['bones'],
                parents=hierarchy(kit['bones'].tolist()),alignment=align)
    body['p']*=st.height
    assert sorted(np.unique(body['ids']))==list(range(len(names)))
    assert np.all(body['weights']>=-.0001) and np.allclose(body['weights'].sum(1),1.,atol=.0001)
    assert np.isfinite(body['p']).all() and np.isfinite(body['a']).all()
    return body

if __name__=='__main__':
    for i in range(9):
        style=sk.getstyle(i)
        body=make(style)
        print(style.code,len(body['p']),len(body['q']),body['slots'])
