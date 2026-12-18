import {createApp,ref,h,nextTick} from 'vue'
import Title from '../../Web/client/src/TitleScreen.vue'
import Result from '../../Web/client/src/Result.vue'
import Report from '../../Web/client/src/Report.vue'
import Game from '../../Web/client/src/LiveGame.vue'
const ctx=window.preview
const {id,index:v,sample,go,notify,inside}=ctx
const empty=id==='A04'&&v===1
const resume=(id==='A03'&&v===0)||(id==='A02'&&v===1)
const running=(id==='A03'&&v===1)||(id==='A02'&&v===2)
const session={
  catalogue:sample.catalogue, ai:false, native:{resume,running,completed:2,stillTitle:ctx.shot||id==='A01'&&v===1},
  entries:empty?[]:[sample.exams.practice,{...sample.exams.exam,reportId:'demo'},sample.exams.retry]
}
const title=({A01:'',A02:'start',A03:'start',A04:'history',A05:'settings',A06:'practice',A07:'admin',A08:'admin',A10:'quality'})[id]
const modes=ctx.qualityModes=['clear','balanced','performance']
const quality=ref(id==='A10'?modes[v]:ctx.prefs.quality||modes[0])
function setQuality(value){
  quality.value=ctx.prefs.quality=value
  inside('A10',modes.indexOf(value))
}
const sound=ref(id==='A05'?!v:ctx.prefs.sound??true)
function toggle(){sound.value=!sound.value;ctx.prefs.sound=sound.value}
function open(n,field=false){if(!n)go('C01');else if(field)go('C02',0,n);else go('S'+String(n).padStart(2,'0'),0,n,true)}
function jump(mode,n){
 if(mode==='visit')go('F05',0)
 else if(mode==='practice')open(n)
 else if(mode==='resume'||mode==='exam')go('C02',0,20)
 else open(n)
}
function home(mode){go(mode==='history'?'A04':'A01')}
function showExam(which){go(which==='practice'?'G05':'G04',which==='retry'?1:which==='exam'?2:0)}
function startTitle(){
 return ()=>h(Title,{session,sound:sound.value,quality:quality.value,onQuality:setQuality,initial:title,onSound:toggle,onOpen:open,
  onResume:showExam,onNative:jump,onReport:()=>go('H04'),onRefresh:()=>{}})
}
function startResult(){
 const record=id==='G05'?'practice':id==='G04'&&v===1?'retry':'exam'
 const exam={...sample.exams[record],reportId:v===2&&id==='G04'?'demo':null}
 return ()=>h(Result,{session,exam,onOpen:open,onHome:home,onDraft:()=>go(exam.reportId?'H04':'H01')})
}
function startReport(){
 const page=Number(id.at(-1))-1
 const final=id==='H04'&&v===0
 const seeded=(id==='H03'?v===0:id==='H01'&&v===1)
 const record=ref(JSON.parse(JSON.stringify(sample.report)))
 if(!final){
   Object.assign(record.value,{final:null,version:0,editions:[],answers:seeded?sample.report.answers:{}})
 }
 ctx.report=JSON.parse(JSON.stringify(record.value))
 ctx.archive={1:ctx.report.final}
 ctx.startPage=page
 return ()=>h(Report,{record:record.value,ai:false,onLeave:()=>go('G04'),onChange:d=>{record.value=d;notify('이 미리보기에서만 발급한 예시입니다.')}})
}
function startLive(){
 return ()=>h(Game,{game:{mode:'exam'},sound:sound.value,ai:false,onSound:toggle})
}
const render=title!==undefined?startTitle():id.startsWith('H')?startReport():id.startsWith('G')?startResult():startLive()
const app=createApp({render})
app.mount('#app')
const q=s=>document.querySelector(s)
const qa=s=>[...document.querySelectorAll(s)]
const end=()=>window.scrollTo(0,document.body.scrollHeight)
async function position(){
 await nextTick()
 if(id==='A02'||id==='A03'){
   const route=q('.route-panel')
   if(route)route.scrollTop=route.scrollHeight
 }
 if(id==='A06'&&v===1)qa('.practice-head').at(-1)?.click()
 if((id==='A07'&&v>0)||id==='A08'){
   if(id==='A08'&&v===1){
     const f=q('.admin-controls select')
     f.selectedIndex=6;f.dispatchEvent(new Event('change',{bubbles:true}))
   }else{
     const s=q('.admin-search')
     s.value=v===2?'S99':id==='A08'?'목재':'S12'
     s.dispatchEvent(new Event('input',{bubbles:true}))
   }
 }
 if(id==='G06'||id==='G07'){
   const node=id==='G06'&&v===0?q('.proof-list details'):v===1?qa('.pod-review').at(-1):id==='G07'?q('.pod-review'):null
   if(node)node.open=true
   await document.fonts.ready
   window.scrollTo(0,id==='G06'&&v!==1?Math.max(0,(q('.result-grid')?.offsetTop||0)-80):document.body.scrollHeight)
 }
 if(id==='H03'&&v===0)window.scrollTo(0,65)
 await nextTick()
 await document.fonts.ready
 if(id==='A03'&&q('.route-panel'))endPanel()
 document.body.dataset.ready='yes'
 ctx.ready?.()
}
function endPanel(){const box=q('.route-panel');box.scrollTop=box.scrollHeight}
position()
document.addEventListener('click',e=>{
 const link=e.target.closest('a')
 if(link){e.preventDefault();notify('오프라인 예시에서는 외부 링크를 열지 않습니다.');return}
 const btn=e.target.closest('button')
 if(btn?.closest('.report-tabs'))return
},true)
document.addEventListener('keydown',event=>{
 if(event.key==='Escape'&&!event.isComposing){
   const backInFrame=q('.title-panel,.title-back,.ue-pause')
   if(!backInFrame)ctx.close()
 }else if(event.altKey&&event.key==='Enter'){event.preventDefault();ctx.expand()}
})
window.addEventListener('error',e=>ctx.error?.(e.message))
