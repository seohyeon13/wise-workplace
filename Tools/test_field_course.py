"""Run a five-site trainee paper in a private, unattended UE profile."""
import argparse
import itertools
import json
import os
import re
import threading
import uuid
from unittest.mock import patch

from field_motion_reel import event as step, jobs, take
from test_field import root, test as run_game
from test_replay_impact import FLAGS


def run(build, walk=False):
    book=json.loads((root/'Content/FieldData/Training.json').read_text('utf8'))
    cases={c['number']:c for c in book['cases']}
    def distance(ids):
        return sum(book['tripMm'][25*a+b] for a,b in zip((0,*ids),ids))
    order=min(itertools.permutations([1,3,12,13,20]),key=distance)
    assert order[0]==1
    types=list(dict.fromkeys(c['typeId'] for c in cases.values() if c['number'] in order))
    key=str(uuid.uuid4())
    label='CourseWalk'+key[:8]
    link=root/'Saved/FieldReview'/label/'link'
    link.mkdir(parents=True)
    save=link/'Training.json'
    first=dict(id=order[0],site=cases[order[0]]['facility'])
    save.write_text(json.dumps(dict(version=3,stage=1,sheet=0,types=types,attempt=key,
                                    order=order,completed=[],current=first)),'utf8')
    (link/'session.json').write_text(json.dumps(dict(mode='resume',case=0,course=key,types=types)),'utf8')
    (link/'playing').touch()
    stations=jobs()
    plan=[step('log','Gate',24),step('sheet'),step('snap','Gate',4)]
    for index,n in enumerate(order):
        tag=f'S{n:02d}'
        ops,_=take(n,stations[n]['objects'],18,set())
        assert [op['do'] for op in ops[:2]]==['drill','enter']
        plan.append(step('await',tag+'Walk',6,page=0,stage=1))
        if walk and index:
            plan.append(step('snap',f'Route{index+1}',3))
        plan.append(step('hike',tag,max=5600,jam=106) if walk else step('enter',delay=8))
        plan.extend([step('await',tag+'Film',5,page=18,stage=2),step('press','Tab',6),
                     step('await',tag+'Brief',3,page=19),step('press','E',9)])
        for op in ops[2:]:
            # S01 tools are on the south edge of a cart. Test the two
            # previously rejected approaches without changing the player yaw.
            if n==1 and op.get('n') in (0,1) and op['do'] in ('hand','tap'):
                token=op['n']
                if op['do']=='hand':
                    if not token:
                        plan.extend([step('jump',at=[-286,145,0],yaw=-90,delay=6),
                                     step('thing',n=0),step('log','BeyondRadius')])
                    plan.append(step('jump',at=[-286,-330,0] if not token else [-435,-149,0],yaw=-90,delay=6))
                else:plan.append(step('thing',n=token,delay=2))
            else:plan.append(op)
        plan.extend([step('align','lead',18),step('press','E',15),step('await',tag+'Sign',2,page=11),
                     step('press','One',6),step('answer',n=0),step('await',tag+'Score',6,page=10,max=180),
                     step('snap',f'Result{index+1}',3),step('press','E',12)])
    plan.extend([step('await','Finish',6,page=13,stage=5),step('snap','Final',5),step('quit')])
    stop=threading.Event()
    def keep_alive():
        while not stop.wait(2):
            (link/'alive').touch()
    worker=threading.Thread(target=keep_alive,daemon=True)
    worker.start()
    try:
        with patch.dict(os.environ,SF_TRAINING_LINK=str(link),SF_TRAINING_SAVE=str(save)):
            run_game(plan,build,label,FLAGS+' -FieldAcademy -FieldQAStop','1152x648',
                     900 if walk else 450,18,profile=label)
    finally:
        stop.set()
        worker.join()
    log=(root/'Saved/Logs'/f'Field-{label}.log').read_text('utf8',errors='replace')
    assert 'SF_NEW_ASSESSMENT gate=' in log and 'drill=1' not in log
    if walk:
        assert 'SF_ROUTE_ART loaded ' in log and 'SF_ROUTE_ART fallback' not in log
        arrivals=re.findall(r'SF_CHECK HIKED_S(\d+) .*?stage=2 ui=18\b',log)
        assert [int(n) for n in arrivals]==list(order),arrivals
    assert 'SF_HAND_END S01 token=0' not in log.split('SF_CHECK BeyondRadius')[0]
    assert 'SF_HAND_END S01 token=0' in log and 'SF_HAND_END S01 token=1' in log
    handovers=re.findall(r'SF_COURSE_RESULT slot=\d+ case=(\d+) points=\d+ position=([^\r\n]+)',log)
    departures=re.findall(r'SF_COURSE_NEXT case=(\d+) position=([^\r\n]+)',log)
    assert [int(i) for i,_ in handovers]==list(order)
    assert [int(i) for i,_ in departures]==list(order[1:])
    assert [p for _,p in departures]==[p for _,p in handovers[:-1]]
    result=json.loads((link/f'result-{key}.json').read_text('utf-8-sig'))
    assert result['practice'] is False and result['key']==key
    assert [r['id'] for r in result['completed']]==list(order)
    assert all(r['mistakes']==0 for r in result['completed'])
    assert json.loads(save.read_text('utf-8-sig'))['stage']==5
    print('Course complete',label,order,distance(order)/1000,'m')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('build')
    parser.add_argument('--walk',action='store_true',help='Follow the guide on foot between all sites.')
    run(**vars(parser.parse_args()))
