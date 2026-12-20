'use strict'
const el = id => document.getElementById(id)
const sources = JSON.parse(el('apiData').textContent)
const cases = JSON.parse(el('caseData').textContent)
const two = n => String(n).padStart(2,'0')
const safe = s => String(s).replace(/[&<>"']/g, c=>'&#'+c.charCodeAt(0)+';')
const link = (url, text) => '<a class="out" href="'+safe(url)+'" target="_blank" rel="noreferrer noopener">'+safe(text)+' <span aria-hidden="true">↗</span></a>'
const tabs = (buttons, i) => buttons.forEach((b,n)=>b.setAttribute('aria-pressed',String(n===i)))
const controls=(id, go)=>{
 const g=el(id), buttons=Array.from(g.querySelectorAll('button'))
 const choose=i=>{tabs(buttons,i);go(i)}
 g.addEventListener('click',e=>{const n=buttons.indexOf(e.target.closest('button'));if(n>=0)choose(n)})
 g.addEventListener('keydown',e=>{
  if(!['ArrowRight','ArrowLeft','ArrowUp','ArrowDown','Home','End'].includes(e.key))return
  const n=buttons.indexOf(document.activeElement)
  if(n===-1)return
  e.preventDefault()
  const index=e.key==='Home'?0:e.key==='End'?buttons.length-1:(n+(/Right|Down/.test(e.key)?1:-1)+buttons.length)%buttons.length
  buttons[index].focus({preventScroll:true})
  choose(index)
 })
 choose(0)
 return choose
}
el('apiList').innerHTML=sources.map((a,i)=>'<button aria-controls="src-'+a.id+'"><span class="num">'+two(i+1)+'</span><span>'+safe(a.name)+'<small>'+safe(a.unit)+'</small></span><b>'+safe(a.stat)+'</b><i>›</i></button>').join('')
el('apiDetails').innerHTML=sources.map((a,i)=>{
 const office=a.id==='law'?'법제처':'한국산업안전보건공단'
 return '<article class="apiCard" id="src-'+a.id+'">'+
 '<div class="tagline"><span>'+office+'</span><span class="badge'+(a.direct?' direct':'')+'">'+(a.direct?'시나리오 연결':'참고 자료')+'</span></div>'+
 '<h3><span class="only-print">'+safe(a.name)+' · '+safe(a.stat)+'<br></span>'+safe(a.why)+'</h3><p class="official">'+safe(a.sub)+'</p><p>'+safe(a.text)+'</p>'+
 '<div class="endpoint"><div class="endpointTop"><strong>GET</strong><span>'+safe(a.file)+'</span></div><code>'+safe(a.base)+(a.second?'<br>'+safe(a.second):'')+'</code></div>'+
 '<dl><dt>조회 조건</dt><dd>'+safe(a.input)+'</dd><dt>응답</dt><dd>'+safe(a.output)+'</dd></dl>'+
 '<div class="apibottom"><span>'+safe(a.raw)+'</span>'+link(a.url,'공식 문서')+'</div></article>'
}).join('')
controls('apiList',i=>document.querySelectorAll('.apiCard').forEach((a,n)=>a.hidden=n!==i))
controls('which',i=>{el('pod').hidden=i!==0;el('report').hidden=i!==1})
const routes=[
 ['현장 시작',[
  ['Vue → Django','GET /api/session','세션과 사례 목록, 출제 유형과 이어하기 상태를 받습니다.'],
  ['Vue → Django','POST /api/company/types','회사의 교육 유형을 새 종합 점검과 교육생 과정에 적용합니다.'],
  ['Vue → Django','POST /api/native','점검 모드와 화질 설정을 보냅니다.'],
  ['Django → Unreal','bridge.launch','현재 세션을 위한 게임과 스트리밍을 준비합니다.'],
  ['Unreal ↔ 브라우저','WebRTC','공장 영상과 소리를 받고 조작 입력을 보냅니다.']]],
 ['포드 질문',[
  ['Vue → Django','POST /api/native','한글 질문을 send 모드로 보냅니다.'],
  ['게임 → Django','native.hint','게임이 질문에 현재 행동과 소지품 정보를 붙입니다.'],
  ['포드 → 조회 도구','coach.advise','단서와 기록을 확인합니다. 설정에 따라 AI를 호출합니다.'],
  ['Django → 게임','힌트 전달','게임이 답변을 표시합니다. 수신 기록에 따라 감점을 처리합니다.']]],
 ['보고서 발급',[
  ['Vue → Django','GET /api/exam/{id}','본인 점검의 이수 결과와 상세 조치를 확인합니다.'],
  ['Vue → Django','POST /api/exam/{id}/draft','다섯 사례를 모두 마치면 첫 초안을 요청합니다.'],
  ['Django → 에이전트','report_agent.compose','행동 이력과 근거로 요약하고 복습할 사례를 고릅니다.'],
  ['Vue → Django','POST /api/report/{id}/publish','의견을 제출하고 검토를 마친 발급본을 저장합니다.']]]
]
el('paths').innerHTML=routes.map(([name,steps])=>'<div class="path" aria-label="'+name+'"><h4 class="only-print">'+name+'</h4><ol>'+steps.map(([edge,fn,what])=>'<li><strong>'+edge+'</strong><code>'+fn+'</code><p>'+what+'</p></li>').join('')+'</ol></div>').join('')
controls('pathSwitch',i=>document.querySelectorAll('.path').forEach((v,n)=>v.hidden=n!==i))
el('caseIndex').innerHTML=cases.map((c,i)=>'<option value="'+i+'">'+c.id+' · '+safe(c.title)+'</option>').join('')
el('dots').innerHTML=cases.map((c,i)=>'<button aria-label="'+c.id+' '+safe(c.title)+'" title="'+safe(c.title)+'">'+two(i+1)+'</button>').join('')
let current=0
const show=controls('dots',i=>{
 const c=cases[i]
 current=i
 el('still').src=c.img
 el('still').alt=c.id+' '+c.title+' 현장'
 el('stillText').textContent=c.site+'  ·  '+c.area
 el('caseIndex').value=i
 el('evidence').innerHTML='<article><h4>국내재해사례</h4><h3>'+safe(c.incident)+'</h3>'+
 '<p>게시번호 <code>'+safe(c.board)+'</code></p><p>수집일 '+safe(c.date)+'</p>'+link(c.source,'공단 게시물')+
 '</article><article><h4>관련 법령</h4><h3>'+safe(c.law)+'</h3><p>'+safe(c.code)+'</p>'+link(c.url,'조문 원문')+'</article>'
})
el('caseIndex').onchange=e=>show(Number(e.target.value))
el('prev').onclick=()=>show((current+cases.length-1)%cases.length)
el('next').onclick=()=>show((current+1)%cases.length)
const zoom=el('zoom')
document.querySelectorAll('.photo').forEach(button=>button.addEventListener('click',()=>{
 const from=button.querySelector('img'), to=zoom.querySelector('img')
 to.src=from.src;to.alt=from.alt
 zoom.showModal()
}))
zoom.addEventListener('click',e=>{if(e.target.tagName!=='IMG')zoom.close()})
zoom.addEventListener('close',()=>zoom.querySelector('img').removeAttribute('src'))
el('print').onclick=()=>window.print()
const anchors=Array.from(document.querySelectorAll('nav a'))
function refresh(){
 const current=anchors.filter(a=>document.querySelector(a.hash).getBoundingClientRect().top<=Math.max(122,innerHeight*.24)).at(-1)
 anchors.forEach(a=>a===current?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'))
}
addEventListener('scroll',refresh,{passive:true})
addEventListener('resize',refresh)
refresh()