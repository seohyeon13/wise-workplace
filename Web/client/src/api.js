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
export function readQuality(){
  const stored=readPref('quality',DEFAULT_QUALITY)
  return ['performance','balanced','clear'].includes(stored)?stored:DEFAULT_QUALITY
}
export function setPref(key,value){
  try {localStorage.setItem('sf.edu.'+key,JSON.stringify(value))} catch{}
}
