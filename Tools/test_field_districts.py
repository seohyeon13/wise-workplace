"""Run the four six-site papers through the packaged character and menu.

Example: python -B Tools/test_field_districts.py BUILD QA_NAME 1
Use a new QA_NAME and rerun with 2 .. 4 in order. Only the local rehearsal
save is used. No sync flags, no warps, no direct setting of task progress.
"""
from pathlib import Path
import argparse, json, re
from test_field import root, test
from test_field_hands import review
from field_motion_reel import event,jobs,ordered
from field_catalog import incident_samples,data,FIELD,TESTS
# Reproducible FRandomStream seed. An intentional change to the draw or
# case data must be checked against the 24 IDs before updating the fixture.
SEED=310
SHEETS=[[7,3,2,22,5,24],[1,20,12,16,8,17],[23,14,11,10,9,6],[18,13,4,15,19,21]]
assert sorted(sum(SHEETS,[]))==list(range(1,25))

def prepare(index,stills=False,fps=13):
    stations=jobs()
    shots=data(FIELD/'Shots.json')['sequences']
    paper=SHEETS[index]
    out=[];wanted=set()
    def act(op,label='',d=0,**kwargs):
        out.append(event(op,label,d,**kwargs))
    def key(code,delay):act('press',code,delay)
    def snap(label,d=0):act('snap',label,d)
    def arrive(label,d=1):act('hike',label,d,max=5701,jam=110)
    def after(label,page,d=1,limit=322):act('await',label,d,page=page,max=limit)
    def answer(d):act('answer',d=d,n=0)
    act('log','Home',19)
    key('One',16)
    act('sheet');snap('Gate',2);act('log','StartPaper')
    for pos,n in enumerate(paper):
        tag=f'S{n:02d}'
        if pos==5:
            act('log','FifthReport',1);snap('Fifth',1)
            arrive('LeaveFifth',3)
            after('PhoneRings',12);act('log','Ring',3);snap('Call',1)
            key('E',40);snap('InCall',9);act('log','Voice',2)
            after('AfterCall',0,1,510)
            snap('Return',2);arrive('CallToGate',5);act('log','Transfer',1)
            key('E',round(9*fps))
            act('carcheck','Departed',n=3)
            act('down','G')
            act('down','W',round(10.3*fps))
            snap('Trip',round(4.6*fps))
            act('carcheck','CrossRoad',n=3)
            snap('Street',round(7.4*fps))
            snap('Y1',round(9.3*fps))
            act('log','Parking',round(8.*fps))
            act('up','W')
            act('up','G',round(.6*fps))
            act('carcheck','Parked',n=6,yard=True)
            snap('Seated',round(.32*fps))
            key('E',round(3.*fps))
            act('carcheck','Entry',n=0,yard=True)
            snap('Arrival',2)
        arrive(tag+'In',4);act('log',tag+'Door')
        if stills:snap(tag+'Film')
        # Let the entire cutscene play. 'at' just waits for the clock.
        stamps=incident_samples(shots[tag])
        act('at',t=stamps[-1]-.06);snap(tag+'Contact')
        after(tag+'Rewind',19,1,420)
        snap(tag+'Intro',1);key('E',10)
        act('live',tag+'Far');arrive(tag)
        act('live',tag+'Near');snap(tag+'Near',2)
        key('E',24);act('live',tag+'Face')
        if stills:snap(tag+'Face')
        key('One',6);answer(4)
        if n==7:
            after(tag+'Colleague',0);act('live',tag+'Other')
            arrive('S07B');act('live',tag+'Next');key('E',23)
            snap(tag+'Talk2',1);key('One',5)
        act('live',tag+'Leave',30)
        if stills:snap(tag+'Safe')
        after(tag+'Away',10);key('E',7)
        act('clearance');act('live',tag+'Done')
        done=0
        for item in ordered(n,stations[n]['objects']):
            i=item['token']
            wanted.add((n,i))
            suffix=f'{i:02d}';ident=tag+'_'+suffix
            if not item['take']:done|=1<<i
            last=not item['take'] and item['group']&~done==0
            act('focus',d=2,n=i);arrive(ident)
            act('target',d=11,n=i);act('motor',tag+'Tap'+str(i))
            act('tap',d=2,n=i,fallback=False)
            if last:answer(1)
            if not item['take']:act('exercise',ident,n=i)
            if stills or n in (7,12,21):
                if not item['take']:act('grip',ident,t=1.35,max=210)
                snap(tag+'Grip'+suffix)
            after(ident+'Done',10 if last else 0,3)
            act('checkhand',n=i)
            if last:key('E',9)
        arrive(tag+'Lead');key('E',18);key('One',4)
        answer(5);after(tag+'Signed',10,3);key('E',6)
        snap(tag+'Score',2);act('log',tag+'Result',1)
    act('sheet');snap('Summary',3);act('log','Standing',2);act('quit')
    return out,wanted

def verify(index,name,save,wanted):
    raw=root/'Saved/Logs'/('Field-'+name+'.log')
    log=raw.read_text('utf8',errors='ignore')
    sheet=SHEETS[index]
    choices=[[int(i) for i in s.split()]for s in re.findall(r'SF_BALLOT +([\d ]+)',log)]
    assert choices==[sheet,sheet],choices
    occurred=[int(x) for x in re.findall(r'SF_INCIDENT floor=\d+ case=(\d+) drill=0',log)]
    assert occurred==sheet,occurred
    bounds=re.findall(r'SF_SPACE active=(\d+) checked=([1-9]\d*) .+?cramped=0',log)
    assert [int(i)for i,n in bounds]==sheet,bounds
    route=re.findall(r'SF_CHECK HIKED_(\S+)',log)
    assert len(route)==len(wanted)+3*len(sheet)+2+int(7 in sheet),route
    touch=re.findall(r'SF_POINTER n=(\d+) cursor=\d+ hit=(-?\d+).*?near=(\d+)',log)
    assert len(touch)==len(wanted) and all(x==y and near=='1' for x,y,near in touch),touch
    assert len(re.findall('SF_CHECK OK_ITEM_',log))==len(wanted)
    phases=['SF_CHECK FifthReport','SF_SUPPORT_CALL incoming','SF_CHECK Ring','SF_SUPPORT_CALL answered',
            'SF_CAR_BOARD formal=1','SF_CAR_READY','SF_CAR_EXIT','SF_CAR_ARRIVE formal=1',
            'SF_SUPPORT_DEPART',f'SF_INCIDENT floor=5 case={sheet[-1]:02d}']
    indices=[log.index(p) for p in phases]
    assert indices==sorted(indices),indices
    assert review(raw,wanted)
    saved=data(save)
    rounds=saved['completed']
    assert saved['sheet']==index and saved['stage']==5
    assert [r['id']for r in rounds]==sheet
    assert all(r['mistakes']==0 and r['viewed'] and not r['pack'] and r['trail'][0]==128 for r in rounds)
    archived=TESTS/(name+'-assessment.json')
    archived.write_bytes(save.read_bytes())
    print('Paper',index+1,sheet,len(route),'walks,',len(wanted),'interactions,',sum(int(n)for i,n in bounds),'stance checks. Score 60/60.',flush=True)

def run(build,profile,num,width,fps,stills,report):
    assert build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    assert re.fullmatch(r'\d{8}-\d{6}',build)
    assert re.fullmatch('[A-Za-z0-9]{2,35}',profile)
    assert num in (1,2,3,4) and 720<=width<=1920 and 10<=fps<=30
    name=profile+str(num);index=num-1
    save=root/'Saved/FieldReview'/profile/'Saved/Field/QATraining.json'
    plan,wanted=prepare(index,stills,fps)
    if not report:
        if num==1:assert not save.exists(),'Use a new QA profile'
        else:
            prior=TESTS/(profile+str(num-1)+'-assessment.json')
            assert prior.is_file()and prior.read_bytes()==save.read_bytes(),'Missing verified previous paper'
        flags=f'-FieldMenu -FieldMovies -FieldSeed={SEED} -FieldPersistQA -FieldQAStop -FieldHandTrace -FieldLineQA'
        test(plan,build,name,flags,f'{width}x{round(width*.3125)*2}',seconds=2300,fps=fps,profile=profile)
    verify(index,name,save,wanted)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('build');p.add_argument('profile');p.add_argument('num',type=int)
    p.add_argument('--width',type=int,default=864)
    p.add_argument('--fps',type=int,default=13)
    p.add_argument('--stills',action='store_true')
    p.add_argument('--report',action='store_true')
    run(**vars(p.parse_args()))
