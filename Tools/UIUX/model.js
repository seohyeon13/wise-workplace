import {ref,computed,watch,reactive} from 'vue'
const unpack=id=>JSON.parse(document.getElementById(id).textContent)
export const {screens,cases,styles,paths,groups,labels,mark,version}=unpack('project')
export const refPics=unpack('compared'),thumbs=unpack('thumbnails')
export const sample=unpack('examples')
export const prefs={}
export const book=[...screens,...cases,...styles]
export const find=Object.fromEntries(book.map(x=>[x.id,x]))
export const groupName=Object.fromEntries([...groups,{id:'S',name:'사례별 재연'},{id:'T',name:'색상·글꼴'}].map(x=>[x.id,x.name]))
const urls=new Map()
function readMedia(id,type){
 if(urls.has(id))return urls.get(id)
 const raw=document.getElementById(id)
 if(!raw)return ''
 const data=raw.textContent
 const chunks=[]
 for(let i=0;i<data.length;i+=65536){
   const piece=atob(data.slice(i,i+65536))
   const chunk=new Uint8Array(piece.length)
   for(let j=0;j<piece.length;j++)chunk[j]=piece.charCodeAt(j)
   chunks.push(chunk)
 }
 const url=URL.createObjectURL(new Blob(chunks,{type}))
 urls.set(id,url)
 return url
}
export const photo=name=>readMedia('image-'+name,name.startsWith('quality:')?'image/png':'image/webp')
export const movie=name=>readMedia('movie-'+name,'video/mp4')
let runtime
export function preview(){return runtime??=unpack('preview')}
export const tidy=s=>String(s||'').normalize('NFKC').toLowerCase().replace(/[\s·+\-.,/_]/g,'')
export const matches=(term,item)=>{
 if(!term.trim())return true
 const words=term.trim().split(/\s+/).map(tidy)
 const text=tidy([item.id,item.name,item.short,item.design,item.behavior,item.guide,item.delta,item.area,item.plant,item.project,item.category,item.font,item.colors?.join(' '),groupName[item.group],labels[item.kind],item.shots?.map(x=>x.title).join(' '),...item.source].join(' '))
 return words.every(w=>text.includes(w))
}
export const toast=ref('')
let timer
export function notify(message){
 toast.value=message
 clearTimeout(timer)
 timer=setTimeout(()=>toast.value='',2800)
}
const storage='safefactoryue.current-picker.v1'
export const failed=ref(false)
const fresh=()=>({ui:false,ux:false,note:''})
function parseRow(id,entry){
 if(!find[id]||typeof entry!=='object'||!entry)return fresh()
 return {ui:entry.ui===true,ux:find[id].kind!=='style'&&entry.ux===true,note:typeof entry.note==='string'?entry.note.slice(0,1500):''}
}
let restore={}
try{restore=JSON.parse(localStorage.getItem(storage)||'{}')??{}}catch{failed.value=true}
export const picks=reactive(Object.fromEntries(book.map(i=>[i.id,parseRow(i.id,restore[i.id])])))
watch(picks,()=>{try{localStorage.setItem(storage,JSON.stringify(picks));failed.value=false}catch{failed.value=true}})
export const chosen=id=>picks[id].ui||picks[id].ux
export const selected=computed(()=>book.filter(i=>chosen(i.id)))
export const annotated=computed(()=>book.filter(i=>picks[i.id].note.trim()&&!chosen(i.id)))
export const present=computed(()=>[...selected.value,...annotated.value])
export function selectBoth(id){
 const p=picks[id]
 p.ui=p.ux=!(p.ui&&p.ux)
}
export function clearRow(id){picks[id]=fresh()}
export const describe=i=>[picks[i.id].ui?'UI 디자인':'',picks[i.id].ux?'UX 동작':''].filter(Boolean).join(' · ')||'메모만'
export const output=computed(()=>{
 const entries=present.value.map(item=>{
   const p=picks[item.id]
   return ['['+item.id+'] '+item.name+'  ·  '+describe(item),p.ui?'디자인  '+item.design:'',p.ux?'동작  '+item.behavior:'',
     p.ui&&item.colors?'색상  '+item.colors.join('  ')+'    글꼴  '+item.font:'',
     p.note.trim()?'메모  '+p.note.trim():'','관련 파일  '+item.source.join(', ')].filter(Boolean).join('\n')
 })
 return 'SafeFactoryUE UI/UX 검토 목록\n선택 '+selected.value.length+'개 · 메모만 '+annotated.value.length+'개\n\n'+entries.join('\n\n')
})
export async function copy(value,message='클립보드에 복사했습니다.'){
 try{
  if(!navigator.clipboard)throw Error()
  await navigator.clipboard.writeText(value)
 }catch{
  const previous=document.activeElement
  const ta=document.createElement('textarea')
  Object.assign(ta.style,{position:'fixed',top:'0',left:'0',opacity:0})
  ta.value=value;document.body.append(ta);ta.select()
  let ok=false
  try{ok=document.execCommand('copy')}catch{}
  ta.remove();previous?.focus({preventScroll:true})
  if(!ok){notify('복사할 수 없습니다. 텍스트 파일을 저장해 주세요.');return}
 }
 notify(message)
}
export function download(asText=false){
 const data=asText?'\ufeff'+output.value:JSON.stringify({
   format:storage,project:'SafeFactoryUE',version,items:present.value.map(i=>({id:i.id,name:i.name,...picks[i.id],
    design:picks[i.id].ui?i.design:undefined,behavior:picks[i.id].ux?i.behavior:undefined,
    source:i.source,colors:i.colors,font:i.font}))
 },null,2)
 const a=document.createElement('a')
 a.href=URL.createObjectURL(new Blob([data],{type:asText?'text/plain;charset=utf-8':'application/json;charset=utf-8'}))
 a.download='SafeFactoryUE_UIUX_'+new Date().toLocaleDateString('sv-SE')+(asText?'.txt':'.json')
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),3000)
}
export async function parseFile(file){
 if(!file||file.size>2000000)throw Error()
 const obj=JSON.parse((await file.text()).replace(/^\ufeff/,''))
 if(obj?.format!==storage||!Array.isArray(obj.items))throw Error()
 const rows=new Map()
 for(const row of obj.items){
   if(!row||typeof row.id!=='string'||!Object.hasOwn(find,row.id))continue
   const p=parseRow(row.id,row)
   if(p.ui||p.ux||p.note.trim())rows.set(row.id,p)
 }
 if(!rows.size)throw Error()
 return rows
}
export function importFile(rows,replace){
 if(replace)for(const item of book)clearRow(item.id)
 for(const [id,p] of rows){
   const current=picks[id]
   current.ui||=p.ui;current.ux||=p.ux
   if(p.note.trim()&&!current.note.includes(p.note))current.note=[current.note.trim(),p.note].filter(Boolean).join('\n').slice(0,1500)
 }
 notify(rows.size+'개 항목을 불러왔습니다.')
}
