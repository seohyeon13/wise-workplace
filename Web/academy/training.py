"""Company accident types and trainee courses.

A manager chooses at least two of the six accident types. A trainee course is
five single-case games drawn from those types, spread as evenly as possible.
"""
from __future__ import annotations
import re,secrets,string,uuid
from collections import Counter
from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from .book import BOOK,CASES,RNG,require,short,Rejected
from .models import Company,Profile,Course,Assessment

COURSE_SIZE=5
MIN_TYPES=2
COURSE_PASS=34  # same ratio as the six-site exam (40 of 60), rounded up

def _types():
    seen={}
    for c in BOOK['cases']:
        seen.setdefault(c['typeId'],dict(id=c['typeId'],name=c['category'],cases=[]))
        seen[c['typeId']]['cases'].append(c['number'])
    return list(seen.values())

TYPES=_types()
TYPE_IDS=[t['id'] for t in TYPES]
CASES_BY_TYPE={t['id']:t['cases'] for t in TYPES}

def type_catalogue():
    return [dict(id=t['id'],name=t['name'],
                 cases=[dict(number=n,name=CASES[n]['name'],area=CASES[n]['area']) for n in t['cases']])
            for t in TYPES]

def clean_types(raw):
    require(isinstance(raw,list) and all(isinstance(x,str) for x in raw),'사고 유형을 다시 선택해 주세요.')
    picked=[t for t in TYPE_IDS if t in raw]
    require(len(picked)==len(set(raw)),'알 수 없는 사고 유형입니다.')
    require(len(picked)>=MIN_TYPES,f'사고 유형을 {MIN_TYPES}개 이상 선택해 주세요.')
    return picked

# --- balanced draw -----------------------------------------------------------

def split(types,history):
    """How many of the five cases each type gets. The remainder goes to the
    types this trainee has seen least, with random tie breaks."""
    k=len(types)
    base,extra=divmod(COURSE_SIZE,k)
    order=sorted(types,key=lambda t:(history[t],RNG.random()))
    return {t:base+(1 if i<extra else 0) for i,t in enumerate(order)}

def interleave(picks):
    """Order the cases so the same type does not appear twice in a row
    whenever that is possible."""
    left={t:list(v) for t,v in picks.items() if v}
    out,last=[],None
    while left:
        options=[t for t in left if t!=last] or list(left)
        most=max(len(left[t]) for t in options)
        t=RNG.choice([t for t in options if len(left[t])==most])
        out.append(left[t].pop())
        if not left[t]:del left[t]
        last=t
    return out

def draw_course(types,past=()):
    """past: schedules of this trainee's earlier courses, newest first."""
    seen_case=Counter(n for s in past for n in s)
    seen_type=Counter(CASES[n]['typeId'] for s in past for n in s)
    picks={}
    for t,count in split(types,seen_type).items():
        pool=sorted(CASES_BY_TYPE[t],key=lambda n:(seen_case[n],RNG.random()))
        picks[t]=pool[:count]
    return interleave(picks)

# --- accounts ----------------------------------------------------------------

USERNAME=re.compile(r'[A-Za-z0-9_.-]{4,30}')

def invite_code():
    alphabet=string.ascii_uppercase+string.digits
    alphabet=''.join(c for c in alphabet if c not in 'O0I1')
    while True:
        code=''.join(secrets.choice(alphabet) for _ in range(8))
        if not Company.objects.filter(code=code).exists():return code

@transaction.atomic
def signup(data):
    role=data.get('role')
    require(role in ('manager','trainee'),'가입 유형을 선택해 주세요.')
    username=short(data,'username',30)
    require(USERNAME.fullmatch(username),'아이디는 영문, 숫자, _ . - 로 4~30자입니다.')
    password=data.get('password')
    require(isinstance(password,str) and 8<=len(password)<=128,'비밀번호는 8자 이상입니다.')
    name=short(data,'name',40)
    User=get_user_model()
    require(not User.objects.filter(username__iexact=username).exists(),'이미 사용 중인 아이디입니다.',409)
    if role=='manager':
        company=Company.objects.create(name=short(data,'company',60),code=invite_code())
    else:
        code=short(data,'code',12).upper()
        company=Company.objects.filter(code=code).first()
        require(company is not None,'초대코드를 확인해 주세요.',404)
    user=User.objects.create_user(username,password=password)
    return Profile.objects.create(user=user,nickname=name,role=role,company=company)

def me(owner):
    c=owner.company
    return dict(username=owner.user.username,name=owner.nickname,role=owner.role,
                company=dict(name=c.name,types=c.types,**({'code':c.code} if owner.role=='manager' else {})) if c else None)

# --- courses -----------------------------------------------------------------

def rounds(course):
    return {a.slot:a for a in course.rounds.prefetch_related('attempts')}

def course_summary(course):
    done=rounds(course)
    slots=[]
    for i,n in enumerate(course.schedule):
        a=done.get(i)
        attempt=a.attempts.all()[0] if a else None
        c=CASES[n]
        slots.append(dict(number=n,name=c['name'],category=c['category'],typeId=c['typeId'],area=c['area'],
                          sif=c['sif'],done=a is not None,points=attempt.points if attempt else None,
                          assessment=str(a.pk) if a else None))
    finished=len(done)==len(course.schedule)
    total=sum(s['points'] for s in slots if s['done'])
    critical=any(s['sif'] and s['points']==0 for s in slots if s['done'])
    return dict(id=str(course.pk),types=course.types,started=course.started,finished=course.finished,
                completed=len(done),count=len(course.schedule),total=total,maximum=10*len(course.schedule),
                minimum=COURSE_PASS,critical=critical,
                passed=(not critical and total>=COURSE_PASS) if finished else None,
                next=next((i for i in range(len(course.schedule)) if i not in done),None),cases=slots)

def open_course(owner):
    return owner.courses.filter(finished__isnull=True).first()

def trainee_state(owner):
    c=owner.company
    current=open_course(owner)
    history=owner.courses.filter(finished__isnull=False)[:20]
    return dict(types=c.types if c else [],ready=bool(c and len(c.types)>=MIN_TYPES),
                current=course_summary(current) if current else None,
                history=[course_summary(x) for x in history])

@transaction.atomic
def start_course(owner):
    owner=Profile.objects.select_for_update().get(pk=owner.pk)
    require(owner.role=='trainee','교육 대상자만 시작할 수 있습니다.',403)
    current=open_course(owner)
    if current:return current
    company=owner.company
    require(company and len(company.types)>=MIN_TYPES,'관리자가 아직 교육 유형을 정하지 않았습니다.',409)
    past=[c.schedule for c in owner.courses.all()[:6]]
    return Course.objects.create(owner=owner,company=company,types=list(company.types),
                                 schedule=draw_course(company.types,past))

def course_id(raw):
    try:return uuid.UUID(str(raw))
    except ValueError:return None

def next_slot(owner,pk):
    pk=course_id(pk)
    course=pk and owner.courses.filter(pk=pk,finished__isnull=True).first()
    require(course is not None,'진행 중인 교육을 찾지 못했습니다.',404)
    s=course_summary(course)
    require(s['next'] is not None,'이미 모든 현장을 마쳤습니다.',409)
    return course,s['next'],course.schedule[s['next']]

def attach(owner,assessment,course_ref,slot):
    """Record a finished single-case game as one slot of a course. Repeated
    imports of the same result are harmless; a slot is filled only once."""
    pk=course_id(course_ref)
    if not pk or type(slot) is not int or not assessment.practice:return
    course=owner.courses.filter(pk=pk,finished__isnull=True).first()
    if not course or not 0<=slot<len(course.schedule):return
    if assessment.schedule!=[course.schedule[slot]] or assessment.course_id:return
    if course.rounds.filter(slot=slot).exists():return
    assessment.course=course;assessment.slot=slot
    assessment.save(update_fields=['course','slot'])
    if course.rounds.count()==len(course.schedule):
        course.finished=timezone.now()
        course.save(update_fields=['finished'])

# --- manager -----------------------------------------------------------------

def manager_view(owner):
    require(owner.role=='manager' and owner.company,'관리자만 볼 수 있습니다.',403)
    c=owner.company
    return dict(name=c.name,code=c.code,types=c.types,updated=c.updated,
                catalogue=type_catalogue(),minimum=MIN_TYPES,size=COURSE_SIZE)

def set_types(owner,data):
    require(owner.role=='manager' and owner.company,'관리자만 바꿀 수 있습니다.',403)
    c=owner.company
    c.types=clean_types(data.get('types'))
    c.save(update_fields=['types','updated'])
    return manager_view(owner)

def trainees(owner):
    require(owner.role=='manager' and owner.company,'관리자만 볼 수 있습니다.',403)
    rows=[]
    for p in owner.company.members.filter(role='trainee').select_related('user').order_by('nickname'):
        current=open_course(p)
        last=p.courses.filter(finished__isnull=False).first()
        rows.append(dict(username=p.user.username,name=p.nickname,joined=p.created,
                         current=course_summary(current) if current else None,
                         last=course_summary(last) if last else None,
                         finishedCount=p.courses.filter(finished__isnull=False).count()))
    return dict(trainees=rows)

def allowed_case(owner,number):
    """Trainees may replay single cases only within their company's types."""
    if owner.role!='trainee':return True
    types=owner.company.types if owner.company else []
    return CASES[number]['typeId'] in types
