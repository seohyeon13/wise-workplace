"""Generate an offline route explorer from the live, saved Unreal bounds and the image manifest."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
rev=root/'Review'
flow=root/'SourceArt/Press/Flow'
def read(p):return json.loads(p.read_text('utf8'))
def serialize(v):return json.dumps(v,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')
views=read(flow/'views.json')
s=read(flow/'site.json')
m=read(flow/'models.json')
now=read(rev/'verification.json')
before=read(flow/'prior.json')
routes=read(rev/'routes.json')
checks=read(rev/'ue-routes.json')
assert routes['map_source']=='saved UE level' and sorted(checks['passed'])==sorted(routes['paths'])
assert not checks['failed'] and len(m)==len(now['process'])==routes['new_count']
assert all(abs(c-a)<.51 for k,row in m.items() for aa,cc in zip(row['bounds'],now['process'][k]['bounds']) for a,c in zip(aa,cc))
grid={}
def box(k,record,group='',text='',title=''):
    (x,y,z),(a,b,c)=record['bounds']
    return [k,*[round(v,1) for v in (x,-b,a-x,b-y)],group,text,title or k]
def machinery(r):
    res=[]
    for name,o in r['objects'].items():
        if name.startswith(('Factory','Markings')):continue
        if name.startswith('Hazard'):res.append(box('CP02',o,'press','02','CP–02 훈련 프레스'));continue
        n=int(name.split('_')[1])
        if n in [1,2,3,8,11,18,19]:continue
        g='small';label='';title='벽체 부속'
        if n in [22,27,30]:
            g='press';label={22:'01',27:'03',30:'04'}[n];title='단발 프레스 CP–'+label
        elif n in [23,25,28,31,40,43,46]:g='input';title='입고 소재'
        elif n in [24,26,29,32,41,44,47]:g='output';title='가공품'
        elif 33<=n<=38:g='tool';title='금형 선반'
        elif n in (39,42,45):g='bench';title='조립대';label='A'+str((n-39)//3+1)
        elif 48<=n<=52:g='stock';title='적재대';label='R'+str(n-47)
        elif n in [15,16,17]:g='cart';title='핸드카 또는 대차'
        elif n in [53,54]:g='tool';title='공구함'
        elif n in [6,7,12,13]:g='red';title='소방 설비'
        res.append(box('item'+str(n),o,g,label,title))
    return res
def extras():
    res=[]
    for key,rec in now['process'].items():
        if key in ['DepartmentSigns','FeedBus','Parts','Strip'] or key.startswith('BenchDress'):continue
        t=m[key]['title'];cat=m[key]['zone']
        paint={'Crown':'05','Fixture':'06','Metrology':'QC'}.get(key,'')
        g={'auto':'press','assembly':'bench','shipping':'output','logistics':'stock','dies':'tool','structure':'tool','press':'tool'}.get(cat,'stock')
        if key.startswith(('Rail','Pier')):g='rail'
        if key in ['TrolleyB','TrolleyA','Lift']:g='cart'
        if key in ['Packed','Packing','Weight','ShippingDesk']:g='output'
        if key in ['Coils','Blanks']:g='input'
        if key.startswith('SideDoor'):g='door'
        res.append(box(key,rec,g,paint,t))
    return res
marks=flow/'paint.json'
if (root/'Saved/FlowData/SM_FlowMark.npz').is_file():
    import numpy as np
    a=np.load(root/'Saved/FlowData/SM_FlowMark.npz')
    v=(a['p'][a['q']][:,:,:2]*[1.,-1]).round(1)
    encoded=[''.join('M'+' '.join('%g,%g'%(x,y) for x,y in t)+'Z' for t in v[a['ids']==c]) for c in range(2)]
    marks.write_text(serialize(encoded),'utf8')
route_names={
 'logistics':'운반 통로','cross':'출입구 사이 횡단 통로','press_walk':'프레스 앞 작업 통로','die_access':'금형 선반 옆 통로',
 'stock_access':'적재대 앞 통로','lesson':'훈련 프레스 CP–02','aisle_south':'운반로 남단','aisle_north':'운반로 북단',
 'west_door':'서쪽 출입구','east_door':'동쪽 출입구','stock':'적재대','manual_assembly':'조립대',
 'shipping':'계량 · 출하','receiving':'강판 입고','dies':'금형 교환 통로','feeder':'강판 교정기',
 'press_05':'자동 프레스 P–05','press_06':'2차 성형기 P–06','qa':'초품 검사대'}
assert set(route_names)==set(routes['paths'])
cameras={'logistics':'corridor','cross':'gate','press_walk':'entry','die_access':'dieaisle','stock_access':'bins',
         'lesson':'near','aisle_south':'plant','aisle_north':'north','west_door':'west','east_door':'ppe','stock':'stacker',
         'manual_assembly':'bench','shipping':'stockout','receiving':'receiving','dies':'pump','feeder':'straight','press_05':'power',
         'press_06':'cabinet','qa':'inspection'}
base=sys.argv[1] if len(sys.argv)>1 else 'catalogFlow3'
meta=[]
for i,(key,caption,p,t) in enumerate(views):
    prefix='catalogFlow0' if i<22 else 'catalogFlow1Extras'
    previous=prefix+'_'+key+'.png'
    final=base+'_'+key+'.png'
    assert (rev/previous).is_file() and (rev/final).is_file(),key
    meta.append(dict(id=key,title=caption,p=[p[0],-p[1]],t=[t[0],-t[1]],before=previous,after=final,stage=i>=22))
scene=dict(prior=machinery(before),today=machinery(now)+extras(),views=meta,
           paths=routes['paths'],routeNames=route_names,cameras=cameras,marks=read(marks),
           entry=s['entry'][:2],moved=routes['moved'],count=len(m),sweeps=checks['sweeps'])
html=(root/'Tools/flow_plan.html').read_text('utf8').replace('/*LEVEL*/null',serialize(scene))
assert '/*LEVEL*/' not in html
(rev/'layout.html').write_text(html,'utf8')
print('Plan',len(scene['today']),'fixtures',len(meta),'cameras',len(cameras),'routes')
