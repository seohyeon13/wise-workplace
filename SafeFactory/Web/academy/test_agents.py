"""No network access. Simulate the two Responses API contracts used by the game."""
from __future__ import annotations
import json
import tempfile
import uuid
from pathlib import Path
from unittest.mock import patch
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

@override_settings(GMS_API_KEY='local-fixture-only',GMS_MODEL='mock')
class TwoAgents(TestCase):
    def setUp(self):
        self.http=self.enterContext(patch('academy.coach.httpx.Client'))
        self.conn=self.http.return_value.__enter__.return_value
        self.requests=[]
        self.queue=[]
        def simulate(url,json,headers):
            # Fail immediately before any external I/O.
            from types import SimpleNamespace
            import copy
            self.assertEqual(url,'https://gms.ssafy.io/gmsapi/api.openai.com/v1/responses')
            self.assertEqual(headers['Authorization'],'Bearer local-fixture-only')
            self.assertEqual(json['model'],'mock')
            self.assertIs(self.http.call_args.kwargs['follow_redirects'],False)
            self.assertIs(json['store'],False)
            self.assertNotIn('local-fixture-only',repr(json))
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
        for pending in [[302],[401],[429],[lookup('unknown')],[lookup(),message(dict(step='wrong',
                         answer='안내입니다.'))],[coach.httpx.ConnectTimeout('local')]]:
            with self.subTest(reason=type(pending[0]).__name__):
                self.queue.extend(pending)
                a=native.hint(self.prompt)
                self.assertFalse(a['charge'])
                self.assertEqual(a['source'],'fallback')
                self.assertTrue(a['answer'])
                self.assertNotIn('local-fixture-only',str(a))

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
        self.assertEqual(report['draft']['provider'],'GMS')
        self.queue.append(message(dict(opinion='대피와 최종 인계까지 확인했습니다. 다음 현장의 선행조건을 복습해 주세요.')))
        r=report_agent.publish(self.owner,report['id'],dict(author='이름전송검사',version=0,
            feeling='점검 의견',future='실습을 반복하려고 합니다.',total=0))
        self.assertEqual(r['final']['reviewSource'],'ai')
        self.assertEqual(r['final']['reviewProvider'],'GMS')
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

    def test_session_discloses_only_provider(self):
        self.owner.role='manager'
        self.owner.save()
        self.client.force_login(self.owner.user)
        data=self.client.get('/api/session').json()
        self.assertTrue(data['ai'])
        self.assertEqual(data['aiProvider'],'GMS')
        self.assertNotIn('local-fixture-only',json.dumps(data))
        self.assertNotIn(coach.GMS_RESPONSES_URL,json.dumps(data))

    @override_settings(GMS_API_KEY='')
    def test_unconfigured_never_calls_network(self):
        self.assertEqual(native.hint(self.prompt)['source'],'rule')
        self.conn.post.assert_not_called()


class GmsSettings(SimpleTestCase):
    def test_server_env_and_offline(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(portal_settings,'BASE_DIR',Path(directory)), \
             patch.object(portal_settings,'RUNTIME',Path(directory)), \
             patch.object(portal_settings,'PUBLIC_DATA_OFFLINE',False), \
             patch.dict(portal_settings.os.environ,{'SF_USE_PROVIDER':'0'}):
            path=Path(directory)/'.env'
            path.write_text('OPENAI_API_KEY=unused\nLAW_OC=test-id\nDATA_GO_KR_SERVICE_KEY=test%2Bkey\n',encoding='utf8')
            self.assertFalse(portal_settings.gms_config()[0])
            self.assertEqual(portal_settings.public_data_keys(),('test-id','test%2Bkey'))
            for alias in ('GMS_API_KEY','GMS_KEY','GMS키'):
                path.write_text(alias+'=test-gms\n',encoding='utf-8-sig')
                self.assertEqual(portal_settings.gms_config(),('test-gms','gpt-4o-mini'))
            (path.parent/'.env.local').write_text('GMS_API_KEY=local\nGMS_MODEL=chosen\n',encoding='utf8')
            self.assertEqual(portal_settings.gms_config(),('local','chosen'))
            with patch.object(portal_settings,'PUBLIC_DATA_OFFLINE',True):
                self.assertEqual(portal_settings.gms_config(),('',''))
