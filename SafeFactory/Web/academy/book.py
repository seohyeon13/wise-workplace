"""Shared catalogue. Never serialize full assessment data to a client."""
import json, secrets
from itertools import permutations, pairwise
from pathlib import Path

BOOK=json.loads((Path(__file__).parent/'data'/'book.json').read_text('utf8'))
CASES={c['number']:c for c in BOOK['cases']}
NAMES={c['id']:c for c in CASES.values()}
STOP,EXTRA,ALT,CLOSE=128,64,32,512
RNG=secrets.SystemRandom()
TYPE_LABELS={c['typeId']:c['category'] for c in CASES.values()}
EXAM_SIZE=BOOK['examSize']
MINIMUM=BOOK['pass']

class Rejected(Exception):
    def __init__(self,message,status=400):
        self.message=message
        self.status=status
        super().__init__(message)

def require(condition,message='잘못된 요청입니다.',status=400):
    if not condition:raise Rejected(message,status)

def integer(data,key,mini=0,maxi=999):
    val=data.get(key)
    require(type(val) is int and mini<=val<=maxi)
    return val

def short(data,key,limit=500,optional=False):
    val=data.get(key,'')
    require(isinstance(val,str) and len(val)<=limit and (optional or val.strip()) and '\x00' not in val,
            f'입력한 내용을 확인해 주세요. 최대 {limit}자입니다.')
    return val.strip()

def goals(case):
    return case['fixes']+case['helper']

def goal(case,bit,alt=False):
    if bit==STOP:
        return dict(label='작업 중지 · 안전구역 대피 요청',reason=BOOK['stop'],**BOOK['stop'])
    if bit==CLOSE:return dict(reason=BOOK['verify'],**case['close'])
    item=next((f for f in goals(case) if f['bit']==bit),None)
    require(item is not None,'이 현장에 없는 조치입니다.')
    return dict(item,**item['other'][0]) if alt and item.get('other') else item

def needed(case,bit):
    if bit==STOP:return 0
    if bit==CLOSE:return STOP|case['fullMask']
    return STOP|goal(case,bit)['needs']

def complete(case,mask):
    return needed(case,CLOSE)&~mask==0

def proof(case,bit,alt=False):
    f=goal(case,bit,alt)
    refs=[BOOK['library'][k] for k in f['refs'] if k in BOOK['library']]
    return dict(label=f['label'],why=f['why'],cite=f['cite'],refs=refs)

def selection(values):
    require(isinstance(values,list) and 1<=len(values)<=len(TYPE_LABELS)
            and all(isinstance(k,str) and k in TYPE_LABELS for k in values)
            and len(set(values))==len(values),'사고 유형을 하나 이상 선택해 주세요.')
    return [k for k in TYPE_LABELS if k in values]

def policy(owner):
    # Signed-in accounts use the company selection. Only legacy profiles
    # without a role can refer to the old workstation setting.
    if owner.role:
        return selection(owner.company.types) if owner.company and owner.company.types else []
    from .models import ExamPolicy
    types=ExamPolicy.objects.filter(pk=1).values_list('types',flat=True).first()
    return selection(types) if types else list(TYPE_LABELS)

def distance_mm(order):
    """Gate to first entrance, then each handover to the next entrance."""
    return sum(BOOK['tripMm'][25*a+b] for a,b in pairwise((0,*order)))

def shortest_order(ids):
    # Only reorder the draw. A legacy single-type paper repeats one of
    # the first three cases at the end, never the immediately preceding case.
    repeat=len(set(ids))!=len(ids)
    choices=permutations(ids)
    if repeat:
        choices=(p for p in choices if len(set(p[:-1]))==EXAM_SIZE-1 and p[-1] in p[:-2])
    return list(min(choices,key=distance_mm))

def draw(types):
    """Balanced random quotas. Every type has four reviewed cases."""
    kinds=selection(types)
    RNG.shuffle(kinds)
    ids=[]
    for i,kind in enumerate(kinds):
        count=len(range(i,EXAM_SIZE,len(kinds)))
        pool=[n for n,c in CASES.items() if c['typeId']==kind]
        ids.extend(RNG.sample(pool,min(count,len(pool))))
        if count>len(pool):
            # The fifth single-type question repeats one of the first three.
            ids.append(RNG.choice(ids[:-1]))
            return shortest_order(ids)
    RNG.shuffle(ids)
    return shortest_order(ids)

def valid_draw(ids,types):
    kinds=selection(types)
    if len(ids)!=EXAM_SIZE or any(type(i) is not int or i not in CASES for i in ids):
        return False
    counts=[sum(CASES[n]['typeId']==k for n in ids) for k in kinds]
    if sum(counts)!=EXAM_SIZE or max(counts)-min(counts)>1:
        return False
    if len(kinds)==1:
        return len(set(ids[:-1]))==EXAM_SIZE-1 and ids[-1] in ids[:-2]
    return len(set(ids))==EXAM_SIZE

def summary(c):
    return {k:c[k] for k in ('id','number','name','category','typeId','facility','area','caseTitle')}

def public_catalogue():
    plants=[{**p,'id':i} for i,p in enumerate(BOOK['floors'])]
    return dict(plants=plants,cases=[summary(r)for r in CASES.values()],limit=MINIMUM,
                count=EXAM_SIZE,types=TYPE_LABELS,note=BOOK['note'])

def visible(a,o):
    if a.mask & o['bit']:return False
    if not o['take']:return o['token'] not in a.placed
    # A supply consumed by one part of a multi-part job stays consumed.
    objects=CASES[a.number]['objects']
    return o['token'] not in a.inventory and all(objects[i]['source']!=o['token'] for i in a.placed)

def placed(a):
    return sum(1<<i for i in a.placed)

def blocked(a,o):
    case=CASES[a.number]
    if not a.mask&STOP:return 'stop'
    if o['take']:return ''
    if needed(case,o['bit'])&~a.mask:return 'order'
    if o['depend']&~placed(a):return 'step'
    if o['source']>=0 and o['source'] not in a.inventory:return 'supply'
    return ''

def available(a):
    case=CASES[a.number]
    if not a.mask&STOP:
        return {'worker'+str(i):w['speaker']+' · '+case['station']['request']
                for i,w in enumerate(case['workers']) if not a.heard&(1<<i)}
    if complete(case,a.mask):
        return {'close':case['station']['chief']+' · '+case['verify']}
    choices={}
    for obj in case['objects']:
        if not visible(a,obj) or blocked(a,obj):continue
        # Suggest supplies for actions whose prerequisites have been resolved.
        if obj['take'] and needed(case,obj['bit'])&~a.mask:continue
        choices['item'+str(obj['token'])]=(obj['where'] or obj['label'])+' · '+obj['verb']
    return choices
