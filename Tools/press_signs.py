"""Extract embedded art directly from the local GLB copies, keeping original PNG bytes."""
import json, hashlib, struct
from pathlib import Path
art=Path(__file__).resolve().parents[1]/'SourceArt'
out=art/'Press/Signs'
out.mkdir(exist_ok=True)
layout={a['key']:a for a in json.loads((art/'Layouts/s01.json').read_text(encoding='utf8'))['actors']}
scene=json.loads((art/'Press/scene.json').read_text(encoding='utf8'))
ref=json.loads((art/'Press/reference.json').read_text(encoding='utf8'))
signs={}
for a in scene['actors']:
    key=a['key']
    if key not in layout: continue
    data=(art/'models'/layout[key]['model']).read_bytes()
    length=struct.unpack_from('<I',data,12)[0]
    info=json.loads(data[20:20+length])
    for name,mat in ref[key+'_'+a['asset']]['surfaces'].items():
        if not mat['images']: continue
        idx=int(mat['images'][0].split('.')[0].split('_')[1])
        img=info['images'][idx]
        assert img['mimeType']=='image/png'
        view=info['bufferViews'][img['bufferView']]
        offset=28+length+view.get('byteOffset',0)
        raw=data[offset:offset+view['byteLength']]
        assert raw.startswith(b'\x89PNG')
        tex='T_'+hashlib.sha256(raw).hexdigest()[:12]
        (out/(tex+'.png')).write_bytes(raw)
        signs[name]=tex
(out/'index.json').write_text(json.dumps(signs,indent=2,ensure_ascii=False),encoding='utf8')
print(len(signs),'slots',len(set(signs.values())),'unique images')
