"""Check framing of the baked first-person action sequences at all cuts.
The layout test checks events in the runtime .hands files. These broad
phase candidates are inspected in the actual Unreal viewport.
"""
from review_field_actors import *
def timeline(op,data):
    n=op['frames']
    angle=np.deg2rad(op['yaw'])
    f=np.array([np.cos(angle),np.sin(angle),0])
    side=np.array([-f[1],f[0],0])
    wide=op.get('bulk')
    at=np.array(op['at'])
    low=(at[2]-op['stand'][2])<77.
    eye=at+side*(213. if wide else 145.)-f*(107. if wide else 71.)+[0.,0.,87. if low else 57.]
    focus=at-f*18.+[0.,0.,27. if low else 9.]
    initial=op.get('view',dict(fromPt=eye,to=focus))
    stages=[(0,initial)]
    for cut in op.get('cuts',[]):
        if 'fromPt' in cut:
            stages.append((round(cut['begin']*30),cut))
    if len(stages)==1 and 'outcome' in op:
        stages.append((round((n-1)*op.get('cutAt',1.)),op['outcome']))
    for (i,shot),j in zip(stages,[a for a,_ in stages[1:]]+[n]):
        if i>=j:continue
        o=np.broadcast_to(shot['fromPt'],(j-i,3)).astype(float)
        t=np.broadcast_to(shot['to'],(j-i,3)).astype(float)
        if 'follow' in shot:
            p=next(m for m in op['rig'] if m['mesh']==shot['follow'])
            add=data[p['data']:p['data']+10*n].reshape(-1,10)[i:j,:3]
            o+=add
            t+=add
        yield i,j,o,t
def sight(area,root=ROOT):
    a=json.loads((root/(area+'.json')).read_text('utf8'))
    ops=[]
    for job in a['stations']:
        for op in job['objects']:op['s']=job['number'];ops.append(op)
    count=0
    for op,data in walk_tracks(root/(area+'.hands'),b'SFH1',ops):
        n=op['frames']
        actors=[('P',matrices(data,a['operatorBones'],0,op['stand'],n))]
        if 'partner' in op:
            t=op['partner']
            actors.append(('T',matrices(data,t['bones'],t['data'],t['at'],n)))
        for i,j,o,target in timeline(op,data):
            count+=1
            u=target-o
            d=np.linalg.norm(u,axis=1)[:,None]
            direction=u/d
            for who,body in actors:
                pts=[]
                probes=list(samples(body))
                for hand in "LR":
                    shoulder=body['arm'+hand]
                    upper=body['vest']*.51+body['head']*.49
                    probes.extend([('upper'+hand,.49*shoulder+.51*upper,12.6),
                            ('chest'+hand,.66*body['vest']+.34*shoulder,13.1),
                            ('bicep'+hand,.65*shoulder+.35*body['sleeve'+hand],7.8)])
                probes.append(('neck',body['vest']*.222+body['head']*.778,10.6))
                for b,p,r in probes:
                    span=p[i:j]-o
                    f=np.sum(span*direction,axis=1,keepdims=True)
                    near=np.maximum(6.,np.minimum(d*.76,f))
                    offset=np.linalg.norm(span-near*direction,axis=1)
                    gap=offset-r
                    fmin=gap.argmin()
                    if gap[fmin]<-1.72:
                        pts.append((gap[fmin],b,int(fmin)+i,round(float(near[fmin,0]/d[fmin,0]),2)))
                if pts:
                    gap,b,frame,ratio=min(pts)
                    print('%02d %d %-9s'%(op['s'],op['token'],op['style']),who,b,int(gap),round(frame/30.,2),ratio)
    print(area,count,'shots')
if __name__=="__main__":
    for area in ("Main","Port"):sight(area)
