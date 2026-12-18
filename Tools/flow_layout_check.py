"""Check installed envelopes and plan walkability in the game, not real-world site certification."""
from flow_layout import *
import numpy as np
from scipy.ndimage import distance_transform_edt,label as components
from collections import deque
from shapely.geometry import box,Point
def modules():
    result={}
    for file in ('machines','fittings','logistics','shell','aux'):
        p=cache/(file+'.json')
        if p.exists():result.update(read(p))
    return result
def existing(src):
    bases=read(art/'Catalog/models.json')
    bases.update(read(art/'Patina/models.json'))
    bays=read(art/'Stores/bays.json')
    db={}
    for row in src['actors']:
        if row['asset'] not in bases:continue
        rec=bays.get(label(row),bases[row['asset']])
        db[row['key']]=dict(mesh=rec['name'],bounds=bounds(row,rec['bounds']),title=label(row))
    return db
def solid(b):
    mn,mx=b
    return box(mn[0],mn[1],mx[0],mx[1])
def active(db):
    return {k:solid(rec['bounds']) for k,rec in db.items()
            if rec['bounds'][0][2]<175 and rec['bounds'][1][2]>8 and rec.get('physics')!='none'
            and k not in ['Prop_018','Prop_019']}
def check_overlaps(db):
    items=active(db)
    issues=[]
    for k1,k2 in itertools.combinations(items,2):
        a,b=items[k1],items[k2]
        if not a.intersects(b):continue
        q=a.intersection(b)
        if q.area>.5:issues.append([k1,k2,round(q.area,1),list(map(round,q.bounds))])
    return issues
def stage():
    d=existing(site);d.update(modules())
    print('fixtures',len(d))
    for a in check_overlaps(d):print('CHECK',a)
    fields=active(d)
    for name,(x,y,z) in site['checks'].items():
        print(name,min((round(Point(x,y).distance(v)),k) for k,v in fields.items()))
    for k in ['Prop_053','PressFan','Prop_015','Prop_016','Prop_054','Prop_010','Prop_031','Lift','Metrology','TrolleyA','Transfer','Crown','GaugeCart','Prop_022','Prop_031','Prop_023']:
        if k in fields:print(k,list(map(round,fields[k].bounds)))
if __name__=='__main__':stage()

