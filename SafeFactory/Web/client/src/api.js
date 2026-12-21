let csrf=''
export async function api(path, body, signal) {
  const write=body!==undefined
  let response, data
  try {
    response=await fetch('/api/'+path,{
      method:write?'POST':'GET',
      headers:write?{'Content-Type':'application/json','X-CSRFToken':csrf}:{},
      cache:'no-store',credentials:'same-origin', signal,
      body:write?JSON.stringify(body):undefined,
    })
    data=await response.json()
  } catch(e) {
    if(e.name==='AbortError') throw e
    throw new Error('서버에 연결할 수 없습니다. 실행 창을 확인한 뒤 다시 시도해 주세요.')
  }
  if(!response.ok){
    const err = new Error(data.error||'기록을 불러오지 못했습니다.')
    err.status=response.status
    throw err
  }
  if(data.csrf) csrf=data.csrf
  return data
}
export const dateText=(s)=>new Date(s).toLocaleString('ko-KR',{year:'numeric',month:'2-digit',day:'2-digit', hour:'2-digit',minute:'2-digit',hour12:false})
export const pad=(n)=>String(n).padStart(2,'0')
export const code=(n)=>'S'+pad(n)
export const aiDestination=provider=>provider==='GMS'?'GMS를 통해 OpenAI에':'OpenAI에'
export const still=(n,v=1)=>'/media/stills/'+code(n)+'-'+v+'.webp'
export function lessonNote(line){return line?.replace(/\s+/g,' ').trim()}
// Lock just a short Escape press in app fullscreen. The browser retains
// its own long-press exit and all system shortcuts.
export async function syncEscape(){
  const kb=navigator.keyboard
  if(!kb?.lock)return false
  try{
    if(!document.fullscreenElement){
      kb.unlock()
      return false
    }
    await kb.lock(['Escape'])
    if(!document.fullscreenElement){kb.unlock();return false}
    return true
  }catch{return false}
}
let changing=false
export async function fullscreen(){
  if(changing)return
  changing=true
  try {
    if(document.fullscreenElement)await document.exitFullscreen()
    else if(document.documentElement.requestFullscreen)await document.documentElement.requestFullscreen()
  }catch{}finally{changing=false}
}
export function readPref(key,alt){
  try {return JSON.parse(localStorage.getItem('sf.edu.'+key))??alt} catch{return alt}
}
export function readVolume(){
  const value=readPref('volume',100)
  return Number.isInteger(value)&&value>=1&&value<=100?value:100
}
export const DEFAULT_QUALITY='clear'
export const QUALITY_PRESETS=[
  {id:'performance',icon:'gauge',label:'프레임 우선',note:'움직일 때 끊긴다면 선택하세요. 그래픽 부하를 줄입니다.'},
  {id:'balanced',icon:'balance',label:'균형',note:'이 PC의 메모리에 맞춰 선명도와 움직임을 조절합니다.'},
  {id:'clear',icon:'image',label:'화질 우선',note:'글씨와 먼 설비가 더 선명해집니다. 프레임이 낮아질 수 있습니다.'},
  {id:'fhd',icon:'monitor',label:'FHD',resolution:'1920 × 1080',note:'작은 글씨와 먼 표지판을 더 선명하게 볼 수 있습니다.'},
  {id:'qhd',icon:'screen',label:'QHD',resolution:'2560 × 1440',note:'QHD 모니터에서 전체 화면으로 볼 때 가장 선명합니다.'}
]
export function readQuality(){
  const stored=readPref('quality',DEFAULT_QUALITY)
  return QUALITY_PRESETS.some(p=>p.id===stored)?stored:DEFAULT_QUALITY
}
export function setPref(key,value){
  try {localStorage.setItem('sf.edu.'+key,JSON.stringify(value))} catch{}
}
