<script setup>
import {ref,computed,onMounted} from 'vue'
import {api,dateText} from './api'
import './roles.css'

const props=defineProps({session:Object,first:Boolean})
const emit=defineEmits(['home','changed','logout'])
const tab=ref('types')   // types | trainees | company
const info=ref(null),picked=ref([]),saved=ref([]),people=ref(null)
const error=ref(''),notice=ref(''),busy=ref(false)

const minimum=computed(()=>info.value?.minimum??2)
const dirty=computed(()=>picked.value.join()!==saved.value.join())
const enough=computed(()=>picked.value.length>=minimum.value)
const split=computed(()=>{
  const k=picked.value.length,size=info.value?.size??5
  if(k<minimum.value)return ''
  if(k>size)return `유형 ${k}개 중 ${size}개에서 1문제씩 출제하고, 빠지는 유형은 매번 바뀝니다.`
  const base=Math.floor(size/k),extra=size%k
  const parts=Array.from({length:k},(_,i)=>base+(i<extra?1:0))
  return `교육생 1명당 ${size}문제를 유형별 ${parts.join(' / ')}개로 나눠 무작위로 출제합니다.`+(extra?' 더 많이 나오는 유형은 매번 돌아갑니다.':'')
})

async function load(){
  try{
    info.value=await api('company')
    picked.value=[...info.value.types];saved.value=[...info.value.types]
  }catch(e){error.value=e.message}
}
async function loadPeople(){
  try{people.value=(await api('company/trainees')).trainees}
  catch(e){error.value=e.message}
}
function toggle(id){
  notice.value=''
  const order=info.value.catalogue.map(t=>t.id)
  picked.value=picked.value.includes(id)?picked.value.filter(x=>x!==id):order.filter(x=>x===id||picked.value.includes(x))
}
async function save(){
  if(!enough.value||busy.value)return
  busy.value=true;error.value=''
  try{
    info.value=await api('company/types',{types:picked.value})
    saved.value=[...info.value.types]
    notice.value='저장했습니다. 이제부터 새로 시작하는 교육에 적용됩니다.'
    emit('changed')
  }catch(e){error.value=e.message}
  finally{busy.value=false}
}
function open(next){
  tab.value=next;error.value='';notice.value=''
  if(next==='trainees')loadPeople()
}
async function copyCode(){
  try{await navigator.clipboard.writeText(info.value.code);notice.value='초대코드를 복사했습니다.'}
  catch{notice.value='초대코드를 직접 선택해 복사해 주세요.'}
}
const typeName=id=>info.value?.catalogue.find(t=>t.id===id)?.name||id
function progress(c){return c?`${c.completed} / ${c.count}`:'-'}
function result(c){
  if(!c)return '-'
  return `${c.total} / ${c.maximum}점 · ${c.passed?'이수':'재교육'}`
}
onMounted(load)
</script>

<template>
  <main class="role-page">
    <header class="role-head">
      <div>
        <span class="role-kicker">안전 관리자</span>
        <h1>{{info?.name||session.user.company?.name}}</h1>
      </div>
      <nav class="role-head-actions">
        <button v-if="saved.length>=minimum" @click="emit('home')">시작 화면</button>
        <button @click="emit('logout')">로그아웃</button>
      </nav>
    </header>
    <div class="role-tabs wide" role="tablist" aria-label="관리자 메뉴">
      <button role="tab" :aria-selected="tab==='types'" @click="open('types')">{{saved.length?'교육 유형 수정':'교육 유형 선택'}}</button>
      <button role="tab" :aria-selected="tab==='trainees'" @click="open('trainees')" :disabled="!saved.length">교육생 현황</button>
      <button role="tab" :aria-selected="tab==='company'" @click="open('company')">초대코드</button>
    </div>
    <p v-if="error" class="role-error" role="alert">{{error}}</p>

    <section v-if="tab==='types'&&info" class="role-section">
      <p v-if="!saved.length" class="role-callout">먼저 우리 회사에 해당하는 사고 유형을 {{minimum}}개 이상 골라 주세요. 언제든 이 탭에서 다시 바꿀 수 있습니다.</p>
      <p v-else class="role-note">현재 적용 중: <b>{{saved.map(typeName).join(', ')}}</b><span v-if="info.updated"> · {{dateText(info.updated)}} 저장</span></p>
      <div class="type-grid">
        <button v-for="t in info.catalogue" :key="t.id" class="type-card" :aria-pressed="picked.includes(t.id)" @click="toggle(t.id)">
          <span class="type-check" aria-hidden="true">{{picked.includes(t.id)?'✓':''}}</span>
          <b>{{t.name}}</b>
          <ul><li v-for="c in t.cases" :key="c.number">{{c.name}}<small>{{c.area}}</small></li></ul>
        </button>
      </div>
      <footer class="role-save">
        <p :class="{'role-error':!enough}" aria-live="polite">{{enough?split:`사고 유형을 ${minimum}개 이상 선택해 주세요. (현재 ${picked.length}개)`}}</p>
        <p v-if="notice" class="role-ok" role="status">{{notice}}</p>
        <button class="role-primary" :disabled="!enough||!dirty||busy" @click="save">{{busy?'저장 중…':'저장'}}</button>
      </footer>
      <p class="role-note">이미 교육을 시작한 교육생은 진행 중인 5개 현장을 그대로 마치고, 다음 교육부터 바뀐 유형이 적용됩니다.</p>
    </section>

    <section v-else-if="tab==='trainees'" class="role-section">
      <p v-if="!people" class="role-note">불러오는 중…</p>
      <p v-else-if="!people.length" class="role-callout">아직 가입한 교육생이 없습니다. 초대코드 탭의 코드를 교육생에게 알려 주세요.</p>
      <table v-else class="role-table">
        <thead><tr><th>이름</th><th>아이디</th><th>진행 중</th><th>최근 결과</th><th>이수 횟수</th></tr></thead>
        <tbody>
          <tr v-for="p in people" :key="p.username">
            <td>{{p.name}}</td><td>{{p.username}}</td>
            <td>{{progress(p.current)}}</td>
            <td :class="{fail:p.last&&!p.last.passed}">{{result(p.last)}}</td>
            <td>{{p.finishedCount}}회</td>
          </tr>
        </tbody>
      </table>
    </section>

    <section v-else-if="tab==='company'&&info" class="role-section">
      <p class="role-note">교육생은 회원가입할 때 이 코드를 입력해 우리 회사에 소속됩니다.</p>
      <div class="invite">
        <code>{{info.code}}</code>
        <button class="role-primary" @click="copyCode">복사</button>
      </div>
      <p v-if="notice" class="role-ok" role="status">{{notice}}</p>
    </section>
  </main>
</template>
