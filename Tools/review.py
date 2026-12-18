"""Append a verified before/after comparison, then render the local review gallery."""
from pathlib import Path
import argparse, html, json, struct
from datetime import date

root=Path(__file__).resolve().parents[1]/'Review'
flow_views=json.loads((root.parent/'SourceArt/Press/Flow/views.json').read_text('utf8'))
flow_labels={k:name for k,name,_,_ in flow_views}
p=argparse.ArgumentParser()
for arg in ['before','after','title','details']: p.add_argument(arg)
p.add_argument('--play',action='store_true')
p.add_argument('--angles',nargs='+',choices=['line','press','dies','work','truck','cart','fire','wall','goods','tools','crane','stock','door','racks','aisle','loading','glass','travel']+list(flow_labels))
opt=p.parse_args()
db=root/'history.json'
items=json.loads(db.read_text(encoding='utf8')) if db.exists() else []
def views(play,angles=None):
    if play:return {'':'플레이 화면'}
    labels=dict(zip('line press dies work truck cart fire wall goods tools crane stock door racks'.split(),
        '작업장전경 실습프레스 금형선반 작업대 핸드파레트 대차 소화기 소화전·게시판 가공품함 공구함 크레인 금속판재 출입구 적재선반'.split()))
    labels.update(line='작업장 전경',press='실습 프레스',aisle='작업자 시점',loading='적재 구역',glass='창틀과 벽체',travel='운반 통로')
    labels.update(flow_labels)
    return {'_'+k:labels[k] for k in angles or ['line','press']}
for view in views(opt.play,opt.angles):
    pair=[]
    sizes=[]
    for prefix in [opt.before,opt.after]:
        assert prefix.isidentifier()
        data=(root/f'{prefix}{view}.png').read_bytes()
        assert data[:4]==b'\x89PNG' and len(data)>20000
        sizes.append(struct.unpack('>II',data[16:24]))
        pair.append(data)
    assert sizes[0]==sizes[1]
    if not opt.play: assert sizes[0]==(960,540)
    assert pair[0]!=pair[1],'Identical files'
record=dict(vars(opt),date=str(date.today()))
if not any((r['before'],r['after'])==(opt.before,opt.after) for r in items):
    items.append(record)
    db.write_text(json.dumps(items,indent=2,ensure_ascii=False),encoding='utf8')
doc="""<!doctype html><html lang="ko"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SafeFactory · 프레스 작업장 비교</title>
<style>
*{box-sizing:border-box}body{background:#101817;color:#ecf1ec;margin:4% auto;font:16px/1.65 'Malgun Gothic',sans-serif;width:92%;max-width:1600px}
h1{letter-spacing:-.05em;font-size:clamp(28px,4vw,48px);margin:0}h2{margin-bottom:0}p{margin-top:.5em;color:#c2d0cb}
small,a{color:#96dfbe}article{border-top:1px solid #40504d;margin:2em 0;padding-top:1em}
section{display:grid;grid-template-columns:1fr 1fr;gap:14px}img{width:100%;display:block;margin-top:8px}
figure{margin:0}figcaption{font-size:14px;color:#b8c5c3}b{color:#96dfbe}a{text-decoration:none}
@media(max-width:740px){section{grid-template-columns:1fr}}
summary{cursor:pointer;color:#96dfbe;padding:.65rem 0}
details{max-width:1015px;margin:0 auto 1.5rem}
details div{position:relative}details img+img{position:absolute;inset:0;margin:0;clip-path:inset(0 0 0 50%)}
input{width:100%;accent-color:#8ee7ba}a:focus-visible,summary:focus-visible{outline:2px solid #96dfbe}
</style><header><small>SAFEFACTORY &nbsp; / &nbsp; S01 &nbsp; · &nbsp; UE 5.9</small><h1>프레스 작업장</h1>
<p>동일 시점 비교 · 설비 촬영 960 × 540 · 수평 화각 76.094° &nbsp; <a href="verification.json">배치 검증값 ↗</a> &nbsp; <a href="input-test.json">입력 시험 ↗</a></p></header>"""
doc+='<a href="sources.html">제품·작업장 사진 출처와 모델링 기준 ↗</a>'
if (root/'shift.html').is_file():
    doc+='<p><a href="shift.html">작업자 동선 · 초품 인계와 설비 가동 순서 보기 ↗</a></p>'
if (root/'stock.html').is_file():
    doc+='<p><a href="stock.html">UB–2410 · 소재 한 장이 U형 부품으로 접히는 과정 ↗</a></p>'
if (root/'panel.html').is_file():
    doc+='<p><a href="panel.html">CP–02 손잡이와 한글 제어반 · 훈련 단계별 전후 비교 ↗</a></p>'
if (root/'millFlow3_banks.png').is_file():
    doc+="""
<style>
.latest{margin:1.75rem 0;display:grid;grid-template-columns:minmax(0,2fr) minmax(240px,1fr);gap:2rem;align-items:center;background:#172321;padding:1.3rem}
.latest img{margin:0}.latest h2{font-size:clamp(1.4rem,2.4vw,2.4rem);line-height:1.25;margin:.65rem 0}
.latest nav{display:grid;gap:.8rem}.latest nav a{border-top:1px solid #425a55;padding-top:.7rem}
@media(max-width:850px){.latest{grid-template-columns:1fr;gap:1rem;padding:1rem}}
</style>
<aside class="latest">
  <a href="millFlow3_banks.png"><img alt="코일 전개기 쪽에서 바라본 두 프레스 열" src="millFlow3_banks.png"></a>
  <div><small>S01　/　24 m × 40 m</small><h2>프레스와 조립 라인</h2>
  <p>왼쪽에 코일 전개기와 자동 프레스, 오른쪽에 단발 프레스 4대가 보인다. 각 작업대의 재고와 부품은 바닥 표시 안에 배치했다. 이 장면은 언리얼에서 직접 촬영했다.</p>
  <nav><a href="layout.html">배치도에서 경로와 사진 보기 ↗</a>
  <a href="millFlow3_after.png">게임 시작 위치와 화면 안내 ↗</a>
  <a href="millFlow3_auto.png">자동 프레스와 코일 교정기 ↗</a>
  <a href="millFlow3_equipment.png">실습 프레스와 입고장 ↗</a>
  <a href="walk-test.json">실제 키 입력으로 걸은 경로 시험 ↗</a>
  <a href="#mill-check">재배치 전후 플레이 화면 ↓</a><a href="#mill-views">같은 위치에서 촬영한 24곳 ↓</a></nav></div>
</aside>"""
    # Show one complete set of game views. In-progress captures stay out of the cover.
    passes=sorted(root.glob('millFlow*_banks.png'),key=lambda p:p.stat().st_mtime,reverse=True)
    for f in passes:
        prefix=f.name.removesuffix('banks.png')
        if all((root/(prefix+k+'.png')).is_file() for k in ('after','equipment','auto','complete','retry')):
            doc=doc.replace('millFlow3_',prefix)
            break
    current=sorted(root.glob('win*Release.png'),key=lambda p:p.stat().st_mtime)
    latest=current[-1].stem if current else 'winFlowRelease'
    if (root/(latest+'.png')).is_file():
        doc+=f'<p><a href="{latest}.png">Windows 실행판 캡처 ↗</a></p>'
for i,r in reversed(list(enumerate(items,1))):
    if r['before']=='millStores_equipment' and r['after']=='millFlow3_equipment':doc+='<div id="mill-check"></div>'
    if r['before']=='catalogFlow0' and r['after']=='catalogFlow3':doc+='<div id="mill-views"></div>'
    doc+=f'<article><small>{i:02} &nbsp; / &nbsp; {r["date"]}</small><h2>{html.escape(r["title"])}</h2><p>{html.escape(r["details"])}</p>'
    if r['before']=='original' and r['after']=='finish':
        doc+='<a href="field_after.png">플레이 시작 화면 ↗</a>　<a href="field_complete.png">정비 구역 플레이 화면 ↗</a>'
    if r['before']=='catalog0' and r['after']=='catalog1':
        doc+='<a href="catalogGame_after.png">작업장 플레이 전경 ↗</a>　<a href="catalogGame_complete.png">실습 프레스 근접 플레이 ↗</a>'
    for view,title in views(r.get('play'),r.get('angles')).items():
        doc+=f'<h3>{title}</h3><section>'
        for key,caption in [('before','변경 전'),('after','변경 후')]:
            file=f'{r[key]}{view}.png'
            doc+=f'<figure><figcaption>{caption}</figcaption><a href="{file}"><img loading="lazy" alt="{title} {caption}" src="{file}"></a></figure>'
        doc+='</section>'
    doc+='</article>'
doc+="""<script>
for (const pair of document.querySelectorAll('section')) {
 const d=document.createElement('details')
 d.innerHTML='<summary>겹쳐 보기</summary><div></div><input type="range" aria-label="변경 전과 후의 경계" value="50" min="0" max="100">'
 for (const img of pair.querySelectorAll('img')) d.querySelector('div').append(img.cloneNode())
 d.oninput=e=>{d.querySelector('img+img').style.clipPath='inset(0 0 0 '+e.target.value+'%)'}
 pair.after(d)
}
</script>"""
(root/'index.html').write_text(doc+'</html>',encoding='utf8')
