// The production template and icons, backed by UI state only. No connection.
import {computed,ref,watch,onMounted,onBeforeUnmount} from 'vue'
import Icon from './Icon.vue'
const props=defineProps({game:Object,sound:Boolean,ai:Boolean})
const emit=defineEmits(['leave','result','sound'])
const ctx=window.preview, v=ctx.index
const ready=ref(ctx.id!=='A09'),surface=ref(),entry=ref()
const state={assessment:ctx.id==='C07'&&v===2},view={phase:1,practice:ctx.id==='C07'&&v===1,notebook:!(ctx.id==='C07'&&v===2)}
const menu=ref(),opening=false,stage=ref(v+1)
function menuTabs(){}
function notebook(){ctx.go('C06',view.practice?1:0)}
const error=ref(v===3?'게임 화면에 연결할 수 없습니다. 다시 연결해 주세요.':'')
const rejected=false,ending=false,focus=false,large=false,draft=''
let composing=false
const bar=ref(ctx.id==='C07'),meter=ref(ctx.id==='C08'?v===0:ctx.prefs.meter===true)
const measuring=computed(()=>meter.value&&!bar.value&&ready.value)
const fps=30
watch(meter,value=>ctx.prefs.meter=value)
function toggleMenu(){
 bar.value=!bar.value
 ctx.inside(bar.value?'C07':'C08',bar.value?(state.assessment?2:view.practice?1:0):meter.value?0:1)
}
function activate(){ctx.go('C02')}
function result(){ctx.go('G04')}
function fullscreen(){ctx.expand()}
function leave(){ctx.go('A01')}
function reload(){error.value='';stage.value=2;setTimeout(()=>ctx.go('C01'),520)}
function play(){reload()}
function edit(){}
function submit(){}
function key(e){
 if((e.key==='F10'||e.key==='Escape')&&ready.value){
   e.stopImmediatePropagation()
   e.preventDefault()
   toggleMenu()
 }
}
onMounted(()=>{surface.value.style.backgroundImage='url("'+ctx.back+'")';window.addEventListener('keydown',key,true)})
onBeforeUnmount(()=>window.removeEventListener('keydown',key,true))
