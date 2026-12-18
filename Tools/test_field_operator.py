"""Test the animated player at the S12 tray on a private Windows build.

The actual component transforms and original SK_Operator07 weights are
used to check the lip, end rails and top, separately from the capsule.
The --worker mode checks the operator in the accident replay. Run with
python -B Tools/test_field_operator.py ARCHIVE --worker.
"""
from collections import defaultdict
import math,re,sys
import numpy as np
from scipy.spatial.transform import Rotation
from test_field import test,root
from test_field_pp import keys,MOVES,pos

# Machine-local limits in centimetres. Keep soft shadows and floor markers
# out of the checks. Bounds are the actual metal, not the navigation buffer.
origin=np.array([-11046.,-10289.,0.])
bounds={
    'shelf':((-158.,242.,94.),(186.5,80.5,8.)),
    'top':((-158.,242.1,101.71),(185.9,80.2,.59)),
    'rim':((-158.,322.,104.),(186.,1.52,3.8)),
    'ridge':((-158.,322.,107.89),(186.,1.57,.39)),
    'side':((27.,242.,103.16),(1.5,79.,3.)),
    'left':((-343.,242.,103.16),(1.5,79.,3.)),
}
for x in (18.,-334.):
    for y in (212.,293.):
        bounds['leg%d_%d'%(x,y)]=((x,y,45.),(4.5,4.5,44.))
        bounds['base%d_%d'%(x,y)]=((x,y,5.),(7.,8.,5.))
        bounds['foot%d_%d'%(x,y)]=((x,y,83.),(8.5,9.5,2.5))
def itinerary(extra=False,edges=False):
    ops=[]
    for op in keys():
        k=op.get('key','')
        if op['do']=='log' and k.endswith('Begin'):
            ops.append(dict(do='skin',key=k[:-5]))
        ops.append(op)
        if op['do']=='log' and k.endswith('Finish'):ops.append(dict(do='skin',key=''))
    if edges:
        ops=ops[:4]
        # Leave the employee's station and use the exposed ends of the
        # tray as well as its front. Include banked turns and a running jump.
        ops.extend([dict(do='quiet',n=0,delay=1),dict(do='align',key='worker',delay=13),
                    dict(do='press',key='E',delay=26),dict(do='press',key='One',delay=7),
                    dict(do='answer',n=0,delay=4),dict(do='await',page=10,max=266,delay=3),
                    dict(do='press',key='E',delay=11),dict(do='clearance'),dict(do='quiet',n=1)])
        for name,x,y,yaw,run,jump in (
            ('RightEdge',242.,286.,180.,False,False),
            ('RightRun',264.,305.,180.,True,False),
            ('RightBoot',244.,278.,180.,True,True),
            ('FarEdge',-560.,237.,0.,False,False),
            ('FarRun',-594.,273.,0.,True,False),
            ('FarBoot',-565.,298.,0.,True,True),
            ('Diagonal',114.,445.,-125.,False,False),
            ('Corner',114.,445.,-125.,True,True),
            ('Glance',23.,475.,-108.,True,False),
            ('FrontRunJump',-25.,575.,-90.,True,True)):
            ops.extend([dict(do='jump',at=pos((x,y)),yaw=yaw,delay=13),dict(do='skin',key=name)])
            if run:ops.extend([dict(do='down',key='W'),dict(do='up',key='W')])
            ops.append(dict(do='down',key='W',delay=5))
            if jump:ops.extend([dict(do='down',key='SpaceBar',delay=2),dict(do='up',key='SpaceBar')])
            ops.extend([dict(do='log',key=name+'Hold',delay=32),dict(do='up',key='W',delay=13),
                        dict(do='skin',key=''),dict(do='snap',key=name,delay=2)])
        return ops+[dict(do='log',key='Finished'),dict(do='quit')]
    if not extra:return ops
    ops=ops[:-2]
    for i in range(8):
        angle=-90.
        if 4<=i<6:angle+=(-1 if i%2 else 1)*20.
        start=432.+(i%4)*32.-(i//4)*7.
        stop=-23.-(start-381.)*math.tan(math.radians(angle+90.))
        if i>5:start=550.+i
        name='Phase'+str(i)
        ops.extend([dict(do='jump',at=pos((stop,start)),yaw=angle,delay=15),
                    dict(do='skin',key=name)])
        if i>=2:ops.extend([dict(do='down',key='W'),dict(do='up',key='W')])
        ops.append(dict(do='down',key='W',delay=6))
        if i>5:ops.extend([dict(do='down',key='SpaceBar',delay=2),dict(do='up',key='SpaceBar')])
        ops.extend([dict(do='log',key=name+'Hold',delay=35),dict(do='up',key='W',delay=11),
                    dict(do='skin',key='')])
    return ops+[dict(do='log',key='Finished'),dict(do='quit')]
def open_lane(fps=24):
    # The clear approach at the front gate is the control. An unimpeded
    # running jump should still use the long stride at the same speed.
    seq=[dict(do='log',key='Home',delay=24),dict(do='press',key='Two',delay=5),
         dict(do='press',key='One',delay=11),dict(do='press',key='One',delay=24),
         dict(do='await',key='Gate',page=0,max=145,delay=3)]
    def step(action,key,delay=1,**opts):seq.append(dict(do=action,key=key,delay=delay,**opts))
    def drive(mark,wait):
        step('skin',mark);step('down','W');step('up','W');step('down','W',wait)
        step('down','SpaceBar',2);step('up','SpaceBar',max(1,round(.22*fps)-2))
        step('snap',mark,max(2,round(.45*fps)))
        step('up','W',max(4,round(.52*fps)))
        step('skin','')
    drive('Unblocked',round(.29*fps))
    seq.extend([dict(do='drill',n=12,delay=14),dict(do='enter',key='gate',delay=13),
                dict(do='quiet',n=1)])
    for i,y in enumerate((485.,502.,527.,543.,562.,575.,582.,557.)):
        step('jump','',14,at=pos((-23. if i%2 else -12.,y)),yaw=-90.)
        drive('Spin'+str(i),round((.115+.04*(i%4))*fps))
    step('log','Finished');step('quit','')
    return seq
def readback(path):
    frames={};rows=defaultdict(dict);bind={}
    for line in path.read_text('utf8',errors='replace').splitlines():
        if 'SF_SKIN_' not in line:continue
        t=line.split('SF_SKIN_')[1].split()
        if t[0]=='BIND':bind[t[2]]=(int(t[1]),np.array(t[3:],float))
        if t[0]=='FRAME':frames[int(t[1])]=(t[2],np.array(t[3:],float))
        if t[0]=='DATA':
            rows[int(t[1])][int(t[2])]=np.array(t[3:],float).reshape(-1,10)
    assert len(frames)>200 and frames.keys()==rows.keys(),(len(bind),len(frames),len(rows))
    return bind,frames,{f:np.vstack([q[i]for i in sorted(q)]) for f,q in rows.items()}
def deform(xyz,w,rest,picked):
    """Reconstruct deformed vertices in blocks small enough for the game laptop."""
    n=len(picked)
    affected=[]
    for i in range(w.shape[1]):
        vertices=np.flatnonzero(w[:,i]>.000001)
        if not len(vertices):continue
        points=xyz[vertices]-rest[i]
        affected.append((i,vertices,points,w[None,vertices,i,None]))
    for lo in range(0,n,16):
        m=picked[lo:lo+16]
        q=np.zeros((len(m),len(xyz),3),np.float32)
        for i,ix,shapes,wt in affected:
            a=m[:,i]
            r=Rotation.from_quat(a[:,3:7]).as_matrix().astype('f')
            x=shapes[None,:,:]*a[:,None,7:].astype('f')
            q[:,ix]+=wt*(np.einsum('tij,tkj->tki',r,x)+a[:,None,:3].astype('f'))
        yield lo,q

def audit_worker(folder):
    """Read the packaged S12 performance, including its separate camera clock."""
    import json
    from scipy.spatial import ConvexHull
    script=json.loads((folder/'Shots.json').read_text('utf8'))['sequences']['S12']
    payload=np.fromfile(folder/'Cues/S12.pose','<f')
    actor=script['players'][0]
    assert actor['role']=='Assembly' and np.allclose(actor['at'],origin)
    n=script['frames'];hz=script['fps'];bones=actor['bones']
    offset=actor['data']
    keys=payload[offset:offset+n*len(bones)*7].reshape(n,len(bones),7)
    picked=np.concatenate((keys,np.ones((n,len(bones),3),np.float32)),axis=2)
    with np.load(root/'Saved/FlowData/SK_ShiftAssemblyU03.npz') as model:
        table=model['bones'].tolist()
        keep=[table.index(k)for k in bones]
        rest=model['rest'][keep]
        weights=model['weights'][:,keep]
        major=np.array(bones)[weights.argmax(1)]
        mask=(weights.sum(1)>.99)&~np.isin(major,['shadeL','shadeR','ground'])
        xyz=model['p'][mask];w=weights[mask];major=major[mask]
    assert len(xyz)>25000
    targets={**bounds,
        'electrical box':((135.,210.,112.),(21.5,9.,17.)),
        'socket':((135.,222.,112.),(11.,7.,11.)),
        'post':((135.,202.,55.),(5.5,5.,54.5)),
        'base':((135.,210.,6.),(21.,25.5,6.)),
        'sign':((227.,156.6,96.),(40.5,1.,11.))}
    clearance={k:np.inf for k in targets}
    def glove(side):
        return np.array([k.endswith(side)and k.startswith(('glove','Thumb','Index','Middle','Ring','Little'))for k in major])
    right=glove('R');left=glove('L')
    thigh=major=='thighL';knee=major=='shinR';toe=major=='bootR'
    offset=script['camera']
    camera=payload[offset:offset+n*7].reshape(n,7).astype(float)
    camera[:,:3]-=origin
    camera[:,3:6]-=origin
    # The first frame of a cut belongs to the new camera. A nonintegral
    # sample would put the view between cameras for part of a frame.
    cuts=np.array(script['cuts'])*hz
    assert np.max(np.abs(cuts-np.rint(cuts)))<1.e-5
    at,span,rate=script['stretch']
    clocks=np.arange(round(cuts[-2]),n)
    frames=np.rint(clocks-(1.-rate)*np.clip(clocks-at*hz,0.,span*hz)).astype(int)
    # Slow motion can show a pose twice under different camera transforms.
    # Inspect every camera sample, including both sides of a transition.
    assert np.all(np.diff(frames)>=0) and frames[-1]<n
    cameras=defaultdict(list)
    for frame,clock in zip(frames,clocks):cameras[frame].append(clock)
    posture=[];screen=[];lap=[]
    for start,q in deform(xyz,w,rest,picked):
        low=q.min(axis=(0,1));high=q.max(axis=(0,1))
        for label,(p,s) in targets.items():
            if np.any((low-np.asarray(p)-s)>clearance[label]) or np.any((np.asarray(p)-high-s)>clearance[label]):continue
            distance=(np.abs(q-np.array(p,'f'))-np.array(s,'f')).max(2).min()
            clearance[label]=min(clearance[label],float(distance))
        for j,v in enumerate(q,start):
            if j>=round(8.9*hz):
                posture.append([j/hz,v[:,2].min(),v[knee,2].min(),v[toe,2].min(),v[right,2].min()])
                # The other hand must travel outside the near thigh, then
                # settle on it. Its fingertips should never pass through.
                faces=ConvexHull(v[thigh]).equations
                lap.append((v[left]@faces[:,:3].T+faces[:,3]).max(1).min())
            for clock in cameras.get(j,()):
                row=camera[clock]
                forward=row[3:6]-row[:3];forward/=np.linalg.norm(forward)
                across=np.cross([0,0,1],forward);across/=np.linalg.norm(across)
                up=np.cross(forward,across)
                d=v-row[:3]
                assert (d@forward).min()>10.
                h=.5-(d@up)/(d@forward)*(8./9.)/np.tan(np.radians(.5*row[6]))
                screen.append([h.min(),h.max()])
    assert min(clearance.values())>0.,clearance
    samples=np.array(posture)
    settled=samples[samples[:,0]>=10.48]
    assert samples[:,1].min()>=-.05 and settled[:,2:].max()<.55,settled[::13]
    knee_down=samples[samples[:,2]<.4,0][0]
    hand_down=samples[samples[:,4]<.45,0][0]
    assert 9.3<knee_down<hand_down<10.5,(knee_down,hand_down)
    assert min(lap)>-.05 and max(lap[-45:])<.6,(min(lap),max(lap[-45:]))
    assert len(screen)==len(clocks) and np.min(screen)>.09 and np.max(screen)<.85
    print('S12 actor',len(xyz),'vertices x',n,'samples. Contact',round(knee_down,3),round(hand_down,3),
          'clearance (cm)',{k:round(v,2)for k,v in clearance.items()if v<12. or k=='sign'})
    print('Vertical frame bounds',round(np.min(screen),3),round(np.max(screen),3),'glove/thigh',round(min(lap),3))

def audit(name,strict=True):
    bind,frames,pose=readback(root/f'Saved/Logs/Field-{name}.log')
    with np.load(root/'Saved/FlowData/SK_Operator07.npz') as data:
        xyz=data['p']
        rest=data['rest']
        names=data['bones'].tolist()
        w=data['weights']
    # UE names are case insensitive. Another asset can register a
    # different capitalization (e.g. Head) before the player loads.
    refs={k.casefold():v for k,v in bind.items()}
    bind={k:refs[k.casefold()] for k in names}
    idx=[bind[k][0] for k in names]
    delta=np.array([bind[k][1] for k in names])-rest
    print('Binding',len(idx),'max delta',abs(delta).max())
    assert np.max(abs(delta))<.02,delta[:10]
    major=np.array(names)[w.argmax(1)]
    good=~np.isin(major,['root','shadeL','shadeR','ground'])
    xyz=xyz[good];w=w[good];major=major[good]
    allkeys=list(pose)
    # Check a control jump in open space during the same run.
    if any(tag=='Unblocked' for tag,_ in frames.values()):
        samples={tag:[v for k,v in frames.values() if k==tag] for tag,_ in frames.values()}
        test0=samples.pop('Unblocked')
        assert max(v[5]for v in test0)>480.
        assert max(v[3]for v in test0)>146.
        assert min(v[7] for v in test0 if v[3]>128.)>.9
        assert len(samples)==8
        for label,jump in samples.items():
            assert max(v[3] for v in jump)>141.,label
            assert min(v[2]+10289. for v in jump)<382.55,label
        print('Unblocked peak',max(v[3] for v in test0),'cm, speed',max(v[5]for v in test0),
              'air reach',min(v[7] for v in test0 if v[3]>128.))
        allkeys=[fr for fr in allkeys if frames[fr][0]!='Unblocked']
    n=len(allkeys)
    picked=np.array([pose[k][idx] for k in allkeys])
    picked[:,:,:3]-=origin
    report=defaultdict(list)
    near={}
    for lo,q in deform(xyz,w,rest,picked):
        for j,v in enumerate(q):
            fr=allkeys[lo+j]
            label,p=frames[fr]
            # The plate spans most of the machine, so reject the half
            # space in front of it before doing detailed checks.
            ix=np.flatnonzero((v[:,1]<389.)&(v[:,2]<140.)&(v[:,0]<93.))
            if not len(ix):continue
            offset=(v[ix,0].min(),v[ix,0].max(),v[ix,1].min(),v[ix,1].max())
            best=None
            pts=v[ix]
            for kind,(center,d) in bounds.items():
                if (offset[0]>center[0]+d[0]+66. or offset[1]<center[0]-d[0]-66. or
                    offset[2]>center[1]+d[1]+66. or offset[3]<center[1]-d[1]-66.):continue
                dist=(np.abs(pts-center)-d).max(1)
                k=dist.argmin()
                row=(float(dist[k]),fr,str(major[ix[k]]),kind,pts[k],p)
                if best is None or row[0]<best[0]:best=row
            if best:
                report[label].append(best)
                near[fr]=best[0]
    assert {frames[k][0] for k in allkeys}==set(report),(set(report),len(frames))
    print(n,'frames',len(xyz),'body vertices',len(near),'close poses')
    for key,table in report.items():
        d,fr,j,part,v,p=min(table,key=lambda r:r[0])
        print(key,len(table),'contact',sum(r[0]<-.05 for r in table),'min %.2f'%d,fr,j,part,
              np.round(v,2),'pose',np.round(p[4:],3))
    if strict:assert min(near.values())>=-.05, 'Player mesh crossed the tray'
if __name__=='__main__':
    build,name=sys.argv[1:3]
    assert re.fullmatch(r'\d{8}-\d{6}',build) and build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    if name=='--worker':
        audit_worker(root/'Builds'/build/'Windows/SafeFactoryUE/Content/FieldData')
        sys.exit(0)
    assert re.fullmatch(r'[A-Za-z0-9]{2,36}',name)
    if '--report'not in sys.argv:
        fps=15 if '--slow' in sys.argv else 30 if '--fast' in sys.argv else 24
        if '--jump' in sys.argv:ops=open_lane(fps)
        else:
            assert fps==24
            ops=itinerary('--extended'in sys.argv,'--edges' in sys.argv)
        test(ops,build,name,'-FieldMenu -FieldLineQA',
             '896x504',seconds=780,fps=fps,profile='RealSleeves',refresh='--refresh' in sys.argv)
    audit(name,'--probe'not in sys.argv)
