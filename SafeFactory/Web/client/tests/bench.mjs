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
if(process.env.SF_REDUCED_MOTION==='1')await p.emulateMedia({reducedMotion:'reduce'})

let log=[],defects=[],session,cs,id,vu={}
const mode=process.argv[2]||'gate'
const qa=process.env.SF_QA_NAME||mode
// On shared-memory GPUs canvas readbacks and screenshots compete with the
// decoder. Time the actual game without holding a second set of video frames.
const timingOnly=process.env.SF_TIMING_ONLY==='1'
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
      result.push(d.kind,d.packetsReceived,d.framesPerSecond||d.totalAudioEnergy?.toFixed(4),d.framesDropped||0)
    }})
   }catch{}
  }
  return result
 })
 write(name,state(),values)
 if(!timingOnly)await p.screenshot({path:resolve(dir,qa+'-'+name+'.jpg'),quality:93,timeout:12000})
}
const key=async(k,ms=360)=>{await p.keyboard.press(k);await delay(ms)}
const walk=async(k,ms=1000)=>{await p.keyboard.down(k);await delay(ms);await p.keyboard.up(k);await delay(430)}
const waitState=async (name,check,timeout=10500)=>{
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
   await p.getByLabel('시나리오 검색').fill('S'+String(n).padStart(2,'0'))
   await p.locator('.admin-row').first().getByRole('button',{name:film?/재연/:/현장/}).click()
 }
 await frame()
}
async function pod(prompt='어디로 가야 해?'){
 await key('q')
 await waitState('pod',v=>v.pod)
 await snap('Pod')
 const f=p.getByRole('textbox',{name:'포드에게 질문'})
 await f.fill(prompt)
 await delay(690)
 await snap('Text')
 await f.press('Enter')
 await delay(1100)
 await waitState('answer',v=>!v.waiting)
 await snap('Answer',1000)
 await key('Escape')
 await waitState('pod closed',v=>!v.pod)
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
 // Rendering the button can finish before an async response event handler.
 await prepareManager(ctx,root)
 const initialSession=p.waitForResponse(r=>r.url()===root+'/api/session')
 await p.goto(root)
 const response=await initialSession
 assert.ok(response.ok(), 'Session endpoint returned '+response.status())
 session=await response.json()
 cs=session.csrf
 await p.getByRole('button',{name:'점검 시작하기'}).waitFor()
 await p.waitForFunction(()=>document.querySelector('.factory-title nav button')?.disabled===false)
 assert.ok(session&&!session.ai&&session.native.enabled,'Start the game server with --offline using an empty QA directory.')
 write('title',{still:!!session.native.stillTitle})
 if(session.native.stillTitle)assert.ok(await p.locator('.assembly-video').evaluate(v=>v.paused&&!v.hasAttribute('src')),'Title allocated a decoder')
const setup=process.env.SF_SITE||'gate'
const scene=Number(setup)
let marks=[]
if(!timingOnly)await p.evaluate(()=>{
 const sel=()=>document.querySelector('.ue-canvas video')
 window.images=[]
 let seen=null,visible=false
 const watch=new MutationObserver(()=>{
    const v=sel()
    if(!v||seen===v)return
    seen=v
    const draw=()=>{
      if(!v.isConnected)return
      const on=!document.querySelector('.ue-load')&&getComputedStyle(v.closest('.ue-frame')).opacity==='1'
      if(on||!visible){
        if(!visible||window.images.length<7){
          const c=document.createElement('canvas');c.width=640;c.height=360
          c.getContext('2d').drawImage(v,0,0,c.width,c.height)
          if(!on)window.lastHidden=c
          else{visible=true;window.images.push(c)}
        }
      }
      if(window.images.length<7)v.requestVideoFrameCallback(draw)
    }
    v.requestVideoFrameCallback(draw)
 })
 watch.observe(document.body,{subtree:true,childList:true})
})
if(setup==='resume'){
 assert.ok(session.native.resume,'Expected a private QA checkpoint')
 await click('점검 시작하기')
 await p.locator('.route-resume').click()
 await frame()
}else if(setup==='practice'){
 await click('설정')
 await click('사업장별 연습')
 await p.locator('.practice-head').last().click()
 await p.locator('.practice-cases button').last().click()
 await frame()
}else await go(scene||0,process.env.SF_FILM==='1')
await delay(600)
if(!timingOnly){
 const first=await p.evaluate(()=>{
  const b=document.createElement('canvas')
  b.width=1280;b.height=720
  const g=b.getContext('2d')
  window.images.filter((c,i)=>[0,1,3,6].includes(i)).forEach((c,i)=>g.drawImage(c,i%2*640,Math.floor(i/2)*360))
  return b.toDataURL('image/jpeg',.9)
 })
 fs.writeFileSync(resolve(dir,qa+'-First.jpg'),Buffer.from(first.split(',')[1],'base64'))
}
await snap('Arrive')
if(process.env.SF_METER==='1'){
 await key('F10')
 const toggle=p.getByRole('checkbox',{name:'FPS 표시'})
 await toggle.check()
 await click('계속하기')
 await p.locator('.ue-fps').filter({hasText:/[0-9]+ FPS/}).waitFor({timeout:6000})
 write('FPS meter',await p.locator('.ue-fps').innerText())
}
if(!process.env.SF_FAST){
 const start=async()=>{
   await p.evaluate(()=>{
    window.counter={times:[],done:false}
    const v=document.querySelector('.ue-canvas video'),data=counter
    function draw(t,f){
      if(data.done)return
      data.times.push([t,f.presentedFrames,f.mediaTime,f.processingDuration])
      v.requestVideoFrameCallback(draw)
    }
    v.requestVideoFrameCallback(draw)
   })
 }
 const finish=async title=>{
  const result=await p.evaluate(async()=>{
    const c=window.counter;c.done=true
    const x=c.times,n=x.length
    if(n<2)return {n}
    const sec=(x.at(-1)[0]-x[0][0])*.001
    const widths=x.slice(1).map((f,i)=>f[0]-x[i][0]).sort((a,b)=>a-b)
    const v=document.querySelector('.ue-canvas video')
    const info={n,sec:sec.toFixed(2),visible:+((x.at(-1)[1]-x[0][1])/sec).toFixed(1),callbacks:+((n-1)/sec).toFixed(1),
      p95:Math.round(widths[Math.floor(.95*widths.length)]),p99:Math.round(widths[Math.floor(.99*widths.length)]),
      longest:Math.round(widths.at(-1)),hitches:widths.filter(t=>t>=100).length}
    for(const pc of window.pc){
      if(pc.connectionState!=='connected')continue
      const s=await pc.getStats()
      s.forEach(d=>{if(d.type==='inbound-rtp'&&d.kind==='video'){
        Object.assign(info,{size:[d.frameWidth,d.frameHeight],frames:d.framesReceived,decoded:d.framesDecoded,drop:d.framesDropped,decoder:d.decoderImplementation,decodeMs:+(1000*d.totalDecodeTime/d.framesDecoded).toFixed(2),jitterMs:Math.round(d.jitterBufferDelay*1000/d.jitterBufferEmittedCount),packetsLost:d.packetsLost,stalls:d.freezeCount})
      }})
    }
    return info
  })
  write(title,result);marks.push({title,...result})
  assert.ok(vu.running&&vu.connected&&result.size&&result.sec>=5,'Interrupted sample '+title)
 }
 if(process.env.SF_FILM==='1'){await key('Tab',500);await key('Enter',600)}
 await p.mouse.click(733,413)
 await delay(750)
 await start()
 await delay(7600)
 await finish('Still')
 await start()
 for(const letter of ['a','d','w','s','d','a','s','w']){
    await p.keyboard.down(letter);await delay(1030);await p.keyboard.up(letter);await delay(210)
 }
 await finish('Walk')
 await snap('Walk')
 if(process.env.SF_FASTPAN){
   const look=vu.view?.pointer===true
   if(look){
     await p.mouse.down({button:'right'})
     await waitState('free look',v=>!v.pointer)
   }
   await start()
   let x=715
   for(let t=0;t<90;t++){
     x+=t<45?10:-10
     await p.mouse.move(x,324)
     await delay(72)
   }
   await finish('Pan')
   if(look)await p.mouse.up({button:'right'})
   await snap('Pan')
 }
 fs.writeFileSync(resolve(dir,qa+'-measurement.json'),JSON.stringify(marks,null,2))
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
