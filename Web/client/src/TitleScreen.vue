<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { dateText, code, DEFAULT_QUALITY } from './api'
import Icon from './Icon.vue'
import VolumeControl from './VolumeControl.vue'
import './titleScreen.css'
import './roles.css'

const props=defineProps({session:Object,sound:Boolean,volume:Number,initial:String,quality:{type:String,default:DEFAULT_QUALITY}})
const emit=defineEmits(['sound','volume','quality','open','resume','native','refresh','report','course','manage','logout'])
const user=computed(()=>props.session?.user||null)
const trainee=computed(()=>user.value?.role==='trainee')
const roleName=computed(()=>trainee.value?'교육생':'안전 관리자')
const training=computed(()=>props.session?.training||{})
const course=computed(()=>training.value.current||null)
const lastCourse=computed(()=>training.value.history?.[0]||null)
const typeNames=computed(()=>{
  const names=props.session?.catalogue.types||{}
  return (course.value?.types||training.value.types||[]).map(id=>names[id]||id)
})
const page=ref(props.initial==='history'?'history':['settings','practice','admin','quality'].includes(props.initial)?'settings':'main')
const panel=ref(['admin','practice','start','quality'].includes(props.initial)?props.initial:'')
const presets=[
  {id:'performance',label:'프레임 우선',note:'움직일 때 끊긴다면 선택하세요. 그래픽 부하를 줄입니다.'},
  {id:'balanced',label:'균형',note:'이 PC의 메모리에 맞춰 선명도와 움직임을 조절합니다.'},
  {id:'clear',label:'화질 우선',note:'글씨와 먼 설비가 더 선명해집니다. 프레임이 낮아질 수 있습니다.'}
]
const qualityName=computed(()=>presets.find(p=>p.id===props.quality)?.label)
const open=ref(''), filter=ref('all'),query=ref(''),recordFilter=ref('recent'),video=ref(null)
const rows=computed(()=>{
  const all=props.session?.catalogue.cases||[]
  // Trainees practise only the accident types their manager chose.
  return trainee.value?all.filter(r=>(training.value.types||[]).includes(r.typeId)):all
})
const kinds=computed(()=>props.session?.catalogue.types||{})
const allKinds=computed(()=>Object.keys(kinds.value))
const savedKinds=computed(()=>props.session?.types||allKinds.value)
const plants=computed(()=>props.session?.catalogue.plants||[])
const groups=computed(()=>plants.value.map((p,i)=>({...p,rows:rows.value.filter(r=>r.facility===i)})).filter(g=>g.rows.length))
const site=ref('all'),list=ref(null)
function normal(s){return String(s).normalize('NFKC').toLowerCase().replace(/[\s·+.-]/g,'')}
const filtered=computed(()=>{
  const words=query.value.trim().split(/\s+/).map(normal)
  return rows.value.filter(r=>{
    if(site.value!=='all'&&site.value!==r.facility)return false
    if(filter.value!=='all'&&filter.value!==r.typeId)return false
    const p=plants.value[r.facility]
    const source=normal([r.id,r.name,r.category,r.area,r.caseTitle,p.code,p.title,p.code==='Y1'?'조선소':'본단지'].join('|'))
    return words.every(s=>source.includes(s))
  })
})
function allSites(){site.value=filter.value='all';query.value=''}
function choose(p,event){
  const item=event.currentTarget.parentElement
  open.value=open.value===p.code?'':p.code
  if(open.value)nextTick(()=>{
    const box=list.value
    if(!box||!item.isConnected)return
    const top=item.getBoundingClientRect().top-box.getBoundingClientRect().top
    if(top<0||top+item.offsetHeight>box.clientHeight)
      box.scrollTop+=top
  })
}
watch([site,filter,query],()=>{if(list.value)list.value.scrollTop=0})
// Older courses have only individual scores. Each new course has its own
// clickable five-case assessment, so it needs no separate summary row.
const legacyCourses=computed(()=>{
  const papers=new Set((props.session?.entries||[]).filter(e=>e.courseId&&!e.practice&&e.phase==='finished').map(e=>e.courseId))
  return (training.value.history||[]).filter(c=>!papers.has(c.id))
})
const records=computed(()=>(props.session?.entries||[]).filter(e=>{
  if(e.phase!=='finished')return false
  if(recordFilter.value==='practice')return e.practice&&!e.courseId
  if(recordFilter.value==='exam')return !e.practice||!!e.courseId
  return true
}))
function recordTitle(r){
  if(r.courseId)return r.practice?'이전 교육 · '+r.title:`정식 평가 · ${r.count}건 · ${r.passed?'이수':'재교육'}`
  if(r.practice)return '연습 · '+r.title
  return r.title+(r.passed?' · 이수':' · 재시험')
}
const native=computed(()=>props.session?.native||{})
const size=computed(()=>props.session?.catalogue.count||5)
const continuing=computed(()=>native.value.resume&&!confirmRestart.value)
const completed=computed(()=>continuing.value?Math.min(size.value,native.value.completed||0):0)
const selectionText=computed(()=>{
  const types=continuing.value&&native.value.resumeTypes?.length?native.value.resumeTypes:savedKinds.value
  return types.length===allKinds.value.length?'전체 사고 유형':types.map(k=>kinds.value[k]).join(' · ')
})
const itinerary=computed(()=>Array.from({length:size.value},(_,i)=>{
  const id=continuing.value?(i===completed.value?native.value.currentCase:native.value.completedCases?.[i]):null
  const c=rows.value.find(r=>r.number===id)
  return {name:c?.name||(i<completed.value?'점검 완료':i===completed.value?'다음 사고 현장':'무작위 배정'),
          detail:c?plants.value[c.facility].title+' · '+c.category:'화면 하단 방향계를 따라 이동하세요.'}
}))
const running=computed(()=>native.value.running&&!native.value.stopping)
const confirmRestart=ref(false)
watch(panel,()=>{confirmRestart.value=false})
function startRoute(){
  if(running.value)emit('native','exam')
  else if(native.value.resume&&!confirmRestart.value)emit('native','resume')
  else emit('open',null)
}
watch(groups,v=>{if(v.length&&!open.value)open.value=v[0].code},{immediate:true})

function toggle(name){panel.value=panel.value===name?'':name}
function start(){
  if(!props.session)return
  emit('refresh')
  panel.value='start'
}
function back(){
  if(confirmRestart.value){confirmRestart.value=false;return}
  if(panel.value){panel.value='';return}
  if(page.value!=='main')page.value='main'
}
function history(){
  page.value='history'
  panel.value=''
  emit('refresh')
}
function titleKey(e){if(e.key==='Escape')back()}
onMounted(()=>window.addEventListener('keydown',titleKey))
onBeforeUnmount(()=>window.removeEventListener('keydown',titleKey))
// Wait for the local memory check before opening a second video decoder.
// The title artwork is already in the scene's CSS background.
watch([video,()=>!!props.session&&!props.session.native?.stillTitle],([v,play],_,cleanup)=>{
  if(!v||!play||matchMedia('(prefers-reduced-motion: reduce)').matches)return
  let frame=0
  const tick=()=>{
    frame=requestAnimationFrame(tick)
    if(!v.duration)return
    const left=v.duration-v.currentTime
    v.style.opacity=left<0.8?Math.max(left/0.8,0):1
  }
  v.src='/assembly-hall.mp4'
  v.play().catch(()=>{})
  frame=requestAnimationFrame(tick)
  cleanup(()=>{
    cancelAnimationFrame(frame)
    v.style.opacity=0
    v.pause()
    v.removeAttribute('src')
    v.load()
  })
},{flush:'post'})
function restart(e){const v=e.currentTarget; v.style.opacity=0; v.currentTime=0; v.play().catch(()=>{})}
</script>

<template>
  <main class="factory-title">
    <p v-if="user" class="title-user"><b>{{user.name}}</b> · {{user.company?.name}} · {{roleName}}</p>
    <div class="assembly-scene" aria-hidden="true">
      <video class="assembly-video" ref="video" muted playsinline preload="none" disablePictureInPicture
          @ended="restart" @error="$event.currentTarget.style.display='none'"/>
    </div>
    <section class="title-content">
      <template v-if="page==='main'">
        <h1>슬기로운<br>현장생활</h1>
        <nav aria-label="시작 메뉴">
          <button v-if="!trainee" aria-label="관리자 페이지" @click="emit('manage')">관리자 페이지</button>
          <button :aria-label="trainee?'교육 시작하기':'점검 시작하기'" @click="start" :disabled="!session">{{trainee?'교육 시작하기':'점검 시작하기'}}</button>
          <button aria-label="내 점검 기록" @click="history" :disabled="!session">내 점검 기록</button>
          <button aria-label="설정" @click="page='settings';panel=''" :disabled="!session">설정</button>
          <button aria-label="로그아웃" @click="emit('logout')">로그아웃</button>
        </nav>
        <p class="title-fullscreen-hint">Alt + Enter로 전체화면 / 창 모드 전환</p>
      </template>
      <template v-else>
        <h2>{{page==='settings'?'설정':'내 점검 기록'}}</h2>
        <div v-if="page==='settings'" class="title-options">
          <button @click="emit('sound')" :aria-pressed="sound">현장 소리 · {{sound?'켜짐':'꺼짐'}}</button>
          <VolumeControl :value="sound?volume:0" @change="emit('volume',$event)"/>
          <button :class="{on:panel==='quality'}" :aria-expanded="panel==='quality'" @click="toggle('quality')">화질 · {{qualityName}}</button>
          <button :class="{on:panel==='practice'}" :aria-expanded="panel==='practice'" @click="toggle('practice')">사업장별 연습</button>
          <button v-if="!trainee" :class="{on:panel==='admin'}" :aria-expanded="panel==='admin'" @click="toggle('admin')">사례별 체험</button>
        </div>
        <div v-else class="record-box">
          <div v-if="trainee&&legacyCourses.length&&recordFilter!=='practice'" class="record-list course-records">
            <div v-for="c in legacyCourses" :key="c.id" class="record-line">
              <button disabled>
                <span><b>교육 과정 · {{c.cases.map(x=>x.category).filter((v,i,a)=>a.indexOf(v)===i).join(', ')}}</b><small>{{dateText(c.finished)}}</small></span>
                <span>{{c.total}} / {{c.maximum}}점 · {{c.passed?'이수':'재교육'}}</span>
              </button>
            </div>
          </div>
          <div class="record-filters">
            <button v-for="[v,k] in [['recent','전체'],['exam',trainee?'정식 평가':'종합 점검'],['practice','연습']]" :key="v" :aria-pressed="recordFilter===v" @click="recordFilter=v">{{k}}</button>
          </div>
          <div class="record-list">
            <div v-for="r in records" :key="r.id" class="record-line">
              <button @click="emit('resume',r.id)">
                <span><b>{{recordTitle(r)}}</b><small>{{dateText(r.updated)}}</small></span>
                <span>{{r.total}} / {{r.count*10}}점 ›</span>
              </button>
              <button v-if="r.reportId" class="report-link" @click="emit('report',r.reportId)">보고서</button>
            </div>
            <p v-if="!records.length">완료된 기록이 없습니다.</p>
          </div>
        </div>
        <button class="title-back" @click="panel='';page='main'">← 시작 화면</button>
      </template>
    </section>

    <aside v-if="panel" class="title-panel" :class="'panel-'+panel" :aria-label="panel==='start'?'점검 시작':panel==='admin'?'사례별 체험':panel==='quality'?'화질 설정':'사업장별 연습'">
      <button class="title-panel-close" aria-label="닫기" @click="panel=''"><Icon name="close" :size="panel==='start'?28:22"/></button>
      <template v-if="panel==='quality'">
        <span class="title-panel-tag">GRAPHICS</span>
        <h2>현장 화질</h2>
        <p class="title-panel-lead">이 브라우저에 저장되며 다음에 현장을 열 때 적용됩니다.</p>
        <div class="title-panel-list quality-list" role="group" aria-label="현장 화질">
          <button v-for="preset in presets" :key="preset.id" :aria-pressed="quality===preset.id" @click="emit('quality',preset.id)">
            <b>{{preset.label}}<span v-if="preset.id===DEFAULT_QUALITY">기본</span></b>
            <small>{{preset.note}}</small>
          </button>
        </div>
        <p class="title-panel-lead">현장에서 Esc를 눌러 수첩을 열거나 FPS 표시를 켤 수 있습니다.</p>
      </template>
      <template v-else-if="panel==='practice'">
        <span class="title-panel-tag">PRACTICE</span>
        <h2>사업장별 연습</h2>
        <p class="title-panel-lead">{{trainee?'우리 회사 교육 유형의 작업을 하나씩 연습합니다. 연습 점수는 교육 결과에 반영되지 않습니다.':'본단지 5개 공장과 해진조선에서 한 가지 작업을 연습합니다.'}}</p>
        <div class="title-panel-list" ref="list">
          <section v-for="t in groups" :key="t.code" class="practice-type" :class="{open:open===t.code}">
            <button class="practice-head" :aria-expanded="open===t.code" @click="choose(t,$event)">
              <span class="practice-no">{{t.code}}</span>
              <span class="practice-name"><b>{{t.title}}</b><small>{{t.route}}</small></span>
              <span class="practice-count">{{t.rows.length}}건 <span class="chev" aria-hidden="true"></span></span>
            </button>
            <div v-if="open===t.code" class="practice-cases">
              <button v-for="r in t.rows" :key="r.id" @click="emit('native','practice',r.number)">
                <span class="case-code">{{code(r.number)}}</span>
                <span class="case-name">{{r.name}}<small>{{r.area}} · {{r.category}}</small></span><span class="go">연습 →</span>
              </button>
            </div>
          </section>
        </div>
        <button class="title-panel-exam" @click="start"><span>{{trainee?'교육 과정 · 현장 5곳':'종합 점검 · 무작위 5건'}}</span><span>{{trainee?'교육 안내 →':'시험 안내 →'}}</span></button>
      </template>
      <template v-else-if="panel==='admin'&&!trainee">
        <span class="title-panel-tag">CASES</span>
        <h2>사례별 체험</h2>
        <p class="title-panel-lead">사고 재연을 보거나 조치 현장에서 바로 시작하세요. 체험 점수는 이수에 반영되지 않습니다.</p>
        <div class="admin-controls">
          <select v-model="site" aria-label="사업장 선택">
            <option value="all">전체 사업장</option>
            <option v-for="(p,i) in plants" :key="p.code" :value="i">{{p.code}} · {{p.title}}</option>
          </select>
          <input class="admin-search" type="search" aria-label="시나리오 검색" placeholder="사례 번호, 작업, 구역 검색" v-model="query">
        </div>
        <div class="admin-chips" role="group" aria-label="사고 유형 필터">
          <button v-for="(label,k) in {all:'전체',...kinds}" :key="k" :class="{on:filter===k}" :aria-pressed="filter===k" @click="filter=k">{{label}}</button>
        </div>
        <div class="case-summary"><span aria-live="polite">{{filtered.length}} / {{rows.length}}건</span>
          <button v-if="query||filter!=='all'||site!=='all'" @click="allSites">조건 초기화</button>
        </div>
        <div class="title-panel-list admin-list" ref="list">
          <div v-for="r in filtered" :key="r.id" class="admin-row">
            <span class="admin-row-id">{{code(r.number)}}</span>
            <span class="admin-row-name">{{r.name}}<small>{{plants[r.facility].code}} · {{r.area}} · {{r.category}}</small></span>
            <button @click="emit('open',r.number)">사고 재연</button>
            <button class="primary" @click="emit('open',r.number,true)">조치 현장 →</button>
          </div>
          <p v-if="!filtered.length" class="title-panel-lead">조건에 맞는 작업이 없습니다.</p>
        </div>
      </template>
      <div v-else-if="trainee&&running&&native.mode!=='course'" class="route-panel course-panel">
        <p class="route-kicker">{{user.company?.name}} 안전교육</p>
        <h2>개별 연습이 진행 중입니다</h2>
        <p class="route-rule">정식 평가를 시작하려면 연습 현장에서 메뉴를 열고 시작 화면으로 돌아오세요.</p>
        <button class="title-panel-exam" @click="emit('course')">
          <b>연습 현장으로 돌아가기</b><Icon name="arrow" size="1.5em"/>
        </button>
      </div>
      <div v-else-if="session&&trainee" class="route-panel course-panel">
        <p class="route-kicker">{{user.company?.name}} 안전교육</p>
        <h2>{{course?'정식 평가를 이어갑니다':'정문에서 출발하는 정식 평가입니다'}}</h2>
        <div class="course-types" aria-label="교육 유형"><span v-for="n in typeNames" :key="n">{{n}}</span></div>
        <template v-if="!training.ready&&!course">
          <p class="route-rule">관리자가 아직 교육 유형을 정하지 않았습니다. 관리자에게 문의해 주세요.</p>
        </template>
        <template v-else>
          <ol v-if="course" class="route-list">
            <li v-for="(c,i) in course.cases" :key="i" :class="{done:c.done,low:c.done&&c.points<course.minimum}" :aria-current="i===course.next?'step':undefined">
              <span class="route-dot" aria-hidden="true"><Icon v-if="c.done" name="check" size="72%"/></span>
              <strong>{{i+1}}</strong>
              <div>{{c.name}}<small v-if="i===course.next">{{c.category}} · {{c.area}}</small></div>
              <b v-if="c.done">{{c.points}}점</b>
            </li>
          </ol>
          <p class="route-rule" aria-live="polite">
            <template v-if="!course">무작위로 뽑은 5건을 가장 짧은 동선으로 안내합니다. 현장에 도착하면 사고 영상이 시작됩니다.<br></template>
            각 사례에서 {{course?.minimum??session.catalogue.limit}}점 이상을 받아야 이수합니다. 한 건이라도 미달하면 5건 모두 재교육을 받습니다.
            <template v-if="!course&&lastCourse"><br>지난 교육 {{lastCourse.total}} / {{lastCourse.maximum}}점 · {{lastCourse.passed?'이수':'재교육 필요'}}</template>
          </p>
          <button class="title-panel-exam" @click="emit('course')">
            <b>{{running?'실행 중인 현장으로':course?'교육 이어하기':lastCourse?.passed===false?'재교육 시작':'새 교육 시작'}}</b>
            <span>{{running?'돌아가기':course?course.completed+' / '+course.count+' 완료':'정문 출발'}}</span>
            <Icon name="arrow" size="1.5em"/>
          </button>
        </template>
      </div>
      <div v-else-if="session" class="route-panel">
        <p class="route-kicker">현장 안전점검</p>
        <h2>사고 상황 {{size}}건을 점검합니다</h2>
        <p class="picked-types">{{continuing?'진행 중인 점검':'회사 교육 유형'}} · {{selectionText}}</p>
        <ol class="route-list">
          <li v-for="(item,i) in itinerary" :key="i" :class="{done:i<completed,low:i<completed&&native.scores?.[i]!=null&&native.scores[i]<session.catalogue.limit}" :aria-current="i===completed?'step':undefined">
            <span class="route-dot" aria-hidden="true"><Icon v-if="i<completed" name="check" size="72%"/></span>
            <strong>{{String(i+1).padStart(2,'0')}}</strong>
            <div>{{item.name}}<small v-if="i===completed">{{item.detail}}</small></div>
            <b v-if="i<completed">{{native.scores?.[i]!=null?native.scores[i]+'점':'완료'}}</b>
          </li>
        </ol>
        <p class="route-rule" aria-live="polite">
          <template v-if="confirmRestart">진행 중인 점검을 종료하고 처음부터 새로 시작할까요?</template>
          <template v-else>사례마다 10점 만점에 {{session.catalogue.limit}}점 이상이면 이수합니다. 한 건이라도 미달하면 5건 모두 재시험입니다.</template>
        </p>
        <button class="title-panel-exam" :class="{'route-resume':native.resume&&!running&&!confirmRestart}" @click="startRoute">
          <b>{{running?'실행 중인 현장으로':confirmRestart?'처음부터 시작':native.resume?'점검 이어하기':'새 점검 시작'}}</b>
          <span>{{running?'돌아가기':native.resume&&!confirmRestart?completed+' / '+size+' 완료':'정문 출발'}}</span>
          <Icon name="arrow" size="1.5em"/>
        </button>
        <div v-if="!running" class="route-actions">
          <button v-if="confirmRestart" @click="confirmRestart=false">취소</button>
          <template v-else>
            <button v-if="native.resume" @click="confirmRestart=true">처음부터 새로<Icon name="down" size="1.1em"/></button>
            <button class="resume-native" @click="emit('native','visit')">자유 탐방<Icon name="down" size="1.1em"/></button>
          </template>
        </div>
      </div>
    </aside>
  </main>
</template>
<style>
.record-box{width:min(90vw,630px);background:#0a1612bf;border:1px solid #ffffff20;border-radius:13px;padding:17px;backdrop-filter:blur(15px)}
.record-filters{display:flex;flex-wrap:wrap;gap:9px}
.record-filters button,.title-content .report-link{font-size:14px;border-radius:50px;border:1px solid #ffffff40;padding:6px 12px}
.record-filters button[aria-pressed=true],.title-content .report-link:hover{background:#d9e87a;color:#11241e;text-shadow:none}
.record-list{margin-top:14px;overflow:auto;max-height:48vh;scrollbar-width:thin}
.record-line{display:flex;align-items:center;gap:12px;padding:11px 4px;border-bottom:1px solid #ffffff30}
.record-line>button:first-child{display:flex;gap:8px;align-items:center;justify-content:space-between;text-align:left;flex:1;font-size:16px}
.record-line>button:first-child:hover{color:#d9e87a}
.record-line>button>span:last-child{font-size:14px;white-space:nowrap}
.record-line small{display:block;color:#bdc9c1;font-size:12px;margin-top:6px}
@media(max-width:600px){
  .title-panel{padding:20px 15px;inset:9px}
  .title-panel h2{font-size:24px}
  .admin-row{padding:10px 3px;gap:4px;grid-template-columns:30px 1fr auto auto;font-size:13px}
  .admin-row button{padding:6px 5px}
  .practice-head{grid-template-columns:20px 1fr auto;padding:10px}
  .practice-cases{padding:0 5px 8px}
  .record-box{padding:10px;width:100%}
  .record-line{gap:5px}
  .record-line>button:first-child{flex-wrap:wrap}
  .title-content .report-link{padding:5px 7px}
}
</style>
