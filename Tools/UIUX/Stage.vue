<script setup>
import {ref,computed,onMounted,onBeforeUnmount,watch,nextTick} from 'vue'
import {thumbs,sample,photo,movie,notify,preview,prefs,refPics} from './model.js'
const props=defineProps({item:Object,v:Number,reel:Object,playing:Boolean,compare:String,zoom:Boolean,start:Object})
const emit=defineEmits(['go','inside','close','expand','variant','reset'])
const frame=ref(null),film=ref(null),slot=ref(null),field=ref(null)
const position=ref(45),text=ref(''),paused=ref(true),silent=ref(prefs.silent??true),at=ref(0),fail=ref(''),ready=ref(false)
const poster=ref(true)
const id=computed(()=>props.item.id)
const idx=computed(()=>props.v)
const quality=computed(()=>id.value==='A10'&&idx.value>=3)
const web=computed(()=>props.item.kind==='web'&&!quality.value)
const leftShot=computed(()=>quality.value?(idx.value===3?'quality:performance':'quality:balanced'):'before:'+props.reel.id+'Peak')
const rightShot=computed(()=>quality.value?(idx.value===3?'quality:balanced':'quality:clear'):'now:'+props.reel.id+'Peak')
const leftLabel=computed(()=>quality.value?(idx.value===3?'기존 · 960×540':'균형 · 1088×612'):'적용 전')
const rightLabel=computed(()=>quality.value?(idx.value===3?'균형 · 1088×612':'화질 우선 · 1280×720'):'적용 후')
const isFilm=computed(()=>props.item.kind==='film')
const comparison=computed(()=>isFilm.value&&(id.value==='B02'?idx.value===0:idx.value===2))
const frozen=computed(()=>id.value==='B03'&&idx.value===0)
const actualFilm=computed(()=>isFilm.value&&!comparison.value&&!frozen.value)
const key=computed(()=>{
 const k=props.item.shots?.[props.v]?.key
 if(!k)return ''
 const m=k.match(/^case(\d*):(\w+)$/)
 if(!m)return k
 return 'now:'+(m[1]?'S'+m[1]:props.reel.id)+m[2]
})
function showError(reason){fail.value=reason||'화면을 불러오지 못했습니다.'}
function navigate(target,v=0,number,play=false){emit('go',target,v,number,play)}
function variant(v){emit('variant',v)}
let observer,alive=true
const width=ref(1280),height=ref(720)
function fit(){
 if(!slot.value)return
 const {clientWidth:w,clientHeight:h}=slot.value
 if(!w||!h)return
 const unit=props.zoom?Math.max(1,Math.min(w/1280,h/720)*1.55):Math.min(w/1280,h/720)
 width.value=Math.floor(1280*unit)
 height.value=Math.floor(720*unit)
}
function loadWeb(){
 if(!frame.value||!alive)return
 const win=frame.value.contentWindow
 const doc=win.document
 if(!doc.getElementById('app')||win.preview)return
 const ensure=fn=>(...args)=>{if(alive)fn(...args)}
 win.preview={
  ...props.start,sample,prefs,shot:false,
  back:photo('u:Press'),movie,still:code=>photo('still:'+code),
  inside:ensure((...args)=>emit('inside',...args)),go:ensure(navigate),
  close:ensure(()=>emit('close')),expand:ensure(()=>emit('expand')),notify:ensure(notify),
  ready:ensure(()=>ready.value=true),error:ensure(showError)
 }
 const pack=preview()
 const css=doc.createElement('style')
 css.textContent=pack.css+pack.font
 doc.head.append(css)
 const script=doc.createElement('script')
 script.textContent=pack.js
 doc.body.append(script)
}
function begin(){
 const v=film.value
 if(!v)return
 v.muted=silent.value
 const clip=id.value!=='B03'&&idx.value===1
 at.value=clip?Math.max(0,props.reel.impact-1.35):0
 v.currentTime=at.value
 if(props.playing||clip){v.focus({preventScroll:true});v.play().catch(()=>{})}
 ready.value=true
}
function toggle(){
 if(!actualFilm.value){
   if(isFilm.value)navigate(id.value,id.value==='B02'?1:id.value==='B03'?1:0,props.reel.number,true)
   return
 }
 const v=film.value
 if(v?.paused)v.play().catch(()=>notify('동영상을 재생할 수 없습니다.'))
 else v?.pause()
}
function finishMovie(){
 paused.value=true
 poster.value=true
 if(actualFilm.value&&id.value!=='B02')navigate('B04',0,props.reel.number)
}
function mute(){
 silent.value=!silent.value
 prefs.silent=silent.value
 film.value.muted=silent.value
}
function seek(event){
 at.value=Number(event.target.value)
 poster.value=false
 film.value.currentTime=at.value
}
function time(s){return Math.floor(s/60)+':'+String(Math.floor(s)%60).padStart(2,'0')}
const questions=['어디를 먼저 확인할까?','작업자에게 뭘 물어볼까?','어떤 점이 위험해?']
function fill(question){text.value=question;field.value.focus()}
function submit(){
 const question=text.value.trim()
 if(!question){field.value.focus();return}
 variant(/가는 길|어디로|지도|길 찾기/.test(question)?3:2)
 if(question!==questions[0])notify('실제 현장에서 촬영한 답변 예시입니다. 입력한 내용은 전송되지 않습니다.')
}
function bounds([x,y,w,h]){return {left:x/12.8+'%',top:y/7.2+'%',width:w/12.8+'%',height:h/7.2+'%'}}
const hotspots=computed(()=>{
 const current=props.item.actions.filter(a=>a[3])
 if(id.value==='F01'&&idx.value!==0)return []
 if(id.value==='D01'&&idx.value===1)return [current[0],['C05','대화 마치기','E',current[1][3]]]
 if(id.value==='D06'&&idx.value!==0)return []
 return current
})
function choose(n){
 const answers=[2,1,3]
 const question=id.value==='D04'?0:idx.value
 if(answers[question]===n)navigate(['D05','E03','D06'][question],question===2?2:0)
 else if(question===0)navigate('D04')
 else notify('오답 예시 · 1점 감점 후 같은 문항에서 다시 선택합니다.')
}
function plant(n){
 if(idx.value===0){if(n>=1&&n<=6)variant(n);return}
 const item=sample.catalogue.plants[idx.value-1].choices[n-1]
 if(item)navigate('S'+String(item).padStart(2,'0'),0,item,true)
}
function press(key){
 if(isFilm.value&&['Space','Enter','R'].includes(key))return true
 if(id.value==='C06'&&idx.value===0&&key==='6'){navigate('C01');return true}
 if(id.value==='F05'&&idx.value===1&&key==='1'){variant(2);return true}
 if(id.value==='C03'&&key==='Esc'){navigate('C01');return true}
 if(id.value==='D01'&&key==='Esc'){navigate('C05');return true}
 if(id.value==='D01'&&idx.value===1&&key==='E'){navigate('C05');return true}
 if(id.value==='F01'&&idx.value===1&&key==='E'){navigate('F02');return true}
 if(['D03','D04'].includes(id.value)&&['1','2','3'].includes(key)){choose(+key);return true}
 if(id.value==='D02'&&idx.value===1&&key==='Enter'){variant(2);return true}
 if(id.value==='B04'&&key==='Enter'){navigate('C02');return true}
 if(id.value==='I01'&&!idx.value&&key==='Enter'){navigate('C01');return true}
 if(id.value==='I01'&&idx.value===1&&key==='Esc'){variant(0);return true}
 if(id.value==='I02'&&'123456'.includes(key)){plant(+key);return true}
 if(id.value==='F07'&&key==='H'){variant(idx.value===3?2:3);return true}
 if(id.value==='F03'){
  const i=idx.value
  if(key==='E'){
   if(i===16)navigate('F04')
   else variant(i===0?1:i===1?2:i===15?16:i>=13?15:i)
   return true
  }
  if(key==='V' && i>=2 && i<=14){
   variant(i===13?14:i===14?13:i===3?4:i===4?2:3)
   return true
  }
  if(key==='D' && i>=2 && i<=7){variant(i<5?5:8);return true}
  if(key==='A' && i>=8 && i<=10){variant(10);return true}
  if(i===0)return key==='W'||key==='R'||key==='F'
  if(key==='W'){
   if(i===16)navigate('F04')
   else if(i<13||i===15)variant(i<2?i+1:i<5?5:i+1)
   return true
  }
  if(key==='R' && i<13){variant(2);return true}
 }
 if(id.value==='C09'&&key==='V'){variant(idx.value===1?0:1);return true}
 return false
}
defineExpose({press,choose,plant})
onMounted(()=>{
 observer=new ResizeObserver(fit);observer.observe(slot.value)
 fit()
})
watch(()=>[props.zoom,props.compare],()=>nextTick(()=>{
 if(props.compare==='ref')film.value?.pause()
 fit()
 const sc=slot.value
 if(sc)sc.scrollTo((sc.scrollWidth-sc.clientWidth)/2,(sc.scrollHeight-sc.clientHeight)/2)
}))
onBeforeUnmount(()=>{
 alive=false
 observer?.disconnect()
 if(film.value)film.value.pause()
})
</script>

<template>
 <div class="stageGrid" :class="{paired:compare==='pair'}">
  <section v-show="compare!=='ref'" class="stageColumn">
   <div v-if="compare==='pair'" class="stageTitle"><b>SafeFactoryUE</b>{{item.name}}</div>
   <div class="stageViewport" :class="{magnify:zoom}" ref="slot">
    <div class="nativeBox" :style="{width:width+'px',height:height+'px'}">
     <div class="nativePlane" :style="{transform:'scale('+width/1280+')'}">
      <img v-if="web&&!ready" :src="thumbs[id]" class="waitFrame" alt="">
      <iframe v-if="web" ref="frame" :title="item.name+' 조작 예시'" allow="autoplay; fullscreen" :class="{ready}"
       srcdoc="<!doctype html><html lang='ko'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'></head><body><div id='app'></div></body></html>"
       @load="loadWeb"></iframe>
      <div v-else-if="comparison||quality" class="overlap" :class="{qualities:quality}">
       <img :src="photo(rightShot)" :alt="quality?rightLabel:reel.name+' 강조 효과 적용 후'">
       <img :src="photo(leftShot)" :style="{clipPath:'inset(0 '+(100-position)+'% 0 0)'}" :alt="quality?leftLabel:reel.name+' 강조 효과 적용 전'">
       <div class="splitLine" :style="{left:position+'%'}"><span><Icon name="move"/></span></div>
       <b class="stamp before" v-if="position>18">{{leftLabel}}</b><b class="stamp after" v-if="position<80">{{rightLabel}}</b>
       <input :aria-label="quality?'현장 화질 비교 경계':'효과 적용 전후 경계'" type="range" min="0" max="100" step=".1" v-model.number="position">
      </div>
      <img v-else-if="frozen" :src="photo('now:'+reel.id+'Peak')" :alt="reel.name+' 사고 순간'">
      <div v-else-if="actualFilm" class="playBox">
       <video ref="film" :key="reel.id" :src="movie(reel.id)" :muted="silent" playsinline preload="auto" :poster="thumbs[reel.id]" tabindex="-1"
        @loadedmetadata="begin" @timeupdate="at=$event.target.currentTime" @click="toggle" @play="paused=false;poster=false" @pause="paused=true"
        @ended="finishMovie" @error="showError('이 브라우저에서 동영상을 열 수 없습니다. Chrome 또는 Edge로 열어 주세요.')"></video>
       <img v-if="poster" :src="thumbs[reel.id]" class="filmPoster" :alt="reel.name">
       <button v-if="paused" class="playButton" aria-label="영상 재생" @click="toggle"><Icon name="play"/></button>
      </div>
      <div v-else class="screenPhoto">
       <img :src="photo(key)" :alt="item.name+' · '+item.shots[idx].title">
       <button v-for="a in hotspots" :key="a[0]" class="hot" :style="bounds(a[3])" :title="a[1]" :aria-label="a[1]" @click="navigate(a[0])"></button>
       <template v-if="id==='D03'||id==='D04'">
        <button v-for="n in 3" :key="n" class="hot" :style="bounds([667,232+95*(n-1),534,84])" :aria-label="n+'번 선택'" @click="choose(n)"></button>
       </template>
       <template v-if="id==='D02'&&idx===0">
        <button v-for="(q,i) in questions" :key="q" class="hot" :style="bounds([247+i*265,518,256,45])" :aria-label="q" @click="fill(q)"></button>
        <form class="pod" :style="bounds([247,572,786,49])" @submit.prevent="submit">
         <input ref="field" aria-label="질문 입력 예시" v-model="text" placeholder="현장에 대해 질문하세요" maxlength="500">
         <button aria-label="예시 답변 열기"></button>
        </form>
       </template>
       <button v-if="id==='D02'&&idx===1" class="hot" :style="bounds([930,572,103,49])" aria-label="질문 제출 예시" @click="variant(2)"></button>
       <button v-if="id==='D01'||id==='D06'&&idx===0" class="hot" :style="bounds([1034,524,131,43])" aria-label="대화 닫기" @click="navigate(id==='D01'?'C05':'D06:1')"></button>
       <template v-if="id==='C06'">
        <button v-for="(a,n) in item.actions.slice(0,4)" :key="a[0]" class="hot" :style="bounds([333,(idx?227.5:201.5)+67*n,614,64])" :aria-label="a[1]" @click="navigate(a[0])"></button>
        <button v-if="!idx" class="hot" :style="bounds([333,469.5,614,49])" aria-label="점검 이어하기" @click="navigate('C01')"></button>
        <button class="hot" :style="bounds([842,idx?152:126,103,43])" aria-label="현장 메뉴로" @click="navigate('C07',idx)"></button>
       </template>
       <template v-if="id==='F05'&&!idx">
        <button v-for="n in 2" :key="n" class="hot" :style="bounds([314,162+(n-1)*70,651,64])" :aria-label="n===1?'본단지 선택':'해진조선 선택'" @click="n===1?variant(1):navigate('F04')"></button>
       </template>
       <template v-if="id==='F05'&&idx===1">
        <button class="hot" :style="bounds([314,162,651,44])" aria-label="정문에서 출발" @click="variant(2)"></button>
        <button class="hot" :style="bounds([314,562,651,44])" aria-label="출장 차량에서 출발" @click="navigate('F03')"></button>
       </template>
       <template v-if="id==='I02'">
        <button v-for="n in idx?4:6" :key="n" class="hot" :style="bounds([314,162+(n-1)*(idx?86:73),651,idx?80:67])" :aria-label="n+'번 항목 열기'" @click="plant(n)"></button>
        <button class="hot" :style="bounds([310,624,110,42])" aria-label="이전 메뉴" @click="idx?variant(0):navigate('I01')"></button>
       </template>
       <template v-if="id==='I01'&&!idx">
        <button v-for="(action,n) in item.actions" :key="n" class="hot" :style="bounds([[46,252,398,73],[46,333,398,60],[46,399,398,60],[46,465,398,43],[380,615,75,45]][n])" :aria-label="action[1]" @click="navigate(action[0])"></button>
       </template>
       <button v-if="id==='C01'&&idx!==1||id==='C02'&&idx!==1" class="hot" :style="bounds([1026,520,237,185])" aria-label="전체 지도 보기" @click="navigate('C03')"></button>
      </div>
      <div class="fail" v-if="fail">{{fail}}<button @click="emit('reset')">다시 열기</button></div>
     </div>
    </div>
   </div>
   <div v-if="actualFilm" class="movieTools">
    <button class="ic" :aria-label="paused?'재생':'일시정지'" @click="toggle"><Icon :name="paused?'play':'pause'"/></button>
    <div class="timeline" :style="{'--current':Math.min(100,100*at/reel.duration)+'%','--t':(100*(reel.impact-.3)/reel.duration)+'%','--d':180/reel.duration+'%'}">
     <span></span><input type="range" aria-label="재연 위치" :value="at" min="0" :max="reel.duration" step=".01" @input="seek">
    </div>
    <time>{{time(at)}} / {{time(reel.duration)}}</time>
    <button class="ic" :title="silent?'소리 켜기':'소리 끄기'" :aria-label="silent?'소리 켜기':'소리 끄기'" @click="mute"><Icon :name="silent?'mute':'volume'"/></button>
   </div>
  </section>
  <section v-if="compare!=='ue'&&item.other" class="reference stageColumn">
   <div class="stageTitle"><b>참고 프로젝트</b>{{item.other}} · {{refPics[item.other].name}}</div>
   <div class="stageViewport"><img :src="refPics[item.other].img" :alt="'참고 프로젝트 '+refPics[item.other].name"></div>
  </section>
 </div>
</template>
