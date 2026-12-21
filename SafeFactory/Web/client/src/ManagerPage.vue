<script setup>
import {ref,computed,onMounted} from 'vue'
import {api,dateText} from './api'
import Icon from './Icon.vue'
import './roles.css'
import './manager.css'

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
  people.value=null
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
    notice.value='저장했습니다. 새 종합 점검과 교육생 과정에 적용됩니다.'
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
// In a retake, count a person once in the active group. Their previous
// result is still shown in the results column.
function status(person){
  if(person.current)return '진행 중'
  if(!person.last)return '미시작'
  return person.last.passed?'이수':'재교육'
}
const totals=computed(()=>{
  const all=people.value||[]
  const counts={'전체 교육생':all.length,'진행 중':0,'이수':0,'재교육':0,'미시작':0}
  for(const p of all)counts[status(p)]++
  return counts
})
function initial(person){
  const part=(person.name||person.username).trim().split(/\s+/).at(-1)
  return Array.from(part)[0]
}
const statusIcon={'진행 중':'play','이수':'check','재교육':'flag','미시작':'pause'}
const typesTitle=computed(()=>saved.value.length?'교육 유형 수정':'교육 유형 선택')
const groupCount=computed(()=>{
  const count=info.value.catalogue.length
  return picked.value.length===count?`${count}개 모두 선택`:`${count}개 중 ${picked.value.length}개 선택`
})
onMounted(load)
</script>

<template>
  <main class="role-page" :class="{'show-trainees':tab==='trainees'}">
    <div class="role-layout">
      <header class="role-head">
        <div>
          <span class="role-kicker"><Icon name="factory" :size="24"/> 안전 관리자</span>
          <h1>{{info?.name||session.user.company?.name}}</h1>
        </div>
        <nav class="role-head-actions">
          <button v-if="saved.length>=minimum" @click="emit('home')">시작 화면</button>
          <button @click="emit('logout')">로그아웃</button>
        </nav>
      </header>
      <div class="role-tabs" role="tablist" aria-label="관리자 메뉴">
        <button role="tab" :aria-selected="tab==='types'" @click="open('types')"><Icon name="grid"/>{{typesTitle}}</button>
        <button role="tab" :aria-selected="tab==='trainees'" @click="open('trainees')" :disabled="!saved.length"><Icon name="people"/>교육생 현황</button>
        <button role="tab" :aria-selected="tab==='company'" @click="open('company')"><Icon name="key"/>초대코드</button>
      </div>
      <div class="role-content">
        <p v-if="error" class="role-error" role="alert">{{error}}</p>
        <section v-if="tab==='types'&&info" class="role-section" :aria-label="typesTitle">
          <div class="role-heading">
            <h2>{{typesTitle}}</h2>
            <span class="role-count" aria-live="polite">{{groupCount}}</span>
          </div>
          <p v-if="!saved.length" class="role-callout">먼저 우리 회사에 해당하는 사고 유형을 {{minimum}}개 이상 골라 주세요. 언제든 이 탭에서 다시 바꿀 수 있습니다.</p>
          <div class="type-grid">
            <button v-for="t in info.catalogue" :key="t.id" class="type-card" :aria-pressed="picked.includes(t.id)" @click="toggle(t.id)">
              <span class="type-heading">
                <Icon :name="t.id" :size="26"/><b>{{t.name}}</b>
                <span class="type-check" aria-hidden="true"><Icon v-if="picked.includes(t.id)" name="check" :size="19"/></span>
              </span>
              <span class="type-cases">
                <span v-for="c in t.cases" :key="c.number">{{c.name}}<small>{{c.area}}</small></span>
              </span>
            </button>
          </div>
          <footer class="role-save">
            <div aria-live="polite">
              <p :class="{'role-error':!enough}">{{enough?split:`사고 유형을 ${minimum}개 이상 선택해 주세요. (현재 ${picked.length}개)`}}</p>
              <p class="role-note">새 점검과 새 교육부터 적용하며 진행 중인 배정은 유지합니다.</p>
              <p v-if="dirty&&saved.length" class="role-note">현재 적용 중인 유형　{{saved.map(typeName).join(', ')}}</p>
              <p v-if="info.updated" class="role-note">최근 저장　{{dateText(info.updated)}}</p>
              <p v-if="notice" class="role-ok" role="status">{{notice}}</p>
            </div>
            <button class="role-primary" :disabled="!enough||!dirty||busy" @click="save">{{busy?'저장 중…':'저장'}}</button>
          </footer>
        </section>
        <section v-else-if="tab==='trainees'" class="role-section" aria-label="교육생 현황">
          <div class="role-heading">
            <h2>교육생 현황</h2>
            <span v-if="people" class="role-count">총 {{people.length}}명</span>
          </div>
          <p v-if="!people&&!error" class="role-note" role="status">불러오는 중…</p>
          <template v-if="people">
            <dl class="trainee-counts">
              <div v-for="name in ['전체 교육생','진행 중','이수','재교육']" :key="name">
                <dt>{{name}}</dt><dd>{{totals[name]}}<small>명</small></dd>
              </div>
            </dl>
            <p v-if="totals['미시작']" class="role-note">아직 교육을 시작하지 않은 교육생이 {{totals['미시작']}}명 있습니다.</p>
            <p v-if="!people.length" class="role-callout">아직 가입한 교육생이 없습니다. 초대코드 탭의 코드를 교육생에게 알려 주세요.</p>
            <div v-else class="trainee-list">
              <table class="role-table" aria-label="교육생별 진행 상태">
                <thead><tr><th scope="col">교육생 / 아이디</th><th scope="col">진행 중</th><th scope="col">최근 결과</th><th scope="col">완료 횟수</th><th scope="col">상태</th></tr></thead>
                <tbody>
                  <tr v-for="p in people" :key="p.username">
                    <th scope="row">
                      <div class="trainee-name">
                        <span aria-hidden="true">{{initial(p)}}</span>
                        <div>{{p.name}}<small>{{p.username}}</small></div>
                      </div>
                    </th>
                    <td data-label="진행 중">
                      <div v-if="p.current" class="trainee-progress">
                        {{p.current.completed}} / {{p.current.count}}건
                        <span class="course-track" aria-hidden="true">
                          <i v-for="n in p.current.count" :key="n" :class="{filled:n<=p.current.completed,next:n===p.current.completed+1}"></i>
                        </span>
                      </div>
                      <template v-else>—</template>
                    </td>
                    <td data-label="최근 결과">
                      <template v-if="p.last">
                        {{p.last.total}} / {{p.last.maximum}}점
                        <small v-if="p.current">{{p.last.passed?'이수':'재교육'}}</small>
                      </template>
                      <template v-else>—</template>
                    </td>
                    <td data-label="완료 횟수">{{p.finishedCount}}회</td>
                    <td data-label="상태">
                      <span class="trainee-state" :class="{attention:status(p)==='재교육'}">
                        <Icon :name="statusIcon[status(p)]" :size="16"/>{{status(p)}}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </template>
        </section>
        <section v-else-if="tab==='company'&&info" class="role-section">
          <div class="role-heading"><h2>초대코드</h2></div>
          <p class="role-note">교육생은 회원가입할 때 이 코드를 입력해 우리 회사에 소속됩니다.</p>
          <div class="invite">
            <code>{{info.code}}</code>
            <button class="role-primary" @click="copyCode">복사</button>
          </div>
          <p v-if="notice" class="role-ok" role="status">{{notice}}</p>
        </section>
      </div>
    </div>
  </main>
</template>
