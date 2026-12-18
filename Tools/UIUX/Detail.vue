<script setup>
import {ref,computed,nextTick,onMounted,onBeforeUnmount} from 'vue'
import {find,groupName,cases,labels,picks,selected,selectBoth,copy,toast} from './model.js'
import Stage from './Stage.vue'
const props=defineProps({initial:String,initialIndex:Number,group:Array,journey:String})
const emit=defineEmits(['done','basket'])
const dialog=ref(),stage=ref(),aside=ref(),scroll=ref(),big=ref(false),zoom=ref(false)
const at=ref(''),v=ref(0),num=ref(1),serial=ref(0),compare=ref('ue'),playing=ref(false),seed=ref({})
const item=computed(()=>find[at.value])
const pick=computed(()=>picks[at.value])
const place=computed(()=>props.group.indexOf(at.value))
const reel=computed(()=>cases[num.value-1])
const bars=computed(()=>item.value.kind==='film'||['B04','C02'].includes(at.value))
const choices=computed(()=>item.value.shots.map((s,k)=>k===0&&at.value==='B04'&&![1,20,24].includes(num.value)?reel.value.name:s.title))
const trail=ref([])
function go(target,index=0,number,play=false,remember=true){
 const [id,part]=target.split(':')
 const next=find[id]
 if(!next)return
 if(remember&&at.value&&at.value!==id)trail.value.push([at.value,v.value,num.value])
 if(remember&&trail.value.length>40)trail.value.shift()
 if(id.startsWith('S'))num.value=next.number
 else if(number)num.value=number
 if(id!==at.value){compare.value='ue';zoom.value=false}
 if(!next.other)compare.value='ue'
 at.value=id
 v.value=Number(part??index)||0
 if(id==='B04'){
   if(v.value)num.value=v.value===1?20:24
   else v.value=num.value===20?1:num.value===24?2:0
 }
 seed.value={id,index:v.value}
 playing.value=!!play
 serial.value++
 nextTick(()=>{
  if(aside.value)aside.value.scrollTop=0
  if(scroll.value)scroll.value.scrollTop=0
 })
}
function inner(id,index=0){
 if(!find[id])return
 if(id!==at.value&&at.value)trail.value.push([at.value,v.value,num.value])
 at.value=id;v.value=index
 if(!item.value.other)compare.value='ue'
}
function back(){
 const last=trail.value.pop()
 if(last)go(...last,false,false)
}
function nav(offset){
 const n=place.value
 if(n===-1){go(props.initial);return}
 const k=n+offset
 if(k<0||k>=props.group.length)return
 go(props.group[k])
}
function variant(index){
 if(at.value==='B04'&&!index&&[20,24].includes(num.value))num.value=1
 go(at.value,index,num.value,item.value.kind==='film')
}
function switchFilm(value){
 const id=at.value.startsWith('S')?cases[value-1].id:at.value
 const current=id==='B04'||id==='C02'?0:v.value
 go(id,current,value,item.value.kind==='film')
}
function reset(){
 compare.value='ue';zoom.value=false
 go(at.value,0,num.value)
}
function expand(){big.value=!big.value;zoom.value=false}
function dismiss(){
 if(zoom.value)zoom.value=false
 else if(big.value)big.value=false
 else dialog.value.close()
}
function event(e){
 if(e.defaultPrevented||e.isComposing||e.metaKey||e.ctrlKey||!dialog.value.matches(':modal')||document.querySelector('dialog.overlay[open]'))return
 if(e.target.closest('input,textarea,select,[contenteditable]'))return
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();nav(e.key==='ArrowLeft'?-1:1);return}
 if(e.altKey&&e.key==='Enter'){e.preventDefault();expand();return}
 if(compare.value==='ref')return
 if((e.key===' '||e.key==='Enter')&&e.target.closest('button')&&e.target.matches(':focus-visible'))return
 const key=e.key===' '?'Space':e.key==='Escape'?'Esc':e.key.length===1?e.key.toUpperCase():e.key
 if(stage.value?.press(key)){e.preventDefault();return}
 const button=item.value.actions.find(a=>a[2]===key)
 if(button){e.preventDefault();go(button[0]);return}
 if(key==='H'&&['C01','C02'].includes(at.value)){e.preventDefault();variant(v.value===1?2:1)}
}
function setCompare(key){compare.value=key;zoom.value=false}
go(props.initial,props.initialIndex)
onMounted(()=>{
 dialog.value.showModal()
 dialog.value.focus()
 window.addEventListener('keydown',event)
})
onBeforeUnmount(()=>window.removeEventListener('keydown',event))
</script>

<template>
 <dialog ref="dialog" class="detail" :class="{theater:big}" aria-labelledby="screenTitle" @cancel.prevent="dismiss" @close="emit('done')" @click.self="dismiss" tabindex="-1">
  <div class="detailBody">
   <header class="modalHead">
    <button v-if="trail.length" class="ic trailBack" title="이전 장면으로" aria-label="이전 장면으로" @click="back"><Icon name="corner"/></button>
    <span class="badge">{{item.id}}</span><h2 id="screenTitle">{{item.name}}</h2>
    <span class="sep"></span>
    <span class="metaText wide">{{journey||groupName[item.group]}}</span>
    <template v-if="place>=0">
     <button class="ic" title="이전 화면 (←)" aria-label="이전 화면" :disabled="!place" @click="nav(-1)"><Icon name="left"/></button>
     <span class="fraction">{{place+1}} / {{group.length}}</span>
     <button class="ic" title="다음 화면 (→)" aria-label="다음 화면" :disabled="place===group.length-1" @click="nav(1)"><Icon name="right"/></button>
    </template>
    <button v-else class="textButton" @click="nav(0)">목록으로 복귀</button>
    <button class="ic outline close" aria-label="상세 닫기" title="닫기 (Esc)" @click="dialog.close()"><Icon name="x"/></button>
   </header>
   <div class="inspect" ref="scroll">
    <section class="workbench">
     <div class="toolrow">
      <div class="switcher">
       <button :aria-pressed="compare==='ue'" @click="setCompare('ue')"><Icon :name="item.kind==='film'?'film':item.kind==='web'?'pointer':'panel'"/>현재 UE</button>
       <template v-if="item.other">
        <button :aria-pressed="compare==='ref'" @click="setCompare('ref')">참고 화면</button>
        <button :aria-pressed="compare==='pair'" @click="setCompare('pair')"><Icon name="columns"/>나란히</button>
       </template>
      </div>
      <span class="sep"></span>
      <button class="ic" title="처음 상태로" aria-label="처음 상태로" @click="reset"><Icon name="refresh"/></button>
      <button class="ic" title="화면 확대" aria-label="화면 확대" :disabled="compare==='ref'" :aria-pressed="zoom" @click="zoom=!zoom"><Icon :name="zoom?'unzoom':'zoom'"/></button>
      <button class="ic" :title="big?'정보 함께 보기':'크게 보기'" :aria-label="big?'정보 함께 보기':'크게 보기'" @click="expand"><Icon :name="big?'shrink':'expand'"/></button>
     </div>
     <Stage :key="serial" ref="stage" :item="item" :start="seed" :v="v" :reel="reel" :playing="playing" :compare="compare" :zoom="zoom"
      @inside="inner" @go="go" @variant="variant" @close="dismiss" @expand="expand" @reset="reset"/>
     <div class="underStage">
      <template v-if="compare!=='ref'">
       <div class="variants">
        <button v-for="(choice,n) in choices" :key="n" :aria-pressed="v===n" @click="variant(n)">{{choice}}</button>
        <span class="sep"></span>
        <select v-if="bars" aria-label="재연 사례" :value="num" @change="switchFilm(+$event.target.value)">
         <option v-for="r in cases" :key="r.id" :value="r.number">{{r.id}} · {{r.name}}</option>
        </select>
        <span v-else-if="at==='A10'&&v>=3" class="smallLabel">8GB PC · 실제 캡처</span>
        <span v-else class="smallLabel"><i class="typeDot" :class="item.kind"></i>{{labels[item.kind]}}</span>
       </div>
       <div class="actions" v-if="item.actions.length">
        <span>장면 이동</span>
        <button v-for="[target,label,key] of item.actions" :key="target" :aria-label="label" :aria-keyshortcuts="key==='Esc'?'Escape':key" @click="go(target)"><kbd v-if="key">{{key}}</kbd>{{label}}</button>
       </div>
       <p v-if="at==='A10'&&v>=3" class="hint"><Icon name="info"/><span>경계선을 움직여 안내 글씨와 작업복을 비교하세요. 8GB PC에서 1280×720 창으로 촬영했으며, 오른쪽 위 FPS는 촬영 순간의 값입니다.</span></p>
       <p v-else class="hint"><Icon name="info"/><span>{{item.guide}}<template v-if="item.kind==='film'"> <b>사고 시각 {{reel.impact.toFixed(2)}}초</b></template></span></p>
      </template>
      <template v-else>
       <p class="hint"><Icon name="info"/>SafeFactory에서 가져온 비교용 정지 화면입니다. ‘현재 UE’를 누르면 체험으로 돌아갑니다.</p>
      </template>
     </div>
    </section>
    <aside class="inspector">
     <div class="detailsForm" ref="aside">
      <div class="sectionTop"><h3>선택할 항목</h3><button class="textButton" @click="selectBoth(at)">{{pick.ui&&pick.ux?'둘 다 해제':'둘 다 선택'}}</button></div>
      <label class="optionRow" v-for="k in ['ui','ux']" :key="k" :class="{on:pick[k]}">
       <input type="checkbox" v-model="pick[k]"><span><strong>{{k==='ui'?'UI 디자인':'UX 동작'}}</strong>{{k==='ui'?item.design:item.behavior}}</span>
      </label>
      <section v-if="item.measurements" class="delta fpsNote">
       <table>
        <caption>S20 목재 연마실 · 평균 FPS</caption>
        <thead><tr><th scope="col">화질</th><th scope="col">정지</th><th scope="col">걷기</th><th scope="col">회전</th></tr></thead>
        <tbody>
         <tr v-for="row in item.measurements" :key="row.mode" :class="{defaultMode:row.mode==='화질 우선'}">
          <th scope="row">{{row.mode}}<small>{{row.size}}</small></th>
          <td>{{row.still.toFixed(1)}}</td><td>{{row.walk.toFixed(1)}}</td><td>{{row.pan.toFixed(1)}}</td>
         </tr>
        </tbody>
       </table>
       <p>Iris Xe · 메모리 8GB에서 측정한 구간 평균입니다. 기본은 화질 우선입니다. 움직임이 끊기면 균형을 선택하세요.</p>
      </section>
      <section v-if="item.other" class="delta">
       <div class="sectionTop"><h4>참고 프로젝트와 비교</h4><button class="textButton" @click="setCompare(compare==='pair'?'ue':'pair')"><Icon name="columns"/>{{compare==='pair'?'현재 UE':'나란히'}}</button></div>
       <p>{{item.delta}}</p>
      </section>
      <section v-if="item.kind==='film'" class="delta caseInfo">
       <h4>{{reel.id}} · {{reel.name}}</h4><p>{{reel.site}} · {{reel.area}} · {{reel.category}}</p>
       <button v-if="!item.number" class="textButton" @click="go(reel.id)">이 사례만 선택하기 <Icon name="arrow"/></button>
      </section>
      <label class="note"><b>메모</b><small>선택 사항</small><textarea v-model="pick.note" maxlength="1500" rows="3" placeholder="예) 안내 글씨를 조금 더 크게"></textarea></label>
      <details class="sources" :key="at">
       <summary><Icon name="code"/>관련 소스 파일 <Icon name="down"/></summary>
       <button v-for="src in item.source" :key="src" title="경로 복사" @click="copy(src,'파일 경로를 복사했습니다.')">{{src}}<Icon name="copy"/></button>
      </details>
     </div>
     <div class="basketBase"><button class="primary" @click="emit('basket')"><Icon name="inbox"/>선택 목록 <b class="counter">{{selected.length}}</b><span class="sep"></span><Icon name="right"/></button></div>
    </aside>
   </div>
   <div v-if="toast" role="status" class="toast">{{toast}}</div>
  </div>
 </dialog>
</template>
