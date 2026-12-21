<script setup>
import {computed,onBeforeUnmount,onMounted,ref} from 'vue'
import {api} from './api'

const props=defineProps({examId:String,round:Number,step:Number})
const result=ref(null)
const loading=ref(false)
const active=ref('')
const expanded=ref({})
const controller=new AbortController()
const messages={
  offline:'오프라인 모드입니다. 아래 교재 참고 자료를 확인하세요.',
  missing:'이 자료의 API 인증 정보가 설정되지 않았습니다.',
  unavailable:'지금은 기관 자료를 불러올 수 없습니다.',
  empty:'일치하는 자료를 찾지 못했습니다.'
}
const clock=new Intl.DateTimeFormat('ko-KR',{
  timeZone:'Asia/Seoul',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23'
})
const groups=computed(()=>{
  const data=result.value
  if(!data)return []
  const list=[]
  if(data.laws.length)list.push({id:'law',title:'법령 원문',source:'법제처 국가법령정보센터',rows:data.laws})
  list.push({id:'accident',title:'실제 사고',source:'안전보건공단 국내재해사례',rows:[data.accident]})
  list.push({id:'sif',title:'유사 사고·대책',source:'안전보건공단 중대재해(SIF) 자료',rows:[data.sif]})
  return list
})
const current=computed(()=>groups.value.find(g=>g.id===active.value))
const allOffline=computed(()=>groups.value.every(g=>g.rows.every(r=>r.state==='offline'||r.state==='missing')))
async function load(){
  loading.value=true
  try{
    result.value=await api('exam/'+props.examId+'/evidence',{round:props.round,step:props.step},controller.signal)
    if(!current.value)active.value=(groups.value.find(g=>g.rows.some(r=>r.data))||groups.value[0]).id
  }catch(error){
    if(error.name!=='AbortError')result.value=null
  }finally{
    loading.value=false
  }
}
onMounted(load)
onBeforeUnmount(()=>controller.abort())
</script>

<template>
  <section class="evidence" aria-label="공공기관 조회 자료" :aria-busy="loading">
    <div v-if="loading&&!result" class="message" role="status">공공기관 자료를 조회하고 있습니다…</div>
    <div v-else-if="!result" class="message" role="status">
      자료를 불러오지 못했습니다. 아래 교재 참고 자료를 확인하세요.
      <button type="button" @click="load">다시 조회</button>
    </div>
    <div v-else-if="allOffline" class="message" role="status">{{messages[result.accident.state]}}</div>
    <template v-else>
      <div class="sources" role="group" aria-label="자료 선택">
        <button v-for="group in groups" :key="group.id" type="button"
                :aria-pressed="active===group.id" @click="active=group.id">{{group.title}}</button>
      </div>
      <div v-if="current" class="records" aria-live="polite">
        <div class="provider">
          <b>{{current.source}}</b>
          <button v-if="current.rows.some(r=>r.state==='unavailable')" type="button" :disabled="loading"
                  @click="load">{{loading?'조회 중…':'다시 조회'}}</button>
        </div>
        <article v-for="r in current.rows" :key="r.article||current.id">
          <header>
            <strong v-if="current.id==='law'">{{r.name}} {{r.article}}</strong>
            <strong v-else-if="current.id==='accident'">{{r.data?.title||'교육 사례의 사고 개요'}}</strong>
            <strong v-else>유사 사고와 예방대책</strong>
            <time v-if="r.data" :datetime="r.checkedAt">
              {{r.state==='cached'?'저장된 응답':'직접 조회'}} · {{clock.format(new Date(r.checkedAt))}}
            </time>
          </header>
          <p v-if="!r.data" class="notice">{{messages[r.state]}}</p>
          <template v-else-if="current.id==='law'">
            <small v-if="r.data.effective">법령 시행일 {{r.data.effective}}</small>
            <div class="law-text">
              <p v-for="(line,i) in r.data.lines.length>6&&!expanded[r.article]?r.data.lines.slice(0,2):r.data.lines" :key="i">{{line}}</p>
              <button v-if="r.data.lines.length>6" type="button" :aria-expanded="!!expanded[r.article]"
                      @click="expanded[r.article]=!expanded[r.article]">
                {{r.article}} {{expanded[r.article]?'접기':'전체 보기'}}
              </button>
            </div>
          </template>
          <template v-else-if="current.id==='accident'">
            <small>공단 자료 번호 {{r.data.board}}</small>
            <p>{{r.data.overview}}</p>
          </template>
          <template v-else>
            <small>‘{{r.data.term}}’ 관련 사고를 검색한 참고 자료입니다.</small>
            <p>{{r.data.overview}}</p>
            <template v-if="r.data.factor"><b>위험 요인</b><p>{{r.data.factor}}</p></template>
            <b>예방대책</b><p>{{r.data.prevention}}</p>
          </template>
        </article>
      </div>
    </template>
  </section>
</template>

<style scoped>
.evidence{margin:2px 12px 16px 28px;background:#f6f9f6;border:1px solid #d7e4db;border-radius:9px;color:#233b31;overflow-wrap:anywhere}
.sources,.provider,header,.message{display:flex;align-items:center;gap:6px 14px;flex-wrap:wrap}
.sources{padding:0 16px;gap:20px;background:#edf4ef;border-radius:9px 9px 0 0;border-bottom:1px solid #d7e4db}
button{font:inherit;font-weight:600;background:none;border:0;color:#205f46;padding:4px 0}
.sources button{color:#51665c;font-size:13px;padding:11px 2px 9px;border-bottom:3px solid transparent}
.sources button[aria-pressed=true]{color:#12553a;border-color:#1e744c}
button:hover{color:#0b432b;text-decoration:underline;text-underline-offset:4px}
.records,.message{padding:14px 18px 16px}
.provider,header,.message{justify-content:space-between}
.provider{font-size:12px;color:#256047;margin-bottom:6px}
.provider button,.message button{text-decoration:underline;text-underline-offset:3px}
article+article{border-top:1px solid #d7e4db;margin-top:14px;padding-top:13px}
header{font-size:15px;line-height:1.55;color:#162e22}
small,time,.message{color:#50645a;font-size:12px}
time{white-space:nowrap}
small{display:block;margin-top:2px}
p{margin:5px 0 0;line-height:1.72;white-space:pre-line;max-width:64em;word-break:keep-all}
article>b{display:block;margin-top:12px;font-size:13px;color:#206043}
.law-text{margin-top:5px}
.law-text button{margin-top:5px;font-size:13px;text-decoration:underline;text-underline-offset:3px}
.law-text p:first-child{margin-top:0}
.notice{color:#755129}
@media(max-width:600px){
  .evidence{margin-inline:0}
  .sources{gap:0;justify-content:space-around;padding-inline:2px}
  .sources button{font-size:12px;padding-inline:1px}
  .records,.message{padding:12px}
  header{align-items:start;flex-direction:column;gap:2px}
}
</style>
