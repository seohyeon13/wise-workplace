"""JSON session interface for the Vue title, exercises, Pod and A4 reports."""
from __future__ import annotations
import json,uuid
from functools import wraps
from django.conf import settings
from django.contrib.auth import login,get_user_model
from django.db import transaction
from django.http import JsonResponse,FileResponse,HttpResponse
from django.middleware.csrf import get_token
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe
from . import book,engine,report_agent
from .models import Profile,ExamPolicy

def reject(request,reason=''):
    return JsonResponse({'error':'세션이 만료되었습니다. 화면을 새로고침해 주세요.'},status=403)

def json_api(method):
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
                if fn.__name__=='session':
                    if not request.user.is_authenticated:
                        with transaction.atomic():
                            user=get_user_model().objects.create_user('local_'+uuid.uuid4().hex)
                            Profile.objects.create(user=user)
                        login(request,user)
                    data['_csrf']=get_token(request)
                book.require(request.user.is_authenticated,'다시 접속해 주세요.',401)
                owner=Profile.objects.get_or_create(user=request.user)[0]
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

@json_api('GET')
def session(request,owner,data):
    return dict(catalogue=book.public_catalogue(),types=book.policy(),csrf=data['_csrf'],nickname=owner.nickname,
                ai=bool(settings.OPENAI_API_KEY),native=native_status(owner),
                entries=history(owner))

@json_api('GET')
def ledger(request,owner,data):
    return dict(entries=history(owner),types=book.policy(),native=native_status(owner))

@json_api('POST')
def set_types(request,owner,data):
    types=book.selection(data.get('types'))
    ExamPolicy.objects.update_or_create(pk=1,defaults={'types':types})
    return dict(types=types)

@json_api('GET')
def show(request,owner,data,pk):
    return engine.describe(engine.owned(owner,pk))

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
