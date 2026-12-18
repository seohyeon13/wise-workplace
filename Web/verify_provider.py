"""Explicit, optional provider test. Uses synthetic game events in RAM only."""
import os,uuid,time
os.environ['DJANGO_SETTINGS_MODULE']='portal.settings'
from django.conf import settings
settings.DATABASES['default']['NAME']=':memory:'
import django
django.setup()
from django.core.management import call_command
from academy import coach,report_agent
from academy.tests import new_user,begin,act,solve
from academy.models import Assessment
from academy.book import BOOK

def probe():
    call_command('migrate',verbosity=0,interactive=False)
    original=coach.ask
    def watch(*args,**kwargs):
        start=time.monotonic()
        try:
            result=original(*args,**kwargs)
            print('Structured fields',list(result),[len(t)for t in result.values()],round(time.monotonic()-start,1),flush=True)
            return result
        except coach.Unavailable as ex:
            print('Status',str(ex)[:20],flush=True)
            raise
    coach.ask=report_agent.ask=watch
    owner=new_user()
    owner.group=0
    owner.papers=[BOOK['cycles'][0].index(7)//6];owner.save()
    s=act(owner,begin(owner),'watch')
    s=act(owner,s,'talk',who=1)
    question={'ticket':str(uuid.uuid4()),'question':'누구와 대화해야 해요?'}
    h=coach.request_hint(owner,s['id'],question)
    s['revision']=coach.receive(owner,s['id'],h)['revision']
    print('Pod',h['source'],h['basis'],h['answer'][:115],flush=True)
    s=act(owner,s,'close')
    end=solve(owner,s)
    d=report_agent.draft(owner,end['id'])
    print('Review',d['draft']['source'],end['total'],d['draft']['overview'],d['draft']['focus'][0]['why'],flush=True)
    final=report_agent.publish(owner,d['id'],{'version':0,'feeling':'세척과 용접이 함께 진행되어 놀랐습니다.',
              'reason':'불티가 번질 위험 때문입니다.','future':'두 작업자가 모두 대피했는지 먼저 보겠습니다.'})['final']
    print('Edition',final['reviewSource'],final['total'],final['review'],flush=True)
    assert final['total']==58
    assert h['source']==d['draft']['source']==final['reviewSource']=='ai'

if __name__=='__main__':probe()
