"""Evidence-first port of the original reporting agent (4 A4 sheets)."""
from __future__ import annotations
import re
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from .book import CASES,CLOSE,ALT,STOP,goal,goals,proof,require,short,integer
from .coach import Call,Unavailable,ask
from .engine import owned,assessment_summary
from .models import Report,Edition

FIELDS=('feeling','reason','future')
GUIDE=dict(
    feeling='점검 중 기억에 남은 장면과 그때 느낀 점을 써 주세요.',
    reason='그때 조치를 하지 않았다면 어떤 사고로 이어질 수 있었나요?',
    future='같은 현장을 다시 맡으면 가장 먼저 무엇을 확인할지 써 주세요.')

def evidence(a):
    c=CASES[a.number]
    alt=bool(a.mask&ALT)
    done=[goal(c,b,alt)['label'] for b in a.trail if b not in (STOP,CLOSE)]
    wrong=[{'kind':v.result,'action':v.label,'selected':v.detail}for v in a.events.filter(kind='mistake')[:10]]
    facts=dict(scenario=c['id'],title=c['name'],type=c['category'],sif=c['sif'],score=a.points,
        solved=a.closed,hazard=c['caseTitle'],done=done,verify=c['verify'],mistakes=wrong,
        wrong=a.actions,order=a.order_errors,reason=a.reason_errors,hints=a.received,
        law=list(dict.fromkeys(goal(c,x['bit'],alt)['cite'] for x in goals(c))),
        correct=' → '.join(done),evacuated=bool(a.mask&STOP))
    return facts

def weakness(f):
    # Same weighting as the old report. A wrong reason is a failed knowledge check.
    w=(10-f['score'])*2+(f['wrong']+f['order'])*3+f['hints']*2
    if not f['solved']:w+=15
    if f['reason']:w+=4
    if f['sif']:w+=1
    return w

def pick_focus(facts, n=3):
    ranked = sorted(facts, key=lambda f: (-weakness(f), f['scenario']))
    chosen = [f for f in ranked if weakness(f) > 1][:n]
    if len(chosen) < 2:  # 모두 잘 했어도 사망사고급 상황 위주로 2개는 돌아본다
        rest = [f for f in sorted(facts, key=lambda f: (not f['sif'], f['scenario'])) if f not in chosen]
        chosen += rest[:2 - len(chosen)]
    return chosen



def why_focus(f):
    parts=[]
    if f['wrong']:parts.append(f"위험 판단을 {f['wrong']}회 수정했습니다.")
    if f['order']:parts.append(f"조치 순서를 {f['order']}회 다시 확인했습니다.")
    if f['reason']:parts.append(f"이유 선택에서 {f['reason']}회 오답이 있었습니다.")
    if f['hints']:parts.append(f"포드의 도움을 {f['hints']}회 받았습니다.")
    if parts:return ' '.join(parts)
    return ('중대 사고로 이어질 수 있는 사례입니다. ' if f['sif'] else '모든 조치를 마쳤습니다. ')+f['verify']

def clean(line,budget):
    line=' '.join(line.split())
    if not line or len(line)>budget or re.search(r'https?://|<[^>]*>|\d+\s*점|합격|불합격|이수 판정',line):
        raise Unavailable('format')
    return line

def review_summary(facts,focus):
    flawless=[f for f in facts if f['score']==10]
    reasons=sum(f['reason'] for f in facts)
    premature=sum(f['order'] for f in facts)
    actions=sum(f['wrong'] for f in facts)
    helped=sum(f['hints']>0 for f in facts)
    if len(flawless)==len(facts):
        return '모든 사례에서 힌트나 재시도 없이 조치를 마쳤습니다. 작업자 대피와 최종 인계까지 확인했습니다.'
    if flawless:
        line=f"{len(facts)}건 중 {len(flawless)}건은 힌트나 재시도 없이 마쳤습니다."
    else:
        line='각 현장에서 작업자에게 대피를 요청하고, 필요한 조치를 마친 후 작업반장에게 인계했습니다.'
    review=focus[0]['title']
    if reasons and reasons>=max(premature,actions):
        return line+f" 이유를 다시 선택한 기록이 {reasons}회 있습니다. 각 조치가 어떤 사고를 막았는지 되짚어 보세요."
    if premature:
        return line+f" 선행조건을 충족하기 전에 조치를 시도한 기록이 {premature}회 있습니다."
    if actions:
        return line+f" {review}에서 위험과 조치가 어떻게 연결되는지 다시 확인하세요."
    return line+f" 포드의 도움을 받은 {helped}건을 다시 연습해 보세요."

def review_opinion(draft,answers):
    # Only remark on actions present in this report. A self-assessment is
    # never treated as evidence that a particular action actually happened.
    focus=draft['focus'][0]
    target=next(x for x in draft['cases'] if x['scenario']==focus['scenario'])
    strong=max(draft['cases'],key=lambda x:x['score'])
    lines=[]
    if strong['score']==10:
        lines.append(strong['title']+' 현장은 힌트나 재시도 없이 조치를 마쳤습니다.')
    else:
        lines.append('모든 사례에서 작업자 대피와 작업반장 인계 기록이 있습니다.')
    point=focus.get('review')
    if point:
        issue='이유를 다시 선택했습니다.' if point['kind']=='reason' else '선행조건을 놓쳤습니다.'
        lines.append('‘'+target['title']+'’에서 ‘'+point['label']+'’의 '+issue)
        lines.append(point['why'])
    else:
        lines.append('‘'+target['title']+'’ 현장을 다시 살펴보세요.')
        if target['reason']:
            lines.append('조치 이유를 다시 선택한 기록이 있습니다. 각 조치가 어떤 위험을 줄였는지 현장별 복습에서 확인해 보세요.')
        elif target['order']:
            lines.append('선행조건을 만족하기 전에 다음 조치를 시도했습니다. 순서를 바꿔도 되는 일과 먼저 확인할 일을 구분해 보세요.')
        elif target['wrong']:
            lines.append('처음에 선택한 행동과 최종 조치가 어떻게 달랐는지 비교해 보세요.')
        elif target['hints']:
            lines.append('포드와 나눈 대화를 가린 뒤 같은 상황에서 필요한 물건과 작업자를 직접 찾아보세요.')
        else:
            lines.append('실제로 수행한 조치는 “'+target['correct']+'”입니다.')
    if answers['future']:
        lines.append('다음 점검에서는 작성한 계획에 따라 ‘'+target['title']+'’의 위험 요인과 첫 조치를 연결해 설명해 보세요.')
    elif not answers['reason']:
        lines.append('다음 점검 때 어떤 위험을 먼저 확인할지 한 가지 정리해 보세요.')
    return ' '.join(lines)

def draft_text(facts,focus):
    fields=['overview']+['summary_'+f['scenario']for f in facts]+['focus_'+f['scenario']for f in focus]
    try:
        result=ask(
          '너는 슬기로운 현장생활의 안전교육 보고서 작성 에이전트다. 각 현장의 사실만 토대로 보고서체(~했습니다)로 쓴다. '
          'overview에는 잘한 점과 반복된 실수를 두 문장 110자 이내로 쓴다. '
          'summary_로 시작하는 각 항목에는 그 사례에서 실제로 수행한 조치를 done에서 구체적으로 찾아 한 문장 65자 안에 쓴다. '
          'focus_ 항목에는 해당 기록의 실수, 이유 오답, 포드 도움 횟수에 근거한 복습 이유를 한 문장 80자 안에 쓴다. '
          '오류가 없으면 해당 현장을 다시 검토할 가치만 쓴다. hints가 0이면 도움을 받았다고 쓰지 않는다. '
          '교육 시뮬레이션이다. 점수, 합격, 이수, 실제 사고 발생, 미조치, 의도는 서술하지 않는다.',
          dict(records=facts,focusIds=[f['scenario']for f in focus]),fields,timeout=26,tokens=1900)
        return {k:clean(v,175 if k=='overview' else (119 if k.startswith('focus') else 89)) for k,v in result.items()},'ai'
    except Unavailable as ex:
        data={'overview':review_summary(facts,focus)}
        for f in facts:
            data['summary_'+f['scenario']]=f['correct']
        for f in focus:data['focus_'+f['scenario']]=why_focus(f)
        return data,'rule' if str(ex)=='offline' else 'fallback'

def focus_material(attempt):
    """Use the recorded step, with references from the course, never a model URL."""
    case=CASES[attempt.number]
    alt=bool(attempt.mask&ALT)
    steps=[b for b in attempt.trail if b not in (STOP,CLOSE)]
    known={STOP,CLOSE,*steps}
    # A numerical grade from an older save has no event to attribute.
    faults=[(e.result,e.bit) for e in attempt.events.filter(kind='mistake')
            if e.bit in known and e.result in ('reason','order')]
    fault=next((e for e in faults if e[0]=='reason'),faults[0] if faults else None)
    review=None
    if fault:
        kind,bit=fault
        g=goal(case,bit,alt)
        review=dict(kind=kind,label=g['label'],why=g['why'])
        steps.insert(0,bit)
    links={}
    for bit in dict.fromkeys(steps):
        for ref in proof(case,bit,alt)['refs']:
            url=ref['url']
            if not url.startswith('https://'):continue
            caption=ref['short'] if ref['kind']!='규칙' else '규칙 '+ref['short']
            if url in links:
                # Several articles can share a single official link.
                labels=links[url]['labels']
                if caption not in labels:
                    labels.append(caption)
                    links[url]['title']+=' · '+ref['title']
            else:
                links[url]=dict(url=url,title=ref['org']+' · '+ref['title'],labels=[caption])
    return dict(review=review,links=[dict(url=x['url'],title=x['title'],label=' · '.join(x['labels']))
                                    for x in links.values()])

def compose(e):
    # The same scenario can appear twice. Keep distinct event histories,
    # prompt keys and review material for both attempts.
    attempts={}
    facts=[]
    for a in e.attempts.all():
        f=evidence(a)
        if f['scenario'] in attempts:
            f['scenario']+=f"_round{a.ordinal+1}"
            f['title']+=' (재출제)'
        attempts[f['scenario']]=a
        facts.append(f)
    focus=pick_focus(facts)
    words,source=draft_text(facts,focus)
    overall=assessment_summary(e)
    count=sum(f['wrong']+f['order']+f['reason'] for f in facts)
    help_count=sum(f['hints']for f in facts)
    cases=[dict(**{k:f[k] for k in ('scenario','title','type','sif','score','solved','hazard','correct','law',
        'wrong','order','reason','hints')},summary=words['summary_'+f['scenario']]) for f in facts]
    return dict(assessmentId=str(e.pk),source=source,createdAt=timezone.now().isoformat(),
        provider=settings.AI_PROVIDER if source=='ai' else '',
        total=overall['total'],max=10*len(facts),legacy=overall['legacy'],minimum=overall['minimum'],passed=overall['passed'],critical=overall['critical'],
        overview=words['overview'],errors=count,hints=help_count,cases=cases,channel=e.channel,
        focus=[dict(**{k:f[k]for k in ('scenario','title','hazard','correct','law')},
            why=words['focus_'+f['scenario']],**focus_material(attempts[f['scenario']])) for f in focus],guide=GUIDE)

def format_opinion(parts):
    # Keep every section intact. Never cut off the end of a generated sentence.
    sentences=[]
    for part in parts:
        text=clean(part,350)
        sentences.append(text if text.endswith(('.','!','?','。')) else text+'.')
    review=clean(' '.join(sentences),350)
    if not 3<=len(re.split(r'(?<=[.!?。])\s+',review))<=4:
        raise Unavailable('format')
    return review

def opinion(draft,answers):
    facts=dict(cases=draft['cases'],focus=draft['focus'],answers={k:answers[k] for k in FIELDS})
    fields=('strength','reflection','next_action')
    try:
        result=ask(
          '너는 안전교육 보고서의 검토 에이전트다. 교육생의 점검 기록과 본인 의견(feeling=느낀 점, '
          'reason=조치 이유, future=향후 조치)을 검토한다. 세 항목에 보고서체로 한 문장씩 쓴다. '
          'strength에는 현장명과 실제로 잘한 행동 하나를 쓴다. '
          'reflection에는 작성자 의견 한 가지를 구체적인 점검 기록과 연결한다. 의견이 비어 있으면 기록만 쓴다. '
          'next_action에는 집중 검토 사례에 근거해 다음 실습에서 보완할 점 한 가지를 제안한다. '
          '실수나 누락을 지어내지 않는다. 기록과 의견을 구분한다. 임의의 수치, 법조문, 점수, 이수 여부는 쓰지 않는다. '
          '각 항목은 110자 이내로 작성하고 마침표로 끝낸다.',
          facts,fields,timeout=24,tokens=850)
        return format_opinion(result[k] for k in fields),'ai'
    except Unavailable as ex:
        return review_opinion(draft,answers),'rule' if str(ex)=='offline' else 'fallback'

def public(r):
    return dict(id=str(r.pk),draft=r.draft,answers=r.answers,final=r.final or None,version=r.version,
        editions=list(r.editions.order_by('-version').values('version','issued')))

def fetch(owner,pk):
    r=Report.objects.filter(pk=pk,assessment__owner=owner).first()
    require(r is not None,'보고서를 찾지 못했습니다.',404)
    return r

def draft(owner,pk):
    e=owned(owner,pk)
    require(e.phase=='finished' and not e.practice and assessment_summary(e)['passed'] is not None,
            '종합 점검을 모두 마친 뒤에 작성할 수 있습니다.',409)
    with Call(('draft',e.pk)):
        if hasattr(e,'report'):return public(e.report)
        # No lock is held during provider requests.
        doc=compose(e)
        r,_=Report.objects.get_or_create(assessment=e,defaults={'draft':doc})
        return public(r)

def publish(owner,pk,data):
    answers={k:short(data,k,40 if k=='author' else 2000,True) for k in (*FIELDS,'author')}
    version=integer(data,'version',0,2147483646)
    with Call(('publish',pk)):
        r=fetch(owner,pk)
        if r.version and answers==r.answers:return public(r)
        require(version==r.version,'다른 창에서 이미 새 보고서를 발급했습니다.',409)
        review,source=opinion(r.draft,answers)
        with transaction.atomic():
            r=Report.objects.select_for_update().get(pk=r.pk)
            require(version==r.version,'보고서 버전이 바뀌었습니다.',409)
            r.version+=1
            doc={**r.draft,'title':'현장 안전점검 결과 보고서','writtenAt':timezone.localdate().isoformat(),
                 'author':answers['author'],'answers':{k:answers[k] for k in FIELDS},'review':review,
                 'reviewSource':source,'reviewProvider':settings.AI_PROVIDER if source=='ai' else '',
                 'version':r.version}
            r.final=doc;r.answers=answers;r.save()
            Edition.objects.create(report=r,version=r.version,final=doc)
            return public(r)
