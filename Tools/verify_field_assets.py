"""Check a loose FieldData directory before release or after extracting the game.
Usage: python Tools/verify_field_assets.py [path/to/Content/FieldData]
"""
from pathlib import Path
import argparse,collections,json,math,struct
import numpy as np
from verify_film import check as check_films

def book(root,name):
    return json.loads((root/(name+'.json')).read_text('utf8'))

def audit_geometry(root,area):
    name=area['name']
    assert area.get('finish')==1
    raw=root/(name+'.sfmesh')
    groups=area['meshes']
    assert len({x['key'] for x in groups})==len(groups)
    flags=collections.Counter()
    stats_ink=set()
    high=18 if area.get('fluid') else 17 if area.get('shell') else (16 if area.get('prints') else 14)
    if area.get('prints'):
        assert area['printHeight']<=3072
        assert (root/(name+'Prints.png')).stat().st_size>10000
    with raw.open('rb') as f:
        assert f.read(4)==b'SFM4'
        for s in groups:
            assert f.tell()==s['offset'],s['key']
            count=struct.unpack('<i',f.read(4))[0]
            assert 1<=count<=high+1
            total=0
            for _ in range(count):
                slot,n=struct.unpack('<ii',f.read(8))
                assert n%4==0 and 4<=n<=2000000 and 0<=slot<=high
                total+=n//4
                v=np.frombuffer(f.read(36*n),np.uint8).reshape(n,36)
                if slot>14:
                    uv=v[:,16:24].copy().view('<f4')
                    assert (uv>=-.0001).all() and (uv<=1.0001).all(),s['key']
                    stats_ink.add(slot)
                if slot==0:
                    data=v[:,15].reshape(-1,4)
                    assert (data[:,0]<16).all()
                    flags.update((data[:,1]//32).tolist())
                assert np.isfinite(v[:,:12].copy().view('<f4')).all()
                assert np.isfinite(v[:,16:24].copy().view('<f4')).all()
                assert np.isfinite(v[:,24:36].copy().view('<f2')).all()
            assert f.tell()==s['offset']+s['bytes'] and total==s['quads']
        assert raw.stat().st_size==f.tell()
    expected={15,16} if area.get('prints') else set()
    if area.get('shell'):expected.add(17)
    if area.get('fluid'):expected.add(18)
    assert stats_ink==expected,stats_ink
    assert all(flags[j]>0 for j in range(3)),flags
    with (root/(name+'.ground')).open('rb') as f:
        w,h=struct.unpack('<ii',f.read(8))
        assert 1024<=w<=8192 and 1024<=h<=8192
        plane=np.fromfile(f,'u1')
        assert plane.size==w*h and plane.min()<128 and plane.max()>239
    with (root/(name+'.walk')).open('rb') as f:
        assert f.read(4)==b'WALK'
    print(name,'finish families',dict(sorted(flags.items())),'ground',w,h)

def walk_tracks(path,magic,entries):
    with path.open('rb') as f:
        assert f.read(4)==magic
        for row in sorted(entries,key=lambda e:e['offset']):
            assert row['offset']==f.tell(),(row.get('code'),row['offset'],f.tell())
            size=row['samples']
            values=np.fromfile(f,dtype='<f',count=size)
            assert len(values)==size and np.isfinite(values).all()
            yield row,values
        assert path.stat().st_size==f.tell()

def audit_motion(entry,values,tracks):
    end=0
    for start,width,step in sorted(tracks):
        assert start==end and width>0,(entry.get('code',entry.get('label')),start,end,width,step)
        end+=entry['frames']*width
        view=values[start:end].reshape(entry['frames'],-1,step)
        q=view[:,:,3:7]
        assert np.max(abs((q*q).sum(-1)-1.))<.003,(entry.get('label'),start,width)
        if step==7:
            # Skeleton rotations q and -q encode the same pose. Detect
            # abrupt elbow/forearm flips, independent of quaternion sign.
            dist=np.linalg.norm(np.diff(view[:,:,:3],axis=0),axis=2)
            dots=np.abs((q[:-1]*q[1:]).sum(-1))
            angle=np.rad2deg(2*np.arccos(np.clip(dots,0.,1.)))
            for metric,limit in ((dist,13.),(angle,25.)):
                assert metric.max(initial=0.)<limit,(entry.get('code',entry.get('label')),
                    start,np.unravel_index(metric.argmax(),metric.shape),float(metric.max()))
    assert end==len(values),(len(values),end)

def check_partner(op,data,mesh,stats):
    # A sewn role tag must follow the same vest as the assisting worker
    # on every pose, and must be absent when the interaction is over.
    actor=op['partner']
    assert op['trade'] and actor['role']!='Operator'
    rows=[p for p in op['rig'] if ' : team patch ' in mesh[p['mesh']]['key']]
    assert len(rows)==1,(op['label'],rows)
    link=rows[0]
    badge=mesh[link['mesh']]
    n=op['frames']
    assert badge['quads']==8*14 and badge['state'][1:]==[256,256],badge
    assert link['from']==0. and link['through']>(n-1)/30.
    off=actor['data'];size=len(actor['bones'])
    vest=data[off:off+n*size*7].reshape(n,size,7)[:,actor['bones'].index('vest')]
    k=link['data']
    tag=data[k:k+10*n].reshape(n,10)
    assert np.all(tag[:,7:]==1.)
    assert np.max(np.abs(vest[:,:3]-tag[:,:3]))<.004,op['label']
    assert np.min(np.abs((vest[:,3:]*tag[:,3:7]).sum(1)))>.99999,op['label']
    stats['teamBadges']+=1
    stats['badgeFrames']+=n

def audit_area(root,area,stats,voices):
    name=area['name']
    audit_geometry(root,area)
    mesh=area['meshes']
    shapes={s['key'] for s in mesh}
    ids={c['code'] for c in area['cells']}
    assert len(ids)==len(area['cells'])
    assert ids=={t['code'] for t in area['crewJobs']}
    assert ids=={r['key'] for r in voices['cells'] if r['site']==name}
    assert all(x['key'] in shapes for x in voices['drives'] if x['site']==name)
    for c,data in walk_tracks(root/(name+'.shift'),b'SFW1',area['cells']):
        tracks=[]
        stats['workplaces']+=1
        for a in c['players']:
            assert len(a['bones'])>=48
            tracks.append((a['data'],len(a['bones'])*7,7))
        for p in c['props']:
            tracks.append((p['data'],10,10))
            assert p['key'] in shapes and p['begin']<p['end']
            stats['workProp']+=1
        audit_motion(c,data,tracks)
        cuts=c['views']
        if c['code']=='FL-12':
            assert len(cuts)==5 and [v[0]for v in cuts[3:]]==['FL-12-chips','FL-12-board']
        else:assert 1<=len(cuts)<=4
        assert cuts[0][2]==0
        for key,label,begin in cuts:
            camera=area['cameras'][key]
            assert label and 0<=begin<c['frames']
            assert math.dist(camera['fromPt'],camera['to'])>16 and 20<=camera['fov']<=99,key
            if 'track' in camera:
                assert any(cam['data']==camera['track'] for cam in c['props']),key
                assert 0.<camera['weight']<=1.
                stats['tracked']+=1
            stats['views']+=1
        assert c['marks'][0][0]==0
        assert [x[0] for x in c['marks']]==sorted({x[0] for x in c['marks']})
        for v in c['monitor']:
            assert len(v['stages'])==len(c['marks'])
            assert all(x in shapes for x in v['stages']+v['hold'])
    ops=[]
    for j in area['stations']:
        items=j['objects']
        n=j['number']
        assert [o['token'] for o in items]==list(range(len(items)))
        assert len(items)<=30
        if n==10:
            # A lens in or beyond F2's front wall hides the unloading sequence.
            wall=next(m for m in mesh if m['key']=='F20 · cladding')
            inside=wall['center'][1]-wall['extent'][1]
            signal=next(x for x in items if x['style']=='signal')
            for shot in [signal['view'],*signal['cuts']]:
                assert shot['fromPt'][1]<inside,('S10 camera behind wall',shot.get('begin',0),shot['fromPt'])
        for x in items:
            i=x['token']
            assert x['depend'] < (1<<len(items))
            assert x['group'] < (1<<len(items))
            if x['source']>=0:
                assert items[x['source']]['take'] and not x['take'],(n,i)
            if x['take']:
                assert any(z['source']==i for z in items) and 0<=x['mesh']<len(mesh),(n,i)
            if x.get('alternate'):assert n==6
            assert x['precision']<1.,(n,i,x['precision'])
            assert x['label'] and x['verb']
            ops.append(x)
            stats['pick' if x['take'] else 'operate']+=1
    for x,data in walk_tracks(root/(name+'.hands'),b'SFH1',ops):
        tracks=[(0,7*len(area['operatorBones']),7)]
        if x['carry']>=0:tracks.append((x['carry'],10,10))
        if 'partner' in x:
            a=x['partner']
            tracks.append((a['data'],7*len(a['bones']),7))
            stats['partners']+=1
            if area.get('teamBadges'):check_partner(x,data,mesh,stats)
        anchors={p['mesh'] for p in x.get('rig',[])}
        for cut in x.get('cuts',[]):
            if 'follow' in cut:
                assert cut['follow'] in anchors and len(cut['fromPt'])==len(cut['to'])==3
        for p in x.get('rig',[]):
            tracks.append((p['data'],10,10))
            assert 0<=p['mesh']<len(mesh)
        audit_motion(x,data,tracks)
    print(name,'max key-frame error (cm)',max(x['precision'] for x in ops))

def check_press(root,stats):
    catalog=book(root,'PressWatch')['press']
    assert {c['code'] for c in catalog}=={'P-05','P-06','CP-01','CP-03','CP-04','QC-01',
        'PK-01','AS-03','MT-02','LG-01','LG-02','FL-01'}
    assert len({c['clip'] for c in catalog})==len(catalog)==12
    for c in catalog:
        assert c['clip'].startswith(('SK_Shift','SK_Dock'))
        views,keys=c['views'],set(c['cameras'])
        assert 1<=len(views)<=4
        assert {row[0] for row in views}==keys
        assert {cut[1] for cut in c['cuts']}==set(range(len(views)))
        for k,v in c['cameras'].items():
            assert 22<=v['fov']<=97 and math.dist(v['fromPt'],v['to'])>14,k
            assert not v.get('bone') or v['bone']==c['follow']
        assert 120%c['period']==0
        for table in (c['marks'],c['cuts']):
            frames=[t[0] for t in table]
            assert frames==sorted(set(frames)) and frames[0]==0 and frames[-1]<30*c['period']
        stats['pressJobs']+=1
        stats['pressViews']+=len(views)
        stats['pressCuts']+=len(c['cuts'])

def audit_grounds(area,stats):
    # A tree replacement must not leave duplicate crowns or silently
    # remove an old colliding street tree. The game-check additionally
    # loads each UStaticMesh and requires all four levels of detail.
    name=area['name']
    seen=set()
    grove=area['grove']
    assert not any(p[0].startswith('Tree') for p in area['instances'])
    species={'Plane','Lime','Fir','Elm','Hazel','Holly','Fescue'}
    assert {c['type'] for c in grove}==species
    for c in grove:
        key=(c['type'],c['shadow'],c['cull'])
        assert key not in seen and c['cull']>0,key
        seen.add(key)
        plants=np.asarray(c['plants'],dtype=float)
        assert len(plants)>0 and plants.shape[1]==9
        assert np.all(np.isfinite(plants)) and np.all(plants[:,4:7]>0)
        stats['vegetation']+=len(plants)
    if name=='Main':
        assert 'Campus_TreeTrunks' in area['disable'] and 'Campus_PlantingBeds' in area['disable']
        stems={t for t in area['disable'] if t.startswith(('Campus_Avenue','Campus_Tree')) and t!='Campus_TreeTrunks'}
        assert len(stems)==116
        assert all('Campus_Tree'+t in area['disable'] for t in ('Plane','Lime','Fir','Elm'))
        # Reproduce the reported avatar clipping spot on the wet line.
        tray=[m for m in area['boxes'] if abs(m[0]+11204.)<1 and abs(m[1]+10035.25)<1.]
        assert len(tray)==1,tray
        base=tray[0]
        assert base[2]+base[5]/2>=108. and base[10:12]==[0,0]
        # The whole player stops at the outside edge of the drain. A
        # clearance at the lip alone misses hands and moving boots.
        assert abs(base[3]-421.)<.02 and abs(base[4]-186.5)<.02
        assert abs(base[1]+10289.+base[4]/2-347.)<.02
        assert 'S12 · base drain' in {part['key'] for part in area['meshes']}
    if name=='Port':
        models={m['key']:m for m in area['meshes']}
        water=[m for k,m in models.items() if k.startswith('Ocean · water ')]
        wake=area['wake'];tug=models[wake['key']]
        assert area.get('tide')==2 and len(water)>=20
        assert sum(q['quads'] for q in water)==177549
        assert tug['motion'][0]==3 and math.dist(wake['at'][:2],tug['center'][:2])<100.
        assert all(abs(q['center'][2]-wake['at'][2])<.1 and q['at']==[0,0,wake['at'][2]] for q in water)
        assert len([k for k in models if k.startswith('Ocean · headland')])==4
        assert len([k for k in models if k.startswith('Ocean · intertidal stone')])==2

def check_staff(site,stats):
    seen=set()
    for person in site['crew']:
        idx=person['patch'];asset=site['meshes'][idx]
        assert idx not in seen and asset['quads']==112 and not asset['motion']
        assert asset['state'][1:]==[256,256] and not asset['shadow']
        assert asset['key'].endswith(person['label']) and asset['at']==person['at']
        assert bool(person['story'])==(person['job']=='Lead')
        assert (person['label']=='반장')==(person['job']=='Lead')
        seen.add(idx)
        if person['job']=='Patrol':continue
        # The body has its own collider. Also check both forearms, reader
        # and helmet against the surrounding walls, rails and furniture.
        x,y,z=person['at']
        hits=0
        for b in site['boxes']:
            if b[9] not in (0,person['story']) or b[12]&4:continue
            if b[2]+.5*b[5]<z+7 or b[2]-.5*b[5]>z+198:continue
            if b[:2]==[x,y] and b[12]==3 and 35<=b[3]<=43 and b[5]>=166:
                hits+=1
                continue
            t=math.radians(b[6])
            dx,dy=x-b[0],y-b[1]
            d=max(0.,abs(dx*math.cos(t)+dy*math.sin(t))-.5*b[3])
            h=max(0.,abs(dy*math.cos(t)-dx*math.sin(t))-.5*b[4])
            assert math.hypot(d,h)>=60.,(person['name'],person['at'],b)
        assert hits==1,person
        stats['staffStances']+=1
    stats['staffVests']+=len(seen)
    if site['name']!='Main':return
    # A portion travels from the rollers into the bed under gravity. It
    # must finish before that portion's next release, below the exposed lip.
    groups=[m for m in site['meshes'] if m['motion'] and m['motion'][0]==11]
    lanes=set()
    for part in groups:
        _,spin,period,phase,vx,vy,dz,no,brake,enable,ramp=part['motion']
        assert (no,brake,enable,ramp)==(12,4096,0,1.88)
        t=math.sqrt(-dz/490.5)
        assert 0.19<t<period and abs(spin)>=250 and 0.<=phase<1.
        x,y,z=part['at']
        x+=vx*t+11046.;y+=vy*t+10289.;z+=dz
        if 'off the drum' in part['key']:
            assert 248.<y<273. and 102.4<z<108.
            assert min(abs(x+280),abs(x+179))<22.
            lanes.add(('tray',x<-229.))
        else:
            assert 'intake regrind' in part['key']
            assert abs(y)<1 and 342.<z<350. and -342.<x<51.
            lanes.add(('feed',round((x+321.)/117.2)))
    assert len(lanes)==6 and len(groups)==38
    stats['chipStreams']+=len(groups)
    # The flotation path is continuous. At shutdown only chips which
    # have already crossed the weir can be in the drop zone.
    rafts=[m for m in site['meshes'] if m['motion'] and m['motion'][0]==12]
    streams=collections.defaultdict(list)
    for raft in rafts:
        _,chute,period,phase,sway,reach,fall,no,brake,power,ramp=raft['motion']
        assert (no,brake,power,ramp)==(12,4096,0,1.88)
        assert 'S12 · flotation' in raft['key']
        x,y,z=raft['at']
        x+=11046.;y+=10289.
        assert y==-639. and abs(z-139.55)<.01 and x in (-881.,-816.,-751.)
        assert abs(sway)<16. and 0<=phase<1. and 13.<period<17.
        assert y+reach-chute==259. and y+reach==296.
        assert 134.<z+fall<134.4
        speed=reach/(period-.35)
        # Use positive-down displacement to find contact with the grid.
        vy=-fall*speed/chute
        dt=(math.sqrt(vy*vy+1962.*(z+fall-100.5))-vy)/981.
        assert .214<dt<.32 and 307.<y+reach+speed*dt<319.
        streams[x].append(phase)
    assert len(streams)==3 and all(len(t)==13 and len(set(t))==13 for t in streams.values())
    stats['washRafts']+=len(rafts)
    crests=[m for m in site['meshes'] if m['motion'] and m['motion'][0]==13]
    assert len(crests)==12
    for r in crests:
        t=r['motion']
        assert t[7:]==[12,4096,0,1.88] and 0<t[2]<1. and 0<t[6]<.4
    assert {'S12 · screen','S12 · rinsed PP'}<={m['key'] for m in site['meshes']}

def audit(root):
    check_films(root)
    stats=collections.Counter()
    check_press(root,stats)
    script=book(root,'Training')
    schedules=script['cycles']
    jobs={c['number']:c for c in script['cases']}
    assert len(jobs)==24 and schedules
    for group in schedules:
        assert sorted(group)==list(range(1,25))
        for start in range(0,24,6):
            row=[jobs[i] for i in group[start:start+6]]
            assert len({c['typeId'] for c in row})==6
            assert [c['facility'] for c in row]==list(range(6))
    voices=book(root,'FloorAudio')
    with (root/'FloorAudio.pcm').open('rb') as f:
        assert f.read(4)==b'SFA1' and voices['rate']==24000
        clips=set()
        for n in ['actions','cells','drives']:
            for v in voices[n]:
                assert v['gain']>0 and v['count']>0
                clips.add((v['offset'],v['count']))
        for i,sz in sorted(clips):
            assert i==f.tell()
            pcm=np.fromfile(f,dtype='<i2',count=sz)
            assert len(pcm)==sz and np.std(pcm)>5
        assert f.tell()==voices['length']==(root/'FloorAudio.pcm').stat().st_size
    wanted=set()
    for name in ['Main','Port']:
        site=book(root,name)
        audit_area(root,site,stats,voices)
        audit_grounds(site,stats)
        if site.get('staffVests'):check_staff(site,stats)
        watch=site['cells']+(book(root,'PressWatch')['press'] if name=='Main' else [])
        seen=set()
        prev=''
        for c in watch:
            label=c['section']
            assert label and c['title'] and c['job']
            assert math.dist(c['at'],c['visitor'])<950.,c['code']
            if label!=prev:
                assert label not in seen
                seen.add(label)
                prev=label
            stats['visitor']+=1
        counts=collections.Counter(c['section'] for c in watch)
        assert len(seen)<=9 and max(counts.values())<=12,counts
        wanted.update((c['number'],x['token']) for c in site['stations'] for x in c['objects'])
    assert wanted=={(a['no'],a['token']) for a in voices['actions']}
    print('PASS',len(schedules),'groups',len(clips),'distinct sounds',dict(stats))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('directory',nargs='?',type=Path,default=Path(__file__).resolve().parents[1]/'Content/FieldData')
    audit(ap.parse_args().directory)
