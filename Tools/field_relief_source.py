"""Cache terrain elevation samples used by field_landscape, for re-authoring.
Accessed 2026-12-16 via Mapzen Terrain Tiles on the Registry of Open Data on AWS.
Global terrain data courtesy of the U.S. Geological Survey (SRTM and GMTED2010).
https://registry.opendata.aws/terrain-tiles/
https://github.com/tilezen/joerd/blob/master/docs/attribution.md
"""
from pathlib import Path
import io,hashlib,time,json
import requests
import numpy as np
from PIL import Image

tiles=Path(__file__).resolve().parents[1]/'SourceArt'/'Field'/'Terrain'
tiles.mkdir(parents=True,exist_ok=True)
def obtain(x,y,z=12):
    dst=tiles/f'relief-{z}-{x}-{y}.png'
    endpoints=['s3.amazonaws.com/elevation-tiles-prod','elevation-tiles-prod.s3.amazonaws.com','elevation-tiles-prod.s3.us-east-1.amazonaws.com']
    attempts=[f'https://{host}/terrarium/{z}/{x}/{y}.png' for host in endpoints]
    if not dst.exists():
        for url in attempts:
            try:
                r=requests.get(url,timeout=16)
                r.raise_for_status()
                with Image.open(io.BytesIO(r.content)) as f:
                    assert f.size==(256,256)
                    assert f.mode=='RGB'
                    f.verify()
                dst.write_bytes(r.content)
                break
            except Exception as e:print('height tile',x,y,str(e)[:122],flush=True)
    buf=dst.read_bytes()
    return dict(url=attempts[0],source=dst.name,sha256=hashlib.sha256(buf).hexdigest())

if __name__=='__main__':
    rows=[]
    for y in range(1623,1626):
        for x in range(3511,3514):
            row=obtain(x,y)
            rows.append(row)
            print(row['source'],row['sha256'][:12],flush=True)
    (tiles/'sources.json').write_text(json.dumps(dict(date='2026-12-16',source='Mapzen Terrain Tiles',data='USGS SRTM, GMTED2010',tiles=rows),indent=2),'utf8')
