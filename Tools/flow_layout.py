"""Dimensions in UE cm. The staged source scene stays untouched as a reference."""
from pathlib import Path
import json,math,copy,itertools
root=Path(__file__).resolve().parents[1]
art=root/'SourceArt/Press'
out=art/'Flow'
cache=root/'Saved/FlowData'
cache.mkdir(exist_ok=True)
out.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text('utf8'))
def write(p,v):p.write_text(json.dumps(v,indent=1,ensure_ascii=False),'utf8')
source=read(art/'scene.json')
site=copy.deepcopy(source)
actors={r['key']:r for r in site['actors']}
def key(n):return f'Prop_{n:03d}' if isinstance(n,int) else n
def place(n,x,y,yaw=None,z=None,scale=None):
    r=actors[key(n)]
    r['xyz']=[x,y,r['xyz'][2] if z is None else z]
    if not yaw is None:r['yaw']=yaw
    if scale:r['scale']=scale
    return r
def transform(row,p):
    x,y,z=p
    sx,sy,sz=row.get('scale',[1.,1.,1.])
    angle=math.radians(row['yaw'])
    u,v,w=row['xyz']
    c,s=math.cos(angle),math.sin(angle)
    return [round(u+sx*x*c-sy*y*s,5),round(v+sx*x*s+sy*y*c,5),round(w+sz*z,5)]
def bounds(row,bb):
    pts=[transform(row,p) for p in itertools.product(*zip(*bb))]
    return [[round(f(v),3) for v in zip(*pts)] for f in (min,max)]
def label(row):return row['key']+'_'+row['asset']
# Preserve the hazard anchor used by the existing lesson, including the approach on its east side.
presses=[-910,-400,115,621]
for i,(n,cy) in enumerate(zip([22,'Hazard',27,30],presses)):
    place(n,-640,cy,-90)
    # Raw blanks on the upstream side of the control pedestal. Finished bins face the operator.
    place([23,25,28,31][i],[-561,-557,-552,-569][i],cy+[203,207,205,201][i],-90)
    place([24,26,29,32][i],[-526,-495,-514,-531][i],cy-[150,156,150,151][i],-90)
# Die tooling against the west wall, with cross access gaps between pairs.
for n,y in enumerate([-1030,-855,-516,-341,28,203],33):place(n,-1062,y,-90)
# Parallel manual assembly line. Parts arrive at the north end, cartons leave at the south.
benches=[-362,99,553]
for k,y in enumerate(benches):
    place(39+k*3,768,y,90)
    place(40+k*3,720,y+150,90)
    place(41+k*3,749,y-159,90)
# High storage is a single contiguous bank, across the non-loading end of the hall.
for i,x in enumerate([-582,-291,0,291,582],48):place(i,x,1860,180,scale=[1.,1.,.917])
place(8,-838,1970,180)
place(9,-1012,1907,180)
place(10,-856,1292,-135)
place(15,-849,-1480,0)
place(16,579,-1538,0)
place(17,888,1477,-90)
place(53,-1057,462,-90)
place(54,615,-866,90)
# The bridge runs over the raw-steel receiving bay, away from stock racking.
place(19,0,-1480,0)
site['press_y']=presses
site['bench_y']=benches
site['entry']=[-328,998,164]
site['look']=[-488,-225,147]
site['original_entry']=source['camera']
site['original_look']=source['target']
site['checks']={'lesson':[-345,-280,160],'aisle_south':[287,-1730,160],'aisle_north':[286,1440,160],
                'west_door':[-1050,1100,160],'east_door':[1050,1100,160],'stock':[14,1590,160],
                'manual_assembly':[587,90,160],'shipping':[590,-1223,160],'receiving':[-310,-1390,160],
                'dies':[-905,-355,160],'feeder':[-298,-846,160],'press_05':[-279,-434,160],
                'press_06':[-280,510,160],'qa':[599,829,160]}
if __name__=='__main__':
    before=read(art/'scene.json')
    assert len(actors)==54 and len(site['lights'])==18
    assert actors['Hazard']==next(r for r in before['actors'] if r['key']=='Hazard')
    write(out/'site.json',site)
    print('Moved',sum(r!=s for r,s in zip(before['actors'],site['actors'])),'out of',len(actors))

