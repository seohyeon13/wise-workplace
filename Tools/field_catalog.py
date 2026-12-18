"""Compile the Korean offline directory using the game's data and camera tracks.

Running 'shots' uses an isolated profile. 'render' turns the verified frames into
one self-contained HTML page. No connections or local file reads at runtime.
"""
from pathlib import Path
from io import BytesIO
import base64,json,re,sys,hashlib
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
FIELD=ROOT/'Content/FieldData'
TESTS=ROOT/'Saved/FieldReview/Tests'
REVIEW=ROOT/'Review'
GROUPS=('Main','Port')
KEYS=['One','Two','Three','Four','Five','Six','Seven','Eight','Nine']
def data(p):return json.loads(p.read_text('utf-8-sig'))

def catalogue():
    guide=data(FIELD/'Training.json')
    floors=guide['floors']
    rows=[]
    jobs=[]
    extras=data(FIELD/'PressWatch.json')['press']
    for group in GROUPS:
        doc=data(FIELD/(group+'.json'))
        cells=doc['cells']+(extras if group=='Main' else [])
        sections=[]
        for i,c in enumerate(cells):
            section=c['section']
            if section not in sections:sections.append(section)
            ix=sections.index(section)+1
            code=c['code']
            period=c['period']
            shots=[]
            for j,view in enumerate(c['views']):
                if 'clip' in c:
                    spans=[(b,c['cuts'][i+1][0] if i+1<len(c['cuts']) else 30*period) for i,(b,v) in enumerate(c['cuts']) if v==j]
                    assert spans,(code,j)
                    lo,hi=max(spans,key=lambda x:x[1]-x[0])
                else:
                    lo=view[2]
                    hi=c['views'][j+1][2] if j+1<len(c['views']) else 30*period
                seconds=round((lo*.53+hi*.47)/30.,3)
                shots.append(dict(label=view[1],t=seconds))
            key=code.replace('-','')
            index=sum(o['section']==section for o in cells[:i])
            rows.append(dict(id=code,key=key,plant=c['plant'],site=group,section=section,
                phase=ix,position=index,title=c['title'],job=c['job'],period=period,
                line='clip' in c,marks=c['marks'],shots=shots))
        jobs+=doc['stations']
    assert len(rows)==len(set(r['id']for r in rows))==50
    cases=[]
    labels=data(FIELD/'Shots.json')['sequences']
    train=guide['cases']
    for i,area in enumerate(floors):
        for j,n in enumerate(area['choices']):
            entry=next(v for v in (train.values() if isinstance(train,dict) else train) if v['number']==n)
            station=next(d for d in jobs if d['number']==n)
            code=f'S{n:02d}'
            props=[o['name']for o in station['objects'] if o['take']]
            steps=list(dict.fromkeys(o['label']for o in station['objects'] if not o['take']))
            lines=labels[code]['lines']
            cases.append(dict(id=code,plant=area['code'],title=entry['name'],role=' / '.join(k['speaker'] for k in [station]+station.get('also',[])),
                incident=entry['caseTitle'],area=entry['area'],group=entry['category'],
                path=[3,i+1,j+1],props=props,targets=steps,story=[s for _,s in lines]))
    assert len(cases)==24
    # The wash line feeds FL-12. Its two close cameras show material at the
    # grinder while the operator at the balance is putting the jar away.
    feed=next(r for r in rows if r['id']=='FL-12')
    incident=next(r for r in cases if r['id']=='S12')
    assert incident['plant']==feed['plant']
    incident['details']=[]
    for label,name,desc in [
            ('배출구','분쇄물 배출구','롤러 아래에서 잘린 수지 조각이 받침대로 떨어집니다.'),
            ('절단면','PP보드 절단면','얇은 칸막이가 두 겹의 판을 연결합니다. 잘린 가장자리에서 빈 통로를 볼 수 있습니다.')]:
        i=next(i for i,x in enumerate(feed['shots']) if x['label']==label)
        feed['shots'][i].update(name=name,detail=desc)
        incident['details'].append(dict(id=feed['id'],frame=i+1,name=name))
    return dict(plants=floors,jobs=rows,cases=cases)

def make_shots(site,name,build,width,subset):
    from test_field import test
    assert re.fullmatch(r'\d{8}-\d{6}',build)
    if build in (ROOT/'Play-SafeFactory.cmd').read_text('ascii'):
        raise RuntimeError('Use a private test archive for captures')
    assert re.fullmatch(r'[a-zA-Z0-9]{3,32}',name)
    catalog=catalogue()
    rows=[r for r in catalog['jobs'] if r['site']==site and (not subset or r['id'] in subset)]
    assert rows
    ops=[]
    def step(op,key='',delay=0,**kw):ops.append(dict(do=op,key=key,delay=delay,**kw))
    step('log','Home',19)
    step('press','Two',3)
    step('press',KEYS[GROUPS.index(site)],11)
    expected={}
    for row in rows:
        c=row['id']
        for j,v in enumerate(row['shots'],1):
            key=row['key']+'V'+str(j)
            step('cellshot',c,8 if j==1 else 2,n=j)
            step('lineclip' if row['line'] else 'work',t=v['t'],delay=4)
            step('watchlog',key,0,cell=c)
            step('snap',key,1)
            expected[key]=(c,j)
    step('log','Done',2)
    step('quit')
    test(ops,build,name,'-FieldMenu -FieldLineQA',
             f'{width}x{round(width*9/32)*2}',max(400,8*len(expected)),15,profile='Catalogue')
    log=(ROOT/'Saved/Logs'/('Field-'+name+'.log')).read_text('utf8',errors='replace')
    seen={m[0]:(m[1],int(m[2]))for m in re.findall(r'SF_LOOK (\w+) (\S+) view=(\d+) ',log)}
    missing=[key for key in expected if seen.get(key)!=expected[key] or not (TESTS/name/(key+'.png')).exists()]
    assert not missing,missing
    print('Checked',len(rows),'jobs,',len(expected),'camera positions')

def incident_samples(seq):
    a=[t for t,_ in seq['lines']]+[seq['duration']]
    times=[round(t+.49*(a[i+1]-t),3)for i,t in enumerate(a[:-1])]
    # Use visible moments from the timed shot, including the slow-motion
    # sections. Keep each capture inside its own caption interval.
    scene=int(seq['id'])
    moments={1:10.20,2:9.62,3:10.39,4:10.26,5:10.24,6:10.43,7:10.62,
        8:10.08,9:9.142,10:10.35,11:9.61,12:9.34,13:10.2,14:9.57,15:9.91,
        16:10.55,17:10.52,18:10.99,19:9.69,20:9.86,21:9.147,22:9.1,23:9.57,24:10.325}
    times[-1]=moments[scene]
    takes={1:[1.33,3.91,8.33],4:[1.53,3.89,8.22],7:[1.09,3.75,6.57,8.69],
           8:[1.36,4.72,7.83],12:[2.11,4.28,8.36],20:[1.98,4.94,8.4],23:[1.63,4.65,8.36]}
    if scene in takes:times[:-1]=takes[scene]
    assert len(times)==len(a)-1 and all(a[i]<=t<a[i+1]for i,t in enumerate(times))
    return times
def rehearse(site,name,build,width,subset):
    from test_field import test
    assert re.fullmatch(r'\d{8}-\d{6}',build)
    assert build not in (ROOT/'Play-SafeFactory.cmd').read_text('ascii')
    assert re.fullmatch(r'[A-Za-z0-9]{2,32}',name)
    allscripts=data(FIELD/'Shots.json')['sequences']
    rows=[r for r in catalogue()['cases'] if (site=='Port')==(r['plant']=='Y1') and (not subset or r['id'] in subset)]
    assert rows
    ops=[]
    def step(op,key='',delay=0,**kw):ops.append(dict(do=op,key=key,delay=delay,**kw))
    step('log','Ready',25)
    for r in rows:
        key=r['id'];n=int(key[1:])
        seq=allscripts[key]
        primary=incident_samples(seq)
        step('drill',delay=7,n=n)
        step('enter','gate',delay=9)
        step('quiet',delay=1,n=1)
        # One viewpoint per subtitle and timing probes near the physical
        # contact, so a caption change cannot hide a broken pose.
        snaps={t:key+'V'+str(k+1) for k,t in enumerate(primary)}
        impact=seq['impact']
        times=[impact-.72,impact-.11,impact+.23,impact+.63,impact+1.1,12.41]
        for k,t in enumerate(times):
            if min(abs(x-t)for x in snaps)>.18:snaps[t]=key+'K'+str(k+1)
        for t,filename in sorted(snaps.items()):
            step('seek',filename,delay=4,t=t);step('snap',filename,0)
        step('quiet',n=0,delay=2)
        step('press','Tab',7)
        step('snap',key+'Before',1)
        step('press','E',8)
        step('snap',key+'Duty',1)
        if n==21:
            # The person moving the welder stands at the isolation point
            # until the in-person stop request. Check the occupied position
            # first. Then check every player stance after the handover.
            step('jump',at=[-4019.4,844.,0.],yaw=-90.,delay=11)
            step('obstacle','WelderOccupied',at=[-4019.4,642.,0.],center=[-4019.4,700.9,82.],
                 half=[20.,18.,82.],max=34,delay=5)
            step('snap','WelderOccupied',2)
            step('align','worker',11)
            step('press','E',26)
            step('press','One',6)
            step('answer',n=0,delay=4)
            step('await','WelderIdle',page=10,max=247,delay=2)
            step('press','E',9)
            step('log','WelderRetired',2)
            step('snap','WelderRetired',2)
        step('clearance')
    step('log','Done',2)
    step('quit')
    expected=[o['key']for o in ops if o['do']=='snap']
    test(ops,build,name,'-FieldMenu -FieldLineQA -FieldMovies',
          f'{width}x{round(width*9/32)*2}',max(480,9*len(expected)),16,profile='Catalogue')
    folder=TESTS/name
    assert all((folder/(k+'.png')).is_file() for k in expected)
    log=(ROOT/'Saved/Logs'/('Field-'+name+'.log')).read_text('utf8',errors='replace')
    spaces=re.findall(r'SF_SPACE active=(\d+) checked=([1-9]\d*) .*cramped=0',log)
    assert {int(i)for i,count in spaces}=={int(r['id'][1:])for r in rows},spaces
    if 'S21' in {r['id'] for r in rows}:
        assert re.search(r'SF_CHECK WelderRetired act=21 .*?mask=128 ',log)
        stopped=re.search(r'SF_OBSTACLE WelderOccupied gap=([.\d]+) r=([.\d]+)',log)
        assert stopped and -.35 <= float(stopped[1])-float(stopped[2]) <= 1.
    assert len(re.findall(r'SF_CHECK SCRUB_S\d+[VK]\d+',log))==sum(1 for q in ops if q['do']=='seek')
    print('Verified',len(rows),'incident scenes and',len(expected),'in-game frames')


def trace_catalogue(cat):
    for segment,prefix in [('jobs','Roster'),('cases','Dramas')]:
        for site in GROUPS:
            path=prefix+site
            folder=TESTS/path
            log=(ROOT/'Saved/Logs'/('Field-'+path+'.log')).read_text('utf8',errors='replace')
            assert 'SF_CHECK END ' in log and 'SF_CHECK TIMEOUT' not in log,path
            rows=[r for r in cat[segment] if (site=='Port')==(r['plant']=='Y1')]
            if segment=='jobs':
                seen={m[0]:m[1:] for m in re.findall(r'SF_LOOK (\w+) (\S+) view=(\d+) auto=(\d+) t=([\d.]+) phase=(.+?) speed=',log)}
                for row in rows:
                    for j,v in enumerate(row['shots'],1):
                        key=row['key']+'V'+str(j)
                        slot=seen[key]
                        assert slot[:3]==(row['id'],str(j),'0'),(key,slot)
                        assert abs(float(slot[3])-v['t'])<.041,(key,slot,v)
                        phase=next(mark for t,mark in reversed(row['marks']) if t<=v['t']*30.)
                        assert slot[4]==phase,(key,slot,phase)
            else:
                seen=dict(re.findall(r'SF_CHECK SCRUB_(S\d+V\d+) act=(\d+) .*?ui=18\b',log))
                track=ROOT/'Saved/FieldReview/Catalogue/Saved/FieldReview/Tests'/(path+'.json')
                times={a['key']:a['t']for a in data(track)['play'] if a['do']=='seek'}
                shots=data(FIELD/'Shots.json')['sequences']
                for r in rows:
                    for j,stamp in enumerate(incident_samples(shots[r['id']]),1):
                        key=r['id']+'V'+str(j)
                        assert int(seen[key])==int(r['id'][1:]) and times[key]==stamp,(key,stamp)
            print(path,len(rows),'matched game timing')

def render():
    cat=catalogue()
    trace_catalogue(cat)
    template=Path(__file__).with_suffix('.html').read_text('utf8')
    buckets=[]
    total=0
    used=set()
    report={}
    for tab in ('jobs','cases'):
        for r in cat[tab]:
            c=r['id']
            site='Port' if r['plant']=='Y1' else 'Main'
            folder=TESTS/(('Roster' if tab=='jobs' else 'Dramas')+site)
            views=r.get('shots') or r['story']
            photos=[]
            assert re.fullmatch(r'[A-Z]{1,2}-?\d{2}',c),c
            prefix=r.get('key',c)
            report[c]=[]
            for j,_ in enumerate(views,1):
                key=prefix+'V'+str(j)
                path=folder/(key+'.png')
                with Image.open(path) as src:
                    assert src.width>=960 and abs(src.width*9/src.height-16)<.06,(key,src.size)
                    file=BytesIO()
                    src.convert('RGB').save(file,'WEBP',quality=87,method=3)
                raw=file.getvalue()
                assert len(raw)>3200,key
                digest=hashlib.sha256(raw).hexdigest()
                assert digest not in used,('identical frame',key)
                used.add(digest)
                photos.append('data:image/webp;base64,'+base64.b64encode(raw).decode('ascii'))
                report[c].append(str(path.relative_to(TESTS)))
                total+=1
            buckets.append('<script id="imgs-'+c+'" type="application/json">'+json.dumps(photos,separators=(',',':'))+'</script>')
    assert total==264,total
    payload=json.dumps(cat,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    page=template.replace('__DATA__',payload).replace('__PHOTOS__','\n'.join(buckets))
    assert page.count('data:image/webp;base64,')==total
    assert 'http://' not in page.replace('http://www.w3.org/2000/svg','') and 'https://' not in page
    dest=REVIEW/'Field-Work.html'
    temp=dest.with_suffix('.html.part')
    temp.write_text(page,'utf8',newline='\n')
    temp.replace(dest)
    (TESTS/'CaptureIndex.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
    print(len(report),'entries,',total,'verified stills,',round(dest.stat().st_size/1e6,2),'MB',dest)


def cli():
    if sys.argv[1] in ('shots','films'):
        args=sys.argv[2:]
        fn=make_shots if sys.argv[1]=='shots' else rehearse
        fn(args[0],args[1],args[2],int(args[3]),args[4:])
    elif sys.argv[1]=='list':
        o=catalogue()
        print('Cases',len(o['cases']),o['cases'][0])
        for group in GROUPS:
            rows=[r for r in o['jobs']if r['site']==group]
            print(group,len(rows),sum(len(r['shots'])for r in rows))
            print(' '.join(c['id']+'('+str(c['phase'])+')' for c in rows))
    elif sys.argv[1]=='render':render()
    else:raise ValueError(sys.argv[1])

if __name__=='__main__':cli()
