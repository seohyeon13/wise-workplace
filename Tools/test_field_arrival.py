"""Verify practice access, playback and the subsequent walk to each worker.

Example: python -B Tools/test_field_arrival.py BUILD NAME 12 22 15
With no case numbers it checks the main site and the yard, in that order.
An unattended fixture enters the zone. No state changes during the walk.
"""
import argparse, json, re, math
from test_field import test,root

def plan(numbers):
    seq=[]
    def action(op,key='',d=0,**kw):
        seq.append(dict(do=op,key=key,delay=d,**kw))
    def key(k,d=4):action('press',k,d)
    def wait(label,num,d):
        action('await',label,d,page=num,max=150)
    action('log','Home',23)
    for i in numbers:
        case=f'S{i:02d}'
        action('drill',n=i,d=12)
        action('log',case+'Approach')
        action('fixtureStep',d=5)
        wait(case+'Play',18,3)
        action('log',case+'Inside')
        key('Tab')
        wait(case+'Before',19,3)
        key('E',19)
        wait(case+'Return',0,1)
        action('log',case+'Check')
        action('pose',case+'Check')
        action('live',case+'OnDuty')
        action('snap',case+'View',2)
        action('hike',case,d=2,max=1820,jam=115)
        action('live',case+'Talk')
        action('snap',case+'Near',1)
        action('roster')
    action('log','EndCheck')
    action('quit')
    return seq

def verify(build,name,numbers):
    area=root/'Builds'/build/'Windows/SafeFactoryUE/Content/FieldData'
    stations={s['number']:s for district in ('Main','Port') for s in
              json.loads((area/(district+'.json')).read_text('utf8'))['stations']}
    raw=(root/'Saved/Logs'/('Field-'+name+'.log')).read_text('utf8',errors='replace')
    assert 'SF_CHECK TIMEOUT' not in raw
    markers=[]
    for n in numbers:
        tag=f'S{n:02d}'
        def event(suffix):
            line=re.search('SF_CHECK '+tag+suffix+r' act=(\d+) epoch=\d+ stage=(\d+) ui=(\d+) .+?X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+) yaw=([-\d.]+)',raw)
            assert line,(tag,suffix)
            return tuple(map(int,line.group(1,2,3))),tuple(map(float,line.group(4,5,6,7)))
        assert event('Approach')[0]==(0,1,0),tag
        state,_=event('Inside')
        assert state==(n,2,18),(tag,state)
        state,actual=event('Check')
        assert state==(n,2,0),(tag,state)
        landing=stations[n]['arrival']
        desired=landing['at']
        assert math.hypot(actual[0]-desired[0],actual[1]-desired[1])<3.,(tag,actual,desired)
        assert abs(actual[2]-desired[2]-90.)<7.,(tag,actual,desired)
        assert abs((actual[3]-landing['yaw']+180.)%360.-180.)<2.,(tag,actual,landing)
        assert re.search(f'SF_SHIFT {tag}OnDuty id={n} live=1 .*?hold=0',raw),tag
        assert re.search(f'SF_CHECK HIKED_{tag} act={n:02d}',raw),tag
        assert re.search(f'SF_SHIFT {tag}Talk id={n} live=1 .*?near=1',raw),tag
        markers.append(tag)
    print('Arrival, replay, active worker, conversation range',len(markers),markers)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('build')
    ap.add_argument('name')
    ap.add_argument('ids',nargs='*',type=int)
    ap.add_argument('--fps',type=int,default=14)
    ap.add_argument('--width',type=int,default=960)
    ap.add_argument('--report',action='store_true')
    args=ap.parse_args()
    assert re.fullmatch('[A-Za-z0-9]{2,33}',args.name)
    assert re.fullmatch(r'\d{8}-\d{6}',args.build)
    assert args.build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    assert 12<=args.fps<=30 and 768<=args.width<=1920 and args.width%32==0
    ids=sorted(args.ids or range(1,25),key=lambda n:n in (6,17,21,24))
    assert len(set(ids))==len(ids)and all(1<=k<=24 for k in ids)
    if not args.report:
        test(plan(ids),args.build,args.name,'-FieldMenu -FieldMovies -FieldLineQA -FieldQAStop',
             f'{args.width}x{args.width*9//16}',fps=args.fps,seconds=1480,profile='Arrive')
    verify(args.build,args.name,ids)
