<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { code, DEFAULT_QUALITY, QUALITY_PRESETS as presets } from './api'
import Icon from './Icon.vue'
import VolumeControl from './VolumeControl.vue'
import './titleScreen.css'
import './roles.css'
import './titleCatalog.css'
import TitleHistory from './TitleHistory.vue'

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
const qualityName=computed(()=>presets.find(p=>p.id===props.quality)?.label)
const open=ref(''), filter=ref('all'),query=ref(''),video=ref(null)
const rows=computed(()=>{
  const all=props.session?.catalogue.cases||[]
  // Trainees practise only the accident types their manager chose.
  return trainee.value?all.filter(r=>(training.value.types||[]).includes(r.typeId)):all
})
const kinds=computed(()=>props.session?.catalogue.types||{})
const allKinds=computed(()=>Object.keys(kinds.value))
const savedKinds=computed(()=>props.session?.types||allKinds.value)
const plants=computed(()=>props.session?.catalogue.plants||[])
const covers={A1:1,B2:14,F1:4,F2:15,F3:9,Y1:17}
const groups=computed(()=>plants.value.map((p,i)=>{
  const choices=rows.value.filter(r=>r.facility===i)
  return {...p,rows:choices,cover:choices.find(r=>r.number===covers[p.code])?.number??choices[0]?.number}
}).filter(p=>p.rows.length))
const plant=computed(()=>groups.value.find(p=>p.code===open.value))
const catalogOpen=computed(()=>['quality','practice'].includes(panel.value)||panel.value==='admin'&&!trainee.value)
const catalogTitle=computed(()=>panel.value==='quality'?'현장 화질':panel.value==='admin'?'사례별 체험':plant.value?.title||'사업장별 연습')
const catalogCaption=computed(()=>panel.value==='quality'?'그래픽 설정':panel.value==='admin'?'관리자 메뉴':
  plant.value?'사업장별 연습　 /　'+plant.value.code:'사업장 선택')
const still=n=>'/media/stills/'+code(n)+'-1.webp'
function choose(p){
  open.value=p.code
  nextTick(()=>document.querySelector('.practice-crumb button')?.focus({preventScroll:true}))
}
function returnToPlants(){
  const previous=open.value
  open.value=''
  nextTick(()=>Array.from(document.querySelectorAll('.practice-head')).find(b=>b.dataset.plant===previous)?.focus())
}
watch(panel,()=>{open.value=''})
const site=ref('all'),list=ref(null),atEnd=ref(false),nextCount=ref(3)
const hasFilter=computed(()=>query.value.trim()||filter.value!=='all'||site.value!=='all')
function updateList(){
  const el=list.value
  if(!el?.firstElementChild)return
  const height=el.firstElementChild.offsetHeight||1
  atEnd.value=el.scrollTop+el.clientHeight>=el.scrollHeight-2
  nextCount.value=Math.min(3,Math.max(1,filtered.value.length-Math.round(el.scrollTop/height)-3))
}
function moreCases(){
  const el=list.value
  if(!el?.firstElementChild)return
  el.scrollTop=atEnd.value?0:el.scrollTop+el.firstElementChild.offsetHeight*3
  updateList()
}
watch([site,filter,query,panel],()=>{
  if(list.value){list.value.scrollTop=0;updateList()}
},{flush:'post'})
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


function toggle(name){panel.value=panel.value===name?'':name}
function start(){
  if(!props.session)return
  emit('refresh')
  panel.value='start'
}
function back(){
  if(confirmRestart.value){confirmRestart.value=false;return}
  if(panel.value==='practice'&&plant.value){returnToPlants();return}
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
  <main class="factory-title" :class="{'catalog-open':page==='history'||catalogOpen}">
    <p v-if="user&&(page==='history'||catalogOpen)" class="catalog-user" :title="user.name">
      <Icon name="user"/><b>{{user.company?.name||user.name}}</b> · {{roleName}}
    </p>
    <p v-else-if="user" class="title-user"><b>{{user.name}}</b> · {{user.company?.name}} · {{roleName}}</p>
    <div class="assembly-scene" aria-hidden="true">
      <video class="assembly-video" ref="video" muted playsinline preload="none" disablePictureInPicture
          @ended="restart" @error="$event.currentTarget.style.display='none'"/>
    </div>
    <section class="title-content">
      <template v-if="page==='main'">
        <h1>슬기로운<br>현장생활</h1>
        <nav aria-label="시작 메뉴">
          <button v-if="!trainee" aria-label="관리자 페이지" @click="emit('manage')">관리자 페이지</button>
          <button :aria-label="trainee?'교육 시작하기':'점검 시작하기'" :aria-expanded="panel==='start'" @click="start" :disabled="!session">{{trainee?'교육 시작하기':'점검 시작하기'}}</button>
          <button aria-label="내 점검 기록" @click="history" :disabled="!session">내 점검 기록</button>
          <button aria-label="설정" @click="page='settings';panel=''" :disabled="!session">설정</button>
          <button aria-label="로그아웃" @click="emit('logout')">로그아웃</button>
        </nav>
        <p class="title-fullscreen-hint">Alt + Enter로 전체화면 / 창 모드 전환</p>
      </template>
      <template v-else>
        <h2>{{page==='settings'?'설정':'내 점검 기록'}}</h2>
        <div v-if="page==='settings'" class="title-options">
          <button @click="emit('sound')" :aria-pressed="sound">현장 소리 <small>{{sound?'켜짐':'꺼짐'}}</small></button>
          <VolumeControl :value="sound?volume:0" @change="emit('volume',$event)"/>
          <button :class="{on:panel==='quality'}" :aria-expanded="panel==='quality'" @click="toggle('quality')">화질 <small>{{qualityName}}</small></button>
          <button :class="{on:panel==='practice'}" :aria-expanded="panel==='practice'" @click="toggle('practice')">사업장별 연습</button>
          <button v-if="!trainee" :class="{on:panel==='admin'}" :aria-expanded="panel==='admin'" @click="toggle('admin')">사례별 체험</button>
        </div>
        <p v-else class="history-hint">점검을 마친 날짜순으로<br>내 결과를 살펴보세요.</p>
        <button class="title-back" aria-label="← 시작 화면" @click="panel='';page='main'"><Icon v-if="catalogOpen||page==='history'" name="left"/> <template v-else>← </template>시작 화면</button>
      </template>
    </section>

    <TitleHistory v-if="page==='history'" :session="session" :trainee="trainee"
      @resume="emit('resume',$event)" @report="emit('report',$event)" @close="back" @start="page='main';start()"/>

    <aside v-else-if="catalogOpen" class="catalog-panel" :class="'panel-'+panel" :aria-label="catalogTitle">
      <header class="catalog-heading">
        <div>
          <span><Icon :name="panel==='quality'?'monitor':panel==='admin'?'play':'factory'"/>{{catalogCaption}}</span>
          <h2>{{catalogTitle}}</h2>
        </div>
        <button class="catalog-close" aria-label="닫기" @click="panel=''"><Icon name="close" :size="26"/></button>
      </header>
      <template v-if="panel==='quality'">
        <div class="quality-preview">
          <img src="/quality-preview.png" alt="프레스 작업장" :class="'preview-'+quality">
          <span><Icon name="image"/>{{qualityName}}</span>
        </div>
        <div class="quality-list" role="group" aria-label="현장 화질">
          <button v-for="preset in presets" :key="preset.id" :aria-pressed="quality===preset.id" @click="emit('quality',preset.id)">
            <Icon :name="preset.icon" :size="32"/>
            <span>
              <b>{{preset.label}}<small v-if="preset.id===DEFAULT_QUALITY">기본</small><small v-else-if="preset.resolution" class="resolution">{{preset.resolution}}</small></b>
              <small>{{preset.note}}</small>
            </span>
            <Icon :name="quality===preset.id?'verified':'radio'" :size="24"/>
          </button>
        </div>
        <footer class="catalog-footer"><p><Icon name="info"/>이 브라우저에 저장되며 다음 현장 입장부터 적용됩니다.</p></footer>
      </template>

      <template v-else-if="panel==='practice'">
        <div class="practice-crumb">
          <button v-if="plant" @click="returnToPlants"><Icon name="left"/>사업장 목록</button>
          <span v-else>연습할 사업장을 선택하세요</span>
          <small aria-live="polite">{{plant?'연습 사례 '+plant.rows.length+'건':groups.length+'개 사업장'}}</small>
        </div>
        <div v-if="plant" class="practice-cases practice-grid" key="cases">
          <button v-for="r in plant.rows" :key="r.id" @click="emit('native','practice',r.number)">
            <img :src="still(r.number)" alt="">
            <b>{{code(r.number)}}</b>
            <span>{{r.name}}<strong>연습 <Icon name="chevron"/></strong></span>
            <small>{{r.area}}　·　{{r.category}}</small>
          </button>
        </div>
        <div v-else-if="groups.length" class="practice-plants practice-grid" key="plants">
          <button v-for="t in groups" class="practice-head" :key="t.code" :data-plant="t.code" :title="t.route" @click="choose(t)">
            <img :src="still(t.cover)" alt="">
            <b>{{t.code}}</b>
            <span>{{t.title}}<strong>{{t.rows.length}}건 <Icon name="chevron"/></strong></span>
          </button>
        </div>
        <p v-else class="catalog-empty">연습할 수 있는 사례가 없습니다. 회사 교육 유형을 확인해 주세요.</p>
        <footer class="catalog-footer">
          <p><Icon name="info"/>{{trainee?'연습 점수는 교육 결과에 반영되지 않습니다.':'연습 기록은 종합 점검과 별도로 저장됩니다.'}}</p>
          <button class="catalog-action" @click="start">{{trainee?'교육 안내':'점검 안내'}} <Icon name="arrow"/></button>
        </footer>
      </template>

      <template v-else-if="panel==='admin'&&!trainee">
        <div class="admin-controls">
          <label>
            <select v-model="site" aria-label="사업장 선택">
              <option value="all">전체 사업장</option>
              <option v-for="(p,i) in plants" :key="p.code" :value="i">{{p.code}} · {{p.title}}</option>
            </select>
            <Icon name="down"/>
          </label>
          <label><Icon name="search"/><input class="admin-search" type="search" aria-label="시나리오 검색" placeholder="사례 번호, 작업, 구역 검색" v-model="query"></label>
          <button v-if="hasFilter" aria-label="조건 초기화" @click="allSites"><Icon name="rewind"/>초기화</button>
        </div>
        <div class="admin-chips" role="group" aria-label="사고 유형 필터">
          <button v-for="(label,k) in {all:'전체',...kinds}" :key="k" :aria-pressed="filter===k" @click="filter=k"><Icon :name="k==='all'?'grid':k"/>{{label}}</button>
        </div>
        <div class="case-summary" aria-live="polite">
          <span>{{query.trim()?'‘'+query.trim()+'’ 검색 결과':hasFilter?'조건에 맞는 사례':'전체 사례'}}</span>
          <b>{{filtered.length}}</b> / {{rows.length}}건
        </div>
        <div class="admin-list" :class="{single:filtered.length===1}" ref="list" @scroll="updateList">
          <div v-for="r in filtered" :key="r.id" class="admin-row">
            <img :src="still(r.number)" alt="" loading="lazy">
            <div class="admin-description">
              <small><Icon v-if="filtered.length===1" :name="r.typeId"/>{{code(r.number)}}　/　{{r.category}}</small>
              <b>{{r.name}}</b>
              <small>{{filtered.length===1?plants[r.facility].title:plants[r.facility].code}} · {{r.area}}</small>
            </div>
            <div class="case-controls">
              <button @click="emit('open',r.number)"><Icon name="play"/>사고 재연</button>
              <button class="primary" aria-label="조치 연습 현장" @click="emit('open',r.number,true)"><Icon name="arrow"/>조치 연습</button>
            </div>
          </div>
          <p v-if="!filtered.length" class="catalog-empty">조건에 맞는 작업이 없습니다.</p>
        </div>
        <footer class="catalog-footer">
          <p><Icon name="info"/>체험 점수는 이수에 반영되지 않습니다.</p>
          <button v-if="filtered.length>3" @click="moreCases"><Icon :name="atEnd?'rewind':'arrow'"/>{{atEnd?'처음으로':'다음 '+nextCount+'건'}}</button>
        </footer>
      </template>
    </aside>

    <aside v-else-if="panel==='start'" class="title-panel panel-start" aria-label="점검 시작">
      <button class="title-panel-close" aria-label="닫기" @click="panel=''"><Icon name="close" :size="28"/></button>
      <div v-if="trainee&&running&&native.mode!=='course'" class="route-panel course-panel">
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
