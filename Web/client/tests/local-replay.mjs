import {prepareManager} from './qa-manager.mjs'
import {chromium} from 'playwright-core'
import fs from 'node:fs'
import {resolve} from 'node:path'
import assert from 'node:assert/strict'
const root=process.env.SF_QA_URL||'http://127.0.0.1:8793'
if(!/^http:\/\/127\.0\.0\.1:879[1-9]$/.test(root))throw new Error('Run only on a private test port (8791 to 8799).')
const dir=resolve('../runtime/proofs')
fs.mkdirSync(dir,{recursive:true})
const chrome=process.env.SF_CHROME||['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','/usr/bin/google-chrome','/usr/bin/chromium'].find(x=>fs.existsSync(x))
const b=await chromium.launch({executablePath:chrome,headless:true,args:['--disable-background-networking','--enable-unsafe-swiftshader','--renderer-process-limit=2']})
const ctx=await b.newContext({viewport:{width:1280,height:720},locale:'ko-KR',timezoneId:'Asia/Seoul',acceptDownloads:false})
const p=await ctx.newPage()

let log=[],defects=[],session,cs,id,vu={}
const mode=process.argv[2]||'gate'
const qa=process.env.SF_QA_NAME||mode
assert.ok(/^[a-zA-Z0-9_-]{1,60}$/.test(qa))
assert.ok(['gate','interaction','work','mouse','restore','visit'].includes(mode),'Unknown browser test')
const clock=Date.now()
const write=(...words)=>{
 const line=[((Date.now()-clock)/1000).toFixed(1),...words.map(v=>typeof v=='string'?v:JSON.stringify(v))].join(' ')
 console.log(line)
 log.push(line)
 fs.writeFileSync(resolve(dir,qa+'-events.txt'),log.join('\n'))
}
function clean(s){
 return String(s).replace(/(ws:\/\/[^/]+\/play\/)[a-zA-Z0-9_-]+/g,'$1...').slice(0,220)
}
p.on('websocket',sock=>{
 for(const act of ['framesent','framereceived'])sock.on(act,evt=>{
   try{
    const m=JSON.parse(String(evt.payload))
    if(!['ping','pong'].includes(m.type))write(act==='framesent'?'web>':'UE>',m.type,m.ids||'',m.playerId||'',m.sdp?.length||'')
   }catch{}
 })
})
p.on('pageerror',e=>{write('ui',clean(e.message));defects.push(clean(e.message))})
p.on('console',e=>{if(e.type()==='error'||e.type()==='warning')write('browser',clean(e.text()))})
p.on('response',async r=>{
 if(r.status()>=400)write('http',r.status(),clean(r.url()))
 if(r.url().endsWith('/api/session'))try{session=await r.json();cs=session.csrf}catch{}
 if(r.url().endsWith('/api/native')){
  try{
   let body=await r.json()
   if(body.id){id=body.id;vu=body}
   if(body.error)write('srv',body.error)
  }catch{}
 }
})
const delay=ms=>p.waitForTimeout(ms)
const state=()=>[vu.running,vu.connected,vu.view?.ready,vu.view?.page,vu.view?.case,vu.view?.pointer,vu.view?.pod,vu.view?.mask,vu.view?.mistakes,vu.view?.waiting,!!vu.assessment]
async function snap(name,wait=450){
 await delay(wait)
 const values=await p.evaluate(async()=>{
  const v=document.querySelector('video')
  const a=window.audio?.[window.audio.length-1]
  const result=[v?.videoWidth,v?.videoHeight,v?.currentTime?.toFixed(1),v?.getVideoPlaybackQuality?.().totalVideoFrames,!!document.pointerLockElement,document.activeElement?.tagName,a?.muted,a?.paused]
  for(let pc of window.pc||[]){
   if(pc.connectionState!=='connected')continue
   try{
    const stats=await pc.getStats()
    stats.forEach(d=>{if(d.type==='inbound-rtp'){
      result.push(d.kind,d.packetsReceived,d.framesPerSecond||d.totalAudioEnergy ?.toFixed(4),d.framesDropped||0)
    }})
   }catch{}
  }
  return result
 })

 write(name,state(),values)
}
const key=async(k,ms=360)=>{await p.keyboard.press(k);await delay(ms)}
const walk=async(k,ms=1000)=>{await p.keyboard.down(k);await delay(ms);await p.keyboard.up(k);await delay(430)}
const waitState=async (name,check,timeout=19800)=>{
 const end=Date.now()+timeout
 while(!check(vu.view||{},vu)){
   if(Date.now()>end||vu.error||vu.running===false)throw Error('failed '+name+' '+JSON.stringify(state())+' '+(vu.error||''))
   await delay(110)
 }
}
const click=async(name)=>{await p.getByRole('button',{name,exact:true}).first().click()}
const frame=async()=>{
 await waitState('loading',(v,s)=>v.ready&&s.connected,62000)
 await p.locator('.ue-load').waitFor({state:'hidden',timeout:12500})
 await delay(700)
}
const stop=async()=>{
 if(!id||!cs)return
 const stopres=await ctx.request.post(root+'/api/native',{headers:{'X-CSRFToken':cs},data:{mode:'end',id}})
 write('end',stopres.status())
}
async function go(n=0,film=false){
 if(!n){
   await click('점검 시작하기')
   await p.locator('.panel-start .title-panel-exam').click()
 }else{
   await click('설정')
   await click('사례별 체험')
   await snap('Admin',850)
   await p.getByLabel('시나리오 검색').fill('S'+String(n).padStart(2,'0'))
   await snap('Selection',590)
   await p.locator('.admin-row').first().getByRole('button',{name:film?/재연/:/현장/}).click()
 }
 await frame()
}
try{
 await p.addInitScript(()=>{
  window.audio=[];window.pc=[]
  const RP=window.RTCPeerConnection
  window.RTCPeerConnection=class extends RP{
   constructor(...args){super(...args);window.pc.push(this);for(const name of ['connectionstatechange','iceconnectionstatechange','signalingstatechange'])this.addEventListener(name,()=>console.warn('peer',name,this.signalingState,this.iceConnectionState,this.connectionState))}
  }
  const make=document.createElement.bind(document)
  document.createElement=(tag,...args)=>{
    const el=make(tag,...args)
    if(String(tag).toLowerCase()==='audio')window.audio.push(el)
    return el
  }
 })
 await prepareManager(ctx,root)
 await p.goto(root);await delay(800)
 await p.getByRole('button',{name:'점검 시작하기'}).waitFor()
 await p.waitForFunction(()=>!document.querySelector('.factory-title nav button')?.disabled)
 assert.ok(session&&!session.ai&&session.native.enabled,'Start the game server with --offline using an empty QA directory.')
 write('title')
const pageIs=v=>vu.view?.page===v
const atPage=async(v,delayMs=0,ms=12000)=>{await waitState('page '+v,r=>r.page===v,ms);if(delayMs)await delay(delayMs)}
if(mode==='work'){
 const n=Number(process.env.SF_CASE||1)
 await go(n,true)
 const start=await p.evaluate(()=>{
   const vid=document.querySelector('.ue-canvas video')
   window.delays=[]
   const tick=(ts,frame)=>{
     delays.push([ts,frame.presentedFrames,vid.getVideoPlaybackQuality().totalVideoFrames,frame.mediaTime])
     vid.requestVideoFrameCallback(tick)
   }
   vid.requestVideoFrameCallback(tick)
   return performance.now()
 })
 await snap('Intro',300)
 await atPage(19,550,65000)
 await snap('Watch',150)
 const point=await p.evaluate(()=>performance.now())
 await key('Enter',330)
 await atPage(0,1000,50000)
 await snap('Press',500)
 await walk('d',3060)
 await snap('Walk',270)
 await key('q',1000)
 await snap('Pod',500)
 await key('Escape',970)
 const turns=await p.evaluate(()=>delays)
 const gaps=[]
 for(let i=1;i<turns.length;i++){
   const prev=turns[i-1],t=turns[i]
   if(t[0]-prev[0]>150)gaps.push([Math.round(prev[0]-point),Math.round(t[0]-prev[0])])
 }
 const diff=turns.at(-1)[0]-turns[0][0]
 write('STATS',{interval:Math.round(diff),frames:turns.at(-1)[1]-turns[0][1],fps:+((turns.at(-1)[1]-turns[0][1])*1000/diff).toFixed(1),pause:Math.round(point-start),gaps})
 fs.writeFileSync(resolve(dir,qa+'-frames.json'),JSON.stringify(turns))
}
 if(defects.length)throw Error('Page errors: '+defects.join(' | '))
 write('OK')
}catch(e){
 write('fail',clean(e.stack))
 await snap('Error').catch(()=>{})
 process.exitCode=1
}finally{
 await stop().catch(()=>{})
 await b.close()
}
