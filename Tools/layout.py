"""Generate the static placement manifests. Only read the local reference copy."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'Reference/shared/scenarios'
ART = ROOT/'SourceArt/models'
LAYOUTS = ROOT/'SourceArt/Layouts'

def cm(v):
    # Preserve the scene's X axis. Blender FBX conversion maps (x,-z,y) to (x,z,y).
    x,y,z = v
    return [round(a*100, 5) for a in (x,z,y)]

def build():
    LAYOUTS.mkdir(exist_ok=True)
    paths=sorted(DATA.glob('s[0-9][0-9].json'))
    assert len(paths)==24
    for path in paths:
        s=json.loads(path.read_text(encoding='utf8'))
        result=dict(id=s['id'],title=s['title'],camera=cm(s['camera']['pos']),
                    target=cm(s['camera']['target']),actors=[])
        for i, spec in enumerate([s['hazard'],*s['props']]):
            model=spec.get('model')
            if not model:
                continue
            row=dict(key='Hazard' if not i else f'Prop_{i:03d}',model=model,
                     available=(ART/model).is_file(),xyz=cm(spec['pos']),
                     yaw=-spec.get('yaw',0),state=spec.get('nodes',{}) if i else spec.get('state',{}))
            if spec.get('program'):
                row['program']=spec['program']
            result['actors'].append(row)
        (LAYOUTS/path.name).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
    print(f'{len(paths)} stage layouts in centimetres')

if __name__=='__main__':
    build()
