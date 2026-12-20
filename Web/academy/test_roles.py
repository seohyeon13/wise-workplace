"""Manager and trainee accounts, company accident types and five-case courses."""
import itertools
from collections import Counter
from types import SimpleNamespace
from django.test import TestCase, Client, override_settings
from . import native, training
from .book import CASES
from .models import Profile, Course
from .test_native import sample, payload

def post(c, path, data):
    return c.post(path, data, content_type='application/json')

def account(c, role, username, **extra):
    data = dict(role=role, username=username, password='password123', name=username, **extra)
    return post(c, '/api/auth/signup', data)

def type_of(n):
    return CASES[n]['typeId']

class Draw(TestCase):
    def test_catalogue_has_six_types_of_four_cases(self):
        self.assertEqual(len(training.TYPES), 6)
        self.assertTrue(all(len(t['cases']) == 4 for t in training.TYPES))

    def test_every_selection_is_balanced(self):
        for k in range(2, 7):
            for types in itertools.combinations(training.TYPE_IDS, k):
                for _ in range(15):
                    s = training.draw_course(list(types))
                    self.assertEqual(len(s), 5)
                    self.assertEqual(len(set(s)), 5)
                    counts = Counter(type_of(n) for n in s)
                    self.assertTrue(set(counts) <= set(types))
                    if k <= 5:
                        self.assertEqual(len(counts), k)
                    self.assertLessEqual(max(counts.values()) - min(counts.values()), 1)
                    # A type never appears twice in a row.
                    self.assertTrue(all(type_of(a) != type_of(b) for a, b in zip(s, s[1:])))

    def test_extra_case_and_missing_type_rotate(self):
        types = ['machine', 'elec']
        past = []
        for _ in range(6):
            s = training.draw_course(types, past)
            past.insert(0, s)
        totals = Counter(type_of(n) for s in past for n in s)
        self.assertEqual(totals['machine'], totals['elec'])
        # Each of the eight cases appears before any case repeats too often.
        seen = Counter(n for s in past[-2:] for n in s)
        self.assertTrue(all(v <= 2 for v in seen.values()))
        self.assertEqual(len(seen), 8)
        past = []
        for _ in range(6):
            past.insert(0, training.draw_course(training.TYPE_IDS, past))
        totals = Counter(type_of(n) for s in past for n in s)
        self.assertEqual(set(totals.values()), {5})

class Accounts(TestCase):
    def test_manager_and_trainee_sign_up_and_log_in(self):
        c = Client()
        self.assertIsNone(c.get('/api/session').json()['user'])
        self.assertEqual(c.get('/api/company').status_code, 401)
        self.assertEqual(account(c, 'manager', 'boss01', company='한빛산업').status_code, 200)
        me = c.get('/api/session').json()['user']
        self.assertEqual((me['role'], me['company']['name'], me['company']['types']), ('manager', '한빛산업', []))
        code = me['company']['code']
        self.assertEqual(len(code), 8)
        post(c, '/api/auth/logout', {})
        self.assertIsNone(c.get('/api/session').json()['user'])

        t = Client()
        self.assertEqual(account(t, 'trainee', 'worker01', code='WRONG123').status_code, 404)
        self.assertEqual(account(t, 'trainee', 'worker01', code=code.lower()).status_code, 200)
        me = t.get('/api/session').json()['user']
        self.assertEqual((me['role'], me['company']['name']), ('trainee', '한빛산업'))
        self.assertNotIn('code', me['company'])
        self.assertEqual(account(Client(), 'trainee', 'WORKER01', code=code).status_code, 409)

        fresh = Client()
        self.assertEqual(post(fresh, '/api/auth/login', dict(username='boss01', password='nope')).status_code, 401)
        self.assertEqual(post(fresh, '/api/auth/login', dict(username='boss01', password='password123')).status_code, 200)
        self.assertEqual(fresh.get('/api/session').json()['user']['role'], 'manager')

    def test_signup_validation(self):
        c = Client()
        self.assertEqual(account(c, 'admin', 'boss01', company='x').status_code, 400)
        self.assertEqual(account(c, 'manager', 'a b', company='x').status_code, 400)
        self.assertEqual(post(c, '/api/auth/signup', dict(role='manager', username='boss01', password='short', name='a', company='x')).status_code, 400)

    def test_old_anonymous_browser_user_must_sign_up(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_user('local_old')
        Profile.objects.create(user=user)
        c = Client()
        c.force_login(user)
        self.assertIsNone(c.get('/api/session').json()['user'])
        self.assertEqual(c.get('/api/history').status_code, 401)

class Courses(TestCase):
    def setUp(self):
        self.m = Client()
        account(self.m, 'manager', 'boss01', company='한빛산업')
        self.code = self.m.get('/api/company').json()['code']
        self.t = Client()
        account(self.t, 'trainee', 'worker01', code=self.code)
        self.trainee = Profile.objects.get(user__username='worker01')

    def finish(self, course, slot, number=None):
        number = number or course['cases'][slot]['number']
        return native.finish(self.trainee, payload(sample(number)), course=(course['id'], slot))

    def test_manager_types_need_at_least_two(self):
        r = post(self.m, '/api/company/types', dict(types=['elec']))
        self.assertEqual(r.status_code, 400)
        self.assertIn('2개 이상', r.json()['error'])
        self.assertEqual(post(self.m, '/api/company/types', dict(types=['elec', 'nope'])).status_code, 400)
        r = post(self.m, '/api/company/types', dict(types=['elec', 'machine']))
        self.assertEqual(r.json()['types'], ['machine', 'elec'])
        self.assertEqual(post(self.t, '/api/company/types', dict(types=['elec', 'fall'])).status_code, 403)
        self.assertEqual(post(self.m, '/api/exam-types', dict(types=['chem'])).status_code, 404)
        self.assertEqual(self.m.get('/api/session').json()['types'], ['machine', 'elec'])
        another = Client()
        account(another, 'manager', 'other77', company='다른 회사')
        post(another, '/api/company/types', dict(types=['chem', 'fire']))
        self.assertEqual(self.m.get('/api/history').json()['types'], ['machine', 'elec'])
        self.assertEqual(self.t.get('/api/course').json()['types'], ['machine', 'elec'])
        self.assertNotIn('types', self.t.get('/api/history').json())
        self.assertEqual(self.t.get('/api/company/trainees').status_code, 403)

    def test_trainee_course_follows_the_types_and_is_scored(self):
        self.assertEqual(post(self.t, '/api/course/start', {}).status_code, 409)
        post(self.m, '/api/company/types', dict(types=['chem', 'fire']))
        state = post(self.t, '/api/course/start', {}).json()
        course = state['current']
        self.assertEqual(course['count'], 5)
        self.assertTrue(all(c['typeId'] in ('chem', 'fire') for c in course['cases']))
        # Starting again resumes the same course.
        self.assertEqual(post(self.t, '/api/course/start', {}).json()['current']['id'], course['id'])

        # The manager changes types mid-course: only new courses use them.
        post(self.m, '/api/company/types', dict(types=['elec', 'fall']))
        self.assertEqual(self.t.get('/api/course').json()['current']['types'], ['fire', 'chem'])

        # A result for a different case does not fill the slot.
        other = next(n for n in CASES if n not in [c['number'] for c in course['cases']])
        self.finish(course, 0, other)
        self.assertEqual(self.t.get('/api/course').json()['current']['completed'], 0)
        for i in range(5):
            self.finish(course, i)
            self.finish(course, i)  # a repeated import is harmless
        state = self.t.get('/api/course').json()
        self.assertIsNone(state['current'])
        done = state['history'][0]
        self.assertEqual((done['completed'], done['total'], done['maximum'], done['passed']), (5, 50, 50, True))

        nxt = post(self.t, '/api/course/start', {}).json()['current']
        self.assertTrue(all(c['typeId'] in ('elec', 'fall') for c in nxt['cases']))

        rows = self.m.get('/api/company/trainees').json()['trainees']
        self.assertEqual(rows[0]['username'], 'worker01')
        self.assertEqual(rows[0]['finishedCount'], 1)
        self.assertEqual(rows[0]['last']['total'], 50)
        self.assertEqual(rows[0]['current']['completed'], 0)

    def test_course_uses_the_same_per_case_threshold_as_the_exam(self):
        post(self.m, '/api/company/types', dict(types=['chem', 'fire']))
        for points, passed in [([10, 5, 10, 10, 10], False), ([6] * 5, True)]:
            course = post(self.t, '/api/course/start', {}).json()['current']
            self.assertEqual(course['minimum'], 6)
            self.assertIsNone(course['passed'])
            for i, score in enumerate(points):
                row = sample(course['cases'][i]['number'])
                lost = 10 - score
                row.update(choices=lost, mistakes=lost)
                row['events'][:0] = [dict(kind='fault', id=0, bit=0) for _ in range(lost)]
                result = native.finish(self.trainee, payload(row), course=(course['id'], i))
                detail = self.t.get('/api/exam/' + result['assessment']).json()
                self.assertEqual(detail['courseId'], course['id'])
            latest = self.t.get('/api/course').json()['history'][0]
            self.assertEqual(latest['total'], sum(points))
            self.assertIs(latest['passed'], passed)
            self.assertIs(self.m.get('/api/company/trainees').json()['trainees'][0]['last']['passed'], passed)

    def test_trainee_can_only_launch_course_cases(self):
        post(self.m, '/api/company/types', dict(types=['chem', 'fire']))
        course = post(self.t, '/api/course/start', {}).json()['current']
        calls = []
        def launch(owner, data, course=None):
            calls.append((data['mode'], data.get('case'), course))
            return dict(enabled=True)
        bridge = SimpleNamespace(launch=launch)
        with override_settings(BRIDGE=bridge):
            for mode in ('exam', 'resume', 'retry', 'visit', 'yard'):
                self.assertEqual(post(self.t, '/api/native', dict(mode=mode)).status_code, 403)
            self.assertEqual(post(self.t, '/api/native', dict(mode=[])).status_code, 400)
            outside = next(n for n in CASES if CASES[n]['typeId'] == 'elec')
            self.assertEqual(post(self.t, '/api/native', dict(mode='film', case=outside)).status_code, 403)
            inside = next(n for n in CASES if CASES[n]['typeId'] == 'chem')
            self.assertEqual(post(self.t, '/api/native', dict(mode='film', case=inside)).status_code, 200)
            self.assertEqual(post(self.t, '/api/native', dict(mode='course', course=course['id'])).status_code, 200)
            self.assertEqual(post(self.t, '/api/native', dict(mode='course', course='bad')).status_code, 404)
            self.assertEqual(post(self.m, '/api/native', dict(mode='course', course=course['id'])).status_code, 403)
            self.assertEqual(post(self.m, '/api/native', dict(mode='exam')).status_code, 200)
        self.assertEqual(calls[1], ('film', course['cases'][0]['number'], (course['id'], 0)))
