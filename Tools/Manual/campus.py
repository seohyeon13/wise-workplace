"""Audit the cooked walking grid and hike between the two sites, both ways."""
import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'Tools'))
from test_field import test


def step(cmd, key='', delay=5, **options):
    return dict(do=cmd, key=key, delay=delay, **options)


def walk(build, label='PierWalk', refresh=False, routes=True):
    plan = [step('log','Init',23),step('snap','Gate'),step('press','M'),
            step('snap','Overview'),step('press','M'),step('audit')]
    if routes:
        plan.append(step('routes'))
    for number, origin, key in [(6, 'A1A', 'Pier'), (7, 'Harbour', 'Factory')]:
        plan.extend([
            step('drill',n=number,delay=8),step('go',origin,12),
            step('log','From'+origin),step('press','M'),step('snap','To'+key),
            step('press','M'),step('hike',key,delay=10,max=3800,jam=110),
            step('log','Inside'+key),step('snap','Inside'+key)
        ])
    plan.append(step('quit'))
    test(plan,build,label,'-Field -FieldLineQA -RenderOffscreen -FieldAllPairs -FieldQAStop',
         '1152x648',360,17,profile='PierWalk',sync=refresh,refresh=refresh)
    log = (ROOT/f'Saved/Logs/Field-{label}.log').read_text('utf8',errors='ignore')
    if routes:
        result=re.search(r'SF_ROUTE_CHECK routes=(\d+).*',log)
        assert result and int(result[1])>=779
        print(result[0])
    for number,key in [(6,'Pier'),(7,'Factory')]:
        assert re.search(fr'SF_CHECK HIKED_{key} act={number:02d} .*stage=2',log)
        assert f'SF_WALK {key} ' in log
    print('Walked to the pier and back into the factory.')


def preview(build, label='PierPlan'):
    """Open the two-type picker, start one type and check the map after a turn."""
    cases=json.loads((ROOT/'Content/FieldData/Training.json').read_text('utf8'))['cases']
    kinds=list(dict.fromkeys(c['category'] for c in cases))
    keys='One Two Three Four Five Six'.split()
    e=keys[kinds.index('전기')]
    f=keys[kinds.index('추락')]
    plan=[step('log','Init',22),step('press','One'),step('press','Seven'),
          step('press',e),step('press',f),step('snap','Types'),
          step('press',f),step('snap','Single'),step('press','Enter',16),step('sheet'),
          step('press','M'),step('snap','Start'),step('press','M'),
          step('drill',n=6,delay=12),step('go','A1A',12),step('press','M'),
          step('snap','Pier'),step('press','M'),
          step('drill',n=7,delay=12),step('go','Harbour',12),step('press','M'),
          step('snap','Factory'),step('quit')]
    test(plan,build,label,'-FieldMenu -RenderOffscreen','1280x720',80,17,profile='PierPreview')
    log=(ROOT/f'Saved/Logs/Field-{label}.log').read_text('utf8',errors='ignore')
    row=next(line.split('SF_BALLOT')[-1] for line in log.splitlines() if 'SF_BALLOT' in line)
    ids=list(map(int,row.split()))
    assert len(ids)==5 and len(set(ids[:4]))==4 and ids[4] in ids[:3],ids
    assert all(cases[i-1]['category']=='전기' for i in ids),ids
    print('Electricity-only exam',ids)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('build')
    cli.add_argument('--label',default='PierWalk')
    cli.add_argument('--refresh',action='store_true')
    cli.add_argument('--no-routes',dest='routes',action='store_false')
    cli.add_argument('--preview',action='store_true')
    args=vars(cli.parse_args())
    if args.pop('preview'):
        preview(args['build'],args['label'] if args['label']!='PierWalk' else 'PierPlan')
    else:
        walk(**args)
