"""Build private, disposable sample records from the project's own offline grader."""
import datetime
import json
import os
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[2]
tmp = root/'Saved/UEPicker'
tmp.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root/'Web'))
os.environ.update(SF_DATA_HOME=str(tmp), SF_OFFLINE='1', DJANGO_SETTINGS_MODULE='portal.settings',
                  DJANGO_SECRET_KEY='local-demo-only-not-saved')
import django
from django.conf import settings
settings.DATABASES['default']['NAME']=':memory:'
django.setup()
from django.core.management import call_command
from django.core.serializers.json import DjangoJSONEncoder
from academy import native, book, engine, report_agent
from academy.tests import new_user
from academy.test_native import payload,sample
call_command('migrate',interactive=False,verbosity=0)
owner = new_user()

def synthetic(label, cases, day):
    result=native.finish(owner,payload(*cases))
    exam=engine.describe(engine.owned(owner,result['assessment']))
    exam['id']=label
    exam['started']=exam['updated']=f'2026-12-{day:02d}T04:10:00Z'
    return result, exam

def review(row,bit):
    row.update(reasons=1,mistakes=1)
    reason=book.goal(book.CASES[row['id']],bit)['reason']
    row['events'].insert(-3,dict(kind='fault',id=2,bit=bit,choice=(reason['index']+1)%3))

def hint(row):
    row['mistakes']+=1
    row['pod']=[dict(question='누구에게 먼저 말을 걸면 될까요?',answer='현장에 있는 작업자와 먼저 대화해 보세요.',
                     basis='현장 기록',ai=False)]
    row['events'].insert(0,dict(kind='hint',id=0,bit=0))

schedule=next(s for s in sorted(native.CATALOGUE) if 20 in s)
items=[sample(n) for n in schedule]
wood=items[schedule.index(20)]
review(wood,2)
hint(wood)
result, main=synthetic('exam',items,16)
draft=report_agent.draft(owner,result['assessment'])
draft['draft']['assessmentId']='exam'
answers=dict(author='교육생',feeling='울타리를 먼저 집어도 설치할 때에는 안전콘의 위치를 먼저 확인해야 했다.',
             reason='현장의 안내를 통해 난로 주변에 접근하는 사람과 작업 공간을 구분할 필요를 확인했다.',
             future='다시 연습할 때는 점검 수첩에서 남은 조치와 먼저 해야 하는 일을 확인하겠다.')
doc=report_agent.publish(owner,draft['id'],dict(version=0,**answers))
for k in ('final','draft'):
    doc[k]['assessmentId']='exam'
    doc[k]['createdAt']='2026-12-16T04:13:00Z'
doc['id']='demo'
doc['editions'][0]['issued']='2026-12-16T04:15:00Z'
doc['final']['writtenAt']='2026-12-16'
practice=sample(1)
review(practice,book.STOP)
hint(practice)
_,one=synthetic('practice',[practice],17)
retry=[sample(n) for n in schedule]
critical=next(c for c in retry if book.CASES[c['id']]['sif'])
critical.update(mistakes=10,choices=10)
critical['events'][:0]=[dict(kind='fault',id=0,bit=0) for _ in range(10)]
_,miss=synthetic('retry',retry,15)
assert main['total']==58 and main['passed'] and one['total']==8 and not miss['passed']
output=dict(catalogue=book.public_catalogue(),exams=dict(exam=main,practice=one,retry=miss),report=doc)
(tmp/'example.json').write_text(json.dumps(output,cls=DjangoJSONEncoder,ensure_ascii=False),'utf8')
print('Generated offline samples',schedule,[(k,v['total'])for k,v in output['exams'].items()])
