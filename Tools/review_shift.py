"""Assemble an offline, same-camera shift and mechanical review from genuine Unreal screenshots."""
from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
art=root/'SourceArt/Press'
saved=root/'Saved'
review=root/'Review'
def read(p):return json.loads(p.read_text('utf8'))
def load(path):return read(art/'Crew'/(path+'.json'))
conf=load('shift')
pairs={'crew':('crew1','crew2','views'),'line':('crewDrive0','crewDrive1','drive-views'),
       'motion':('crewPhase0','crewPhase1','phase-views'),'guard':('crewGuard0','crewGuard1','guard-views'),'gate':('crewGate0','crewGate1','gate-views')}
config=art/'Crew'/(sys.argv[1] if len(sys.argv)>1 else 'latest.json')
if config.exists():
    updates=read(config)
    if 'grip' in updates:pairs['grip']=('crewGrip0','crewGrip1','grip-views')
    if 'shop' in updates:pairs['shop']=('crewShop0','crewShop1','shop-views')
    if 'demo' in updates:pairs['demo']=('crewDemo0','crewDemo1','demo-views')
    if 'deck' in updates:pairs['deck']=('crewDeck0','crewDeck1','deck-views')
    if 'log' in updates:pairs['log']=('crewLog0','crewLog1','log-views')
    for key,v in updates.items():pairs[key]=(pairs[key][0],v,pairs[key][2])
records={};counts={}
for group,(base,current,key) in pairs.items():
    rows=load(key)
    a,b=[{r[0]:r[1:] for r in read(saved/(side+'_poses.json'))} for side in (base,current)]
    for tag,t,eye,target,fov,title in rows:
        assert tag in a and a[tag]==b[tag],(group,tag)
        src=[side+'_'+tag+'.png' for side in (base,current)]
        for name in src:assert (review/name).stat().st_size>20000,name
        records[group+'/'+tag]=dict(name=title,t=t,before=src[0],after=src[1],view=b[tag])
    counts[group]=len(rows)
chapters=[]
def part(name,caption,series,items,body,note):
    keys=[series+'/'+k if '/' not in k else k for k in items.split()]
    assert all(k in records for k in keys),[k for k in keys if k not in records]
    chapters.append(dict(title=name,caption=caption,keys=keys,body=body,note=note))
part('초품의 이동','CP–03 · UB–2410','crew','entry blanks pick toPress load index form withdraw tray transfer north cross arrive qcIn qcDesk gauge accept outbound south dispatch packIn pack close exit motion/box3 motion/box4 motion/box5',
    '3번 작업자가 미리 절단하고 구멍을 낸 소재를 성형한다. 첫 제품은 공정 물류 담당자가 검사대로 가져간다. 검사가 끝나면 출하 담당자가 받아 포장대로 이동한다.',
    '한 장을 접어 한 개를 만든다. 입고장에 쌓인 큰 판은 작업자가 옮기는 소재와 구분했다.')
part('작업자와 설비','교대조 · 9명','crew','overview room line helmet face line/cp1 line/cp2 line/cp3wide line/cp4 line/station line/side line/crosscell maintenance service tablet assembly driver dispatch',
    '단발 프레스 담당자 3명과 정비 담당자 1명, 운반 담당자 2명, 품질·조립·포장 담당자 각 1명이 일한다. 이동 중에는 다음 담당자가 통로를 비울 때까지 기다린다.',
    '2번 정비 담당자는 실습이 끝나면 태블릿의 확인 상태가 바뀐다. 정비 대상 프레스는 전체 주기 동안 정지해 있다.')
part('코일과 교정기','자동 공급 · 4초 주기','motion','r1 r2 r3 line/strip nip1 nip2 line/feed',
    '코일에 감긴 강대가 전개기에서 교정기와 피더를 거쳐 자동 프레스로 이어진다. 위아래 롤은 서로 반대 방향으로 회전한다.',
    '3번 작업자가 옮기는 UB–2410과 별개로 BR–0412를 만드는 라인이다. 반복 장면에서 코일의 바깥지름은 일정하다.')
part('자동 프레스','P–05 · 30회','motion','slide1 slide2 slide3 slide4 slide5 line/power',
    '강대가 멈춘 동안에만 파란 슬라이드가 내려간다. 상부 금형, 볼트와 경고판이 함께 움직인다.',
    '하부 금형과 기계 몸체, 조작반은 제자리에 둔다. 표시된 횟수는 120초 동안의 게임 내 동작이다.')
part('배출과 회수','P–05 · BR–0412','motion','line/roller belt1 belt2 belt3 line/belt2 dump1 dump2 dump3',
    '가공품은 경사 롤러에서 평벨트로 옮겨진다. 벨트의 가로 돌기가 양쪽 풀리를 돌아 아래쪽으로 돌아간다.',
    '부품이 회수 대차의 덮개 안으로 들어가면 다음 반복을 준비한다. 대차에 쌓이는 재고량을 계산하지는 않는다.')
part('2차 프레스','P–06 · 15회','motion','hp1 hp2 hp3 hp4 hp5 line/hydro',
    '뒤쪽 공급대에서 넘어온 소재가 중앙에 멈춘다. 주황색 상부 금형과 실린더가 내려왔다가 올라오면 배출부로 이동한다.',
    '자동 프레스와 다른 주기로 움직인다. P–05에서 이 설비까지의 중간 운반은 생략했다.')
for cell,group,route in [('01','cp1','cp1 cp1close'),('03','cp3','cp3wide cp3open cp3'),('04','cp4','cp4 cp4close')]:
    part('단발 프레스 '+cell,'CP–'+cell+' · 작업자 연동','motion',
         ' '.join(group+str(i+1) for i in range(6 if cell=='03' else 4))+' '+' '.join('line/'+s for s in route.split()),
         '작업자가 이송대에 소재를 놓고 양손을 조작부로 옮긴다. 소재가 안쪽에 도착하고 덮개가 닫히면 상부 금형이 내려간다.',
         '금형이 복귀하고 이송대가 돌아온 뒤 가공품을 꺼낸다. 실물 설비의 작동 지침으로 사용할 수 없는 게임용 연출이다.')
part('복귀 시점 조정','CP–01 · 03 · 04','guard','c1end c1release c1rear c3end c3release c3rear c4end c4release c4rear',
     '덮개의 개방 시점을 조정했다. 사진을 한 장씩 비교하면 금형이 복귀할 때까지 덮개가 어떻게 유지되는지 확인할 수 있다.',
     '이 묶음은 가동 모델의 앞선 버전과 다음 버전을 비교한다.')
part('검사와 조립','QC–01 · AS–03','motion','crew/qcIn qa1 qa2 qa3 line/quality crew/accept crew/assembly line/tool crew/driver',
     '품질 담당자는 검사판에 시료를 올려 측정하고 검사 완료 칸으로 옮긴다. 조립 담당자는 옆 작업대에서 공구를 들어 치구의 두 지점을 작업한다.',
     '조립대는 다른 작업을 맡는 독립 공정이다. 측정값은 게임 속 설계 치수에 맞춘 표시다.')
part('포장과 결속','밴딩기 · 6상자','motion','line/pack tie1 tie2 tie3 tie4 tie5 tie6 tie7 tie8 line/inbound',
     '롤러가 큰 출하 상자를 옮긴다. 상자가 멈추면 헤드가 내려오고 밴드가 조여진다. 한 칸 더 움직인 후 두 번째 끈을 묶는다.',
     '큰 상자는 두 번 결속한다. 3번 프레스의 초품은 별도의 작은 상자로 포장한다.')
part('소형 상자 인계','UB–2410 · 출하','motion','crew/packIn crew/pack crew/close box1 box2 box3 box4 box5',
     '작은 상자의 양쪽 덮개를 접고 라벨을 붙인다. 큰 상자가 먼저 빠져나간 뒤 작은 상자가 옆 방향에서 합류한다.',
     '출구 덮개 아래까지 가공품, 라벨, 상자의 이동을 함께 추적한다.')
part('작업장 환기','프레스와 조립대','motion','fan1 fan2 fan3 line/fan2',
     '두 선풍기의 날개가 서로 다른 속도로 돌아간다. 각 선풍기의 회전축은 본체가 향하는 방향에 맞췄다.',
     '철망과 모터 덮개, 전선은 고정돼 있다.')
part('라인 전경','작업장 · 24 × 40 m','line','crosscell station cp1 side cp3wide fan2 feed power belt2 hydro pack',
     '주 통로 양편에서 단발 가공, 자동 공급과 성형, 조립, 검사와 출하가 동시에 진행된다.',
     '출입문 밖이나 창 너머의 외부 공간은 만들지 않았다.')
if 'grip' in pairs:
    part('두 손과 버튼','성형 담당자 · CP–03','grip','reach button hold release crew/withdraw',
         '공급대에 소재를 놓고 두 검지를 조작부에 댄다. 가공이 끝나 이송대가 돌아오면 다시 제품을 집는다.',
         '검지와 나머지 손가락의 굽힘, 장갑 끝과 버튼 면 사이를 나란히 비교할 수 있다.')
    part('조립 공구','AS–03 · 연속 동작','grip','driverrest pick screw1 drillbit screwside lift screw2 return',
         '작업자가 오른손으로 거치대에서 직선형 드라이버를 집어 고정구의 두 나사 위치로 옮긴다. 앞의 비트만 회전한 뒤 공구는 다시 거치대에 놓인다.',
         '단일 사진으로는 회전을 확인하기 어렵다. 동작 설계 검사에 체결 횟수와 손가락별 간격을 기록했다.')
    part('검사대의 초품','QC–01 · 측정과 인계','grip','crew/qcIn gauge1 gauge2 seated gauge3 crew/accept',
         '받은 제품을 측정대에 놓고 치구를 밀어 측정한 뒤 검사 완료 칸으로 옮긴다.',
         '검사대 위에서 제품의 방향과 측정구 위치를 비교한다.')
    part('봉인과 분기 이송','UB–2410 · 개별 상자','grip','boxin boxclose tape boxsend boxmove1 boxmove2 boxmove3 roller',
         '담당자가 상자를 닫으면 라벨이 부착된다. 짧은 이송대를 지나 출하 라인과 만나는 분기점에서 진행 방향이 바뀐다.',
         '별도 대량 포장품과 섞이지 않도록 반출 시점이 다르다.')
    part('정비 기록과 작업복','MT–02 · 물류 · 조립','grip','inspect inspect2 inspect3 inspect4 back dispatch hip visor',
         '왼손으로 기기 뒤를 받치고 오른 검지로 작업 기록을 확인한다. 물류 담당자는 두 가지 색의 조끼로 구분된다.',
         '화면이 손에 가려지는지, 반사띠와 명찰이 입체 표면에 맞게 붙어 있는지 비교한다.')
if 'shop' in pairs:
    part('공구와 작업대','조립대 · 부품별 외형','shop','bench tool drill battery vise fixture fixtures wrench hammer bench2 driver2 packtools',
         '자주 쓰는 작업 공구는 고정구 가까이에 두고 예비 장비와 소켓은 작업대 안쪽에 정리했다.',
         '충전 공구의 배터리 레일, 케이스와 척, 벽면 공구의 형태와 간격을 비교한다.')
if 'demo' in pairs:
    part('플레이 화면과 안내','작업장 둘러보기','demo','entry fix away power stroke hydro load pack assembly',
         '두 자동 설비 가까이에서 개별 가동 상태를 확인한다. 실습용 정비 설비는 조작 대상에서 제외된다.',
         '코일 공급 라인과 유압 프레스의 동작은 각각 따로 확인할 수 있다.')
if 'deck' in pairs:
    part('5호기 조작반','P–05 · 연속 공급','deck','face05 panel05 stock05 stock5b stock5c lamp05 side05',
         '조작반의 수량과 진행 막대는 이 설비의 동작 시계를 따른다. 가까이에서 E를 누르면 현재 주기를 마친 뒤 대기한다.',
         '같은 키로 정지 요청을 취소하거나 대기 중인 설비를 재가동할 수 있다. 수량은 120초마다 처음으로 돌아간다.')
    part('6호기 조작반','P–06 · 2차 성형','deck','face06 panel06 stock06 stock6b stock6c lamp06 toward package',
         '6호기에는 별도의 동작 시계가 있다. 한 설비가 기다리는 동안에도 다른 쪽 조작반의 진행 상태와 포장 공정은 계속 변한다.',
         '위치와 시각을 고정한 비교 화면이다. 게임에서 두 설비를 각각 멈추고 다시 움직일 수 있다.')
if 'log' in pairs:
    part('정비 확인 기록','CP–02 · 실습과 태블릿','log','front side start wrong off lock tag reset',
         '실습 진행에 맞춰 정비 담당자의 태블릿에 확인 표시가 남는다. 입력 순서가 틀리면 다음 항목은 비어 있다.',
         '장면마다 시선을 고정하고 게임에 실제 키 입력을 보냈다. 마지막 R 입력은 실습 기록을 초기화한다.')
if 'shop' in pairs:
    part('정비 공구와 조립 구역','작업대 · 근접 비교','shop','rack peg rail tray vicejaw grip fan worker crew crew2 scope scope2',
         '벽에 걸어 둔 공구의 형태와 바이스 턱, 배터리와 손잡이의 결합부를 가까이에서 살펴볼 수 있다.',
         '작업대 부품과 작업자의 손이 만나는 위치, 작업복과 얼굴도 같은 각도로 다시 확인했다.')
summary=read(review/'drive-design.json')
live=read(review/'drive-live.json') if (review/'drive-live.json').exists() else None
def serial(data):return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
head="""<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>공정별 가동 기록 · SafeFactory</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#0c1416;color:#e9f0f2;font:15px/1.55 'Malgun Gothic',system-ui,sans-serif;word-break:keep-all}button,input{font:inherit;color:inherit}button,a{color:#a7e4d3;text-decoration:none;cursor:pointer}a:hover{text-decoration:underline}button{background:#19292c;border:1px solid #355054;border-radius:6px;padding:9px 15px;transition:background .15s}button:hover{background:#263f42}button[aria-pressed=true],button.current{color:#0c211e;background:#99e5c9;border-color:#99e5c9}button:focus-visible,a:focus-visible,input:focus-visible{outline:3px solid #ffce85;outline-offset:3px}h1,h2,p{margin:0}h1{font-size:clamp(1.65rem,3vw,2.6rem);letter-spacing:-.064em;line-height:1.24;margin:8px 0 15px}h2{font-size:1.32rem;letter-spacing:-.03em}header,.toolbar,.line,.links,.player,.rows{display:flex;gap:.68rem;align-items:center;flex-wrap:wrap}header,.toolbar,.line{justify-content:space-between}header{margin-top:1rem;padding:0 0 1.4rem}.badge,small,.counter{color:#a4c2bc;letter-spacing:.06em;font-weight:600;font-size:.78rem}small{color:#f8c97e}.links{gap:1.1rem;font-size:.9rem}main{max-width:1560px;width:93%;margin:2rem auto 4rem}.container{display:grid;grid-template-columns:226px minmax(0,1fr);gap:22px}.chapters{display:flex;flex-direction:column;gap:6px}.chapters button{text-align:left;padding:9px 10px;background:transparent;border-color:#263539}.chapters button.current{color:#e5fff2;background:#184031;border-color:#5ba68c}.chapters button span{display:inline-block;font:12px Consolas,monospace;opacity:.65;margin-right:12px}.stage{min-width:0}.toolbar{padding:0 0 14px}.player{gap:.45rem}.player button{padding:6px 11px}.readout{min-width:75px;text-align:right;color:#ffce85;font:16px Consolas,monospace}.frame{position:relative;overflow:hidden;background:#1c282b;border-radius:7px;aspect-ratio:1015/552}.frame img{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;display:block}.frame img#after{clip-path:inset(0 0 0 var(--cut,0%))}#split{position:absolute;inset:0 auto 0 var(--cut);width:2px;background:#fefffe;pointer-events:none}.frame [data-badge]{position:absolute;padding:.25rem .62rem;border-radius:4px;background:#101917e6;top:12px;font-size:12px}.prev{left:12px}.next{right:12px}.line{gap:1rem;padding:.7rem .25rem;color:#bdd0cc}.line input{flex:1;min-width:7rem;accent-color:#90dcbe}.rows{gap:.5rem;margin:.7rem 0}.rows button{font-size:.85rem;padding:6px 10px;border-radius:5px}.rows button span{margin-right:7px;font:12px Consolas,monospace;opacity:.72}.explain{padding:1rem 0;margin-top:.8rem;border-top:1px solid #3e4b4c;display:grid;grid-template-columns:1fr 1fr;gap:1.2rem}.explain p{color:#d6e3e1;margin-top:.34rem}#note{color:#b0c6c5}.foot{margin-top:1.75rem;padding:1.3rem 0;border-top:1px solid #364847;display:grid;gap:1rem}.foot p{color:#96aaa7;font-size:.9rem}.stats{display:grid;grid-template-columns:repeat(5,1fr);gap:.65rem;margin-bottom:1.7rem}.stats div{background:#142224;padding:12px 16px;color:#adc3c1;border-bottom:2px solid #355655;border-radius:6px}.stats strong{display:block;font-size:1.3rem;color:#f3f7f6;margin:4px 0}.stats strong i{font:normal 13px 'Malgun Gothic';color:#b1c8c4}.stats div:last-child{border-color:#ddaa6c}#stageNo{letter-spacing:-.04em}#pose{font:13px Consolas,monospace;color:#9bacab}.dim{color:#a4b9b8;font-size:.89rem}.eject{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:9px}footer{font-size:.84rem}.frame [hidden],[hidden]{display:none}
@media(min-width:1170px){.container{grid-template-columns:245px minmax(0,1fr);gap:32px}.chapters{gap:8px}.chapters button{padding:11px 15px}}
@media(max-width:940px){.container{grid-template-columns:1fr;gap:15px}.chapters{flex-direction:row;overflow:auto;padding:.3rem 0 .86rem}.chapters button{white-space:nowrap}.stats{grid-template-columns:repeat(3,1fr)}.stats div{font-size:.82rem;padding:.6rem}.stats strong{font-size:1.16rem}.player{width:100%}.readout{margin-left:auto}.line{gap:.25rem;font-size:.8rem}.explain{grid-template-columns:1fr}.links{gap:.86rem}main{margin-top:1.1rem;width:94%}.rows{flex-wrap:nowrap;overflow:auto;padding:.2rem .2rem .65rem}.rows button{white-space:nowrap}}
@media(max-width:480px){.stats{grid-template-columns:1fr 1fr}.stats div:last-child{grid-column:span 2}.stats strong{display:inline;margin-left:8px}.frame [data-badge]{top:5px;font-size:10px}.readout{min-width:47px;font-size:14px}}
</style>
<main><header><div><div class="badge">SAFEFACTORY　/　S01　 ·　 UE 5.9</div><h1>작업자와 설비의 120초</h1><p class="dim">프레스 작업장　·　동일 구도 전후 비교　·　언리얼 플레이 화면</p></div>
<nav class="links"><a href="index.html">전체 비교</a><a href="layout.html">동선</a><a href="stock.html">소재와 가공품</a><a href="panel.html">정비 실습</a></nav></header>
<div class="stats"><div>작업 인원<strong>9 <i>명</i></strong></div><div>단발 성형<strong>3 <i>대</i></strong></div><div>자동 프레스<strong>30 <i>회</i></strong></div><div>2차 프레스<strong>15 <i>회</i></strong></div><div>포장 결속<strong>6 <i>상자</i> · 12 <i>회</i></strong></div></div>
<div class="container"><nav id="chapter" aria-label="공정 선택" class="chapters"></nav><div class="stage">
<div class="toolbar"><div><small id="caption"></small><h2 id="title" aria-live="polite"></h2></div>
<div class="player"><button id="prev" aria-label="이전 장면">←</button><button id="play" aria-pressed="false">순서대로 보기</button><button id="next" aria-label="다음 장면">→</button><span id="time" class="readout"></span></div></div>
<div class="frame" id="frame"><img id="before" alt="변경 전"><img id="after" alt="변경 후"><div id="split" hidden></div><span class="prev" data-badge id="old" hidden>변경 전</span><span class="next" data-badge id="new">변경 후</span></div>
<div class="line"><button id="newOnly">변경 후</button><input id="curtain" type="range" min="0" max="100" value="0" aria-label="전후 비교선"><button id="oldOnly">변경 전</button><button id="both">반씩 보기</button></div>
<div class="eject"><div id="stageNo" class="counter"></div><div class="links"><a id="original" target="_blank" rel="noopener">이전 원본 ↗</a><a id="updated" target="_blank" rel="noopener">현재 원본 ↗</a></div></div>
<nav class="rows" id="rows" aria-label="장면 선택"></nav>
<div class="explain"><div><small>작업 순서</small><p id="body"></p></div><div><small>확인할 부분</small><p id="note"></p></div></div>
<span id="pose"></span></div></div>
<footer class="foot"><p>숫자는 120초 반복 장면의 가동 횟수다. 순서대로 보기는 해당 시점에 찍은 화면을 넘기며 실제 시간보다 빠르거나 느릴 수 있다. 왼쪽과 오른쪽 방향키로 장면을 옮길 수 있다. 모든 구도는 변경 전후에 카메라 위치, 방향과 화각을 대조했다.</p>
<nav class="links"><a href="drive-design.json">동작 설계 검사</a><a href="drive-live.json">실시간 재생 검사</a><a href="shift-poses.json">자세 검사</a><a href="crew-input.json">정비 실습 시험</a><a href="sources.html">실물 참고 자료</a></nav>
</footer></main>"""
script="""<script>
const $=id=>document.getElementById(id)
let ch=0,idx=0,timer=0
function button(parent,i,name,fn) {
  const b=document.createElement('button'),num=document.createElement('span')
  num.textContent=String(i+1).padStart(2,'0')
  b.append(num,document.createTextNode(name))
  b.addEventListener('click',fn)
  $(parent).append(b)
  return b
}
function mark(parent,n) {
  Array.from($(parent).children).forEach((el,i)=>{
    el.classList.toggle('current',i===n)
    el.setAttribute('aria-current',i===n?'step':'false')
  })
  if($(parent).scrollWidth>$(parent).clientWidth){
    const b=$(parent).children[n]
    $(parent).scrollLeft=b.offsetLeft-$(parent).offsetLeft-25
  }
}
function curtain(v) {
  $('curtain').value=Number(v)
  $('frame').style.setProperty('--cut',v+'%')
  $('old').hidden=v<12
  $('new').hidden=v>88
  $('split').hidden=v===0||v===100
}
function show(n) {
  const section=chapters[ch],len=section.keys.length
  idx=(n+len)%len
  const d=scenes[section.keys[idx]]
  $('title').textContent=d.name
  $('time').textContent=d.t.toFixed(2)+' s'
  $('stageNo').textContent=section.title+'　/　'+(idx+1)+' / '+len
  $('before').src=d.before
  $('after').src=d.after
  $('original').href=d.before
  $('updated').href=d.after
  $('before').alt=d.name+' 변경 전'
  $('after').alt=d.name+' 변경 후'
  $('pose').textContent='카메라 위치 (cm)　'+d.view.slice(0,3).join('  ·  ')+'　　화각 '+d.view[6]+'°'
  mark('rows',idx)
  const load=new Image()
  load.src=scenes[section.keys[(idx+1)%len]].after
}
function pause() {
  clearInterval(timer);timer=0
  $('play').setAttribute('aria-pressed','false')
  $('play').textContent='순서대로 보기'
}
function play(){
  if(timer)return pause()
  $('play').setAttribute('aria-pressed','true')
  $('play').textContent='일시 정지'
  timer=setInterval(()=>show(idx+1),1650)
}
function select(n){
  pause()
  ch=n
  const section=chapters[ch]
  $('caption').textContent=section.caption
  $('body').textContent=section.body
  $('note').textContent=section.note
  $('rows').replaceChildren()
  section.keys.forEach((key,j)=>button('rows',j,scenes[key].name.split(' · ').pop(),()=>{pause();show(j)}))
  mark('chapter',ch)
  show(0)
}
chapters.forEach((chapter,i)=>button('chapter',i,chapter.title,()=>select(i)))
$('prev').onclick=()=>{pause();show(idx-1)}
$('next').onclick=()=>{pause();show(idx+1)}
$('play').onclick=play
$('oldOnly').onclick=()=>curtain(100)
$('newOnly').onclick=()=>curtain(0)
$('both').onclick=()=>curtain(50)
$('curtain').oninput=e=>curtain(Number(e.target.value))
document.addEventListener('keydown',e=>{
  if(e.target.tagName==='INPUT')return
  if(e.key==='ArrowLeft')$('prev').click()
  if(e.key==='ArrowRight')$('next').click()
})
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()})
curtain(0); select(0)
</script></html>"""
meta='<script>const scenes='+serial(records)+',chapters='+serial(chapters)+'</script>'
doc=head+meta+script
assert 'http://' not in doc and 'https://' not in doc
if live is None:doc=doc.replace('<a href="drive-live.json">실시간 재생 검사</a>','')
more=[('hand-fit.json','운반 접점'),('grip-ue.json','검지와 공구'),('shift-sound.json','기계음과 발소리'),('detail-levels.json','거리별 모델'),('line-controls.json','개별 조작 시험')]
doc=doc.replace('<a href="drive-design.json">',''.join('<a href="'+k+'">'+label+'</a>' for k,label in more if (review/k).is_file())+'<a href="drive-design.json">')
(review/'shift.html').write_text(doc,'utf8')
print('Rebuilt',len(chapters),'chapters.',len(records),'matched pairs.')

