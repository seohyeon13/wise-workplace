<script setup>
import {computed,ref} from 'vue'
import {still,dateText,aiDestination} from './api'
import Proof from './Proof.vue'
import Icon from './Icon.vue'
const props=defineProps({exam:Object,session:Object})
const emit=defineEmits(['home','open','draft','retry'])
const trainee=props.session.user?.role==='trainee'
const inCourse=!!props.exam.courseId
const currentCourse=props.session.training?.current
const coursePaper=inCourse&&!props.exam.practice
function low(c){
  return (!props.exam.practice||inCourse)&&(props.exam.legacy?c.sif&&c.points===0:c.points<props.exam.minimum)
}
const failed=props.exam.cases.filter(low)
const first=props.exam.cases.findIndex(failed.length?low:c=>c.points<10)
const retry=!props.exam.practice&&!props.exam.passed
const nextLabel=trainee?(currentCourse?'교육 이어하기':coursePaper?(retry?'재교육 안내':null):'교육 안내 보기')
  :retry?'재시험 시작':props.exam.practice?'다른 사례 체험':'새 시험 시작'
function nextExam(){
  if(!trainee&&props.exam.practice)emit('home','admin')
  else if(trainee){if(currentCourse)emit('open',null);else emit('home','start')}
  else if(retry)emit('retry')
  else emit('open',null)
}
const pick=ref(Math.max(0,first))
const entry=computed(()=>props.exam.cases[pick.value])
const canPractise=computed(()=>!coursePaper&&(!trainee||props.session.training?.types?.includes(entry.value.typeId)))
const mistakes=computed(()=>entry.value.actions.filter(x=>x.kind==='mistake'))
const sum=k=>props.exam.cases.reduce((n,c)=>n+c[k],0)
const feedback=computed(()=>{
  const c=entry.value
  const parts=[['wrong','행동 오류'],['missed','순서 오류'],['reasons','이유 오답'],['hints','포드 힌트']]
    .filter(([k])=>c[k]).map(([k,label])=>label+' '+c[k]+'회')
  if(low(c))parts.unshift('과락 · '+c.points+'점')
  return parts.join(' · ')||'기록된 오류와 힌트 사용이 없습니다.'
})
const day=computed(()=>new Date(props.exam.updated).toLocaleDateString('ko-KR',{year:'numeric',month:'2-digit',day:'2-digit'}))
</script>
<template>
  <main class="game-ui results">
    <div class="result-desk">
      <section class="result-paper" :class="{single:exam.practice}" aria-label="점검 결과표">
        <header class="results-title">
          <div>
            <h1>{{coursePaper?'교육 평가 결과':inCourse?'교육 현장 결과':exam.practice?'연습 결과':'현장 안전점검 결과'}}</h1>
            <time :title="dateText(exam.updated)">{{day}}</time>
          </div>
          <b class="score-line" :aria-label="exam.count*10+'점 만점에 '+exam.total+'점'">{{exam.total}}<small>점</small></b>
          <strong class="result-stamp" :class="{retry}">{{coursePaper?(retry?'재교육':'이수'):inCourse?'교육':exam.practice?'연습':exam.passed?'이수':'재시험'}}</strong>
        </header>
        <div class="case-tabs" aria-label="복습할 현장">
          <div class="case-label"><span>점검 현장</span><span>사업장</span><span>점수</span></div>
          <button v-for="(c,i) in exam.cases" :key="i" @click="pick=i" :aria-pressed="i===pick" aria-controls="case-preview">
            <span>{{c.name}}</span>
            <span>{{session.catalogue.plants[c.facility].title}}</span>
            <span class="case-score" :class="{improve:low(c)}">{{c.points}}<small v-if="low(c)">과락</small></span>
          </button>
        </div>
        <p class="pass-line" v-if="inCourse">교육 결과에 반영된 점수입니다. 5건 모두 각각 {{exam.minimum}}점 이상이어야 이수합니다.</p>
        <p class="pass-line" v-else-if="exam.practice">연습 점수는 {{trainee?'교육 결과':'종합 점검'}}에 반영되지 않습니다.</p>
        <p class="pass-line" v-else-if="exam.legacy">이전 평가 기준 · 60점 중 40점 이상, 중대 위험 현장별 1점 이상</p>
        <p class="pass-line" v-else>5건 모두 각각 {{exam.minimum}}점 이상이어야 이수합니다.</p>
        <p class="risk-zero" v-if="retry">{{failed.length?failed.length+'건 과락 · ':''}}5건을 새로 배정받아 {{coursePaper?'재교육':'재시험'}}을 진행하세요.</p>
        <nav class="result-nav">
          <button @click="emit('home','')"><Icon name="home" size="16"/> 시작 화면</button>
          <button v-if="!coursePaper" @click="emit('home','history')"><Icon name="tag" size="15"/> 내 점검 기록</button>
          <button v-if="nextLabel" @click="nextExam">{{nextLabel}} <Icon name="arrow" size="16"/></button>
        </nav>
      </section>
      <section class="result-side">
        <div id="case-preview" aria-live="polite" aria-atomic="true">
          <img :src="still(entry.number)" alt="">
          <h2>{{entry.name}}</h2>
          <p :class="{improve:entry.points<10}">{{feedback}}</p>
          <p class="trail-preview">{{entry.trail.map(t=>t.label).join(' → ')||entry.caseTitle}}</p>
        </div>
        <a class="detail-jump" href="#result-detail" @click.prevent="$refs.review.focus();$refs.review.scrollIntoView({block:'start'})">조치와 근거 자세히 보기 <Icon name="down" size="16"/></a>
        <div class="issue-row">
          <p v-if="!exam.practice&&exam.reportId">발급본을 보거나 PDF로 저장할 수 있습니다.</p>
          <p v-else-if="!exam.practice&&session.ai">보고서를 작성하면 점검 기록을 {{aiDestination(session.aiProvider)}} 전송합니다.</p>
          <div>
            <button v-if="canPractise" @click="emit('open',entry.number)">다시 연습</button>
            <button v-if="!exam.practice" class="primary" @click="emit('draft')">{{exam.reportId?'보고서 열기':'보고서 작성'}}</button>
            <button v-else class="primary" @click="nextExam">{{nextLabel}}</button>
          </div>
        </div>
      </section>
    </div>
    <section class="result-details" ref="review" id="result-detail" tabindex="-1" :aria-label="entry.name+' 조치 복습'">
      <div class="result-tally" aria-label="전체 오류와 힌트 사용 횟수">
        <span v-for="[k,label] in [['wrong','행동 오류'],['missed','순서 오류'],['reasons','이유 오답'],['hints','포드 힌트']]" :key="k">
          {{label}}<b :class="{improve:sum(k)}">{{sum(k)}}<small>회</small></b>
        </span>
      </div>
      <article class="case-review flow" :key="pick">
        <div class="wide-row"><span class="eyebrow">{{entry.category}}　{{entry.sif?'중대 위험':''}}</span>
           <a :href="entry.caseURL" v-if="entry.caseURL" target="_blank" rel="noopener noreferrer" class="small">관련 사례 <Icon name="link" size="14"/></a>
        </div>
        <h2>{{entry.name}}</h2>
        <p class="muted">{{entry.caseTitle}}</p>
        <div class="note warn" v-if="mistakes.length">
          <b>다시 확인할 행동</b>
          <p v-for="(e,n) in mistakes" :key="n">{{e.result==='order'?'선행조건':e.result==='reason'?'이유 오답':'위험 판단'}} · {{e.label}}
          <small v-if="e.detail">{{e.detail}}</small></p>
        </div>
        <p class="note" v-else>기록된 행동·순서·이유 오류가 없습니다.</p>
        <h3>내가 수행한 조치와 근거</h3>
        <Proof :key="exam.id" :items="entry.trail" :exam-id="exam.id" :round="pick"/>
        <details v-if="entry.advice.length" class="pod-review">
          <summary>포드 대화 {{entry.advice.length}}건</summary>
          <div v-for="(m,i) in entry.advice" :key="i"><b>{{m.question}}</b><p>{{m.answer}}</p><small class="muted">{{m.basis}}</small></div>
        </details>
        <details class="pod-review">
          <summary>전체 행동 기록</summary>
          <p v-for="(v,i) in entry.actions" :key="i">{{i+1}}. {{v.label}} <small class="muted">{{v.detail}}</small></p>
        </details>
        <button v-if="canPractise" class="btn" @click="emit('open',entry.number)"><Icon name="rewind" size="17"/>이 사례 다시 연습</button>
      </article>
    </section>
    <div class="result-footer wide-row"><p class="muted small">{{session.catalogue.note}}</p>
      <button v-if="nextLabel" class="btn" @click="nextExam">{{nextLabel}} <Icon name="arrow" size="17"/></button></div>
  </main>
</template>
<style>
.game-ui.results{--line:#d6dbd7;--muted:#525c60;--ink:#1d2025;--fail:#ae291e;min-height:100vh;background:#e0e2df;color:var(--ink);padding:clamp(18px,4.5vh,52px) max(4.7vw,calc((100% - 1400px)/2)) 48px;isolation:isolate;font-variant-numeric:tabular-nums;color-scheme:light}
.result-desk{display:grid;grid-template-columns:minmax(0,1.6fr) minmax(0,1fr);gap:3.35vw;min-height:min(91vh,870px);align-items:stretch}
.result-paper{display:flex;flex-direction:column;background:#fdfdfb;padding:clamp(24px,4.7vh,48px) 6.4% 22px;box-shadow:0 14px 46px #171d223d,0 2px 4px #171d2220}
.results-title{display:flex;align-items:center;gap:1.45vw;padding:0 0 clamp(12px,1.8vh,22px);border-bottom:3px double;line-height:1.28}
.results-title>div{flex:1}
.results-title h1{font-size:clamp(22px,2.93vw,45px);letter-spacing:-.06em;line-height:1.3}
.results-title time{display:block;font-size:clamp(13px,1.26vw,19px);color:var(--muted);margin-top:6px}
.score-line{font:700 clamp(41px,5.4vw,85px)/1 var(--game-font);white-space:nowrap;letter-spacing:-.04em}
.score-line small{font-size:.38em}
.result-stamp{display:grid;place-items:center;width:clamp(62px,8vw,122px);aspect-ratio:1;border-radius:50%;border:clamp(3px,.38vw,6px) solid;color:var(--fail);transform:rotate(-9deg);font:800 clamp(21px,2.7vw,43px)/1 var(--game-font);letter-spacing:-.08em}
.result-stamp.retry{font-size:clamp(16px,2.1vw,34px)}
.case-tabs{margin:clamp(15px,2.65vh,24px) 0 0;border-left:1px solid #595d60;border-top:1px solid #595d60}
.case-tabs>*{display:grid;grid-template-columns:minmax(0,44fr) minmax(0,42fr) minmax(0,14fr);width:100%;background:transparent;border:0;text-align:left;padding:0;font-size:clamp(14px,1.39vw,21px);line-height:1.35}
.case-tabs span{display:flex;align-items:center;padding:7px clamp(8px,.95vw,14px);border-right:1px solid #595d60;border-bottom:1px solid #595d60;min-height:clamp(40px,min(7.3vh,4.6vw),71px)}
.case-tabs .case-score{flex-direction:column}.case-score small{font-size:.72em}
.case-tabs span:last-child{justify-content:center;padding-inline:2px}
.case-tabs .case-label{background:#eff0ed;font:600 clamp(15px,1.56vw,24px)/1.4 var(--game-font)}
.case-label span{min-height:clamp(37px,min(6.6vh,4.2vw),62px)}
.results .case-tabs button{font-weight:400;letter-spacing:-.05em}
.case-tabs button[aria-pressed=true]{background:#f5edc7}
.case-tabs button[aria-pressed=true] span:first-child,.case-score.improve{font-weight:700}
.case-tabs button:hover{background:#fbf4d7}
.results :focus-visible{outline-color:#156548}
.results .pass-line,.results .risk-zero{color:var(--muted);margin-top:clamp(12px,2.1vh,21px);font-size:clamp(13px,1.19vw,18px)}
.results .improve,.results .risk-zero{color:var(--fail)}
.results .risk-zero{margin-top:6px;font-weight:600}
.result-nav{margin-top:auto;padding-top:18px;display:flex;flex-wrap:wrap;align-items:center;gap:6px 19px}
.result-nav button{font-size:clamp(12px,1vw,15px);display:flex;align-items:center;gap:6px;color:var(--muted);padding:5px 0;background:transparent;border:0}
.result-nav button:last-child:not(:first-child){margin-left:auto}
.result-nav button:hover,.results .detail-jump:hover{text-decoration:underline;text-underline-offset:.2em;color:#132521}
.result-side{display:flex;flex-direction:column;align-items:stretch;gap:12px;font-size:clamp(14px,1.38vw,21px)}
.result-side img{display:block;width:100%;aspect-ratio:1.96;object-fit:cover;border:clamp(5px,.63vw,10px) solid #fff;box-shadow:0 4px 9px #0003}
.result-side h2{font-size:clamp(22px,2.15vw,33px);margin:1.42vw 0 .5vw}
.result-side .trail-preview{font-size:.94em;color:var(--muted);margin-top:.8vw}
.results .detail-jump{display:flex;align-items:center;gap:6px;color:#374341;font-size:.83em;font-weight:600;align-self:flex-start;min-height:32px;text-decoration:none}
.issue-row{margin-top:auto}
.issue-row p{font-size:clamp(12px,1.02vw,16px);margin-bottom:10px;color:#47544f}
.issue-row>div{display:grid;grid-template-columns:1fr 1.35fr;gap:1vw}
.issue-row button:only-child{grid-column:1/-1}
.results .issue-row button{background:white;color:var(--ink);border:1px solid var(--ink);font:700 clamp(16px,1.65vw,25px)/1.35 var(--game-font);min-height:clamp(48px,4.45vw,72px);padding:.45em}
.results .issue-row button.primary{background:var(--ink);color:white}
.results .issue-row button:hover{background:#f5edc7;color:var(--ink)}
.result-details{margin-top:clamp(42px,6vh,78px);scroll-margin-top:20px}
.result-tally{background:white;display:grid;grid-template-columns:repeat(4,1fr);padding:21px 0;border-bottom:1px solid var(--line)}
.result-tally span{padding:0 clamp(18px,3.4vw,52px);display:flex;align-items:center;justify-content:space-between;gap:6px;font-size:14px;font-weight:600;color:#505e5a;line-height:1.2}
.result-tally span+span{border-left:1px solid var(--line)}
.result-tally b{font-size:23px}.result-tally small{font-size:13px;margin-left:5px;font-weight:500}
.results h3{font-size:16px}
.case-review{background:#fff;border:1px solid #dbe3db;padding:clamp(19px,2.5vw,38px);gap:14px}
.case-review .eyebrow{color:#277252;letter-spacing:.025em}
.case-review h2{font-size:clamp(21px,2vw,28px)}
.case-review h2+p{margin-top:-9px;font-size:14px}
.case-review .note{background:#f0f6ee;border:0;color:#235c40;margin:5px 0 7px;padding:16px 18px}
.case-review .note.warn{background:#fff3e5;color:#864524}
.case-review .note p{margin-top:5px}.case-review .note small{display:block;font-size:13px;margin-top:2px}
.results .proof-list{margin-top:-8px}
.results .proof-list details>p,.results .proof-list details>div,.pod-review summary{color:#415c4c}
.results .proof-list summary svg:first-child,.results a,.results .proof-list details a{color:#1d694d}
.results a:hover{color:#103c2c}
.results :is(.case-review,.result-footer) .btn{color:#1c4736;border-color:#a9c0af;justify-self:start}
.results :is(.case-review,.result-footer) .btn:hover{background:#e2ecdf;border-color:#65957c}
.results :is(.case-tabs,.case-review,.result-footer) :focus-visible{outline-color:#126b47}
.pod-review{font-size:14px}.pod-review summary{cursor:pointer;font-weight:600}
.pod-review>div,.pod-review>p{margin-top:9px;padding-left:15px;border-left:2px solid #cadbcf}
.result-footer{margin:26px 0}.result-footer .btn{white-space:nowrap}
@media(max-width:940px){
 .game-ui.results{padding:24px 2.8vw 42px}
 .result-paper{padding:24px 4% 16px}
 .result-nav{gap:8px 12px}
 .result-tally span{padding:0 18px}
 .result-desk{min-height:auto;gap:2.8vw}
}
@media(max-width:760px){
 .game-ui.results{padding:14px 14px 36px;font-size:14px}
 .result-desk{grid-template-columns:minmax(0,1fr);gap:24px}
 .results-title{gap:3vw}.results-title h1{font-size:clamp(18px,4.7vw,30px)}
 .score-line{font-size:clamp(30px,9vw,52px)}
 .result-stamp{width:clamp(44px,13vw,73px);font-size:clamp(16px,4.3vw,26px)}
 .result-stamp.retry{font-size:clamp(12px,3.4vw,19px)}
 .result-side h2{margin:14px 0 5px}
 .result-nav button:last-child:not(:first-child){margin-left:0}
 .case-tabs>*{font-size:clamp(12px,3.35vw,16px)}
 .case-tabs .case-label{font-size:14px}.case-tabs span{padding:7px 6px}
 .issue-row>div{gap:10px}
 .result-tally{padding:4px 0;grid-template-columns:1fr 1fr}
 .result-tally span{font-size:13px;padding:12px 15px}.result-tally b{font-size:19px}
 .result-tally span:nth-child(3){border-left:0}
 .result-footer{align-items:flex-start;flex-direction:column}
}
@media(max-width:400px){.case-review .wide-row a{white-space:nowrap}.result-nav{gap:2px 9px}.result-nav svg{display:none}}
</style>
