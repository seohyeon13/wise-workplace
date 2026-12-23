<script setup>
import {computed,ref,onMounted,onBeforeUnmount,nextTick,watch} from 'vue'
import {Config, PixelStreaming} from '@epicgames-ps/lib-pixelstreamingfrontend-ue5.8'
import {api,aiDestination,fullscreen,readPref,setPref} from './api'
import {measureFrames} from './frames'
import {fitStream} from './viewport'
import {pointerMode,movePanelPointer} from './fieldPointer'
import Icon from './Icon.vue'
import VolumeControl from './VolumeControl.vue'
import './live.css'
const props=defineProps({game:Object,loadingLabel:String,sound:Boolean,volume:Number,aiProvider:String})
const emit=defineEmits(['leave','result','sound','volume'])
const surface=ref(),entry=ref()
const large=ref(!!document.fullscreenElement)
function resizeMode(){large.value=!!document.fullscreenElement}
const state=ref(props.game),view=computed(()=>state.value.view||{})
const focus=ref(false),videoReady=ref(false),connected=ref(false),rejected=ref(false)
const streamProblem=ref(''),bar=ref(false),ending=ref(''),draft=ref('')
const error=computed(()=>state.value.error||streamProblem.value)
// The last case can be saved before the player closes its explanation.
const finalResult=computed(()=>view.value.finish&&!view.value.practice)
const practiceResult=computed(()=>view.value.finish&&view.value.practice&&state.value.assessment)
const loadingTitle=computed(()=>{
  if(ending.value==='home')return '시작 화면으로 돌아갑니다'
  if(error.value)return '연결이 끊겼습니다'
  if(ending.value==='result'||finalResult.value)return '점검 결과를 불러옵니다'
  return props.loadingLabel
})
const showing=ref(false)
const canPresent=computed(()=>!!(view.value.ready&&videoReady.value&&connected.value&&!ending.value&&!finalResult.value))
const ready=computed(()=>canPresent.value&&showing.value)
const meter=ref(readPref('meter',false)===true),fps=ref(null),visible=ref(!document.hidden)
const measuring=computed(()=>meter.value&&ready.value&&visible.value&&!bar.value&&!error.value)
watch(meter,on=>setPref('meter',on))
watch(measuring,(on,_,cleanup)=>{
  fps.value=null
  const v=on&&surface.value?.querySelector('video')
  if(v)cleanup(measureFrames(v,value=>{fps.value=value}))
})
let cancelFrames=()=>{}
// The state link and decoded images travel independently. Do not reveal
// a frame that was already in the browser when the ready notice arrived.
watch(canPresent,(allow)=>{
  cancelFrames()
  showing.value=false
  if(!allow||closed)return
  const v=surface.value?.querySelector('video')
  if(!v)return
  let count=0,handle=0,previous=v.currentTime,stopped=false
  const frames=typeof v.requestVideoFrameCallback==='function'
  const request=()=>frames?v.requestVideoFrameCallback(draw):requestAnimationFrame(draw)
  function draw(){
    if(closed||stopped||!canPresent.value)return
    if(v.readyState>=2&&(frames||v.currentTime!==previous)){
      previous=v.currentTime
      if(++count>=2){showing.value=true;return}
    }
    handle=request()
  }
  handle=request()
  cancelFrames=()=>{
    stopped=true
    if(frames)v.cancelVideoFrameCallback(handle)
    else cancelAnimationFrame(handle)
  }
})
// Page 1 is the native notebook. Use its actual save and resume data in
// the browser so that returning from a subpage restores the same two columns.
const sheet=computed(()=>ready.value&&view.value.page===1&&view.value.notes||null)
const noteItems=computed(()=>{
  const note=sheet.value
  if(!note)return []
  const choices=view.value.course?[['4','조작과 채점 기준']]:[
    ['1','새 점검 시작'], ['2','자유 탐방'], ['3','사례별 연습'], ['4','조작과 채점 기준'],
  ]
  if(note.records)choices.push(['5',note.saved?'저장된 기록':'이번 점검 기록'])
  if(note.resume)choices.unshift(['6','이어하기',note.resume.replace(/^이어하기\s*·\s*/,'')])
  return choices
})
let reopenMenu=false,noteTimer
const choosing=ref(false)
async function choosePage(text,back=false){
  if(!sheet.value||choosing.value||ending.value||closed)return
  choosing.value=true
  reopenMenu=back
  clearTimeout(noteTimer)
  noteTimer=setTimeout(()=>{choosing.value=false;reopenMenu=false},3000)
  const accepted=await control('noteChoice',{text})
  if(!accepted){clearTimeout(noteTimer);choosing.value=reopenMenu=false}
}
watch(()=>!!sheet.value,async shown=>{
  inputs()
  clearTimeout(noteTimer)
  choosing.value=false
  if(shown){
    await nextTick()
    menu.value?.querySelector('.ue-note-list button')?.focus({preventScroll:true})
    return
  }
  const back=reopenMenu
  reopenMenu=false
  if(!ready.value||closed)return
  if(back&&view.value.page===0&&!bar.value){
    await toggleMenu()
    menu.value?.querySelector('.ue-notebook')?.focus({preventScroll:true})
  }else surface.value?.focus({preventScroll:true})
})
const pointer=computed(()=>pointerMode(view.value,focus.value,bar.value||sheet.value))
const panelPoint=ref(null)
const stage=computed(()=>!connected.value?1:videoReady.value?3:2)
const menu=ref(),opening=ref(false)
let intentionalRelease=false,resumeCapture=false,lockTimer
let ps,config,tick,deadline,promptTimer
let serial=0,applied=0,chain=Promise.resolve()
let closed=false,dropCount=0,composing=false,dirty=false,stamp='',waiting=false
const call=(mode,fields={})=>api('native',{id:props.game.id,mode,...fields})
async function control(mode,fields={}){
  if(closed)return
  try{
    const n=++serial
    const task=()=>call(mode,fields)
    const request=mode==='tick'?task():chain.then(task,task)
    if(mode!=='tick')chain=request.catch(()=>{})
    const s=await request
    if(!closed&&s.id===props.game.id&&n>applied){
      applied=n
      state.value=s
      if(finalResult.value&&s.assessment)result()
      else if(!s.running&&!ending.value&&!s.error)leave()
    }
    dropCount=0
    return s
  }catch(e){
    if(e.status===409||++dropCount>6)streamProblem.value=e.message
  }
}
const fitViewport=fitStream()
async function poll(){
  if(closed||ending.value)return
  const v=surface.value?.querySelector('video')
  if(connected.value&&!document.hidden)fitViewport(v,surface.value,ps,performance.now())
  if(!videoReady.value&&connected.value&&v&&v.readyState>=2&&v.currentTime>0){
    videoReady.value=true
    useLocalPlayout()
    rejected.value=false
    await control((bar.value||document.hidden)?'pause':'playing')
    applySound()
  }else await control('tick')
  if(!closed&&!ending.value)tick=setTimeout(poll,ready.value?155:280)
}
function applySound(){
  if(!ps)return
  const audio=ps._webRtcController?.streamController?.audioElement
  if(!audio)return
  audio.volume=props.volume/100
  audio.muted=!props.sound||!ready.value||bar.value||document.hidden
  if(!audio.muted&&audio.paused) audio.play().catch(()=>{})
}
function play(){
  if(!ps)return
  rejected.value=false
  ps.play()
  applySound()
}
function saveEvent(name,fn){
  const listener=e=>{if(!closed)fn(e)}
  ps.addEventListener(name,listener)
}
function useLocalPlayout(){
  // The media never leaves this workstation. Do not add a remote network's
  // playout buffer to camera turns and other controls. Browser minimums apply.
  const pc=ps?._webRtcController?.peerConnectionController?.peerConnection
  for(const r of pc?.getReceivers?.()||[]){
    if(r.track?.kind!=='video')continue
    try{
      if('jitterBufferTarget' in r)r.jitterBufferTarget=0
      else if('playoutDelayHint' in r)r.playoutDelayHint=0
    }catch{}
  }
}
function connect(){
  config=new Config({useUrlParams:false,initialSettings:{
    ss:props.game.url,AutoConnect:false,AutoPlayVideo:true,StartVideoMuted:true,
    TimeoutIfIdle:false,MatchViewportRes:false,HoveringMouse:false,KeyboardInput:false,
    MouseInput:false,TouchInput:false,GamepadInput:false,UseMic:false,UseCamera:false,
    WaitForStreamer:true,StreamerAutoJoinInterval:1000,MaxReconnectAttempts:110
  }})
  ps=new PixelStreaming(config,{videoElementParent:surface.value})
  saveEvent('webRtcConnected',()=>{connected.value=true;streamProblem.value='';useLocalPlayout()})
  saveEvent('webRtcDisconnected',()=>{
    connected.value=false;videoReady.value=false
    if(!ending.value)control('pause')
  })
  saveEvent('playStreamRejected',()=>{rejected.value=true})
  saveEvent('playStreamError',()=>{rejected.value=true})
  saveEvent('webRtcFailed',()=>{streamProblem.value='게임 화면에 연결할 수 없습니다. 다시 연결해 주세요.'})
  ps.connect()
  poll()
  deadline=setTimeout(()=>{if(!ready.value&&!closed)streamProblem.value='연결이 지연되고 있습니다. 같은 현장에 다시 연결해 주세요.'},110000)
}
function release(temporary=false){
  clearTimeout(lockTimer)
  if(surface.value&&document.pointerLockElement===surface.value){
    resumeCapture=temporary
    intentionalRelease=true
    document.exitPointerLock()
  }
}
function returnToField(){
  if(!resumeCapture||view.value.page!==0||bar.value||sheet.value||view.value.pod||
     opening.value||!ready.value||!surface.value||error.value)return
  resumeCapture=false
  if(document.hidden||!document.hasFocus()||document.pointerLockElement)return
  // A browser may require another click after an explicit Escape. Leave
  // the normal click handler available and never retry on blur or a timer.
  try{surface.value.requestPointerLock?.()?.catch?.(()=>{})}catch{}
}
function inputs(){
  if(!config||closed)return
  const mouse=pointer.value==='browser'
  if(mouse)release(!!(bar.value||sheet.value||view.value.pod))
  if(config.isFlagEnabled('HoveringMouse')!==mouse)config.setFlagEnabled('HoveringMouse',mouse)
  const keyboard=ready.value&&!(opening.value||bar.value||sheet.value||view.value.pod||error.value)
  if(config.isFlagEnabled('KeyboardInput')!==keyboard)config.setFlagEnabled('KeyboardInput',keyboard)
  const mouseInput=ready.value&&!bar.value&&!sheet.value&&!opening.value&&!error.value
  if(config.isFlagEnabled('MouseInput')!==mouseInput)config.setFlagEnabled('MouseInput',mouseInput)
  if(mouseInput&&!mouse)returnToField()
}
function menuTabs(e){
  const buttons=Array.from(menu.value?.querySelectorAll('button:enabled,input:enabled')||[])
  if(!buttons.length)return
  const at=buttons.indexOf(document.activeElement)
  e.preventDefault()
  buttons[(at+(e.shiftKey?-1:1)+buttons.length)%buttons.length].focus()
}
async function notebook(){
  if(!bar.value||!view.value.notebook||opening.value)return
  opening.value=true
  try{
    // Submit while paused. The native queue only dispatches on resume.
    const accepted=await control('notebook')
    if(!accepted||!accepted.running||closed||ending.value)return
    await toggleMenu()
  }finally{opening.value=false;inputs()}
}
async function toggleMenu(){
  if(!ready.value||ending.value||error.value)return
  clearTimeout(lockTimer)
  bar.value=!bar.value
  inputs()
  applySound()
  if(bar.value)nextTick(()=>menu.value?.querySelector('.ue-primary')?.focus())
  await control(bar.value||document.hidden?'pause':'playing')
  if(!bar.value){
    if(view.value.pod)entry.value?.focus()
    else surface.value?.focus({preventScroll:true})
  }
}
function activate(){
  if(closed)return
  applySound()
  if(view.value.pod)window.requestAnimationFrame(()=>entry.value?.focus({preventScroll:true}))
}
function panelMove(e){
  if(pointer.value!=='panel'||!ready.value||document.pointerLockElement!==surface.value)return
  const pt=movePanelPointer(ps?._webRtcController?.mouseController,
    surface.value.querySelector('video'),e.movementX,e.movementY,!panelPoint.value)
  if(pt)panelPoint.value=pt
}
function panelDown(e){
  // Never click a button at the camera's last (invisible) position.
  if(focus.value&&view.value.pointer&&!panelPoint.value&&pointer.value!=='browser'){
    e.stopImmediatePropagation()
    e.preventDefault()
  }
}
function lockChanged(){
  const hadFocus=focus.value
  focus.value=!!surface.value&&document.pointerLockElement===surface.value
  clearTimeout(lockTimer)
  const userReleased=hadFocus&&!focus.value&&!intentionalRelease
  intentionalRelease=false
  // Browsers may consume Escape when the mouse is captured. Suppress the
  // fallback for a lost tab, a programmed release or a new dialog.
  if(userReleased&&canOpenMenu()){
    lockTimer=setTimeout(()=>{
      if(!closed&&!focus.value&&document.hasFocus()&&canOpenMenu())toggleMenu()
    },200)
  }
}
function canOpenMenu(){
  return ready.value&&!bar.value&&!opening.value&&!error.value&&!view.value.pod&&
    !document.hidden&&(view.value.menuKey??view.value.page===0)
}
function key(e){
  if(!ready.value)return
  if(e.isComposing||composing||e.keyCode===229)return
  if(sheet.value){
    const digit=e.key.length===1&&noteItems.value.some(item=>item[0]===e.key)
    if(digit||e.key==='Escape'||e.key==='F10'||e.code==='KeyE'||e.key==='Backspace'){
      e.preventDefault();e.stopImmediatePropagation()
      if(!e.repeat)choosePage(digit?e.key:'close',e.key==='F10')
    }
    return
  }
  if(e.key==='F10'||(e.key==='Escape'&&(bar.value||canOpenMenu()))){
    e.stopImmediatePropagation();e.preventDefault()
    if(!e.repeat&&!opening.value)toggleMenu()
    return
  }
  if(bar.value||opening.value)return
  // On the last confirmation, a saved exam can open directly without
  // asking older game builds to render their notebook first.
  const confirm=!e.repeat&&view.value.page===10&&!view.value.practice&&state.value.assessment&&
    (e.code==='KeyE'||e.key==='Enter'||e.code==='Space')
  if(confirm||(e.code==='KeyB'&&practiceResult.value)){
    e.preventDefault();e.stopImmediatePropagation();result();return
  }
  if(!e.repeat)applySound()
  if(view.value.pod&&e.key==='Escape'&&!e.isComposing){
    e.stopImmediatePropagation();e.preventDefault()
    clearTimeout(promptTimer)
    control('back')
  }
}
function submit(e){
  if(e.isComposing||composing||e.keyCode===229)return
  e.preventDefault()
  message()
}
function message(){
  if(view.value.waiting||composing||waiting)return
  const text=draft.value.trim()
  if(!text)return
  waiting=true
  clearTimeout(promptTimer)
  dirty=false
  stamp=draft.value=''
  control('send',{text}).finally(()=>setTimeout(()=>{waiting=false},380))
}
function edit(e){
  draft.value=e.target.value
  dirty=true
  clearTimeout(promptTimer)
  if(!composing)promptTimer=setTimeout(async()=>{
    if(!view.value.pod||closed||waiting)return
    const text=draft.value
    await control('edit',{text})
    if(draft.value===text){dirty=false;stamp=text}
  },120)
}
function onVisibility(){
  visible.value=!document.hidden
  if(closed||ending.value)return
  if(document.hidden)blur()
  if(connected.value&&videoReady.value)control((bar.value||document.hidden)?'pause':'playing')
  applySound()
}
function blur(){resumeCapture=false;clearTimeout(lockTimer);if(ready.value&&!closed)control('blur')}
function reload(){window.location.reload()}
function result(){if(state.value.assessment)leave(state.value.assessment)}
async function leave(id=''){
  if(ending.value)return
  ending.value=id?'result':'home'
  release()
  clearTimeout(tick)
  try{await call('end')}catch{}
  if(id)emit('result',id)
  else emit('leave')
}
watch([()=>props.sound,()=>props.volume],applySound)
watch(pointer,()=>{panelPoint.value=null;inputs()})
watch(()=>view.value.page,()=>{panelPoint.value=null})
watch(ready,shown=>{
  inputs();applySound()
  if(shown&&view.value.pod)nextTick(()=>entry.value?.focus({preventScroll:true}))
})
watch(()=>view.value.pod,async pod=>{
  inputs()
  if(!pod){dirty=composing=false;draft.value=stamp='';clearTimeout(promptTimer);return}
  draft.value=stamp=view.value.prompt||''
  await nextTick()
  entry.value?.focus({preventScroll:true})
})
watch(()=>view.value.prompt,v=>{
  if(!view.value.pod||composing||dirty||waiting||v===stamp)return
  stamp=draft.value=v||''
})
onMounted(()=>{
  window.addEventListener('keydown',key,true)
  window.addEventListener('blur',blur)
  document.addEventListener('visibilitychange',onVisibility)
  document.addEventListener('fullscreenchange',resizeMode)
  document.addEventListener('pointerlockchange',lockChanged)
  document.addEventListener('mousemove',panelMove,true)
  connect()
})
onBeforeUnmount(()=>{
  closed=true
  cancelFrames()
  clearTimeout(noteTimer);clearTimeout(lockTimer);clearTimeout(tick);clearTimeout(deadline);clearTimeout(promptTimer)
  window.removeEventListener('keydown',key,true)
  window.removeEventListener('blur',blur)
  document.removeEventListener('visibilitychange',onVisibility)
  document.removeEventListener('fullscreenchange',resizeMode)
  document.removeEventListener('pointerlockchange',lockChanged)
  document.removeEventListener('mousemove',panelMove,true)
  release()
  if(config){
    config.setFlagEnabled('KeyboardInput',false)
    config.setFlagEnabled('MouseInput',false)
  }
  // Detach both media sinks as well as closing the signalling connection.
  // A new visit must not keep the previous decoder or its last frames alive.
  const video=surface.value?.querySelector('video')
  const audio=ps?._webRtcController?.streamController?.audioElement
  ps?.disconnect()
  for(const medium of [video,audio]){
    if(!medium)continue
    medium.pause()
    medium.srcObject=null
  }
})
</script>
<template>
  <main class="ue-stage" :class="{'field-active':view.page===0}" aria-label="슬기로운 현장생활 실시간 현장" @contextmenu.prevent>
    <div class="ue-frame" :class="{loading:!ready||ending||error}" :inert="!ready||ending||!!error||bar||!!sheet">
      <div ref="surface" class="ue-canvas" tabindex="-1" @pointerdown.capture="activate"
        @mousedown.capture="panelDown" @dblclick.capture="panelDown"/>
      <svg v-if="panelPoint&&pointer==='panel'" aria-hidden="true" class="ue-panel-pointer"
        :style="{transform:'translate('+panelPoint.x+'px,'+panelPoint.y+'px)'}" viewBox="0 0 22 28">
        <path d="M1 1 20 17 12 17 16 25 12 27 8 18 1 24Z" fill="white" stroke="#081721" stroke-width="1.8" stroke-linejoin="round"/>
      </svg>
      <input v-if="view.pod&&!bar&&ready" class="ue-compose" aria-label="포드에게 질문"
          :style="{transform: 'scale(' + (view.podScale || 1) + ')'}"
        type="text" autocomplete="off" maxlength="500" spellcheck="false" ref="entry"
        :title="view.case&&aiProvider?'질문과 현장 기록이 '+aiDestination(aiProvider)+' 전송될 수 있습니다. 개인정보는 입력하지 마세요.':undefined"
        :value="draft" :readonly="view.waiting" @input="edit"
        @compositionstart="composing=true" @compositionend="e=>{composing=false;edit(e)}"
        @keydown.enter="submit"
        :placeholder="view.waiting?'포드가 확인 중이에요…':view.case?'현장에 대해 질문하세요':'길 찾기나 탐방 방법을 물어보세요'">
      <button v-if="ready&&practiceResult&&!bar" class="ue-finish" @click="result">
        <kbd>B</kbd> 연습 결과 <Icon name="arrow" size="18"/>
      </button>
    </div>
    <aside v-if="!ready||ending||error" class="ue-load" :class="{commuting:!ending&&!error}" role="status" aria-live="polite">
      <div class="ue-journey">
        <h2>{{loadingTitle}}</h2>
        <p v-if="error">{{error}}</p>
        <div v-else-if="!ending" class="ue-line" aria-hidden="true"><i :style="{width:(stage*32)+'%'}"/></div>
        <button v-if="!ending&&(rejected||error)" class="ue-retry" @click="error?reload():play()">{{error?'다시 연결':'화면 재생'}}</button>
      </div>
      <button v-if="!ending" type="button" class="ue-load-home" @click="leave()"><Icon name="back" size="19"/>{{error?'시작 화면으로':'홈으로 돌아가기'}}</button>
    </aside>
    <button v-else-if="!bar&&!focus&&!view.pod&&!sheet" class="ue-menu-trigger" title="현장 메뉴 열기 (Esc)" @click="toggleMenu" aria-label="현장 메뉴"><span>Esc</span> 메뉴</button>
    <span v-if="measuring&&!sheet" class="ue-fps">{{fps??'–'}} FPS</span>
    <div v-if="(bar||sheet)&&ready&&!error" class="ue-pause" :class="{expanded:sheet}" @click.self="sheet?choosePage('close'):toggleMenu()">
      <section role="dialog" aria-modal="true" aria-label="현장 메뉴" ref="menu" @keydown.tab="menuTabs">
        <div class="ue-pause-main">
          <h2><Icon name="pause" size="27"/>현장 메뉴</h2>
          <button class="ue-primary" aria-label="계속하기" @click="sheet?choosePage('close'):toggleMenu()">계속하기 <kbd>Esc</kbd></button>
          <button class="ue-notebook" :disabled="!sheet&&(!view.notebook||opening)" :aria-expanded="!!sheet"
              @click="sheet?choosePage('close',true):notebook()" :aria-describedby="!sheet&&!view.notebook?'notebook-note':undefined">
            현장 수첩 <Icon :name="sheet?'back':'arrow'" size="37"/>
          </button>
          <p v-if="!sheet&&!view.notebook" id="notebook-note">걸어서 이동할 수 있을 때 수첩을 열 수 있습니다.</p>
          <button v-if="state.assessment" class="ue-secondary" @click="result">점검 결과 보기</button>
          <button class="ue-secondary" @click="leave()">시작 화면으로</button>
        </div>
        <div v-if="sheet" class="ue-note-list" role="group" aria-label="현장 수첩">
          <button v-for="[n,label,detail] in noteItems" :key="n" :class="{resume:n==='6'}" @click="choosePage(n)"
              :aria-keyshortcuts="n" :disabled="choosing">
            <span>{{label}}<small v-if="detail">{{detail}}</small></span><Icon name="arrow" size="25"/>
          </button>
        </div>
        <div class="ue-group">
          <button type="button" :aria-pressed="sound" aria-label="현장 소리" @click="emit('sound')">
            <Icon :name="sound?'sound':'mute'" size="23"/>현장 소리 <strong>{{sound?'켜짐':'꺼짐'}}</strong>
          </button>
          <VolumeControl :value="sound?volume:0" @change="emit('volume',$event)"/>
          <label><Icon name="gauge" size="23"/>FPS 표시<input type="checkbox" aria-label="FPS 표시" v-model="meter"><strong>{{meter?'켜짐':'꺼짐'}}</strong></label>
          <button @click="fullscreen" :aria-label="large?'전체화면 끄기':'전체화면 켜기'" :aria-pressed="large">
            <Icon name="screen" size="23"/>전체화면 <strong>{{large?'켜짐':'꺼짐'}}</strong>
          </button>
        </div>
      </section>
    </div>
  </main>
</template>
