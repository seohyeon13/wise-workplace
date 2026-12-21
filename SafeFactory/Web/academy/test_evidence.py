"""No credentials, database of real learners, or external network required."""
from concurrent.futures import ThreadPoolExecutor
import json
from threading import Event
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import Client, SimpleTestCase, TestCase, override_settings

from . import book, evidence, native
from .models import Assessment, Profile
from .test_native import payload, sample


def rows(item, total=1):
    return {'header': {'resultCode':'00'}, 'body': {'items':{'item':item}, 'totalCount':total}}


def article(number, sub=0, law='산업안전보건기준에 관한 규칙'):
    unit = {'조문여부':'조문', '조문번호':str(number), '조문가지번호':str(sub),
            '조문내용':'시험 본문', '항':{'항내용':['가','나'], '호':[{'호내용':'다', '목':{'목내용':'라'}}]}}
    return {'법령':{'기본정보':{'법령ID':evidence.LAW_IDS[law],'법령명_한글':law,'시행일자':'20261201'},
                  '조문':{'조문단위':unit}}}


def bulletin(board):
    return dict(business='제조업',boardno=board,keyword='프레스',contents='사고<br>개요')


def related(overview, equipment='프레스'):
    return dict(sifLclsfNm='제조업', disasterOverview=overview, orgtNm=equipment,
                disasterFactor='시험 원인', dcrsCntrplnCn='시험 대책')


def fake(host,path,params):
    if host=='www.law.go.kr':
        return article(92)
    if params['callApiId']==1060:
        return rows([bulletin('wrong'),bulletin(book.CASES[1]['reference'])])
    return rows([related('기타 사고'),related('프레스 금형 교체 중 끼임')])


@override_settings(PUBLIC_DATA_OFFLINE=False, LAW_OC='fake-law-id', DATA_GO_KR_SERVICE_KEY='test%2Bkey%3D')
class PublicData(SimpleTestCase):
    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        self.case=book.CASES[1]
        self.refs=book.proof(self.case,1)['refs']

    def test_review_preserves_identity_and_reuses_only_public_data(self):
        with patch.object(evidence,'_get',side_effect=fake) as fetch:
            first=evidence.lookup(self.case,self.refs)
            second=evidence.lookup(self.case,self.refs)
        self.assertEqual(fetch.call_count,3)
        self.assertEqual(first['laws'][0]['article'],'제92조')
        self.assertEqual(first['laws'][0]['data'],dict(lines=['시험 본문','가','나','다','라'],effective='2026.12.01'))
        self.assertEqual(first['accident']['data']['overview'],'사고\n개요')
        self.assertEqual(first['accident']['data']['board'],self.case['reference'])
        self.assertEqual(first['sif']['data']['overview'],'프레스 금형 교체 중 끼임')
        for a,b in zip([*first['laws'],first['accident'],first['sif']],
                       [*second['laws'],second['accident'],second['sif']]):
            self.assertEqual((a['state'],b['state']),('live','cached'))
            self.assertEqual(a['checkedAt'],b['checkedAt'])
        self.assertNotIn('fake-law-id',json.dumps(first))
        self.assertNotIn('test+key=',json.dumps(first))
        cache.clear()
        with patch.object(evidence,'_get',side_effect=fake) as fetch:
            self.assertEqual(evidence.lookup(self.case,[])['accident']['state'],'live')
            self.assertEqual(fetch.call_count,2)

    def test_branch_and_parent_article_must_match_exactly(self):
        ref=book.BOOK['library']['619의2']
        with patch.object(evidence,'_get',return_value=article(619,2)) as fetch:
            result=evidence._law(ref['org'],'061902')
            self.assertTrue(result['lines'])
            params=fetch.call_args.args[2]
            self.assertEqual((params['target'],params['ID'],params['JO']),('eflaw','007363','061902'))
            self.assertIsNone(evidence._law(ref['org'],'061900'))
            self.assertIsNone(evidence._law('산업안전보건법','061902'))

    def test_search_is_not_identity_and_similar_requires_a_risk_match(self):
        wrong=dict(bulletin(self.case['reference']),business='건설업')
        with patch.object(evidence,'_get',return_value=rows([bulletin('other'),wrong])):
            self.assertIsNone(evidence._accident('프레스',self.case['reference']))
        with patch.object(evidence,'_get',side_effect=[rows(bulletin('other'),101),rows(bulletin('right'),101)]) as fetch:
            self.assertEqual(evidence._accident('프레스','right')['board'],'right')
            self.assertEqual(fetch.call_args.args[2]['pageNo'],2)
        with patch.object(evidence,'_get',return_value=rows(related('프레스 부근 맨홀 추락'))):
            self.assertIsNone(evidence._similar(*evidence.SEARCH['s01'][1:]))

    def test_offline_missing_and_bad_responses_do_not_hide_other_sources(self):
        with patch.object(evidence,'_get',side_effect=fake) as fetch:
            with self.settings(PUBLIC_DATA_OFFLINE=True):
                result=evidence.lookup(self.case,self.refs)
                self.assertEqual(result['laws'][0]['state'],'offline')
            with self.settings(LAW_OC='',DATA_GO_KR_SERVICE_KEY=''):
                result=evidence.lookup(self.case,self.refs)
                self.assertEqual(result['accident']['state'],'missing')
                self.assertEqual(result['sif']['state'],'missing')
            fetch.assert_not_called()
            with self.settings(LAW_OC=''):
                result=evidence.lookup(self.case,self.refs)
                self.assertEqual(result['laws'][0]['state'],'missing')
                self.assertEqual(result['accident']['state'],'live')
                self.assertEqual(fetch.call_count,2)

        def partial(host,path,params):
            if host=='www.law.go.kr':
                raise TimeoutError('fake-law-id')
            if params['callApiId']==1170:
                return {'header':{'resultCode':'99','resultMsg':'test+key='}}
            return fake(host,path,params)
        cache.clear()
        with patch.object(evidence,'_get',side_effect=partial):
            data=evidence.lookup(self.case,self.refs)
            self.assertEqual(data['laws'][0]['state'],'unavailable')
            self.assertEqual(data['sif']['state'],'unavailable')
            self.assertEqual(data['accident']['state'],'live')
            self.assertNotIn('fake-law-id',json.dumps(data))
            self.assertNotIn('test+key=',json.dumps(data))

    def test_one_pending_request_per_resource(self):
        entered=Event()
        release=Event()
        def slow(*args):
            entered.set()
            release.wait(3)
            return fake(*args)
        with patch.object(evidence,'_get',side_effect=slow) as fetch, ThreadPoolExecutor(2) as callers:
            first=callers.submit(evidence.lookup,self.case,self.refs)
            self.assertTrue(entered.wait(3))
            second=callers.submit(evidence.lookup,self.case,self.refs)
            release.set()
            for future in (first,second):
                self.assertIn(future.result(timeout=5)['sif']['state'],('live','cached'))
            self.assertEqual(fetch.call_count,3)

    def test_tls_parameters_encoded_once_and_redirect_rejected(self):
        with patch.object(evidence,'HTTPSConnection') as conn:
            response=conn.return_value.getresponse.return_value
            response.status=200
            response.read.return_value=json.dumps(rows(bulletin('board'))).encode('utf8')
            evidence._accident('프레스','board')
            url=conn.return_value.request.call_args.args[1]
            self.assertEqual(conn.call_args.args[0],'apis.data.go.kr')
            self.assertEqual(parse_qs(urlsplit(url).query)['serviceKey'],['test+key='])
            response.status=302
            with self.assertRaises(ValueError):
                evidence._accident('프레스','board')
            self.assertEqual(conn.return_value.close.call_count,2)

    def test_search_coverage_and_no_law_for_unmapped_step(self):
        self.assertEqual(set(evidence.SEARCH),set(book.NAMES))
        with self.settings(PUBLIC_DATA_OFFLINE=True):
            for case in book.CASES.values():
                self.assertTrue(case['reference'])
                for bit in [book.STOP,*(f['bit'] for f in book.goals(case)),book.CLOSE]:
                    refs=book.proof(case,bit)['refs']
                    laws=evidence.lookup(case,refs)['laws']
                    self.assertEqual(len(laws),sum(r['kind'] in ('법률','규칙') for r in refs))
            self.assertFalse(evidence.lookup(book.CASES[14],book.proof(book.CASES[14],4)['refs'])['laws'])


@override_settings(PUBLIC_DATA_OFFLINE=True)
class ResultAccess(TestCase):
    def setUp(self):
        self.owner=Profile.objects.create(user=User.objects.create_user('student'),role='trainee')
        self.client.force_login(self.owner.user)
        pk=native.finish(self.owner,payload(sample(1)))['assessment']
        self.exam=Assessment.objects.get(pk=pk)
        self.url=f'/api/exam/{pk}/evidence'

    def request(self, step=0, **extra):
        return self.client.post(self.url,{'round':0,'step':step,**extra},content_type='application/json')

    @patch.object(evidence,'_get',side_effect=AssertionError('offline'))
    def test_resolves_trail_and_close_without_changing_grade(self, fetch):
        base=f'/api/exam/{self.exam.pk}'
        before=self.client.get(base).json()
        first=self.request(case=19,keyword='arbitrary',url='https://invalid.example').json()
        self.assertEqual([l['article'] for l in first['laws']],['제51조','제52조'])
        self.assertEqual(self.request(1).json()['laws'][0]['article'],'제92조')
        self.assertEqual(self.request(4).status_code,200)
        self.assertEqual(before,self.client.get(base).json())
        fetch.assert_not_called()

    @patch.object(evidence,'lookup')
    def test_requires_owner_finished_exam_and_valid_step(self, lookup):
        self.assertEqual(self.client.get(self.url).status_code,405)
        csrf=Client(enforce_csrf_checks=True)
        csrf.force_login(self.owner.user)
        self.assertEqual(csrf.post(self.url,{},content_type='application/json').status_code,403)
        for invalid in (-1,5,False,'1'):
            self.assertEqual(self.request(invalid).status_code,400)
        self.assertEqual(self.request(round=1).status_code,400)
        self.exam.attempts.update(closed=False)
        self.assertEqual(self.request().status_code,404)
        self.exam.phase='task'
        self.exam.save()
        self.assertEqual(self.request().status_code,409)
        other=Profile.objects.create(user=User.objects.create_user('other'),role='manager')
        self.client.force_login(other.user)
        self.assertEqual(self.request().status_code,404)
        self.client.logout()
        self.assertEqual(self.request().status_code,401)
        lookup.assert_not_called()
