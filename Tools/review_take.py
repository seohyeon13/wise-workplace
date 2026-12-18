"""Append a complete pair of timed UE takes. Render the gallery once, without resampling."""
from pathlib import Path
from datetime import date
import sys,json,runpy,struct,hashlib
root=Path(__file__).resolve().parents[1]
where=root/'Review'
saved=root/'Saved'
source=root/'SourceArt/Press/Crew'
def read(f):return json.loads(f.read_text('utf8'))
def kind(t):
    return next((kind for key,kind in [('crewLog','log-views'),('crewDeck','deck-views'),('crewFocus','focus-views'),('crewGrip','grip-views'),('crewPhase','phase-views'),('crewDrive','drive-views'),('crewGate','gate-views'),('crewGuard','guard-views'),('crewShop','shop-views'),('crewDemo','demo-views')] if t.startswith(key)),'views')
def append(before,after,label,summary):
    file=where/'history.json'
    records=read(file)
    prior={(r['before'],r['after']) for r in records}
    assert before.isidentifier() and after.isidentifier() and kind(before)==kind(after)
    tags={row[0]:row for row in read(source/(kind(before)+'.json'))}
    def frames(take):
        raw=read(saved/(take+'_poses.json'))
        return {v[0]:v[1:] for v in raw}
    a,b=frames(before),frames(after)
    assert len(b)>0 and set(b).issubset(a), (before,after,set(b)-set(a))
    log=[];extras=[]
    for tag in b:
        assert a[tag]==b[tag],(tag,a[tag],b[tag])
        k,t,eye,aim,fov,title=tags[tag]
        names=[v+'_'+tag for v in (before,after)]
        content=[(where/(v+'.png')).read_bytes() for v in names]
        assert all(c[:4]==b'\x89PNG' and len(c)>20000 for c in content),names
        w,h=struct.unpack('>II',content[0][16:24])
        assert content[0][16:24]==content[1][16:24] and w>=900 and h>=500
        changed=content[0]!=content[1]
        log.append(dict(names=names,seconds=t,fov=fov,matched=True,changed=changed,pose=b[tag],
             sha256=[hashlib.sha256(v).hexdigest() for v in content]))
        if tuple(names) not in prior and changed:
            detail=f'가동 {t}초, 시야각 {fov}°. '+summary
            extras.append(dict(before=names[0],after=names[1],title=label+' · '+title,details=detail,play=True,angles=None,date=str(date.today())))
    (where/(after+'-comparison.json')).write_text(json.dumps(log,indent=1),'utf8')
    if extras:
        tmp=file.with_suffix('.tmp')
        tmp.write_text(json.dumps(records+extras,ensure_ascii=False,indent=2),'utf8')
        tmp.replace(file)
    r=(records+extras)[-1]
    sys.argv=['review',r['before'],r['after'],r['title'],r['details'],'--play']
    runpy.run_path(str(root/'Tools/review.py'))
    print(before,after,len(log),'matched',sum(int(r['changed']) for r in log),'different',len(extras),'added')
if __name__=='__main__':append(*sys.argv[1:])
