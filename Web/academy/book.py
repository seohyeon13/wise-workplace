"""Shared catalogue. Never serialize full assessment data to a client."""
import json, secrets
from pathlib import Path

BOOK=json.loads((Path(__file__).parent/'data'/'book.json').read_text('utf8'))
CASES={c['number']:c for c in BOOK['cases']}
NAMES={c['id']:c for c in CASES.values()}
STOP,EXTRA,ALT,CLOSE=128,64,32,512
RNG=secrets.SystemRandom()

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

def draw(owner):
    # Same shuffled Latin assignments as the UE assessment. A student
    # encounters each of the 24 situations exactly once per four new exams.
    if not owner.papers:
        owner.group=RNG.randrange(len(BOOK['cycles']))
        owner.papers=RNG.sample(range(4),4)
    row=owner.papers.pop()
    owner.save(update_fields=['papers','group'])
    return BOOK['cycles'][owner.group][row*6:row*6+6]

def summary(c):
    return {k:c[k] for k in ('id','number','name','category','typeId','facility','area','caseTitle')}

def public_catalogue():
    plants=[{**p,'id':i} for i,p in enumerate(BOOK['floors'])]
    return dict(plants=plants,cases=[summary(r)for r in CASES.values()],limit=BOOK['pass'],note=BOOK['note'])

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
