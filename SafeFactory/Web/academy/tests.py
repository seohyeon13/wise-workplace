import uuid
from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Profile,Assessment,Attempt,Report
from .book import CASES,BOOK,STOP,ALT,available,Rejected,goal,goals,proof
from .engine import current,advance,begin,owned
from .coach import request_hint,receive
from .report_agent import draft,publish,fetch

def new_user():
    user=get_user_model().objects.create_user('learner'+uuid.uuid4().hex)
    return Profile.objects.create(user=user)

def act(owner,paper,op,**data):
    return advance(owner,paper['id'],dict(revision=paper['revision'],op=op,**data))

def solve(owner,paper,reverse=False,until=None):
    for i in range(320):
        phase=paper['phase']
        if phase=='finished' or phase==until:return paper
        if phase in ('movie','handover'):
            paper=act(owner,paper,dict(movie='watch',handover='next')[phase])
            continue
        a=current(owned(owner,paper['id']))
        if a.quiz:
            assert 'correct' not in paper['quiz']
            paper=act(owner,paper,'reason',choice=a.quiz['correct'])
            continue
        acts=list(available(a))
        assert acts,(a.number,a.mask,a.placed,a.inventory)
        best=acts[-1] if reverse else acts[0]
        if best.startswith('worker'):paper=act(owner,paper,'talk',who=int(best[6:]))
        elif best.startswith('item'):paper=act(owner,paper,'item',token=int(best[4:]))
        else:paper=act(owner,paper,'close')
        assert not paper['feedback'].get('cost'),(a.number,a.mask,best,paper['feedback'])
    raise AssertionError('Progress failed')

class Training(TestCase):
    def setUp(self):self.p=new_user()
    def test_s20_fence_is_a_separate_interaction(self):
        s=act(self.p,begin(self.p,20),'watch')
        s=act(self.p,s,'talk',who=0)
        def confirm(s):
            return act(self.p,s,'reason',choice=current(owned(self.p,s['id'])).quiz['correct'])
        s=confirm(s)
        s=act(self.p,s,'item',token=6)
        s=act(self.p,s,'item',token=7)
        self.assertIn('안전콘',s['feedback']['message'])
        self.assertEqual(s['active']['points'],10)
        self.assertEqual(s['active']['mask'],STOP)
        s=act(self.p,s,'item',token=4)
        s=act(self.p,s,'item',token=5)
        self.assertNotIn('quiz',s)
        a=current(owned(self.p,s['id']))
        self.assertEqual((a.inventory,a.placed,a.mask),([6],[5],STOP))
        self.assertIn('울타리',available(a)['item7'])
        s=act(self.p,s,'item',token=7)
        self.assertEqual(s['active']['mask'],STOP)
        s=confirm(s)
        a=current(owned(self.p,s['id']))
        self.assertEqual((a.inventory,a.placed,a.mask),([],[5,7],STOP|2))
        self.assertEqual(solve(self.p,s)['total'],10)

    def test_every_admin_selection(self):
        from itertools import combinations
        from .book import TYPE_LABELS,draw,valid_draw
        for n in range(1,7):
            for kinds in combinations(TYPE_LABELS,n):
                papers=set()
                for _ in range(50):
                    ids=draw(list(kinds))
                    self.assertTrue(valid_draw(ids,list(kinds)))
                    self.assertEqual(len(ids),5)
                    self.assertEqual(len(set(ids)),4 if n==1 else 5)
                    self.assertEqual(len({CASES[i]['typeId'] for i in ids}),min(5,n))
                    self.assertTrue(all(CASES[i]['typeId'] in kinds for i in ids))
                    self.assertTrue(all(x!=y for x,y in zip(ids,ids[1:])))
                    papers.add(tuple(ids))
                self.assertGreater(len(papers),1)

    def test_repeated_case_has_its_own_grade_and_review(self):
        s=solve(self.p,begin(self.p,types=['elec']))
        self.assertEqual(len(s['cases']),5)
        self.assertTrue(all(c['typeId']=='elec' for c in s['cases']))
        a=owned(self.p,s['id']).attempts.get(ordinal=4)
        a.actions=5
        a.save()
        r=draft(self.p,s['id'])['draft']
        self.assertEqual([c['score'] for c in r['cases']],[10,10,10,10,5])
        self.assertEqual(r['total'],45)
        self.assertEqual(r['max'],50)
        self.assertFalse(r['passed'])
        self.assertEqual(len({c['scenario'] for c in r['cases']}),5)

    def test_every_site_either_order(self):
        for i in CASES:
            for backwards in (True,False):
                with self.subTest(site=i,reverse=backwards):
                    s=solve(self.p,begin(self.p,i),backwards)
                    self.assertEqual(s['total'],10)
                    self.assertIsNone(s['passed'])
                    self.assertGreaterEqual(len(s['cases'][0]['trail']),3)
                    with self.assertRaises(Rejected):draft(self.p,s['id'])
    def test_s07_and_hint_receipt(self):
        s=act(self.p,begin(self.p,7),'watch')
        s=act(self.p,s,'talk',who=1)
        self.assertEqual(s['active']['heard'],2)
        self.assertFalse(s['active']['targets'])
        with self.assertRaises(Rejected):act(self.p,s,'item',token=0)
        ticket=str(uuid.uuid4())
        h=request_hint(self.p,s['id'],dict(ticket=ticket,question='어디로 가면 돼?'))
        a=current(owned(self.p,s['id']))
        self.assertEqual(a.points,10)
        self.assertIn(CASES[7]['workers'][0]['speaker'],h['answer'])
        for i in range(2):
            receipt=receive(self.p,s['id'],h)
            self.assertEqual(receipt['points'],9)
        with self.assertRaises(Rejected):act(self.p,s,'talk',who=0)
        s.update(revision=receipt['revision'])
        dup=request_hint(self.p,s['id'],dict(ticket=str(uuid.uuid4()),question='어디로가면 돼'))
        self.assertFalse(dup['charge'])
        s=act(self.p,s,'talk',who=0)
        pick=current(owned(self.p,s['id'])).quiz['correct']
        s=act(self.p,s,'reason',choice=(pick+1)%3)
        self.assertIn('quiz',s)
        s=act(self.p,s,'reason',choice=pick)
        self.assertTrue(s['active']['targets'])
        s=act(self.p,s,'close')
        self.assertEqual(s['active']['points'],7)
        self.assertEqual(solve(self.p,s)['total'],7)
    def test_paper_edition(self):
        s=solve(self.p,begin(self.p),until='handover')
        self.assertEqual(s['position'],0)
        with self.assertRaises(Rejected):draft(self.p,s['id'])
        s=solve(self.p,s)
        self.assertEqual(s['total'],50)
        self.assertTrue(s['passed'])
        r=draft(self.p,s['id'])
        self.assertEqual(len(r['draft']['cases']),5)
        self.assertEqual(len(r['draft']['focus']),2)
        self.assertEqual(r['id'],draft(self.p,s['id'])['id'])
        with self.assertRaises(Rejected):fetch(new_user(),r['id'])
        doc=publish(self.p,r['id'],dict(version=0,feeling='첫째 현장 기록'))
        self.assertEqual(doc['final']['total'],50)
        copy=publish(self.p,r['id'],dict(version=0,feeling='첫째 현장 기록'))
        self.assertEqual(copy['version'],1)
        with self.assertRaises(Rejected):publish(self.p,r['id'],dict(version=0,feeling='다른 창'))
        edited=publish(self.p,r['id'],dict(version=1,feeling='수정'))
        self.assertEqual(len(edited['editions']),2)
        self.assertEqual(fetch(self.p,r['id']).editions.get(version=1).final['answers']['feeling'],'첫째 현장 기록')
