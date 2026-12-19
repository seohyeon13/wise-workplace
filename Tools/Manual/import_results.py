"""Validate the actual UE checkpoint format using the offline Django importer."""
from pathlib import Path
import argparse
import json
import os
import re
import sys


def check(label):
    assert re.fullmatch(r'[a-zA-Z0-9_-]+',label)
    root=Path(__file__).resolve().parents[2]
    profile=root/'Saved/FieldReview'/label/'Saved/Field'
    sys.path.insert(0,str(root/'Web'))
    os.environ.update(DJANGO_SETTINGS_MODULE='portal.settings', SF_OFFLINE='1',
                      SF_DATA_HOME=str(root/'Saved/FieldReview'/label/'QAWeb'))
    import django
    django.setup()
    from django.core.management import call_command
    from django.db import transaction
    from academy import native, engine
    from academy.tests import new_user

    def read(path):
        return json.loads(path.read_text('utf-8-sig'))

    latest=read(profile/'QATraining.json')
    old=next(d for d in (read(f) for f in sorted((profile/'History').glob('QATraining-*.json'),
             key=lambda f:f.stat().st_mtime_ns,reverse=True)) if d['sheet']==latest['sheet']-1 and d['stage']==5)
    assert latest['stage']==5 and old['types']==latest['types']
    call_command('migrate',interactive=False,verbosity=0)
    with transaction.atomic():
        user=new_user()
        for d,points,passed in [(old,[10,5,10,10,10],False),(latest,[6]*5,True)]:
            submitted=dict(d,key=d['attempt'])
            result=native.finish(user,submitted)
            assert native.finish(user,submitted)==result, 'Duplicate imports must be idempotent'
            paper=engine.describe(engine.owned(user,result['assessment']))
            assert [r['number'] for r in paper['cases']]==d['order']
            assert [r['points'] for r in paper['cases']]==points
            assert paper['minimum']==6 and paper['passed'] is passed and paper['total']==sum(points)
            print('Django verified',d['order'],points,paper['total'],paper['passed'])
        transaction.set_rollback(True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--label',default='PierExam')
    check(**vars(parser.parse_args()))
