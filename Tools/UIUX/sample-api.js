// All data in this adapter is local to the inspection dialog.
export {DEFAULT_QUALITY} from '../../Web/client/src/api.js'
const ctx=window.preview
export const code=n=>'S'+String(n).padStart(2,'0')
export const still=n=>ctx.still(code(n))
export const dateText=s=>new Date(s).toLocaleString('ko-KR',{timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hour12:false})
export const readPref=(k,alt)=>ctx.prefs[k]??alt
export const setPref=(k,v)=>{ctx.prefs[k]=JSON.parse(JSON.stringify(v))}
export async function api(path,body){
 const state=ctx.report
 if(path.endsWith('/publish')){
   const {author,version,...answers}=body
   const next=state.version+1
   const final={...state.draft,author,answers,writtenAt:new Date().toLocaleDateString('sv-SE',{timeZone:'Asia/Seoul'}),
     reviewSource:'rule',review:ctx.sample.report.final.review,version:next}
   ctx.archive[next]=final
   Object.assign(state,{version:next,final,answers:{...answers,author},editions:[{version:next,issued:new Date().toISOString()},...state.editions]})
   return JSON.parse(JSON.stringify(state))
 }
 if(path.includes('/edition/'))return {final:ctx.archive[Number(path.split('/').at(-1))]}
 throw Error('예시 보고서만 지원합니다.')
}
