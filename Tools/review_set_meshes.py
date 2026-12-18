"""Review waist, limbs and head against the drawn surfaces of both sites.

Collider clearance alone does not detect thin details like a deck pipe. This
checks the individual triangle faces, using the same joint-space probes as
review_held_props. Pickup meshes, moving equipment and fingers intentionally
gripping a fitting have their own checks. Units are centimetres.
"""
from review_held_props import ROOT,forms,matrices,walk_tracks,triangles,radius_margin,np,json
from scipy.spatial.transform import Rotation
from pathlib import Path

def devices(site,op):
    if op['take']:return
    station=next(j for j in site['stations'] if j['number']==op['s'])
    for spec in station.get('machinery',[]):
        if spec['bit']==op['bit'] and spec.get('token',op['token'])==op['token']:
            yield spec

def fixed_meshes(site,op,flags):
    # Check the normal entry order as well as the rest of the completed
    # station. Dynamic doors, object tracks and props move in a separate pass.
    n=op['s']
    controlled={part['mesh'] for part in op.get('rig',[])}
    drive={spec['key']for spec in devices(site,op)}
    for i,mesh in enumerate(site['meshes']):
        if mesh['motion'] or i in controlled or mesh['key'] in drive:continue
        k,need,avoid=mesh['state']
        flagset=(384,384|(flags&(op['bit']-1)),384|(flags&~op['bit'])) if k==n else (255,)
        if not any((m&need)==need and not m&avoid for m in flagset):continue
        yield mesh

def people(site,area,keep,base=ROOT):
    tasks=[]
    bits={}
    for j in site['stations']:
        n=j['number']
        bits[n]=sum(set(o['bit'] for o in j['objects']))
        for o in j['objects']:
            o['s']=n
            tasks.append(o)
    for op,data in walk_tracks(base/(area+'.hands'),b'SFH1',tasks):
        n=op['s']
        if keep and n not in keep:continue
        f=op['frames']
        actors=[('player',matrices(data,site['operatorBones'],0,op['stand'],f))]
        if 'partner' in op:
            p=op['partner']
            actors.append(('partner',matrices(data,p['bones'],p['data'],p.get('at',[0,0,0]),f)))
        for who,m in actors:
            points=list(forms(m))
            xyz=np.concatenate([t[1] for t in points],axis=0)
            lo,hi=xyz.min(0)-13.,xyz.max(0)+13.
            yield op,bits[n],who,points,lo,hi

def inspect_area(area,chosen,base=ROOT):
    from collections import defaultdict
    site=json.loads((base/(area+'.json')).read_text('utf8'))
    meshes=site['meshes']
    moving=set()
    for j in site['stations']:
        for o in j['objects']:
            if o.get('mesh',-1)>=0:moving.add(o['mesh'])
    all_people=list(people(site,area,chosen,base))
    bounds=np.asarray([m['center'] for m in meshes])
    ext=np.asarray([m['extent'] for m in meshes])
    mlo=bounds-ext-.1
    mhi=bounds+ext+.1
    todo=defaultdict(list)
    for track,data in enumerate(all_people):
        op,flags,who,points,lo,hi=data
        near=np.nonzero(np.all((mhi>=lo)&(mlo<=hi),axis=1))[0]
        keys={m['key']for m in fixed_meshes(site,op,flags)}
        for i in near:
            if i in moving or meshes[i]['key'] not in keys:continue
            todo[int(i)].append(track)
    issues={}
    for idx,tracks in todo.items():
        m=meshes[idx]
        tri=triangles(base,area,m)+m['at']
        left,right=tri.min(axis=1),tri.max(axis=1)
        for t in tracks:
            op,flags,role,points,lo,hi=all_people[t]
            nearby=np.nonzero(np.all((left<hi)&(right>lo),axis=1))[0]
            if not len(nearby):continue
            ta,tb=left[nearby],right[nearby]
            for label,path,r in points:
                hit=np.all((ta<path.max(0)+r)&(tb>path.min(0)-r),axis=1)
                if not np.any(hit):continue
                # Bound intermediate allocation for dense cylinders and
                # long shots. The narrow phase checks every frame.
                faces=tri[nearby[hit]]
                for k in range(0,len(faces),480):
                    gap,frame=radius_margin(path,r,faces[k:k+480])
                    if gap>=-1.05:continue
                    ident=(op['s'],op['token'],role,m['key'])
                    row=(float(gap),label,int(frame),path[frame].round(2).tolist())
                    if ident not in issues or issues[ident][0]>gap:issues[ident]=row
    print(area,len(all_people),'body tracks,',len(todo),'nearby meshes,',len(issues),'candidates',flush=True)
    for key,row in sorted(issues.items()):
        n,i,role,mesh=key
        d,j,f,p=row
        print('%02d:%d %-7s %6.2f %-8s %3d'%(n,i,role,d,j,f),mesh[:64],p)
    return issues

def moving_parts(site,op,data):
    # Replay the packaged world-space transforms, including the visibility
    # window. The parked copy stops existing when the moving prop takes over.
    f=op['frames'];time=np.arange(f)/30.
    for rig in op.get('rig',[]):
        mask=(time>=rig.get('from',0.))&(time<rig.get('through',99.))
        if not np.any(mask):continue
        offset=rig['data']
        track=data[offset:offset+10*f].reshape(f,10)
        k=rig['mesh']
        scale=track[:,7:]
        if not np.all(np.abs(scale[mask]-1.)<.001):continue
        yield k,mask,track[mask,:3],Rotation.from_quat(track[mask,3:7]).as_matrix()
    for d in devices(site,op):
        kind=d['mode']
        if kind not in ('swing','rotate','tilt','lower','slide','rise','bifold'):continue
        k=next(i for i,m in enumerate(site['meshes'])if m['key']==d['key'])
        a=d.get('t0',.34);b=d.get('t1',.79)
        s=np.clip((time/max((f-1)/30.,.001)-a)/max(.001,b-a),0.,1.)
        s=s*s*(3.-2.*s)
        live=np.ones(f,bool)
        mesh=site['meshes'][k]
        if kind in ('lower','slide','rise'):
            if kind=='rise':live=s>0.
            t=s if kind!='rise'else 1.-s
            pos=mesh['at']+t[:,None]*np.asarray(d['delta'])
            rot=np.broadcast_to(np.eye(3),(len(s),3,3))
        else:
            pivot=np.asarray(d.get('base',mesh['at']))
            rot=Rotation.from_euler("xyz"[d.get('axis',2)],d.get('degrees',90.)*s[:,None],degrees=True).as_matrix()
            pos=pivot+rot@(np.asarray(mesh['at'])-pivot)
            if kind=='bifold':rot=np.swapaxes(rot,1,2)
        yield k,live,pos[live],rot[live]

def moving_area(area,chosen,base=ROOT):
    site=json.loads((base/(area+'.json')).read_text('utf8'))
    tasks=[]
    for j in site['stations']:
        for op in j['objects']:
            op['s']=j['number'];tasks.append(op)
    ntests=0
    issues={}
    for op,data in walk_tracks(base/(area+'.hands'),b'SFH1',tasks):
        if chosen and op['s']not in chosen:continue
        v=op['frames']
        people=[('player',matrices(data,site['operatorBones'],0,op['stand'],v))]
        if 'partner' in op:
            w=op['partner']
            people.append(('partner',matrices(data,w['bones'],w['data'],w.get('at',[0.,0.,0.]),v)))
        points={}
        for role,body in people:
            limbs=list(forms(body))
            points[role]=([p[0]for p in limbs],np.stack([p[1] for p in limbs],axis=1),np.asarray([p[2]for p in limbs]))
        for k,live,origin,rot in moving_parts(site,op,data):
            ntests+=1
            m=site['meshes'][k]
            tri=None
            center=np.asarray(m['center'])-m['at']
            ex=np.asarray(m['extent'])
            for role,(names,paths,radii) in points.items():
                local=np.einsum('fki,fij->fkj',paths[live]-origin[:,None],rot)
                sep=np.abs(local-center)-ex
                cheap=np.any(np.all(sep<radii[None,:,None]-1.,axis=2),axis=0)
                for j in np.nonzero(cheap)[0]:
                    p=local[:,j];r=radii[j]
                    if tri is None:
                        tri=triangles(base,area,m)
                        ta,tb=tri.min(1),tri.max(1)
                    nearby=np.all((ta<p.max(0)+r)&(tb>p.min(0)-r),axis=1)
                    faces=tri[nearby]
                    for first in range(0,len(faces),320):
                        gap,t=radius_margin(p,r,faces[first:first+320])
                        if gap>=-1.05:continue
                        ident=(op['s'],op['token'],role,m['key'])
                        result=(float(gap),names[j],int(np.nonzero(live)[0][t]))
                        if ident not in issues or issues[ident][0]>gap:issues[ident]=result
    print(area,ntests,'moving parts,',len(issues),'candidates')
    for key,row in sorted(issues.items()):
        print('%02d:%d %-7s %-34s'%key,round(row[0],2),row[1],row[2])
    return issues

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--moving',action='store_true')
    parser.add_argument('--site',choices=['Main','Port'])
    parser.add_argument('--root',type=Path,default=ROOT)
    parser.add_argument('cases',nargs='*',type=int)
    a=parser.parse_args()
    for site in [a.site]if a.site else ['Main','Port']:
        inspect_area(site,set(a.cases),a.root)
        if a.moving:moving_area(site,set(a.cases),a.root)
