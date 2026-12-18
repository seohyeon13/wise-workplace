/** Build a deterministic, local, data-only interface between the original case library and UE. */
import fs from 'node:fs'
import path from 'node:path'
import {fileURLToPath} from 'node:url'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
import {ACTIONS,actionsFor,judge,applyFix,isFixed,scenarioScore,PASS_SCORE,POINTS_PER_SCENARIO} from '../Reference/src/exam.js'
import {actionLabel} from '../Reference/src/actionLabels.js'
import {INSPECTION_FINDINGS} from '../Reference/src/inspectionFindings.js'
const root=path.dirname(path.dirname(fileURLToPath(import.meta.url)))
const readP=k=>fs.readFileSync(path.join(root,'Reference',k),'utf8')
const read=k=>JSON.parse(readP('shared/'+k+'.json'))
const reasons=read('action_reasons'),hints=read('scenario_hints'),reports=read('report_rules')
const types=read('accident_types').types
const verified=read('reviewed_cases').cases
const places=[
 [
  "A1",
  "자동차 부품 공장",
  "코일 → 프레스 → 조립·표면처리",
  [
   18,
   1,
   7,
   23
  ]
 ],
 [
  "B2",
  "산업기계·수출 공장",
  "선반 가공 → 배관 검사 → 목재 포장 → 출하",
  [
   14,
   13,
   20,
   3
  ]
 ],
 [
  "F1",
  "자원 재활용 공장",
  "폐자원 선별·재생 및 금속용기 처리",
  [
   2,
   4,
   12,
   11
  ]
 ],
 [
  "F2",
  "곡물 가공 공장",
  "곡물 저장 → 롤러 → 팥앙금 가공",
  [
   10,
   15,
   22,
   16
  ]
 ],
 [
  "F3",
  "화학소재 공장",
  "분말·액상 독립 생산동과 공용 설비",
  [
   8,
   19,
   5,
   9
  ]
 ],
 [
  "Y1",
  "해진조선",
  "자재창고 → 선각 공장 → 대조립 → 의장 안벽",
  [
   6,
   21,
   17,
   24
  ]
 ]
]
const notices=[
 [
  "프레스 비정형 작업",
  "금형 정비 구역",
  "정비 요청이 들어온 프레스 라인을 확인해 주세요."
 ],
 [
  "컨베이어 이물질 제거",
  "건설폐기물 선별장",
  "선별 벨트 주변 작업을 점검해 주세요."
 ],
 [
  "출하장 통로",
  "출하 피킹 구역",
  "출하 작업 중 운반 동선을 확인해 주세요."
 ],
 [
  "분쇄선별기 작업발판",
  "분쇄동 점검 데크",
  "선별기 위 설비 점검이 예정되어 있습니다."
 ],
 [
  "배관 라인 변경",
  "옥외 배관 연결부",
  "공정 배관을 변경하는 구역에서 현장 확인을 요청했습니다."
 ],
 [
  "천장 조명 설치",
  "신축 자재창고",
  "창고 조명 설치를 시작하기 전에 확인이 필요합니다."
 ],
 [
  "스티커 제거 작업",
  "조립동 보수 구역",
  "조립동의 표면 청소와 보수 작업을 점검해 주세요."
 ],
 [
  "TMAH 용기 충전",
  "고순도 약액 충전실",
  "충전 설비의 작업 상태를 확인해 주세요."
 ],
 [
  "수변전실 점검",
  "변전실 출입 통로",
  "전기실 앞 통로에 현장 확인 요청이 있습니다."
 ],
 [
  "곡물 적재 상태",
  "원료 입고 창고",
  "원료 창고에 쌓인 곡물 톤백을 살펴보세요."
 ],
 [
  "공드럼통 가공",
  "금속용기 재생동",
  "회수된 드럼통을 가공하기 전에 현장을 확인해 주세요."
 ],
 [
  "PP보드 분쇄",
  "합성수지 재생동",
  "수지 분쇄 공정에서 담당자가 확인을 기다리고 있습니다."
 ],
 [
  "배관 내시경 검사",
  "대구경 배관 검사장",
  "제작 배관 내부 검사 현장을 점검해 주세요."
 ],
 [
  "선반 사포 연마",
  "유압부품 가공실",
  "가공 중인 실린더 부품을 확인해 주세요."
 ],
 [
  "롤러 표면 청소",
  "곡물 압연 구역",
  "롤러 표면을 청소하는 작업을 확인해 주세요."
 ],
 [
  "태양광 구조물 운반",
  "농장 부속 축사 지붕",
  "태양광 구조물 자재가 축사 지붕으로 올라갔습니다."
 ],
 [
  "천장크레인 인양",
  "대조립 공장",
  "작업대를 옮기는 대조립 공장의 작업 상황을 확인해 주세요."
 ],
 [
  "코일 장착",
  "코일 공급 구역",
  "새 소재를 장착하는 코일 공급 라인에 확인 요청이 있습니다."
 ],
 [
  "분말 사일로 청소",
  "코팅제 원료 저장실",
  "품종을 바꾸기 전 원료 저장설비를 점검해 주세요."
 ],
 [
  "목재 연마실 난방",
  "수출 포장 목공실",
  "포장재 가공실에서 난방 장비를 점검해 달라고 합니다."
 ],
 [
  "CO₂ 용접기 이전",
  "선각 제관 공장",
  "제관 작업장에서 용접기 이전 준비가 진행 중입니다."
 ],
 [
  "진공교반기 세척",
  "팥앙금 조림실",
  "조림을 마친 교반기를 세척하는 현장을 점검해 주세요."
 ],
 [
  "활성탄탑 청소 준비",
  "도장동 배기처리실",
  "배기 설비 청소를 앞두고 정비 구역 확인이 필요합니다."
 ],
 [
  "선박 CO₂ 소화설비",
  "의장 안벽 · 석탄 운반선",
  "접안한 석탄 운반선에서 소화설비 호스 교체 작업을 준비하고 있습니다."
 ]
]
const floors=places.map(([code,title,route,choices])=>({code,title,route,choices}))
assert.deepEqual(places.flatMap(p=>p[3]).sort((a,b)=>a-b),Array.from({length:24},(_,i)=>i+1))
const confirm=Object.fromEntries([...readP('src/scenarioHints.js').matchAll(/(s\d\d):'([^']+)'/g)].map(r=>[r[1],r[2]]))
const actionData=[]
const reason=(topic,sid)=>{
 const group=reasons[topic]
 const r=group?.[sid]||group?.default
 assert(r?.options?.length===3&&[0,1,2].includes(r.correct),JSON.stringify([sid,topic,group]).slice(0,300))
 return {options:r.options,index:r.correct}
}
function dialogue(sid){
 const before=[]
 const helpers={
  s08:['isolate','담당자에게 공급 격리·잔압 처리 요청'],
  s09:['isolate','전기 담당자에게 격리·재투입 방지·검전 요청'],
  s17:['lower','인양물 내림과 안정화 요청']
 }
 if(helpers[sid])before.push({code:helpers[sid][0],label:helpers[sid][1],afterPower:sid==='s08',reason:reason(helpers[sid][0],sid)})
 return before
}
let checked=0
const cases=notices.map(([name,area,brief],i)=>{
 const id='s'+String(i+1).padStart(2,'0'),sc=read('scenarios/'+id),meta=verified.find(x=>x.scenario===id)
 const h=sc.hazard
 const source=types.find(x=>x.scenarios.includes(id))
 assert(source&&meta&&source.cases.some(x=>x.id===meta.id&&x.scenario===id))
 assert.equal(source.id,meta.type)
 assert.equal(id,sc.id);assert.equal(i+1,sc.order)
 const facility=floors.findIndex(p=>p.choices.includes(i+1))
 assert(facility>=0)
 const fixes=h.fix.filter(f=>f.action!=='instruct_worker').map(f=>{
  const encode=t=>({action:t.action,label:actionLabel(h,t.action,h.state),node:t.node,to:t.to,also:t.also??{}})
  return {...encode(f),other:(f.alt??[]).map(encode),reason:reason(f.node,id)}
 })
 assert(fixes.length>0)
 const choices=actionsFor(h).map(a=>({action:a.id,label:a.label}))
 const dialogue=hints[id].clues.filter(e=>e.kind==='dialogue').map(e=>e.sourceText||e.text)
 const records=INSPECTION_FINDINGS[id]
 assert(!!hints[id].outcome&&!!records.length&&!!confirm[id],id)
 const item={
  id,number:i+1,name,originalTitle:sc.title,area,brief,facility,category:source.label.replace(' 사고',''),typeId:source.id,reference:meta.id,caseTitle:meta.title,
  sif:!!h.sif,ordered:!!h.ordered,initial:h.state,neutral:h.neutral??[],workerFix:h.fix.some(f=>f.action==='instruct_worker'),
  choices,fixes,helper:dialogueFor(id),verify:confirm[id],statement:dialogue.join(' '),records,
  intro:hints[id].intro,outcome:hints[id].outcome,clues:hints[id].clues.map(q=>({id:q.id,kind:q.kind,title:q.title,text:q.text})),
  explanation:sc.explain.fix,report:reports[id],steps:sc.workSequence,
  sourceHash:createHash('sha256').update(readP('shared/scenarios/'+id+'.json')).digest('hex')
 }
 // Exhaust every reachable action state against the original scorer, including unordered fixes and alternatives.
 const visit=(nodes,mask)=>{
  const done=fixes.every((f,j)=>(mask&(1<<j))!==0)
  assert.equal(done,isFixed(h,nodes))
  for(const {id:action} of ACTIONS){
   const r=judge({kind:'hazard'},action,h,nodes)
   const available=fixes.map((f,i)=>i).filter(j=>!(mask&(1<<j)))
   const step=available.find(j=>[fixes[j],...fixes[j].other].some(t=>t.action===action))
   const verdict=done?'already':action==='not_hazard'?'dismissed':item.neutral.includes(action)?'neutral':
    step==null?'wrong':item.ordered&&available[0]!==step?'order':'ok'
   assert.equal(r.result,verdict,id+' '+mask+' '+action)
   checked++
   if(verdict==='ok'){
    assert(choices.some(x=>x.action===action),id+' '+action)
    visit(applyFix(nodes,r.fix),mask|(1<<step))
   }
  }
 }
 const stop=judge({kind:'hazard'},'instruct_worker',h,h.state)
 const start=stop.fix?applyFix(h.state,stop.fix):h.state
 visit(start,0)
 actionData.push({id,facility,category:item.category,ordered:item.ordered,actions:fixes.map(f=>f.action)})
 return item
})
function dialogueFor(id){return dialogue(id)}
for(const f of floors)assert.equal(new Set(f.choices.map(n=>cases[n-1].category)).size,4)
let sheets=[[]]
for(const f of floors){
 sheets=sheets.flatMap(p=>f.choices.map(n=>[...p,n])).filter(p=>new Set(p.map(n=>cases[n-1].typeId)).size===p.length)
}
const cycles=[]
function place(used,rounds){
 if(rounds.length===4){cycles.push(rounds);return}
 const fixed=floors[0].choices[rounds.length]
 for(const row of sheets){
  if(row[0]!==fixed||row.some(q=>used.includes(q)))continue
  place([...used,...row],[...rounds,row])
 }
}
place([],[])
assert.equal(new Set(sheets.flat()).size,24)
for(const pack of cycles){
 assert.equal(new Set(pack.flat()).size,24)
 for(const p of pack){
  assert.equal(new Set(p.map(n=>cases[n-1].facility)).size,6)
  assert.equal(new Set(p.map(n=>cases[n-1].typeId)).size,6)
 }
}
assert.equal(new Set(cycles.flat().map(p=>p.join(','))).size,sheets.length)
const mustPass=Math.ceil(PASS_SCORE/100*POINTS_PER_SCENARIO*6)
assert.equal(mustPass,42)
for(let n=0;n<16;n++)assert.equal(scenarioScore(n,true),Math.max(0,10-n))
const dest=path.join(root,'Content','FieldData')
fs.mkdirSync(dest,{recursive:true})
const record={version:1,points:POINTS_PER_SCENARIO,pass:mustPass,stop:reason('stop','s01'),verify:reason('verify','s01'),
 floors,cases,sheets,cycles:cycles.map(pack=>pack.flat())}
fs.writeFileSync(path.join(dest,'Cases.json'),JSON.stringify(record,null,1)+'\n')
fs.writeFileSync(path.join(root,'Review','CaseMatrix.json'),JSON.stringify({
 sites:floors,actions:actionData,checks:checked,types:types.map(x=>x.label),papers:sheets.length,cycles:cycles.length,
 quizCount:6,score:mustPass,example:cycles[0],stepCount:cases.reduce((s,x)=>s+x.fixes.length+Number(x.workerFix),0)
},null,1))
console.log('24 sources,',sheets.length,'exams,',cycles.length,'four-round cycles,',checked,'original action results cross-checked')
