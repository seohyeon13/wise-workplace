"""Cross-check every matched panel photograph with its PIE camera and state readback."""
from pathlib import Path
import json,struct
root=Path(__file__).resolve().parents[1]
review=root/'Review'
def poses(k):return json.loads((root/'Saved'/(k+'_poses.json')).read_text('utf8'))
def png(path):
    with path.open('rb') as f:data=f.read(24)
    assert data.startswith(b'\x89PNG\r\n\x1a\n') and path.stat().st_size>20000
    return struct.unpack('>II',data[16:24])
def compare(base,start,stop):
    before=poses(base+str(start))
    report={}
    for i in range(start,stop+1):
        latest=poses(base+str(i))
        assert len(before)==len(latest)
        for a,b in zip(before,latest):
            assert (a['label'],a['camera'],a['hud'])==(b['label'],b['camera'],b['hud'])
            key=b['label']
            path=review/(base+str(i)+'_'+key+'.png')
            assert png(path)==(1015,552)
            step=b['hud'][0]
            assert b['visible']==([] if i==0 else [step==0,step>0,step>1,step>2]),b
            if i==stop:
                report[key]={**b,'before':base+str(start)+'_'+key+'.png','after':path.name}
    return report
detail=compare('panel',0,4)
row=compare('panelRow',1,4)
assert len(row)==6 and len(detail)==8
assert detail['wrong']['hud']==[0,1,2] and detail['reset']['hud']==[0,0,0]
assert all(detail[key]['camera']==detail['detail']['camera'] for key in ('wrong','reset','tag','lock','off'))
assert poses('millFlow3')==poses('millFlow4') and len(poses('millFlow4'))==10
for key,*_ in poses('millFlow4'):
    assert png(review/('millFlow3_'+key+'.png'))==png(review/('millFlow4_'+key+'.png'))
scene=json.loads((review/'verification.json').read_text('utf8'))
assert len(scene['lesson'])==15
assert len(set(v['mesh'] for v in scene['lesson'].values()))==9
assert {k for k,v in scene['lesson'].items() if v['hidden']}=={'Lesson_Stop','Lesson_Lock','Lesson_Tag'}
data=dict(camera=['x_cm','y_cm','z_cm','yaw','pitch','roll','fov_deg'],hud=['progress','mistakes','notice'],
 visible=['power_on','power_off','lock','tag'],control=detail,workshop=row,matched_game_views=len(poses('millFlow4')))
(review/'panel-check.json').write_text(json.dumps(data,indent=2),'utf8')
print('CP02 camera / label / state parity OK,',len(detail)*4+len(row)*3,'stage comparisons')

