"""Audit the case IDs, runtime data ranges, animation channels and matching sites.
Works on Content/FieldData itself or on the directory shipped in a Windows build.
"""
from pathlib import Path
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import argparse,json,hashlib,collections,re,math
import numpy as np
def read(path):
    return json.loads(path.read_text('utf8'))
def check(root):
    assert (root/'Shots.sfmesh').read_bytes()[:4]==b'SFM4'
    book=read(root/'Training.json')
    sites=[read(root/(n+'.json')) for n in ['Main','Port']]
    shots=read(root/'Shots.json')
    d=shots['sequences']
    assert len(d)==24
    assert {e['number'] for area in sites for e in area['stations']}==set(range(1,25))
    assets=shots['meshes']
    # All thirteen descents must reach the landing in screen time, even
    # with the short slowdown at loss of support. S13 lands inside a pipe.
    descents={3,4,5,6,9,10,13,16,17,18,21,22,24}
    landed=set()
    used=collections.Counter()
    rows=[];texts=set();audio=set();extra=collections.Counter()
    for c in book['cases']:
        n=c['number']; key=f'S{n:02d}'
        loc=sites[c['facility']==5]
        station=next(e for e in loc['stations'] if e['number']==n)
        available={q['key'] for q in loc['meshes']}
        v=d[key]
        assert c['id'].upper()==key and n==v['id'] and c['reference']==v['source'],key
        assert key+'-work' in loc['cameras'],key
        assert len(v['players'])>0 and len(v['cuts'])>=3
        duration=v['duration'];fps=v['fps'];count=v['frames']
        if 'stretch' in v:
            at,span,rate=v['stretch']
            assert .2<=rate<=1. and 0.<span<=2. and 0.<at<at+span<duration and not v['hold']
        assert count==int(duration*fps)+1 and duration>=12
        audio_path=root/('Cues/'+key+'.pcm')
        snd=np.fromfile(audio_path,'<i2')
        assert len(snd)==int(duration*24000) and np.max(np.abs(snd))<32500
        assert np.mean(abs(snd))>100 and np.std(snd)>200
        digest=hashlib.sha256(snd.tobytes()).hexdigest()
        assert digest not in audio
        audio.add(digest)
        values=np.fromfile(root/('Cues/'+key+'.pose'),'<f')
        assert len(values)==v['samples'] and np.isfinite(values).all() and values.nbytes<=16000000
        spans=[]
        def track(thing,width):
            k=thing['data'];end=k+count*width
            assert k>=0 and end<=len(values),(key,thing.get('key'))
            spans.append((k,end))
            return values[k:end].reshape(count,-1)
        def rotations(r):
            assert np.max(np.abs(np.linalg.norm(r,axis=-1)-1.))<.001,key
        def sorted_points(points):
            return points==sorted(set(points))
        stops=v['cuts'];lines=v['lines']
        assert sorted_points([0.]+stops+[duration])
        assert len(lines)==(5 if n==7 else 4) and lines[0][0]==0,key
        assert 0<=lines[-1][0]<=duration-2.
        assert sorted_points([x[0] for x in lines])
        for j,(t,txt) in enumerate(lines):
            dt=(lines[j+1][0] if j+1<len(lines) else duration)-t
            assert re.search('[가-힣]',txt) and dt>2 and len(txt)<53,(key,j,dt,txt)
            assert txt not in texts,(key,txt)
            texts.add(txt)
        cam=track(dict(data=v['camera']),7)
        assert (cam[:,6]>=29).all() and (cam[:,6]<=95).all()
        assert np.min(np.linalg.norm(cam[:,:3]-cam[:,3:6],axis=1))>24.
        assert math.dist(v['focus'][:2],station['worker'][:2])<1550,key
        # Dialogue, pre-incident work and evacuation use their own packed
        # skeletons and attachments. Include them in the contiguous-span audit.
        actors=set()
        before=v['before']
        assert 0<=before['first']<before['last']<=duration and before['rate']>0,key
        assigned={q['actor'] for q in before['people']}
        assert len(assigned)==1+(n==7) and len(station['muster'])==len(assigned),key
        for q in before['people']:
            assert q['role']==v['players'][q['actor']]['role'] and len(q['foot'])==3
            target=station if not q['actor'] or n!=7 else station['also'][0]
            loc=target['worker'] if target is station else target['foot']
            # The baked collision box and dialogue marker are in world space.
            # A hidden contact shadow must never displace a conversation.
            assert math.dist(loc,q['foot'])<=16 and abs(loc[2]-q['foot'][2])<1,(key,loc,q['foot'])
            assert abs(target['talk'][2]-q['foot'][2])<125,(key,q['foot'])
        for who,p in enumerate(v['players']):
            names=p['bones'];actors.add(p['role'])
            assert len(set(names))==len(names) and len(names)>=48
            pose=track(p,7*len(names)).reshape(count,-1,7)
            rotations(pose[:,:,3:])
            assert ('reply' in p)==('retire' in p)==(who in assigned),key
            for part in ('reply','duty','retire'):
                if part in p:
                    extra['actor '+part]+=1
                    segment=track({'data':p[part]},7*len(names)).reshape(count,-1,7)
                    rotations(segment[:,:,3:])
            assert p['end']>=(v.get('hold') or duration),(key,p['role'])
            if 'head' not in names:continue
            head=pose[:,names.index('head'),:3]
            assert np.max(np.std(head,axis=0))>.14,(key,p['role'])
            if n in descents and who in assigned:
                assert not v['hold'],(key,'held mid-fall')
                at,span,rate=v.get('stretch',(v['impact'],0.,1.))
                end=round((duration-(1.-rate)*span)*fps)
                assert end>round((at+.66)*fps)
                floor=106 if n==13 else 0
                for joint in ('head','belt','bootL','bootR','gloveL','gloveR'):
                    xyz=pose[:,names.index(joint),:3]
                    assert 0<xyz[end,2]-floor<45,(key,joint,xyz[end])
                    assert np.linalg.norm(xyz[end]-xyz[end-5])<3.,(key,joint,'unsettled')
                assert head[round(before['last']*fps),2]-head[end,2]>49,(key,'fall')
                landed.add(n)
            for side in ['L','R']:
                for a,b in [('arm','sleeve'),('sleeve','glove'),('thigh','shin'),('shin','boot')]:
                    length=np.linalg.norm(pose[:,names.index(a+side),:3]-pose[:,names.index(b+side),:3],axis=1)
                    assert np.min(length)>17 and np.max(length)<62,(key,a,b,length.min(),length.max())
        if n==3:assert {'Dock_Forklift','Dock_FL01'}<=actors and len(actors)>=3
        for p in v['items']:
            if 'mesh' in p:
                i=p['mesh']
                assert p['key']==assets[i]['key'] and p['key'].startswith(key+' / ')
                used[i]+=1
            elif not p.get('power'):assert p['key'] in available,(key,p['key'])
            if 'data' in p:rotations(track(p,10)[:,3:7])
            for part in ('reply','duty','retire'):
                if part in p:
                    assert p['person'] in assigned,(key,p['key'],part)
                    extra['prop '+part]+=1
                    if part=='duty' and p.get('preparation'):
                        # The pre-incident prop is hidden in the accident clip.
                        # Its only pose was already audited via 'data'.
                        assert p['duty']==p['data'],key
                        if p.get('power'):
                            assert p['key']=='light' and 'mesh' not in p and p['radius']>0
                            assert p['power']>0 and len(p['color'])==3 and min(p['color'])>=0.
                        else:assert 'mesh' in p,key
                        continue
                    rotations(track({'data':p[part]},10)[:,3:7])
            if 'vfx' in p:
                # Flare, fine flame and confined ignition have separate
                # atlas layouts. Each has a bounded lifetime and a distinct seed.
                assert p['vfx'] in range(10) and 0<=p['seed']<635 and 'mesh' in p
                assert 0<=p['begin']<p['end'] and p['end']<30.
                if p['vfx']>=7:assert n in (7,11,19,20)
                if p['vfx']>=8:assert p['end']-p['begin']<=1.26
            if 'curve' in p:
                count_links=p['links']
                assert 'mesh' in p and 2<=count_links<=96 and p['firstZ']<p['lastZ']
                curve=track({'data':p['curve']},10*count_links).reshape(count,count_links,10)
                rotations(curve[:,:,3:7])
                assert np.min(curve[:,:,7:])>.001 and np.max(curve[:,:,7:])<10
                spacing=np.linalg.norm(np.diff(curve[:,:,:3],axis=1),axis=2)
                expected=(p['lastZ']-p['firstZ'])/(count_links-1)
                assert .72*expected < np.min(spacing) and np.max(spacing)<1.34*expected,(key,np.min(spacing),np.max(spacing))
        extent=0
        for a,b in sorted(spans):
            assert a==extent and b>a,(key,a,b,extent)
            extent=b
        assert extent==len(values),key
        rows.append([key,len(stops)+1,len(lines),len(v['players']),len(v['items'])])
    assert sorted(used.keys())==list(range(len(assets))) and max(used.values())==1
    print(len(rows),'cases,',len(texts),'unique Korean captions,',len(audio),'sound tracks,',
          sum(x[1] for x in rows),'shots,',sum(x[3] for x in rows),'skeletal performances,',len(assets),'model groups checked.')
    assert landed==descents,descents-landed
    print(len(landed),'landings and all dialogue anchors checked.')
    print('Auxiliary tracks',dict(extra))
    print('PASS',root)
if __name__=='__main__':
    cmd=argparse.ArgumentParser()
    cmd.add_argument('directory',type=Path,nargs='?',default=Path(__file__).resolve().parents[1]/'Content/FieldData')
    check(cmd.parse_args().directory)
