"""Publish the exact same cases, orders, hardware, labels and references to Django."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
FIELD=ROOT/'Content/FieldData'
WEB=ROOT/'Web'
if not FIELD.is_dir() and (ROOT.parent/'Game/SafeFactoryUE/Content/FieldData').is_dir():
    FIELD=ROOT.parent/'Game/SafeFactoryUE/Content/FieldData'
    WEB=ROOT.parent/'Web'
def load(name):
    return json.loads((FIELD/name).read_text('utf8'))
def export():
    game=load('Training.json')
    movies=load('Shots.json')['sequences']
    stations={s['number']:s for t in ['Main.json','Port.json']for s in load(t)['stations']}
    target=WEB/'academy/data/book.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    parts=0
    def extract(record,fields):
        return {k:record[k]for k in fields.split() if k in record}
    for c in game['cases']:
        n=c['number'];site=stations[n]
        c['movie']=movies[f'S{n:02d}']['lines']
        c['station']=extract(site,'zone chief ack request')
        c['workers']=[extract(w,'speaker word words host') for w in [site]+site.get('also',[])]
        c['objects']=[extract(x,'token bit label style verb where name take source depend keep alternate hint expert result group cuts outcome') for x in site['objects']]
        for i,x in enumerate(c['objects']):
            assert x['token']==i and len(c['objects'])<28
            if 'cuts' in x:x['cuts']=[[k['begin'],k['caption']]for k in x['cuts']]
            if 'outcome' in x:del x['outcome']
            parts+=1
        assert set(x['bit']for x in c['objects'])==set(v['bit']for v in c['fixes']+c['helper'])
    for row in game['cycles']:
        assert sorted(row)==list(range(1,25))
        for i in range(4):
            s=[game['cases'][x-1] for x in row[6*i:6*i+6]]
            assert len({x['typeId']for x in s})==6
            assert [x['facility']for x in s]==list(range(6))
    target.write_text(json.dumps(game,ensure_ascii=False,separators=(',',':')),'utf8')
    print(target,len(stations),'sites',parts,'interactions',len(game['cycles'])*4,'papers')
if __name__=='__main__':export()
