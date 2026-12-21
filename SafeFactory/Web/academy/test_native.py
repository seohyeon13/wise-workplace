"""Native v2 checkpoint fixtures; the game also has end-to-end browser replays."""
import json
import uuid
from unittest.mock import patch
from django.test import TestCase
from . import native,book,engine,report_agent
from .book import Rejected,STOP,CLOSE,ALT,CASES,BOOK
from .tests import new_user
from .models import Assessment,Event,Hint
from .coach import Unavailable

def sample(n, reverse=False, alternate=False):
    case=CASES[n]
    events=[]
    def record(kind,idx=0,bit=0,**kw):
        events.append(dict(kind=kind,id=idx,bit=bit,**kw))
    for i in range(len(case['workers'])):
        record('talk',i,STOP)
    record('confirm',0,STOP)
    r=dict(id=n,site=case['facility'],watched=True,heard=0,taken=0,placed=0,pack=[],
           mask=STOP,trail=[STOP],events=events,pod=[],mistakes=0,choices=0,reasons=0,early=0)
    candidates=list(book.goals(case))
    if reverse:candidates.reverse()
    while candidates:
        fix=next(k for k in candidates if not k['needs']&~r['mask'])
        candidates.remove(fix)
        bit=fix['bit']
        todo=[o for o in case['objects']if not o['take']and o['bit']==bit and
              (n!=6 or bool(o['alternate'])==alternate)]
        if reverse:todo.reverse()
        while todo:
            o=next(x for x in todo if not x['depend']&~r['placed'])
            todo.remove(o)
            i=o['token']
            if o['source']>=0:
                record('object',o['source'],bit)
                r['taken']|=1<<o['source']
            record('object',i,bit)
            r['placed']|=1<<i
        record('confirm',0,bit)
        r['mask']|=bit
        if alternate:r['mask']|=ALT
        r['trail'].append(bit)
    record('confirm',0,CLOSE)
    return r

def payload(*entries):
    return dict(completed=list(entries),practice=len(entries)==1,key=str(uuid.uuid4()).upper())

class Checkpoints(TestCase):
    def setUp(self):
        self.user=new_user()

    def test_s20_final_result_requires_cone_and_fence(self):
        r=sample(20)
        missing=dict(r,taken=r['taken'] & ~(1<<6),placed=r['placed'] & ~(1<<7))
        with self.assertRaises(Rejected):
            native.finish(self.user,payload(missing))
        missing=dict(r,taken=r['taken'] & ~(1<<4),placed=r['placed'] & ~(1<<5))
        with self.assertRaises(Rejected):
            native.finish(self.user,payload(missing))
        self.assertFalse(Assessment.objects.exists())
        schedule=[20,9,1,24,17]
        result=native.finish(self.user,payload(*(sample(n) for n in schedule)))
        paper=engine.describe(engine.owned(self.user,result['assessment']))
        wood=next(c for c in paper['cases'] if c['number']==20)
        applied=[e['label'] for e in wood['actions'] if e['bit']==2 and e['kind']=='apply']
        self.assertEqual(applied,[CASES[20]['objects'][i]['verb'] for i in (5,7)])
        self.assertIn('안전콘',applied[0])
        self.assertIn('울타리',applied[1])
        self.assertEqual(report_agent.draft(self.user,result['assessment'])['draft']['total'],50)

    def test_both_orders_every_site(self):
        for n in CASES:
            for reverse in (True,False):
                with self.subTest(code=n,reverse=reverse):
                    r=sample(n,reverse,n==6 and reverse)
                    data=payload(r)
                    a=native.finish(self.user,data)
                    self.assertEqual(a['total'],10)
                    self.assertEqual(native.finish(self.user,data),a)
                    assessment=engine.describe(engine.owned(self.user,a['assessment']))
                    c=assessment['cases'][0]
                    self.assertEqual(len(c['actions']),len(r['events']))
                    self.assertEqual(c['number'],n)
                    self.assertIsNone(assessment['passed'])
        self.assertEqual(Assessment.objects.count(),48)

    def test_threshold_and_any_one_failure(self):
        self.assertEqual(BOOK['pass'],6)
        schedule=[9,6,21,16,12]
        for losses,expected in [([4]*5,True),([0]*5,True)]+[
                ([5 if i==j else 0 for i in range(5)],False) for j in range(5)]:
            with self.subTest(deductions=losses):
                rows=[sample(n) for n in schedule]
                for r,count in zip(rows,losses):
                    r.update(choices=count,mistakes=count)
                    r['events'][:0]=[dict(kind='fault',id=0,bit=0) for _ in range(count)]
                result=native.finish(self.user,dict(payload(*rows),types=['elec','fall']))
                self.assertEqual(result['total'],50-sum(losses))
                self.assertIs(result['passed'],expected)
                draft=report_agent.draft(self.user,result['assessment'])['draft']
                self.assertEqual(draft['minimum'],6)
                self.assertIs(draft['passed'],expected)
                self.assertIs(draft['critical'],not expected)

    def test_unknown_unbalanced_or_replayed_papers_rejected(self):
        for types,ids in [([], [9]*5),(['elec','elec'],[9,12,22,21,9]),
                          (['elec'],[9,12,22,21,21]),(['elec','fall'],[9,12,22,21,6]),
                          (['elec','fall'],[9,12,4,6,9]),(['fall'],[4,5,6,16,1]),
                          (['fall'],[4,5,6,16]),(['fall'],[4,5,6,16,4,5])]:
            with self.subTest(ids=ids),self.assertRaises(Rejected):
                native.finish(self.user,dict(payload(*(sample(i) for i in ids)),types=types))
        self.assertFalse(Assessment.objects.exists())

    def test_exam_errors_hints_and_report(self):
        cases=[sample(i) for i in BOOK['cycles'][0][:5]]
        for i,r in enumerate(cases):
            if i==0:
                r.update(choices=1,reasons=1,early=1,mistakes=4,
                         pod=[dict(question='누구를 만나야 해?',answer='현장에서 작업자를 찾아보세요.',
                                   basis='현장 기록',ai=False)])
                r['events'][0:0]=[dict(kind='hint',id=0,bit=0),dict(kind='fault',id=0,bit=0),
                         dict(kind='fault',id=1,bit=r['trail'][-1]),
                         dict(kind='fault',id=2,bit=STOP,choice=(BOOK['stop']['index']+1)%3)]
            elif i==3:
                del r['events']  # old v2 save without a detailed log
        data=payload(*cases)
        e=native.finish(self.user,data)
        self.assertEqual(e['total'],46)
        self.assertTrue(e['passed'])
        self.assertEqual(Hint.objects.count(),1)
        self.assertEqual(Event.objects.filter(kind='mistake').count(),3)
        self.assertEqual(native.finish(self.user,data),e)
        self.assertEqual(Hint.objects.count(),1)
        with self.assertRaises(Rejected):engine.owned(new_user(),e['assessment'])
        self.assertEqual(Assessment.objects.count(),1)
        report=report_agent.draft(self.user,e['assessment'])
        self.assertEqual(report['draft']['assessmentId'],e['assessment'])

    def test_report_uses_actual_failed_reason_and_trusted_evidence(self):
        cases=[sample(i) for i in [7,3,12,15,8]]
        row=cases[1]
        row.update(reasons=1,mistakes=1)
        row['events'].insert(0,dict(kind='fault',id=2,bit=STOP,choice=(BOOK['stop']['index']+1)%3))
        exam=native.finish(self.user,payload(*cases))
        report=report_agent.draft(self.user,exam['assessment'])
        focus,other=report['draft']['focus']
        self.assertEqual(focus['scenario'],CASES[3]['id'])
        self.assertEqual(focus['review']['label'],book.goal(CASES[3],STOP)['label'])
        self.assertEqual(focus['review']['why'],BOOK['stop']['why'])
        self.assertIn('법 제51조',focus['links'][0]['label'])
        self.assertIn('법 제52조',focus['links'][0]['label'])
        links=[v['url'] for v in focus['links']]
        self.assertTrue(all(url.startswith('https://') for url in links))
        self.assertEqual(len(set(links)),len(links))
        self.assertIsNone(other['review'])
        answer=report_agent.publish(self.user,report['id'],dict(version=0,author='사례 확인'))
        self.assertEqual(answer['final']['total'],49)
        self.assertIn(focus['review']['label'],answer['final']['review'])

    def test_impossible_events_and_masks(self):
        correct=sample(1)
        for changes in [dict(placed=0),dict(mask=0),dict(reasons=1),dict(pack=[0]),
                        dict(taken=0),dict(site=5),dict(trail=[]),dict(mask=correct['mask']|ALT),
                        dict(events=[dict(kind='fault',id=0,bit=0)])]:
            with self.subTest(changes=changes):
                with self.assertRaises(Rejected):
                    native.finish(self.user,payload(dict(correct,**changes)))
        self.assertFalse(Assessment.objects.exists())
        with self.assertRaises(Rejected):
            native.finish(self.user,payload(*[correct]*6))

    def test_hint_context_and_failure(self):
        a=sample(7)
        a.update(events=[dict(kind='talk',id=1,bit=STOP)],mask=0,trail=[],heard=2,taken=0,placed=0)
        msg=dict(current=a,key=str(uuid.uuid4()).upper(),specific=True,
                 question='어느 작업자와 말하면 되지?',directions='주황색 화살표를 따라가세요.',
                 basis='게임 길 안내')
        reply=native.hint(msg)
        self.assertEqual(reply['answer'],msg['directions'])
        self.assertTrue(reply['charge'])
        with patch('academy.coach.ask',side_effect=Unavailable('timeout')):
            self.assertFalse(native.hint(msg)['charge'])

    def test_signalling_has_one_owner_and_new_negotiation(self):
        from .cast import Signaller
        from websockets.sync.client import connect
        from websockets.exceptions import ConnectionClosedError
        root='http://127.0.0.1:8122'
        s=Signaller(root)
        self.addCleanup(s.close)
        def receive(c,kind):
            d=json.loads(c.recv(timeout=2))
            self.assertEqual(d['type'],kind)
            return d
        def send(c,kind,**d):
            c.send(json.dumps(dict(type=kind,**d)))
        with connect(s.browser_url,origin='http://localhost:8999') as stranger:
            with self.assertRaises(ConnectionClosedError):stranger.recv(timeout=2)
        with connect(s.engine_url,origin='http://127.0.0.1') as game:
            receive(game,'config')
            receive(game,'identify')
            send(game,'endpointId',id='ue')
            receive(game,'endpointIdConfirm')
            for i in range(2):
                with connect(s.browser_url,origin=root) as player:
                    receive(player,'config')
                    send(player,'listStreamers')
                    name=receive(player,'streamerList')['ids'][0]
                    send(player,'subscribe',streamerId=name)
                    tag=receive(game,'playerConnected')['playerId']
                    self.assertEqual(tag,str(101+i))
                    receive(player,'playerCount')
                    with connect(s.browser_url,origin=root) as second:
                        with self.assertRaises(ConnectionClosedError):second.recv(timeout=2)
                    send(game,'offer',playerId=tag,sdp='local')
                    send(game,'iceCandidate',playerId=tag,candidate='one')
                    self.assertEqual(receive(player,'offer')['sdp'],'local')
                    send(player,'ping',time=3)
                    receive(player,'pong')
                    send(player,'answer',sdp='remote',playerId='other')
                    self.assertEqual(receive(game,'answer')['playerId'],tag)
                    self.assertEqual(receive(player,'iceCandidate')['candidate'],'one')
                receive(game,'playerDisconnected')
