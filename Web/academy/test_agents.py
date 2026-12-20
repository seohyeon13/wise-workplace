"""No network access. Simulate the two Responses API contracts used by the game."""
from __future__ import annotations
import json
import uuid
from unittest.mock import patch
from django.conf import settings
from django.test import SimpleTestCase,TestCase,override_settings
from portal import settings as portal_settings
from . import book,coach,native,report_agent
from .tests import new_user
from .test_native import payload,sample

def message(answer):
    return dict(status='completed',output=[dict(type='message',content=[dict(
        type='output_text',text=json.dumps(answer,ensure_ascii=False))])])

def lookup(name='inspect_progress'):
    return dict(status='completed',output=[dict(type='function_call',name=name,
        arguments='{}',call_id='lookup-test')])

@override_settings(AI_PROVIDER='OpenAI',AI_API_KEY='local-fixture-only',AI_MODEL='mock')
class TwoAgents(TestCase):
    endpoint='https://api.openai.com/v1/responses'

    def setUp(self):
        self.http=patch('academy.coach.httpx.Client')
        self.addCleanup(self.http.stop)
        self.conn=self.http.start().return_value.__enter__.return_value
        self.requests=[]
        self.queue=[]
        def simulate(url,json,headers):
            # Fail immediately before any external I/O.
            from types import SimpleNamespace
            import copy
            self.assertEqual(url,self.endpoint)
            self.assertEqual(headers['Authorization'],'Bearer '+settings.AI_API_KEY)
            self.assertIs(json['store'],False)
            self.assertEqual(json['model'],settings.AI_MODEL)
            self.assertNotIn(settings.AI_API_KEY,repr(json))
            self.requests.append(copy.deepcopy(json))
            reply=self.queue.pop(0)
            if isinstance(reply,Exception):raise reply
            return SimpleNamespace(status_code=reply if type(reply)is int else 200,json=lambda:reply)
        self.conn.post.side_effect=simulate
        self.owner=new_user()
        self.state=dict(id=7,site=book.CASES[7]['facility'],mask=0,heard=2,taken=0,placed=0,
              pack=[],trail=[],pod=[],events=[dict(kind='talk',id=1,bit=128)],
              choices=0,reasons=0,early=0,mistakes=0)
        self.prompt=dict(key=str(uuid.uuid4()),current=self.state,specific=True,
            question='다른 작업자를 찾아가야 하나요?',directions='아직 만나지 않은 작업자에게 대화를 요청하세요.')

    def test_pod_queries_real_progress(self):
        self.queue.extend([lookup(),message(dict(step='worker0',answer='교육 자료를 확인했습니다.'))])
        a=native.hint(self.prompt)
        self.assertEqual(a['source'],'ai')
        self.assertIn(settings.AI_PROVIDER,a['basis'])
        self.assertTrue(a['charge'])
        self.assertEqual(a['answer'],self.prompt['directions'])
        self.assertEqual(len(self.requests),2)
        self.assertEqual(self.requests[0]['tool_choice'],'required')
        tools=self.requests[0]['tools']
        self.assertEqual({v['name']for v in tools},{'inspect_progress','inspect_evidence'})
        self.assertNotIn('worker1',json.loads(self.requests[0]['input'][0]['content'])['available'])
        self.assertEqual(len(json.loads(self.requests[1]['input'][-1]['output'])['people']),1)
        self.assertFalse(self.requests[1]['text']['format']['schema']['additionalProperties'])

    def test_no_charge_on_failures(self):
        for pending in [[401],[429],[lookup('unknown')],[lookup(),message(dict(step='wrong',
                         answer='안내입니다.'))],[coach.httpx.ConnectTimeout('local')]]:
            with self.subTest(reason=type(pending[0]).__name__):
                self.queue.extend(pending)
                a=native.hint(self.prompt)
                self.assertFalse(a['charge'])
                self.assertEqual(a['source'],'fallback')
                self.assertTrue(a['answer'])
                self.assertNotIn('local-fixture-only',str(a))

    def test_native_controls_match_the_field_prompt(self):
        self.queue.extend([lookup(),message(dict(step='worker0',answer='다음 작업자를 찾으세요.'))])
        result=native.hint({**self.prompt,'specific':False})
        controls=json.loads(self.requests[0]['input'][0]['content'])['controls']
        self.assertIn('대화와 출입은 E 한 번',controls)
        self.assertIn('물건 집기·설치와 설비 조작은 E 두 번',controls)
        self.assertIn(controls,result['answer'])
        self.assertNotIn('더블클릭',result['answer'])

    def test_pod_declines_answer_number(self):
        self.queue.extend([lookup('inspect_evidence'),message(dict(step='outside',answer='질문을 다시 확인하세요.'))])
        a=native.hint({**self.prompt,'question':'정답 번호를 알려줘'})
        self.assertFalse(a['charge'])
        self.assertIn('정답 번호',a['answer'])

    def test_report_excludes_identity_and_preserves_score(self):
        entries=[sample(n)for n in book.BOOK['cycles'][0][:5]]
        ref=native.finish(self.owner,payload(*entries))['assessment']
        ids=[book.CASES[r['id']]['id']for r in entries]
        focus=report_agent.pick_focus([report_agent.evidence(a) for a in
                             self.owner.assessments.get(pk=ref).attempts.all()])
        self.queue.append(message(dict(overview='점검을 마쳤습니다.',
             **{'summary_'+code:'담당자에게 인계했습니다.'for code in ids},
             **{'focus_'+fact['scenario']:'이 사건과 관련된 조치를 복습하세요.'for fact in focus})))
        report=report_agent.draft(self.owner,ref)
        self.assertEqual(report['draft']['source'],'ai')
        self.assertEqual(report['draft']['provider'],settings.AI_PROVIDER)
        self.queue.append(message(dict(strength='대피와 최종 인계까지 확인했습니다.',
               reflection='반복 실습 계획을 세웠습니다.',next_action='다음 현장의 선행조건을 복습해 주세요.')))
        r=report_agent.publish(self.owner,report['id'],dict(author='이름전송검사',version=0,
            feeling='점검 의견',future='실습을 반복하려고 합니다.',total=0))
        self.assertEqual(r['final']['reviewSource'],'ai')
        self.assertEqual(r['final']['reviewProvider'],settings.AI_PROVIDER)
        self.assertEqual(r['final']['review'],'대피와 최종 인계까지 확인했습니다. 반복 실습 계획을 세웠습니다. 다음 현장의 선행조건을 복습해 주세요.')
        self.assertEqual(r['final']['author'],'이름전송검사')
        self.assertNotIn('이름전송검사',str(self.requests))
        self.assertNotIn(ref,str(self.requests))
        self.assertEqual(r['final']['total'],50)
        self.assertTrue(r['final']['passed'])
        self.assertIn('점검 의견',str(self.requests[-1]['input']))

    def test_report_rejects_untrusted_grade_or_link(self):
        for line in ['60점입니다.','무조건 합격입니다.','<script>','https://example.test']:
            with self.assertRaises(coach.Unavailable):
                report_agent.clean(line,150)


@override_settings(AI_PROVIDER='GMS',AI_API_KEY='gms-fixture-only',AI_MODEL='gms-test-model')
class GmsAgents(TwoAgents):
    endpoint='https://gms.ssafy.io/gmsapi/api.openai.com/v1/responses'

    def test_no_retry_on_another_host_and_no_false_provider_label(self):
        self.queue.extend([302,401,429])
        answer=native.hint(self.prompt)
        self.assertEqual((answer['source'],answer['charge']),('fallback',False))
        entries=[sample(n)for n in book.BOOK['cycles'][0][:5]]
        pk=native.finish(self.owner,payload(*entries))['assessment']
        report=report_agent.draft(self.owner,pk)
        self.assertEqual((report['draft']['source'],report['draft']['provider']),('fallback',''))
        final=report_agent.publish(self.owner,report['id'],dict(version=0))['final']
        self.assertEqual((final['reviewSource'],final['reviewProvider']),('fallback',''))
        self.assertEqual(len(self.requests),3)

    def test_session_only_discloses_provider_name(self):
        self.owner.role='manager'
        self.owner.save()
        self.client.force_login(self.owner.user)
        data=self.client.get('/api/session').json()
        self.assertTrue(data['ai'])
        self.assertEqual(data['aiProvider'],'GMS')
        self.assertNotIn(settings.AI_API_KEY,json.dumps(data))
        self.assertNotIn(self.endpoint,json.dumps(data))


class ProviderChoice(SimpleTestCase):
    def select(self,items,offline=False,system=None):
        with patch.object(portal_settings,'PUBLIC_DATA_OFFLINE',offline), \
             patch.object(portal_settings,'local_envs',return_value=items) as sources, \
             patch.dict(portal_settings.os.environ,system or {},clear=True):
            result=portal_settings.provider()
            if offline:sources.assert_not_called()
            else:sources.assert_called_once_with('env-location.txt')
            return result

    def test_gms_precedes_old_key_and_uses_its_own_model(self):
        for alias in ['GMS_API_KEY','GMS_KEY','GMS키']:
            combo={alias:'  fixture-gms  ','OPENAI_API_KEY':'old','OPENAI_REVIEW_MODEL':'old-model'}
            self.assertEqual(self.select([combo]),('GMS','fixture-gms','gpt-4o-mini'))
            self.assertEqual(self.select([dict(combo,GMS_MODEL='chosen')]),('GMS','fixture-gms','chosen'))
        self.assertEqual(self.select([dict(OPENAI_API_KEY='direct')]),('OpenAI','direct','gpt-4o-mini'))

    def test_offline_and_system_opt_in(self):
        system={'GMS_API_KEY':'from-system','GMS_MODEL':'selected'}
        self.assertEqual(self.select([],system=system),('','',''))
        system['SF_USE_PROVIDER']='1'
        self.assertEqual(self.select([],system=system),('GMS','from-system','selected'))
        self.assertEqual(self.select([dict(GMS_API_KEY='fixture')],True,system),('','',''))


class OpinionFormat(SimpleTestCase):
    def test_length_and_sentence_count(self):
        self.assertEqual(report_agent.format_opinion(['조치를 마쳤습니다','순서를 확인했습니다.','다시 복습하세요.']),
                         '조치를 마쳤습니다. 순서를 확인했습니다. 다시 복습하세요.')
        for parts in (['첫째. 둘째.','셋째. 넷째.','다섯째.'],['가'*120]*3,['적합합니다.','합격입니다.','마쳤습니다.']):
            with self.assertRaises(coach.Unavailable):
                report_agent.format_opinion(parts)
