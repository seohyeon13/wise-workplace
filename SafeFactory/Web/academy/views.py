"""JSON session interface for the Vue title, exercises, Pod and A4 reports."""
from __future__ import annotations
import json
from functools import wraps
from django.conf import settings
from django.contrib.auth import authenticate,login,logout
from django.http import JsonResponse,FileResponse,HttpResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from . import book,engine,evidence as public_data,report_agent,training
from .bridge import CASE_MODES, DEFAULT_QUALITY, MODES
from .models import Profile

def reject(request,reason=''):
    return JsonResponse({'error':'세션이 만료되었습니다. 화면을 새로고침해 주세요.'},status=403)

def json_api(method,public=False):
    def bind(fn):
        @never_cache
        @wraps(fn)
        def wrapped(request,**kwargs):
            try:
                book.require(request.method==method,'요청 방식이 맞지 않습니다.',405)
                if method=='POST':
                    book.require(request.content_type=='application/json','JSON 형식으로 보내 주세요.',415)
                    try:data=json.loads(request.body)
                    except (ValueError,UnicodeError,RecursionError):raise book.Rejected('잘못된 요청입니다.')
                    book.require(isinstance(data,dict))
                else:data={}
                owner=None
                if request.user.is_authenticated:
                    owner=Profile.objects.select_related('company','user').filter(user=request.user).first()
                    # Former anonymous browser users have no role and must sign up.
                    if not owner or not owner.role:
                        logout(request);owner=None
                book.require(public or owner,'로그인해 주세요.',401)
                result=fn(request,owner,data,**kwargs)
                return JsonResponse(result,json_dumps_params={'ensure_ascii':False})
            except book.Rejected as error:
                return JsonResponse(dict(error=error.message),status=error.status)
        return wrapped
    return bind

def history(owner):
    entries=owner.assessments.select_related('report').prefetch_related('attempts')
    # Never expose future draws, even when resuming a paper.
    return [engine.assessment_summary(e) for e in entries]

def native_status(owner):
    if not getattr(settings,'BRIDGE',None):return {'enabled':False}
    return settings.BRIDGE.status(owner)

@json_api('GET',public=True)
def session(request,owner,data):
    base=dict(catalogue=book.public_catalogue(),csrf=get_token(request))
    if owner is None:
        return dict(base,user=None)
    base.update(user=training.me(owner),nickname=owner.nickname,ai=bool(settings.OPENAI_API_KEY),
                aiProvider='OpenAI' if settings.OPENAI_API_KEY else '',
                native=native_status(owner),entries=history(owner))
    if owner.role=='trainee':base['training']=training.trainee_state(owner)
    else:base['types']=book.policy(owner)
    return base

@json_api('POST',public=True)
def signup(request,owner,data):
    profile=training.signup(data)
    login(request,profile.user,backend='django.contrib.auth.backends.ModelBackend')
    return dict(ok=True,csrf=get_token(request))

@json_api('POST',public=True)
def signin(request,owner,data):
    username=book.short(data,'username',30)
    password=data.get('password')
    book.require(isinstance(password,str) and len(password)<=128,'비밀번호를 입력해 주세요.')
    user=authenticate(request,username=username,password=password)
    book.require(user is not None,'아이디 또는 비밀번호가 맞지 않습니다.',401)
    profile=Profile.objects.filter(user=user).first()
    book.require(profile and profile.role,'아이디 또는 비밀번호가 맞지 않습니다.',401)
    login(request,user)
    return dict(ok=True,csrf=get_token(request))

@json_api('POST',public=True)
def signout(request,owner,data):
    logout(request)
    return dict(ok=True,csrf=get_token(request))

@json_api('GET')
def company(request,owner,data):
    return training.manager_view(owner)

@json_api('POST')
def company_types(request,owner,data):
    return training.set_types(owner,data)

@json_api('GET')
def company_trainees(request,owner,data):
    return training.trainees(owner)

@json_api('GET')
def course(request,owner,data):
    book.require(owner.role=='trainee','교육 대상자만 볼 수 있습니다.',403)
    return training.trainee_state(owner)

@json_api('POST')
def course_start(request,owner,data):
    training.start_course(owner)
    return training.trainee_state(owner)

@json_api('GET')
def ledger(request,owner,data):
    result=dict(native=native_status(owner),entries=history(owner))
    if owner.role=='manager':result['types']=book.policy(owner)
    return result

@json_api('GET')
def show(request,owner,data,pk):
    return engine.describe(engine.owned(owner,pk))

@json_api('POST')
def evidence(request,owner,data,pk):
    exam=engine.owned(owner,pk)
    book.require(exam.phase=='finished','점검을 마친 후 근거를 조회할 수 있습니다.',409)
    ordinal=book.integer(data,'round',0,len(exam.schedule)-1)
    attempt=exam.attempts.filter(ordinal=ordinal,closed=True).first()
    book.require(attempt and attempt.number==exam.schedule[ordinal],'완료한 현장을 찾지 못했습니다.',404)
    step=book.integer(data,'step',0,len(attempt.trail))
    case=book.CASES[attempt.number]
    bit=attempt.trail[step] if step<len(attempt.trail) else book.CLOSE
    refs=book.proof(case,bit,bool(attempt.mask & book.ALT))['refs']
    return public_data.lookup(case,refs)

@json_api('POST')
def draft(request,owner,data,pk):
    return report_agent.draft(owner,pk)

@json_api('GET')
def review(request,owner,data,pk):
    return report_agent.public(report_agent.fetch(owner,pk))

@json_api('POST')
def publish(request,owner,data,pk):
    return report_agent.publish(owner,pk,data)

@json_api('GET')
def edition(request,owner,data,pk,version):
    r=report_agent.fetch(owner,pk)
    book.require(0<version<=r.version,'해당 발급본을 찾지 못했습니다.',404)
    return dict(final=r.editions.get(version=version).final)

@json_api('POST')
def native(request,owner,data):
    bridge=getattr(settings,'BRIDGE',None)
    book.require(bridge,'게임 연결이 꺼져 있습니다. Play-SafeFactory.cmd로 시작해 주세요.',409)
    mode=book.short(data,'mode',16)
    if owner.role=='trainee' and mode in MODES:
        book.require(mode in CASE_MODES,'관리자가 정한 교육 과정으로 진행해 주세요.',403)
        book.require(training.allowed_case(owner,book.integer(data,'case',1,24)),
                     '우리 회사 교육 유형에 없는 사례입니다.',403)
    if mode=='exam':
        book.require(book.policy(owner),'관리자 페이지에서 먼저 교육 유형을 선택해 주세요.',409)
    if mode=='course':
        book.require(owner.role=='trainee','교육 대상자만 시작할 수 있습니다.',403)
        course=training.assigned_course(owner,book.short(data,'course',40))
        # Only this server-side branch can resume the trainee's assigned paper.
        return bridge.launch(owner,dict(mode='resume',quality=data.get('quality',DEFAULT_QUALITY)),
                             course=(str(course.pk),None))
    return bridge.launch(owner,data)

@require_safe
@never_cache
def home(request):
    path=settings.WEB_ROOT/'index.html'
    if path.is_file():return FileResponse(path.open('rb'),content_type='text/html; charset=utf-8')
    return HttpResponse('웹 화면을 빌드해 주세요. Web/client 에서 npm ci 후 npm run build',status=503)

@require_safe
def alive(request):
    return JsonResponse({'app':'safe-factory-vue','edition':2,'game':bool(getattr(settings,'BRIDGE',None))})
