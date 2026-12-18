"""Review body clearance at all interactive stations in the baked sites.
Centimetres in the local site frame. These are tests of whole body posture.
Finger targets on tools, valves, connectors and workpieces have their own tests.
"""
import sys,json,os
os.environ.setdefault("OPENBLAS_NUM_THREADS","1")
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from verify_field_assets import walk_tracks
ROOT=Path(__file__).resolve().parents[1]/"Content/FieldData"
def visible_bounds(s,n,stand,mask):
    a=np.array(s["boxes"],float)
    check=(a[:,9]==n)
    flags=np.where(check,mask,255)
    bits=(a[:,9:13]+1.e-5).astype(int)
    vis=((bits[:,3]&4)==0)&((flags&bits[:,1])==bits[:,1])&((flags&bits[:,2])==0)
    delta=a[:,:3]-stand
    ix=vis&(np.linalg.norm(delta[:,:2],axis=1)<(np.linalg.norm(a[:,3:5],axis=1)*.52+431.))
    ix&=(delta[:,2]+a[:,5]*.5>9.)&(delta[:,2]-a[:,5]*.5<221.)
    p=a[ix]
    if not len(p):return None
    return p,Rotation.from_euler("ZYX",p[:,6:9]*[1.,-1.,-1.],degrees=True).as_matrix()
def matrices(rows,bones,offset,stand,count):
    cols=len(bones)
    p=rows[offset:offset+7*cols*count].reshape((count,cols,7))
    return {k:p[:,i,:3]+stand for i,k in enumerate(bones)}
def samples(tr):
    yield 'belt',tr['belt'],11.
    yield 'vest',tr['vest'],12.
    yield 'head',tr['head']+[0,0,5],10.
    for s in "LR":
        for name,r in [('arm',6.43),('shin',5.46),('boot',5.19),('sleeve',4.7)]:
            yield name+s,tr[name+s],r
        yield 'calf'+s,.5*(tr['boot'+s]+tr['shin'+s]),5.6
def near_obstacle(actor,surface,op):
    if surface is None:return
    obs,r=surface
    loc=obs[:,:3]
    h=obs[:,3:6]*.5
    for bone,coords,radius in samples(actor):
        d=np.abs(np.einsum('fni,nij->fnj',coords[:,None,:]-loc[None],r))-h
        dist=np.minimum(0.,d.max(-1))+np.linalg.norm(np.maximum(0.,d),axis=2)-radius
        if op.get('item')=='can' and op['style']=='store' and bone.startswith('sleeve'):
            # The collision hull spans the interior of the chemical cabinet.
            # The arm can cross the sill only through the open half of it.
            opening=[r['begin'] for r in op['cuts']]
            t=np.arange(len(coords))/30.
            rel=coords[:,None,:]-loc[None]
            x,y,z=np.moveaxis(rel,-1,0)
            side=-1. if op['source']==0 else 1.
            interior=(abs(h[:,0]-81.5)<.01)&(abs(h[:,1]-44.)<.01)&(abs(h[:,2]-75.)<.01)
            open_now=((t>=opening[2])&(t<opening[4]))[:,None]
            aperture=(side*x>radius)&(side*x<68.-radius)&(y>radius-36.)&(z>radius-18.)&(z<61.-radius)
            dist[interior[None]&open_now&aperture]=np.inf
        j,m=np.unravel_index(dist.argmin(),dist.shape)
        if dist[j,m]<-.73:yield dist[j,m],j,m,bone
def audit(area,root=ROOT):
    raw=json.loads((root/(area+'.json')).read_text('utf8'))
    ops=[]
    flags={}
    for job in raw['stations']:
        flags[job['number']]=sum(set(x['bit'] for x in job['objects']))
        for x in job['objects']:x['s']=job['number'];ops.append(x)
    total=0;flagged=0;partners=0
    for x,data in walk_tracks(root/(area+'.hands'),b'SFH1',ops):
        n=x['s'];tag=x['token']
        base=np.array(x['stand'],float)
        actors=[('P',matrices(data,raw['operatorBones'],0,base,x['frames']))]
        if 'partner' in x:
            t=x['partner']
            partners+=1
            actors.append(('T',matrices(data,t['bones'],t['data'],t.get('at',[0.,0.,0.]),x['frames'])))
        # Check the bare station, its state on the usual route, and
        # the finished neighbouring actions, including the opposite order.
        states=sorted({384,384|(flags[n]&(x['bit']-1)),384|(flags[n]&~x['bit'])})
        prefix=f'{n:02d} {tag} {x["style"]}'
        if len(actors)>1:
            a,b=actors[0][1],actors[1][1]
            for label,margin in [('belt',33.),('vest',34.),('head',25.)]:
                dist=np.linalg.norm(a[label]-b[label],axis=1)
                if dist.min()<margin:print('pair',prefix,label,round(dist.min(),1));flagged+=1
        for role,h in actors:
            total+=1
            for mask in states:
                bounds=visible_bounds(raw,n,h['belt'][0]-[0.,0.,96.],mask)
                match=list(near_obstacle(h,bounds,x))
                if not match:continue
                d,f,i,bone=min(match)
                c=bounds[0][i]
                print(prefix,role,bone,round(float(d),1),f,'xyz',str(h[bone][f].round(1) if bone in h else ''),'box',str(c[:6].round(1)),len(match))
                flagged+=1
                break
    print(area,"poses",total,"assistants",partners,"review",flagged)
    return flagged
if __name__=='__main__':
    raise SystemExit(int(any([audit(area) for area in ("Main","Port")])))
