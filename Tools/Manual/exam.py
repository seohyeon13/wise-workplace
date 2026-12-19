"""Play two full native papers in a dedicated unattended profile.

The first scores 45 with one 5, the second scores 30 with five 6s. Capture
the type selector, both results and the map at each handover.
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
from test_field import test
from field_motion_reel import event as e, jobs, take

FLAGS = '-FieldMenu -FieldLineQA -FieldPersistQA -FieldSeed=693 -RenderOffscreen'
DB = json.loads((ROOT/'Content/FieldData/Training.json').read_text('utf8'))
CASES = {c['number']:c for c in DB['cases']}
CATEGORIES = list(dict.fromkeys(c['typeId'] for c in CASES.values()))
WANTED = [x for x in CATEGORIES if next(c for c in CASES.values() if c['typeId']==x)['category'] in ('추락','전기')]
KEYS = 'One Two Three Four Five Six'.split()


def press(k,d=6):
    return e('press', k, d)


def wait(k, page, frames=100):
    return e('await', k, 3, page=page, max=frames)


def play(build, label='PierExam', refresh=False):
    base = ROOT/'Saved/FieldReview'/label/'Saved/Field'
    slot = base/'QATraining.json'
    def run(name, body, first=False):
        full=label+name
        test([e('log','Init',19), *body, e('log','Done',3), e('quit')],
             build,full,FLAGS,'1152x648',430,18,profile=label,
             refresh=refresh and first,sync=refresh and first)
        log=(ROOT/f'Saved/Logs/Field-{full}.log').read_text('utf8',errors='ignore')
        assert 'SF_MANUAL_' not in log or 'SF_MANUAL_END' in log
        return log

    with_picker=(ROOT/'Content/FieldData/Campus.json').is_file()
    expected_types=WANTED if with_picker else CATEGORIES

    def record():
        data=json.loads(slot.read_text('utf-8-sig'))
        assert data['version']==3 and sorted(data['types'])==sorted(expected_types),data
        draw=data['order']
        assert len(draw)==len(set(draw))==5
        counts=Counter(CASES[n]['typeId'] for n in draw)
        if with_picker:
            assert sorted(counts)==sorted(WANTED) and sorted(counts.values())==[2,3]
        else:
            assert len(counts)==5
        return data

    if with_picker:
        run('Select',[press('One'),wait('Types',24),press('Seven'),
            *[press(KEYS[CATEGORIES.index(x)]) for x in WANTED],e('snap','Types',6),
            press('Enter',16),e('sheet'),press('M'),e('snap','Plan',4),press('M')],True)
    else:
        run('Select',[press('One',16),e('sheet'),press('M'),e('snap','Plan',4),press('M')],True)
    stations=jobs()
    for attempt in (0,1):
        previous=record()
        scores=([10,5,10,10,10],[6]*5)[attempt]
        body=[press('Six',16),e('sheet')]
        for pos,number in enumerate(previous['order']):
            tag=f'S{number:02}'
            body += [wait(tag+'Entrance',0),e('log','At'+tag),press('M'),
                     e('snap',f'Map{pos+1}',3),press('M')]
            ops,_ = take(number,stations[number]['objects'],18,set())
            assert ops.pop(0)['do']=='drill'
            first=next(j for j,row in enumerate(ops) if row['do']=='answer')
            ops[first:first]=[e('answer',n=1,delay=2) for _ in range(10-scores[pos])]
            body += ops
            body += [e('align','lead',18),press('E',15),wait(tag+'Sign',11),
                     press('One'),e('answer',n=0),wait(tag+'Result',10,180),press('E',12)]
        body += [wait('Finish',13),e('snap','Grade',4)]
        if attempt==0:
            body += [press('Nine',15),wait('Retake',0),e('sheet')]
        log=run(['Fail','Pass'][attempt],body)
        rows=[(int(i),int(s)) for i,s in re.findall(r'SF_HANDOVER case=(\d+) total=\d+ points=(\d+)',log)]
        assert rows==list(zip(previous['order'],scores)),rows
        assert f'SF_ASSESSMENT_DONE score={sum(scores)} pass={attempt}' in log
        after=record()
        if not attempt:
            assert after['attempt']!=previous['attempt'] and after['completed']==[] and after['stage']==1
        else:
            assert after['stage']==5 and len(after['completed'])==5
        print('paper',attempt+1,'cases and scores',rows,flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('build')
    cli.add_argument('--label',default='PierExam')
    cli.add_argument('--refresh',action='store_true')
    play(**vars(cli.parse_args()))
