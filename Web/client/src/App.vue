<script setup>
import {ref,onMounted,onBeforeUnmount,defineAsyncComponent} from 'vue'
import TitleScreen from './TitleScreen.vue'
import Icon from './Icon.vue'
import './live.css'
import {api,readPref,readQuality,setPref,fullscreen,syncEscape} from './api'
const LiveGame=defineAsyncComponent(()=>import('./LiveGame.vue'))
const Result=defineAsyncComponent(()=>import('./Result.vue'))
const Report=defineAsyncComponent(()=>import('./Report.vue'))
const session=ref(null),game=ref(null),exam=ref(null),report=ref(null),panel=ref(''),pending=ref(''),error=ref('')
const sound=ref(readPref('sound',true))
const quality=ref(readQuality())
function chooseQuality(value){
  quality.value=value
  setPref('quality',value)
}
async function secure(line,task){
  if(pending.value)return
  error.value=''
  pending.value=line
  try {await task()}
  catch(e){
    error.value=e.message||'다시 시도해 주세요.'
    if([403,401].includes(e.status))session.value=await api('session').catch(()=>null)
  }finally{pending.value=''}
}
async function refresh(){
  if(session.value)Object.assign(session.value,await api('history'))
}
function setPage(path,replace=false){
  if(location.hash==='#/'+path)return
  window.history[replace?'replaceState':'pushState']({},'','#/'+path)
}
function home(place='',replace=true){
  game.value=null;exam.value=null;report.value=null
  panel.value=place
  setPage(place,replace)
  refresh().catch(e=>error.value=e.message)
}
function play(s,replace=false){
  if(!s.running||s.stopping||!s.url)throw new Error('현장을 정리하고 있습니다. 잠시 후 다시 열어 주세요.')
  session.value.native=s
  exam.value=report.value=null
  game.value=s
  setPage('play',replace)
}
const starting='교육 시작합니다.'
function launch(mode,n,assessment){
  secure(starting,async()=>{
    play(await api('native',{mode,case:n,assessment,quality:quality.value}))
  })
}
function saveTypes(types){
  secure('출제 유형을 저장합니다',async()=>{
    const saved=await api('exam-types',{types})
    session.value.types=saved.types
  })
}
function open(practice=null,field=false){
  if(practice==null)return launch('exam')
  launch(field?'field':'film',practice)
}
async function resume(id,replace=false){
  await secure('점검 기록을 불러옵니다',async()=>{
    const e=await api('exam/'+id)
    if(e.phase!=='finished')throw new Error('시작 화면에서 진행 중인 점검을 이어 주세요.')
    game.value=report.value=null;exam.value=e
    setPage('exam/'+id,replace)
  })
}
function goReport(r,replace=false){
  report.value=r
  setPage('report/'+r.id,replace)
}
function draft(){
  secure('보고서 에이전트가 점검 기록을 검토합니다',async()=>{
    const r=exam.value.reportId?await api('report/'+exam.value.reportId):await api('exam/'+exam.value.id+'/draft',{})
    exam.value.reportId=r.id
    goReport(r)
  })
}
function getReport(id,replace=false){
  secure('보고서를 불러옵니다',async()=>{goReport(await api('report/'+id),replace)})
}
function toggle(){sound.value=!sound.value;setPref('sound',sound.value)}
async function route(){
  const [view,id]=location.hash.slice(1).split('/').filter(Boolean)
  if(!session.value)return
  if(view==='play'){
    await refresh()
    const s=session.value.native
    if(s.running&&!s.stopping){play(s,true);return}
    home('start');return
  }
  if(game.value){
    const prev=game.value.id
    game.value=null
    await api('native',{mode:'end',id:prev}).catch(()=>{})
  }
  if(id&&/^[0-9a-f-]{36}$/.test(id)){
    if(view==='exam'){await resume(id,true);return}
    if(view==='report'){await getReport(id,true);return}
  }
  exam.value=null;report.value=null;panel.value=view||''
  if(panel.value==='history')await refresh()
}
function keys(e){
  if(e.altKey&&e.key==='Enter'){
    e.stopImmediatePropagation()
    e.preventDefault()
    if(!e.repeat&&!e.isComposing)fullscreen()
  }else if(e.key==='Escape'&&document.fullscreenElement&&!e.isComposing){
    // Leave propagation intact so Vue or the game can close its own menu.
    e.preventDefault()
  }
}
async function boot(){
  try{
    session.value=await api('session')
    await route()
  }catch(e){error.value=e.message}
}
onMounted(()=>{
  addEventListener('keydown',keys,true)
  document.addEventListener('fullscreenchange',syncEscape)
  if(document.fullscreenElement)syncEscape()
  addEventListener('popstate',route)
  boot()
})
onBeforeUnmount(()=>{
  removeEventListener('keydown',keys,true)
  document.removeEventListener('fullscreenchange',syncEscape)
  if(document.fullscreenElement)navigator.keyboard?.unlock?.()
  removeEventListener('popstate',route)
})
</script>
<template>
  <LiveGame v-if="game" :key="game.id" :game="game" :sound="sound" :ai="session.ai"
        @sound="toggle" @result="resume($event,true)" @leave="home()"/>
  <Report v-else-if="report" :key="report.id" :record="report" :ai="session.ai"
       @change="report=$event" @leave="resume(report.draft.assessmentId)" @home="home('history')"/>
  <Result v-else-if="exam" :key="exam.id" :exam="exam" :session="session"
       @open="open" @retry="launch('retry',undefined,exam.id)" @draft="draft" @home="home" @report="getReport"/>
  <TitleScreen v-else :session="session" :sound="sound" :quality="quality" @quality="chooseQuality" :initial="panel" :key="panel"
       @types="saveTypes" @refresh="refresh" @open="open" @native="launch" @sound="toggle" @resume="resume" @report="getReport"/>
  <aside v-if="pending===starting" class="ue-load commuting session-start" role="status">
    <div class="ue-journey">
      <h2>{{starting}}</h2>
      <div class="ue-line" aria-hidden="true"><i style="width:8%"/></div>
    </div>
  </aside>
  <div class="busy-cover" v-else-if="pending" role="status"><span><i/>{{pending}}</span></div>
  <div class="global-error" v-if="error" role="alert">
    <Icon name="info"/><span>{{error}}</span>
    <button type="button" @click="error='';if(!session)boot()">{{session?'닫기':'다시 연결'}}</button>
  </div>
</template>
