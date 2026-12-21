"""Server-owned progress, grading and reasons. Only finished actions set a bit."""
from django.db import transaction
from django.conf import settings
from django.utils import timezone
from .book import (BOOK,CASES,STOP,ALT,CLOSE,RNG,goal,proof,needed,visible,placed,complete,
                   goals,blocked,draw,require,short,integer,summary,Rejected,policy,selection,EXAM_SIZE,MINIMUM)
from .models import Profile,Assessment,Attempt,Event

def event(a,kind,bit,label,result='ok',detail=''):
    Event.objects.create(attempt=a,kind=kind,bit=bit,label=label[:220],result=result,detail=detail[:550])

def penalty(a,result,label,bit=0,detail=''):
    if result=='order':a.order_errors+=1
    elif result=='reason':a.reason_errors+=1
    else:a.actions+=1
    event(a,'mistake',bit,label,result,detail)

def current(e):
    return e.attempts.get(ordinal=e.position)

def row(a,expand=False):
    c=CASES[a.number]
    data=dict(**summary(c),points=a.points,sif=c['sif'],closed=a.closed,
              missed=a.order_errors,wrong=a.actions,reasons=a.reason_errors,hints=a.received,elapsed=a.elapsed)
    if expand:
        data.update(trail=[proof(c,b,bool(a.mask&ALT)) for b in a.trail]+([proof(c,CLOSE)] if a.closed else []),
                    actions=list(a.events.values('label','kind','bit','detail','result')),
                    advice=list(a.hints.filter(delivered=True).values('question','answer','basis','source','charged')),
                    caseURL=c['caseURL'],verify=c['verify'])
    return data

def assessment_summary(e,expand=False):
    all_rounds=list(e.attempts.all())
    ended=[r for r in all_rounds if r.closed]
    points=sum(r.points for r in ended)
    count=len(e.schedule)
    # Preserve the grading rule on archived six-site results.
    legacy=count==6 and not e.practice
    failed=any(CASES[r.number]['sif'] and r.points==0 if legacy else r.points<MINIMUM for r in ended)
    graded=e.phase=='finished' and not e.practice and len(ended)==count and count in (EXAM_SIZE,6)
    grade=(not failed and (not legacy or points>=40)) if graded else None
    return dict(id=str(e.pk),practice=e.practice,channel=e.channel,phase=e.phase,completed=len(ended),
                revision=e.revision,position=e.position,count=count,legacy=legacy,types=e.types,
                courseId=str(e.course_id) if e.course_id else None,
                title=CASES[e.schedule[0]]['name'] if e.practice else ('이전 종합 점검 · 6건' if legacy else '종합 점검 · 5건'),
                total=points,minimum=40 if legacy else MINIMUM,critical=failed and not e.practice,
                passed=grade,started=e.started,updated=e.updated,
                cases=[row(a,expand) for a in ended] if expand else [],
                reportId=str(e.report.pk) if hasattr(e,'report') else None)

def instructions(a):
    c=CASES[a.number]
    active=[]
    for o in c['objects']:
        if not visible(a,o):continue
        info={k:o[k] for k in ('token','bit','where','label','verb','name','take','alternate','source','expert')}
        if o['source']>=0:
            source=c['objects'][o['source']]
            info['supply']=source['name']
            info['from']=source['where']
        active.append(info)
    return active

def describe(e):
    data=assessment_summary(e,e.phase=='finished')
    if e.phase=='finished' or e.channel=='ue':return data
    a=current(e)
    c=CASES[a.number]
    data['active']=dict(**row(a),mask=a.mask,heard=a.heard,
        media=[p.stem for p in settings.MEDIA_ROOT.glob(f'S{a.number:02d}*.mp4')],
        pictures=[p.stem for p in (settings.MEDIA_ROOT/'tools').glob(f'S{a.number:02d}-*.jpg')],
        clues=[dict(title=r['title'],text=r['text'])for r in c['clues']],
        evidence=[proof(c,b,bool(a.mask&ALT)) for b in a.trail]+([proof(c,CLOSE)] if a.closed else []),
        brief=c['brief'],zone=c['station']['zone'],tip=c['station']['request'],chief=c['station']['chief'],
        workers=c['workers'],introduction=c['intro'],verify=c['verify'],captions=c['movie'],
        supplies=[dict(token=i,name=c['objects'][i]['name']) for i in a.inventory],
        targets=instructions(a) if a.mask&STOP else [],
        history=list(a.hints.filter(delivered=True).values('question','answer','basis','source','charged')),
        events=list(a.events.order_by('-id')[:35].values('kind','label','result','detail')),
        ready=complete(c,a.mask),passedSteps=[goal(c,i,bool(a.mask&ALT))['label']for i in a.trail],
        allSteps=2+len(goals(c)))
    if a.quiz:
        data['quiz']={k:a.quiz[k] for k in ('prompt','options')}
    return data

def new_round(e):
    Attempt.objects.create(assessment=e,number=e.schedule[e.position],ordinal=e.position)

@transaction.atomic
def begin(owner,practice=None,types=None):
    owner=Profile.objects.select_for_update().get(pk=owner.pk)
    if practice is not None:require(type(practice) is int and practice in CASES)
    kinds=[] if practice else (policy(owner) if types is None else selection(types))
    e=Assessment.objects.create(owner=owner,types=kinds,schedule=[practice] if practice else draw(kinds),
                                practice=bool(practice))
    new_round(e)
    return describe(e)

def quiz(a,bit,token=-1,who=0):
    c=CASES[a.number]
    f=goal(c,bit,token>=0 and c['objects'][token]['alternate'])
    q=f['reason']
    indices=RNG.sample(range(len(q['options'])),len(q['options']))
    a.quiz=dict(bit=bit,token=token,who=who,prompt=f['label'],options=[q['options'][k]for k in indices],
                correct=indices.index(q['index']))

def act_on_object(a,o,ui):
    i=o['token']
    if o['take']:
        a.inventory.append(i)
        event(a,'pick',o['bit'],o['verb'],'ok',o['where'])
    else:
        a.placed.append(i)
        if o['source']>=0:a.inventory.remove(o['source'])
        event(a,'apply',o['bit'],o['verb'],'ok',o['where'])
    ui['motion']=dict(file=f'S{a.number:02d}-{i:02d}',text=o['verb'],cuts=o.get('cuts',[]))
    ui['message']=o.get('result') or o['verb']+' 완료'

def handle_object(a,num,ui):
    c=CASES[a.number]
    require(a.mask&STOP and 0<=num<len(c['objects']),'먼저 작업자를 만나 주세요.')
    o=c['objects'][num]
    require(visible(a,o),'이미 처리한 항목입니다.',409)
    missing=blocked(a,o)
    if missing=='order':
        todo=' · '.join(f['label'] for f in goals(c)if f['bit']&needed(c,o['bit'])&~a.mask)
        penalty(a,'order',o['verb'],o['bit'],todo)
        ui.update(message='먼저 확인할 조치가 있습니다. '+todo,error=True)
    elif missing=='step':
        todo=next(q for q in c['objects'] if 1<<q['token']&o['depend']&~placed(a))
        ui.update(message=todo['verb']+'부터 진행해 주세요.')
    elif missing=='supply':
        first=c['objects'][o['source']]
        ui.update(message=first['where']+'에서 '+first['name']+'부터 챙겨 주세요.')
    elif not o['take'] and not o['group']&~(placed(a)|(1<<num)):
        quiz(a,o['bit'],num)
    else:
        act_on_object(a,o,ui)

def confirm(e,a,data,ui):
    q=a.quiz;choice=integer(data,'choice',0,len(q['options'])-1)
    bit=q['bit'];c=CASES[a.number]
    if choice!=q['correct']:
        penalty(a,'reason',q['prompt'],bit,q['options'][choice])
        ui.update(message='이 조치가 필요한 이유를 다시 골라 주세요.',error=True)
        return
    a.quiz={}
    require(not needed(c,bit)&~a.mask and not a.mask&bit,'단계가 달라졌습니다.',409)
    alt=False
    if bit==CLOSE:
        a.closed=True
        a.elapsed=max(0,round((timezone.now()-a.started).total_seconds()))
        e.phase='handover'
        ui.update(message=c['conclusion'])
    elif bit==STOP:
        a.heard|=1<<q['who']
        require(a.heard==(1<<len(c['workers']))-1)
        ui.update(message=c['station']['ack'])
    else:
        obj=c['objects'][q['token']]
        require(not blocked(a,obj) and visible(a,obj))
        act_on_object(a,obj,ui)
        alt=obj['alternate']
    if bit!=CLOSE:
        a.mask|=bit|(ALT if alt else 0)
        a.trail.append(bit)
    ui['proof']=proof(c,bit,alt)
    event(a,'close' if bit==CLOSE else 'confirm',bit,q['prompt'],'ok',q['options'][choice])

@transaction.atomic
def advance(owner,pk,data):
    e=owned(owner,pk,True)
    require(e.channel=='web' and e.phase!='finished','종료되었거나 게임에서 진행 중인 기록입니다.',409)
    require(e.revision==integer(data,'revision',0,2**31-1),'다른 창에서 진행 상태가 변경되었습니다.',409)
    op=short(data,'op',30)
    a=current(e);c=CASES[a.number];ui={};score=a.points
    if e.phase=='movie' and op=='watch':
        e.phase='task'
        event(a,'movie',0,'사고 재연 확인')
    elif e.phase=='handover' and op=='next':
        if e.position+1==len(e.schedule):
            e.phase='finished';e.finished=timezone.now()
        else:
            e.position+=1
            e.phase='movie'
            new_round(e)
    elif e.phase!='task':
        raise Rejected('현재 단계에서는 선택할 수 없습니다.',409)
    elif a.quiz:
        if op=='cancel':a.quiz={}
        elif op=='reason':confirm(e,a,data,ui)
        else:raise Rejected('먼저 이유를 고르거나 닫아 주세요.',409)
    elif op=='talk':
        who=integer(data,'who',0,len(c['workers'])-1)
        require(not a.mask&STOP and not a.heard&(1<<who),'이미 대피를 요청했습니다.',409)
        if (a.heard|(1<<who))!=(1<<len(c['workers']))-1:
            a.heard|=1<<who
            event(a,'talk',STOP,c['workers'][who]['speaker']+' 대피 요청')
            ui.update(message='다른 작업자에게도 직접 중지와 대피를 요청해 주세요.')
        else:quiz(a,STOP,who=who)
    elif op=='item':
        handle_object(a,integer(data,'token',0,27),ui)
    elif op=='ignore':
        penalty(a,'wrong','위험이 없다고 판단')
        ui.update(message='현장의 단서를 다시 살펴보세요.',error=True)
    elif op=='close':
        if complete(c,a.mask):quiz(a,CLOSE)
        else:
            penalty(a,'order','확인 전 인계',CLOSE)
            ui.update(message='아직 미완료된 조치가 있습니다.',error=True)
    else:raise Rejected('지원하지 않는 행동입니다.')
    a.save()
    e.revision+=1
    e.save()
    return {**describe(e),'feedback':{**ui,'cost':score-a.points}}

def owned(owner,pk,lock=False):
    src=Assessment.objects.select_for_update() if lock else Assessment.objects
    e=src.filter(owner=owner,pk=pk).first()
    require(e is not None,'점검 기록을 찾지 못했습니다.',404)
    return e
