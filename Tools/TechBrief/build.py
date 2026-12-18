"""Build the Korean, portable technology brief from the actual game curriculum.

Run Tools/TechBrief/build.py [--reference path/to/SafeFactory].  The optional
read-only check validates the five public data collectors in the original
project. No credentials, learner folders, network, or server are used.
"""
import argparse, base64, json, re
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'SafeFactoryUE_Tech.html'

def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")

def data(path):
    return json.loads(read(path))

def uri(path):
    p = ROOT / path
    fmt = {'.jpg':'jpeg', '.webp':'webp', '.png':'png'}[p.suffix]
    return f'data:image/{fmt};base64,' + base64.b64encode(p.read_bytes()).decode('ascii')

def official(url, domain):
    u = urlparse(url)
    assert u.scheme == 'https' and u.hostname == domain and not u.username
    return url

def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(',',':')).replace('<',r'\u003c')

def verify_sources(reference, sources):
    path = reference.resolve(strict=True)
    notes = (path/'data/SOURCES.md').read_text('utf-8-sig')
    assert all(x in notes for x in ['2026-11-30','1,468','1,649','7,922','3종','4개 법령'])
    assert '4,216' in (path/'docs/scenarios-24.md').read_text('utf-8-sig')
    for src in sources:
        actual = (path/'agent/app/collectors'/src['file']).read_text('utf-8-sig')
        assert src['base'] in actual and all(key in actual for key in src['check']),src['file']
    print("Verified five collector implementations and two provenance documents")

def index():
    book = data('Web/academy/data/book.json')
    cases = []
    for c in book['cases']:
        name = c['id']
        assert re.fullmatch(r's\d\d',name)
        ref = data('Reference/shared/scenarios/'+name+'.json')['explain']['case']
        assert ref['apiEndpoint'].endswith('/disaster_api02/getdisaster_api02')
        assert ref['title'] == c['caseTitle'] and ref['boardno'] == c['reference']
        assert c['caseURL'].endswith(c['reference'])
        source = official(c['caseURL'], 'portal.kosha.or.kr')
        refs = [book['library'][k] for k in c['referenceList']]
        article = next(x for x in refs if x['short']==c['primaryArticle'])
        cases.append(dict(id=name.upper(), title=c['name'], area=c['area'], site=book['floors'][c['facility']]['title'],
                    incident=c['caseTitle'], board=c['reference'], source=source,
                    law=article['title'], code=article['org'], url=official(article['url'],'www.law.go.kr'),
                    date=ref['retrievedAt'], img=uri('Web/media/stills/'+name.upper()+'-1.webp')))
    assert len(cases)==24 and len({c['board'] for c in cases})==24
    return cases

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--verify', action='store_true')
    opt=parser.parse_args()
    api = data(HERE/'sources.json')
    assert len(api)==5
    if opt.reference: verify_sources(opt.reference,api)
    for a in api:
        a.pop('check')
        official(a['url'],'open.law.go.kr' if a['id']=='law' else 'www.data.go.kr')
    for file, facts in {
        'Web/academy/coach.py':['inspect_progress','inspect_evidence','api.openai.com/v1/responses'],
        'Web/academy/report_agent.py':['pick_focus(facts, n=3)','def opinion(', 'def publish('],
        'Web/portal/urls.py':['api/session','api/native','api/exam/<uuid:pk>/draft','api/report/<uuid:pk>/publish'],
        'Web/client/src/App.vue':["api('session')","api('native'","'/draft'"],
        'Web/academy/native.py':['advise('],
    }.items():
        assert all(match in read(file) for match in facts),file
    cases = index()
    mark=read("Web/client/public/mark.svg").replace('<svg ', '<svg aria-hidden="true" ',1)
    template=read(HERE/'index.html')
    photos={'HERO': 'Web/client/public/assembly-hall.jpg',
            'POD': 'Saved/ShiftUI/web/ShiftFilm1/ShiftFilm1-Answer.jpg',
            'REPORT': 'Saved/UEPicker/web/H01.webp'}
    data_items = dict(CSS=read(HERE/'style.css'),JS=read(HERE/'brief.js'),CASES=encode(cases),
                      API=encode(api),MARK=mark,**{k:uri(v) for k,v in photos.items()})
    for key,value in data_items.items():
        tag='@@'+key+'@@'
        assert tag in template,tag
        template=template.replace(tag,value)
    assert not re.search('@@[A-Z]+@@',template)
    assert not re.search(r'(?i)sk-(?:proj-)?[a-zA-Z0-9_-]{22,}|[A-Z]:\\+Users\\+|serviceKey=|OC=',template)
    if opt.verify:
        assert OUT.read_bytes()==template.encode('utf8'),"Regenerate the brief"
    else:
        tmp=OUT.with_suffix('.writing')
        tmp.write_bytes(template.encode('utf8'))
        tmp.replace(OUT)
    print(OUT.name, OUT.stat().st_size, 'bytes | 5 API, 2 agents, 24 linked records')
if __name__=='__main__':main()
