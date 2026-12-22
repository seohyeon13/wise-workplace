<script setup>
import {ref,computed,reactive,onMounted,onBeforeUnmount,watch,nextTick} from 'vue'
import {api,aiDestination,readPref,setPref} from './api'
import './report.css'
import Icon from './Icon.vue'
const props=defineProps({record:Object,aiProvider:String})
const emit=defineEmits(['leave','change','home'])
const pages=['점검 개요 · 조치 기록','집중 검토 사례','작성자 의견','검토 의견']
const fields=[['feeling','느낀 점'],['reason','조치가 필요했던 이유'],['future','향후 조치']]
const storage='report.'+props.record.id+'.'+props.record.version
const data=reactive({author:'',feeling:'',reason:'',future:'',...props.record.answers,...(readPref(storage,null)||{})})
const editing=ref(!props.record.final||!!readPref(storage,null)),busy=ref(false),error=ref(''),page=ref(0),scale=ref(1),turn=ref('next')
const issued=ref(props.record.final)
const draft=computed(()=>props.record.draft)
const doc=computed(()=>editing.value?draft.value:issued.value)
const author=computed(()=>editing.value?data.author:doc.value.author)
const today=()=>new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Seoul'})
const date=computed(()=>((editing.value?today():doc.value.writtenAt)||today()).replaceAll('-', '. ')+'.')
const source=(t,provider)=>t==='ai'?(provider?provider+' · ':'')+'AI 검토':t==='fallback'?'현장 자료 검토 · AI 연결 실패':'현장 자료 검토'
const timeLabel=s=>'제'+s.version+'판 · '+new Date(s.issued).toLocaleString('ko-KR',{dateStyle:'short',timeStyle:'short'})
const reviewBy=computed(()=>editing.value?source(doc.value.source,doc.value.provider):source(doc.value.reviewSource,doc.value.reviewProvider))
watch(data,()=>{if(editing.value)setPref(storage,data)})
function fit(){
  const w=window.innerWidth
  // Reserve room for the folder and tabs. Keep the A4 sheet readable on short screens.
  const room=w>=1000?w*.55:w-(w<=700?32:120)
  scale.value=Math.min(1,Math.max(.30,room/794))
}
function go(n){
  if(n<0||n>3||page.value===n)return
  turn.value=page.value<n?'next':'prev'
  page.value=n
  window.scrollTo({top:0,behavior:'auto'})
}
function key(e){
  if(e.target?.closest?.('input,textarea,select'))return
  if(e.key==='ArrowRight'||e.key==='PageDown'){go(page.value+1);e.preventDefault()}
  if(e.key==='ArrowLeft'||e.key==='PageUp'){go(page.value-1);e.preventDefault()}
}
async function generate(forPrint=false){
  if(busy.value)return
  error.value=''
  if(fields.some(([k])=>data[k].split('\n').length>7)){
    go(2);error.value='각 의견은 일곱 줄 이내로 정리해 주세요.';return
  }
  busy.value=true
  try{
    const r=await api('report/'+props.record.id+'/publish',{...data,version:props.record.version})
    emit('change',r)
    setPref(storage,null)
    issued.value=r.final
    editing.value=false
    if(!forPrint)go(3)
    return true
  }catch(e){error.value=e.message}finally{busy.value=false}
}
async function choose(e){
  busy.value=true
  try{
    const r=await api('report/'+props.record.id+'/edition/'+e.target.value)
    issued.value=r.final
  }catch(e){error.value=e.message}finally{busy.value=false}
}
function updateField(key,value){
  if(!editing.value){
    Object.assign(data,issued.value.answers,{author:issued.value.author})
    editing.value=true
  }
  data[key]=value
}
async function printDoc(){
  if(busy.value)return
  if(editing.value&&!await generate(true))return
  await nextTick()
  await document.fonts.ready
  window.print()
}
onMounted(()=>{fit();window.addEventListener('resize',fit);window.addEventListener('keydown',key)})
onBeforeUnmount(()=>{window.removeEventListener('resize',fit);window.removeEventListener('keydown',key)})
</script>
<template>
  <div class="report-page" :style="{'--report-width':794*scale+'px'}">
    <button class="report-btn report-back no-print" :disabled="busy" @click="emit('leave')"><Icon name="back" size="17"/>점검 결과</button>
    <div class="report-rail no-print">
    <nav class="report-toolbar no-print" aria-label="보고서 도구">
      <div><b>결과 보고서</b><small>{{reviewBy}}</small></div>
      <template v-if="editing">
        <button v-if="record.final" class="report-btn" @click="editing=false" :disabled="busy">발급본 보기</button>
        <button class="report-btn primary" @click="generate()" :disabled="busy">{{busy?'검토 중…':'보고서 발급'}}</button>
      </template>
      <template v-else>
        <select v-if="record.editions.length>1" :value="issued.version" :disabled="busy" @change="choose" aria-label="발급 이력">
          <option v-for="v in record.editions" :value="v.version" :key="v.version">{{timeLabel(v)}}</option>
        </select>
      </template>
      <button class="report-btn report-print" @click="printDoc" :disabled="busy"><Icon name="print" size="23"/>인쇄 / PDF 저장</button>
    </nav>
    <p class="report-error no-print" v-if="error" role="alert">{{error}}</p>
    <aside class="report-index no-print" aria-label="보고서 안내">
      <div class="report-helper no-print">
        <div class="report-helper-heading">
          <strong>{{editing?'보고서 작성 안내':'보고서 발급 완료'}}</strong>
          <small v-if="!editing">제{{issued.version}}판</small>
        </div>
        <ol>
          <li><b>작성자 의견</b> 탭에 입력하기</li>
          <li><b>인쇄 / PDF 저장</b> 누르기</li>
        </ol>
        <p v-if="editing">1쪽에서 작성자 이름을 입력할 수 있어요. {{aiProvider?'의견은 '+aiDestination(aiProvider)+' 전송됩니다. 개인정보를 입력하지 마세요.':'점검 기록으로 검토 의견을 작성합니다.'}}</p>
      </div>
    </aside>
    </div>
    <div class="report-stage">
      <div class="report-clipboard-clamp no-print" aria-hidden="true"><i/></div>
      <nav class="folio-index no-print" aria-label="보고서 목차">
        <button v-for="(label,i) in ['점검 개요','집중 사례','작성자 의견','검토 의견']" :key="label"
                :aria-label="pages[i]" :title="pages[i]" :aria-current="page===i?'page':undefined" @click="go(i)">
          <small aria-hidden="true">0{{i+1}}</small>
          <b><span v-for="word in label.split(' ')" :key="word">{{word}}</span></b>
          <i v-if="i===2&&editing" :class="{done:fields.every(([k])=>data[k].trim())}" aria-hidden="true"/>
        </button>
      </nav>
      <div class="report-frame" :style="{width:794*scale+'px',height:1123*scale+'px'}">
        <div class="report-sheets" :style="{transform:'scale('+scale+')'}">
          <article v-for="(p,i) in pages" :key="i" class="report-sheet" :class="page===i?'current '+turn:''" :aria-hidden="page!==i">
            <template v-if="i===0">
              <header class="sheet-head">
                <h1>현장 안전점검 결과 보고서</h1>
                <table class="sheet-approval"><tbody>
                  <tr><th rowspan="2">결<br>재</th><th>작성</th><th>검토</th></tr>
                  <tr><td>{{author||' '}}</td><td>{{doc.review?(doc.reviewSource==='ai'?'AI 에이전트':'자료 검토'):' '}}</td></tr>
                </tbody></table>
              </header>
              <table class="sheet-info"><tbody>
                <tr><th>교육 과정</th><td>슬기로운 현장생활 · 현장 안전점검 이수 과정</td><th>작성일</th><td>{{date}}</td></tr>
                <tr><th>작성자</th><td>
                 <input class="sheet-input no-print" aria-label="작성자 이름" maxlength="20" placeholder="이름"
                        :value="author" @input="updateField('author',$event.target.value)" :readonly="busy">
                 <span class="report-print-copy">{{author||'－'}}</span>
                </td><th>점검 결과</th><td><b>{{doc.total}} / {{doc.max}}점</b> · {{doc.passed?'이수':'미이수'}}</td></tr>
              </tbody></table>
              <section>
                <h2>Ⅰ. 점검 개요</h2>
                <p>{{doc.overview}}</p>
                <p>점검한 사고 상황 {{doc.cases.length}}건　·　행동 및 판단 오류 {{doc.errors}}건　·　포드 힌트 {{doc.hints}}회</p>
                <p v-if="doc.minimum&&doc.cases.length===5">이수 기준　사례마다 {{doc.minimum}}점 이상 · 한 건이라도 미달하면 전체 재시험</p>
                <p v-else-if="doc.minimum">이전 이수 기준　총 {{doc.max}}점 중 {{doc.minimum}}점 이상, 중대 위험 사례별 1점 이상</p>
              </section>
              <section>
                <h2>Ⅱ. 현장별 조치 기록</h2>
                <table class="sheet-table">
                  <colgroup><col style="width:8%"><col style="width:19%"><col style="width:13%"><col style="width:8%"><col></colgroup>
                  <thead><tr><th>번호</th><th>점검 현장</th><th>재해 유형</th><th>점수</th><th>조치 내용</th></tr></thead>
                  <tbody><tr v-for="(c,n) in doc.cases" :key="c.scenario">
                    <td class="c">{{n+1}}</td><td>{{c.title}}<sup v-if="c.sif">※</sup></td>
                    <td class="c">{{c.type}}</td><td class="c">{{c.score}}<b v-if="doc.cases.length===5&&c.score<doc.minimum" class="report-fail">과락</b></td><td>{{c.summary}}</td>
                  </tr></tbody>
                </table>
                <p class="sheet-note">※ 사망사고로 이어질 수 있는 위험 현장</p>
              </section>
            </template>
            <section v-if="i===1">
              <h2>Ⅲ. 집중 검토 사례 <small>{{source(doc.source,doc.provider)}}</small></h2>
              <p class="sheet-lead">조치 순서, 잘못된 판단과 포드 도움 횟수를 토대로 복습할 사례를 골랐습니다. 오류가 적을 때는 중대 위험 사례를 우선했습니다.</p>
              <ol class="sheet-focus">
                <li v-for="f in doc.focus" :key="f.scenario">
                  <b>{{f.title}}</b><p>{{f.why}}</p><p class="sheet-sub">○ 위험 상황　{{f.hazard}}</p>
                  <p class="sheet-sub">○ 수행한 조치　{{f.correct}}</p>
                  <div v-if="f.review" class="sheet-review">
                    <b>{{f.review.kind==='reason'?'이유를 다시 고른 조치':'선행조건을 놓친 조치'}}　{{f.review.label}}</b>
                    <p>{{f.review.why}}</p>
                  </div>
                  <p v-if="f.links?.length" class="sheet-sub sheet-sources">○ 관련 근거　
                    <a v-for="link in f.links" :key="link.url" :href="link.url" :title="link.title" target="_blank" rel="noopener noreferrer">{{link.label}}</a>
                  </p>
                  <p v-else-if="f.law.length" class="sheet-sub">○ 관련 근거　{{f.law.join(', ')}}</p>
                </li>
              </ol>
            </section>
            <section v-if="i===2">
              <h2>Ⅳ. 작성자 의견</h2>
              <div v-for="([k,title],n) in fields" :key="k" class="sheet-opinion">
                <h3>{{n+1}}. {{title}}</h3>
                <textarea class="sheet-textarea no-print" maxlength="230" :aria-label="title"
                          :value="editing?data[k]:doc.answers[k]" @input="updateField(k,$event.target.value)"
                          :placeholder="draft.guide?.[k]" :readonly="busy"/>
                <p class="sheet-written report-print-copy">{{(editing?data[k]:doc.answers[k])||'(작성하지 않음)'}}</p>
              </div>
            </section>
            <template v-if="i===3">
              <section>
                <h2>Ⅴ. 검토 의견 <small>{{reviewBy}}</small></h2>
                <p v-if="doc.review" class="sheet-review">{{doc.review}}</p>
                <p v-else class="sheet-placeholder">보고서를 발급하면 에이전트가 점검 기록과 작성자 의견을 검토해 이곳에 의견을 씁니다.</p>
              </section>
              <footer class="sheet-foot">
                <p>위와 같이 현장 안전점검 결과를 보고합니다.</p>
                <p>{{date}}</p>
                <p>작성자 <span class="sheet-sign">{{author}}</span> (인)</p>
              </footer>
              <div class="sheet-seal" v-if="doc.review">{{record.id.toUpperCase()}} · 제{{doc.version}}판<br>이 문서는 교육용 모의 점검 기록입니다.</div>
            </template>
            <div class="sheet-folio">- {{i+1}} / 4 -</div>
          </article>
        </div>
      </div>
    </div>
    <div class="report-pager no-print">
      <button aria-label="이전 쪽" :disabled="page===0" @click="go(page-1)"><Icon name="back" size="17"/></button>
      <span>{{page+1}} / 4쪽 · ← → 키로 넘길 수 있어요</span>
      <button aria-label="다음 쪽" :disabled="page===3" @click="go(page+1)"><Icon name="arrow" size="17"/></button>
    </div>
  </div>
</template>
<style>
.report-page{color-scheme:light;overflow-wrap:anywhere}
.report-page select{background:#163226;color:white;border-radius:5px;padding:7px;border:1px solid #ffffff44;font-size:12px}
.sheet-approval td{max-width:21mm}
.sheet-table{table-layout:fixed}.sheet-table td{word-break:normal;overflow-wrap:anywhere}.sheet-table :is(th,td){padding:1.45mm 1.4mm}
.sheet-head h1{font-size:19.8pt;letter-spacing:.05em}
.sheet-seal{border-top:1px solid #b4b4aa;text-align:center;padding:2mm 0;font-size:8.5pt;color:#555;margin-top:32mm}
.report-print-copy{display:none}
@media print{.report-print-copy{display:block}}
</style>
