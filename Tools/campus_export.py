"""Batch-export selected level and animation modules with the existing Blender rig pipeline."""
import sys,json,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'Tools'))
import crew_export as rig
src=rig.out=root/'SourceArt/Press/Campus'
data=root/'Saved/FlowData/Campus'
env=json.loads((src/'site.json').read_text('utf8'))
args=sys.argv[sys.argv.index('--')+1:]
pick=set(args)-{'all','missing'}
names=[*env['meshes'],*env.get('motions',{})]
count=0
for key in names:
    target=src/(key+'.fbx')
    if 'missing' in args and target.exists():continue
    if pick and not any(v in key for v in pick):continue
    with np.load(data/(key+'.npz'),allow_pickle=False) as blob:
        geo=dict(blob)
    assert np.isfinite(geo['p']).all() and len(geo['q'])>0
    print('module',key,len(geo['q']),flush=True)
    rig.build(key,geo)
    count+=1
    assert target.stat().st_size>3000
print('Exported',count,'of',len(names),'FBX files',flush=True)
