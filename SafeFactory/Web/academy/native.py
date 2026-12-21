"""Translate the UE save format into the same assessment domain used by Vue.

This is a local, single-user teaching simulator, not an anti-cheat boundary.
The translator accepts only a valid case assignment, trail, inventory and
penalty counts. An imported final score and free-form action labels are ignored.
"""
from __future__ import annotations
import uuid
from django.db import transaction
from django.utils import timezone
from .models import Assessment,Attempt,Event,Hint,Course
from .book import EXAM_SIZE,selection,TYPE_LABELS,valid_draw,BOOK,CASES,STOP,CLOSE,ALT,goal,goals,needed,complete,integer,require,short,Rejected
from .engine import event,assessment_summary
from .coach import Call,advise,signature

CATALOGUE={tuple(sheet[k:k+6]) for sheet in BOOK['cycles'] for k in (0,6,12,18)}

def array(data,key,limit):
    a=data.get(key,[])
    require(isinstance(a,list) and len(a)<=limit)
    return a

def field_id(raw):
    try:return str(uuid.UUID(raw))
    except (ValueError,TypeError,AttributeError):raise Rejected('회차 식별자를 확인해 주세요.')

def bits(n,mask):
    return [i for i in range(n) if mask&(1<<i)]

def decode_round(raw,closed=False):
    require(isinstance(raw,dict))
    n=integer(raw,'id',1,24)
    c=CASES[n]
    require(c['facility']==integer(raw,'site',0,5))
    trial=Attempt(number=n,ordinal=c['facility'],closed=closed)
    trial.mask=integer(raw,'mask',0,255)
    trail=array(raw,'trail',8)
    alt=bool(trial.mask&ALT)
    require(not alt or (n==6 and trial.mask&1))
    existing=0
    for k in trail:
        require(type(k) is int and k in {STOP,*[r['bit']for r in goals(c)]})
        require(not existing&k and not needed(c,k)&~existing)
        existing|=k
    require(existing==trial.mask&~ALT)
    require(not closed or complete(c,trial.mask),'완료되지 않은 현장이 있습니다.')
    trial.trail=trail
    full=(1<<len(c['workers']))-1
    trial.heard=integer(raw,'heard',0,full)
    if trial.mask&STOP:trial.heard=full
    else:require(trial.heard!=full)
    count=len(c['objects'])
    taken=integer(raw,'taken',0,(1<<count)-1)
    installed=integer(raw,'placed',0,(1<<count)-1)
    require(trial.mask&STOP or not(taken or installed))
    used=set()
    for k in bits(count,taken):require(c['objects'][k]['take'])
    for k in bits(count,installed):
        o=c['objects'][k]
        require(not o['take']and not needed(c,o['bit'])&~trial.mask)
        require(not o['depend']&~installed)
        if o['source']>=0:
            require(taken&(1<<o['source']) and o['source'] not in used)
            used.add(o['source'])
        if n==6:require(bool(o['alternate'])==alt)
    for f in goals(c):
        bit=f['bit']
        targets=[o for o in c['objects'] if o['bit']==bit and not o['take'] and (n!=6 or bool(o['alternate'])==alt)]
        require(bool(targets))
        require(bool(existing&bit)==all(installed&(1<<o['token']) for o in targets),'설비와 조치 기록이 일치하지 않습니다.')
    trial.inventory=array(raw,'pack',count)
    require(all(type(i)is int for i in trial.inventory) and len(set(trial.inventory))==len(trial.inventory))
    require(set(trial.inventory)==set(bits(count,taken))-used,'소지품을 확인해 주세요.')
    trial.placed=bits(count,installed)
    trial.actions=integer(raw,'choices',0,100000)
    trial.reason_errors=integer(raw,'reasons',0,100000)
    trial.order_errors=integer(raw,'early',0,100000)
    trial.received=len(array(raw,'pod',1024))
    total=trial.actions+trial.reason_errors+trial.order_errors+trial.received
    require(total==integer(raw,'mistakes',0,100000),'감점 기록을 확인해 주세요.')
    return trial

def past(raw):
    lines=[]
    for h in array(raw,'pod',1024):
        require(isinstance(h,dict))
        lines.append(dict(question=short(h,'question',500),answer=short(h,'answer',1600),
                basis=short(h,'basis',256,True)[:250],source='ai' if h.get('ai') is True else 'rule'))
    return lines

def translate(a,raw):
    # Only numeric IDs cross from UE to the transcript. Titles, reasons and
    # action text always come from the current course data on the server.
    c=CASES[a.number]
    lines=past(raw)
    hist=[]
    confirmed=[]
    faults=[a.actions,a.order_errors,a.reason_errors]
    alt=bool(a.mask&ALT)
    logs=array(raw,'events',2048)
    source=set(bits(len(c['objects']),raw['taken']))|set(a.placed)
    errors=['wrong','order','reason']
    for e in logs:
        require(isinstance(e,dict))
        k=short(e,'kind',16)
        i=integer(e,'id',0,100000)
        bit=integer(e,'bit',0,512)
        if k=='talk':
            require(i<len(c['workers']))
            label=c['workers'][i]['speaker']+' 대피 요청'
            hist.append((k,STOP,label,'ok',''))
        elif k=='object':
            require(i in source)
            source.remove(i)
            o=c['objects'][i]
            hist.append(('pick' if o['take'] else 'apply',o['bit'],o['verb'],'ok',o['where'] or o['label']))
        elif k=='hint':
            require(i<len(lines))
            hist.append((k,0,'포드 질문','received',lines[i]['question']))
        elif k in ('fault','confirm'):
            g=goal(c,bit,alt) if bit else None
            label=g['label'] if g else '위험을 해소하지 못하는 행동'
            if k=='fault':
                require(i<len(faults) and faults[i]>0)
                faults[i]-=1
                extra=''
                if i==2 and g:
                    q=g['reason']
                    choice=integer(e,'choice',0,len(q['options'])-1)
                    extra=q['options'][choice]
                elif i==1 and g:extra='선행조건 미충족'
                hist.append(('mistake',bit,label,errors[i],extra))
            else:
                require(g)
                confirmed.append(bit)
                q=g['reason']
                hist.append(('close' if bit==CLOSE else 'confirm',bit,label,'ok',q['options'][q['index']]))
        else:raise Rejected('지원하지 않는 게임 이벤트입니다.')
    expected=[*a.trail]+([CLOSE] if a.closed else [])
    require(not confirmed or expected[-len(confirmed):]==confirmed)
    # Old saves contain the final mask and counts but no fine-grained order.
    # Restore only those facts and label them accordingly.
    old=[]
    for bit in expected[:len(expected)-len(confirmed)]:
        old.append(('close' if bit==CLOSE else 'confirm',bit,goal(c,bit,alt)['label'],'ok','이전 저장 기록'))
    for i,m in enumerate(faults):
        if m:old.append(('mistake',0,['행동 오류','선행조건 오류','이유 오답'][i],errors[i],f'이전 기록 {m}회'))
    return old+hist,lines

def hint(payload):
    a=decode_round(payload.get('current'))
    q=short(payload,'question',500)
    directions=short(payload,'directions',1000,True)
    history,lines=translate(a,payload['current'])
    state=dict(history=[dict(question=x['question'],answer=x['answer'])for x in lines[-6:]],
               events=[dict(kind=k,label=label,result=result)for k,_,label,result,_ in history[-12:]])
    with Call(('game-hint',field_id(payload.get('key')))):
        return advise(a,q,native=dict(directions=directions,specific=bool(payload.get('specific'))),env=state)

def saved_round(a):
    """Rebuild the native handover for a course started in the old player."""
    c=CASES[a.number]
    taken=set(a.inventory)
    taken.update(c['objects'][i]['source'] for i in a.placed if c['objects'][i]['source']>=0)
    pod=[dict(question=h.question,answer=h.answer,basis=h.basis,ai=h.source=='ai')
         for h in a.hints.filter(delivered=True,charged=True)]
    require(len(pod)==a.received,'이전 힌트 내역을 확인해 주세요.')
    return dict(id=a.number,site=c['facility'],viewed=True,mask=a.mask,trail=a.trail,
                heard=a.heard,taken=sum(1<<i for i in taken),placed=sum(1<<i for i in a.placed),
                pack=a.inventory,pod=pod,choices=a.actions,reasons=a.reason_errors,early=a.order_errors,
                mistakes=a.actions+a.reason_errors+a.order_errors+a.received)

def course_seed(course):
    """A new paper starts at the gate. A legacy one resumes at its last handover."""
    from .training import rounds
    done=rounds(course)
    require(valid_draw(course.schedule,course.types) and len(done)<EXAM_SIZE
            and set(done)==set(range(len(done))),'교육 배정 기록을 확인해 주세요.')
    completed=[saved_round(done[i]) for i in range(len(done))]
    require([r['id'] for r in completed]==course.schedule[:len(done)])
    n=course.schedule[len(done)]
    return dict(version=3,stage=1,attempt=str(course.pk),types=list(course.types),order=list(course.schedule),
                sheet=course.owner.courses.filter(started__lt=course.started).count(),
                completed=completed,current=dict(id=n,site=CASES[n]['facility'],viewed=False,
                mask=0,trail=[],heard=0,taken=0,placed=0,pack=[],choices=0,reasons=0,early=0,mistakes=0))

def store_attempt(e,i,a,raw):
    history,lines=translate(a,raw)
    a.assessment=e
    a.ordinal=i
    a.save()
    Event.objects.bulk_create([Event(attempt=a,kind=k,bit=bit,label=label[:220],result=result,detail=detail[:550])
                               for k,bit,label,result,detail in history])
    Hint.objects.bulk_create([Hint(attempt=a,delivered=True,charged=True,context=signature(a,h['question']),**h) for h in lines])

@transaction.atomic
def record_course(owner,course_id,payload):
    """Commit completed cases once, using the same paper for all five and any resumes."""
    key=field_id(payload.get('key'))
    require(owner.role=='trainee' and key==field_id(course_id) and payload.get('practice',False) is False)
    course=Course.objects.select_for_update().filter(owner=owner,pk=key).first()
    require(course is not None and course.types==payload.get('types')
            and payload.get('order',course.schedule)==course.schedule and valid_draw(course.schedule,course.types),
            '교육 유형과 배정 내역을 확인해 주세요.')
    rows=array(payload,'completed',EXAM_SIZE)
    attempts=[decode_round(r,True) for r in rows]
    count=len(rows)
    require(count and [a.number for a in attempts]==course.schedule[:count],'배정된 사례 순서와 다릅니다.')
    paper,_=Assessment.objects.get_or_create(owner=owner,external=key,defaults=dict(
        channel='ue',course=course,types=course.types,schedule=course.schedule,phase='task'))
    require(paper.course_id==course.pk and paper.slot is None and not paper.practice and
            paper.channel=='ue' and paper.schedule==course.schedule and paper.types==course.types)
    previous=list(paper.attempts.all())
    require(len(previous)<=count and all(
        a.ordinal==i and a.number==attempts[i].number and a.points==attempts[i].points
        for i,a in enumerate(previous)),'이미 반영된 점검 기록과 다릅니다.')
    if len(previous)<count:
        require(course.finished is None and paper.phase!='finished')
        for i in range(len(previous),count):
            store_attempt(paper,i,attempts[i],rows[i])
        paper.position=min(count,EXAM_SIZE-1)
        if count==EXAM_SIZE:
            paper.phase='finished'
            paper.finished=course.finished=timezone.now()
            course.save(update_fields=['finished'])
        paper.save(update_fields=['position','phase','finished','updated'])
    return paper

@transaction.atomic
def finish(owner,payload,*,legacy=False,course=None):
    key=field_id(payload.get('key'))
    attempts=array(payload,'completed',6)
    practice=payload.get('practice',False)
    require(type(practice)is bool)
    archived=legacy and len(attempts)==6 and not practice and 'types' not in payload
    require(len(attempts)==(1 if practice else 6 if archived else EXAM_SIZE))
    if course and course[1] is None:
        require(not practice and not archived)
        e=record_course(owner,course[0],payload)
    else:
        exams=[decode_round(r,True) for r in attempts]
        schedule=[a.number for a in exams]
        types=[]
        if archived:
            require(tuple(schedule) in CATALOGUE,'이전 출제 조합을 확인해 주세요.')
        elif not practice:
            types=selection(payload.get('types',list(TYPE_LABELS)))
            require(valid_draw(schedule,types),'출제 유형과 배정 순서를 확인해 주세요.')
        e,new=Assessment.objects.get_or_create(owner=owner,external=key,defaults=dict(channel='ue',
            practice=practice,types=types,schedule=schedule,position=len(exams)-1,phase='finished',finished=timezone.now()))
        require(e.schedule==schedule and e.types==types and e.practice==practice and e.channel=='ue' and e.phase=='finished')
        if new:
            for i,(a,r) in enumerate(zip(exams,attempts,strict=True)):
                store_attempt(e,i,a,r)
    if course and e.practice:
        from .training import attach
        attach(owner,e,*course)
    result=assessment_summary(e)
    return dict(assessment=str(e.pk),total=result['total'],passed=result['passed'],practice=e.practice)
