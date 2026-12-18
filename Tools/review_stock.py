"""Write an offline illustration and matched UE stock photographs from the verified release."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
review=root/'Review'
steel=json.loads((root/'SourceArt/Press/Stock/sets.json').read_text('utf8'))
assert steel['profile']['unfolded_mm']==240 and steel['profile']['unit_ratio']==[1,1]
sets=steel['sets']
rows=[]
for i in range(1,5):
    cells=[v for v in sets.values() if v.get('line')==i]
    raw,=[v for v in cells if v['type']=='blank']
    parts,=[v for v in cells if v['type']=='formed']
    assert raw['lot']==parts['lot']
    assert len(raw['stacks'])>=13 and sum(x[-1] for x in raw['stacks'])==raw['quantity']
    rows.append(['CP–0'+str(i),raw['quantity'],parts['quantity'],raw['lot']])
for name in ('stock','stockBench'):
    poses=[(root/'Saved'/(name+str(i)+'_poses.json')).read_text('utf8') for i in range(3)]
    assert len(set(poses))==1
    for key,*_ in json.loads(poses[0]):
        for n in range(3):
            assert (review/(name+str(n)+'_'+key+'.png')).stat().st_size>20000
template=(root/'Tools/stock_view.html').read_text('utf8')
assert template.count('/*INVENTORY*/')==1
(review/'stock.html').write_text(template.replace('/*INVENTORY*/',json.dumps(rows,ensure_ascii=False)),'utf8')
print('verified stock',rows)

