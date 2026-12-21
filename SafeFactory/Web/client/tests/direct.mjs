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
assert.ok(['gate','interaction','work','mouse','capture','restore','visit','transition','joinery'].includes(mode),'Unknown browser test')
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
 if(process.env.SF_TIMING_ONLY!=='1')await p.screenshot({path:resolve(dir,qa+'-'+name+'.jpg'),quality:93,timeout:12000})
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
   await p.locator('.title-panel-exam').click()
 }else{
   await click('설정')
   await click('사례별 체험')
   await p.getByLabel('시나리오 검색').fill('S'+String(n).padStart(2,'0'))
   await p.locator('.admin-row').first().getByRole('button',{name:film?/재연/:/현장/}).click()
 }
 await frame()
}
// In the isolated QA launcher, the map is a synchronization point for the
// existing fixtureStep script. No public input performs a player teleport.
async function placeForTest(){
 await key('m',60)
 await waitState('QA map',v=>v.page===6,7000)
 await waitState('QA positioning (use qa_integrated.py with SF_QA_FIXTURES=1)',v=>v.page===0,11500)
 await delay(920)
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
 write('title')
if(mode==='gate'){
 await snap('Title')
 await go()
 await snap('Entrance')
 await p.mouse.click(745,460)
 await walk('w',2100)
 await snap('Walk')
 await key('v',1000)
 await snap('View')
 await p.mouse.move(860,440,{steps:10})
 await snap('Pan')
 await key('v')
 await pod()
 await snap('Return')
 await key('F10')
 await snap('Menu')
 await click('계속하기')
 await snap('Resume')
}
if(mode==='interaction'){
 await go(1)
 await snap('Press')
 await pod('어디를 먼저 확인할까?')
 await placeForTest()
 await snap('Worker')
 await key('e',1050)
 await snap('Talk')
}
const pageIs=v=>vu.view?.page===v
const atPage=async(v,delayMs=0,ms=12000)=>{await waitState('page '+v,r=>r.page===v,ms);if(delayMs)await delay(delayMs)}
const cursor=p.locator('.ue-panel-pointer')
const captured=()=>p.evaluate(()=>document.pointerLockElement===document.querySelector('.ue-canvas'))
const physical=[640,360]
async function panelMove(x,y,steps=5){
 if(mode!=='capture')return p.mouse.move(x,y,{steps})
 assert.ok(await captured(),'lost capture before mouse gesture')
 const point=await cursor.boundingBox({timeout:200}).catch(()=>null)
 physical[0]+=x-(point?.x??640)
 physical[1]+=y-(point?.y??360)
 await p.mouse.move(...physical,{steps})
 const shown=await cursor.boundingBox({timeout:2500})
 assert.ok(shown&&Math.abs(shown.x-x)<4&&Math.abs(shown.y-y)<4,
   'panel pointer at '+JSON.stringify(shown)+' instead of '+[x,y])
}
async function reason(tag,first=1){
 await atPage(9,680)
 await snap(tag+'Reason',300)
 for(let i=0;i<4&&pageIs(9);i++){
   await key(String((i+first-1)%4+1),830)
 }
 await waitState(tag+' confirmed',v=>[0,25].includes(v.page))
 if(pageIs(25))await exercise(tag)
 await atPage(0,350)
}
// Use physical pointer events over the streamed game. The test service can
// position a worker, but only these user inputs can complete a manual step.
async function exercise(tag){
 const game=vu.view.exercise
 const manual=['../../Content/FieldData/Manual.json','../../Game/SafeFactoryUE/Content/FieldData/Manual.json'].find(f=>fs.existsSync(f))
 const {games}=JSON.parse(fs.readFileSync(manual,'utf8'))
 assert.ok(games[game]&&vu.view.pointer,'Expected manual pointer mode')
 const video=p.locator('.ue-canvas video')
 const {x,y,width:w,height:h}=await video.boundingBox()
 const scale=Math.min(w/1280,h/720)
 const at=([a,b])=>[x+w/2+(a-488)*scale,y+h/2+(b-183)*scale]
 await snap(tag+'Manual',710)
 const mask=vu.view.mask
 for(const [i,step] of games[game].steps.entries()){
   assert.equal(vu.view.mask,mask)
   assert.equal(vu.view.step,i)
   let path=step.points
   if(step.mode==='wipe')path=[[559,218],[75,218],[75,125],[559,125]]
   if(step.mode==='rotate'){
     const [x,y]=step.points[0]
     path=Array.from({length:step.turns*16+2},(_,j)=>{
       const t=j*Math.PI/8
       return [x+step.grip*Math.cos(t),y+step.grip*Math.sin(t)]
     })
   }
   await panelMove(...at(path[0]))
   await delay(140)
   await p.mouse.down()
   if(step.mode!=='hold'){
     for(const [j,q] of path.slice(1).entries()){
       await panelMove(...at(q))
       await delay(85)
       // Let go after the first turn or the first wet strip. A partial
       // gesture must preserve the current step and leave scoring alone.
       if((step.mode==='rotate'&&step.turns>1&&j===15)||(step.mode==='wipe'&&j===0)){
         await p.mouse.up()
         await snap(tag+'Partial'+i,500)
         assert.equal(vu.view.step,i)
         assert.equal(vu.view.mask,mask)
         await p.mouse.down()
         await delay(150)
       }
     }
     await delay(140)
     await p.mouse.up()
   }
   await waitState(game+' '+(i+1),v=>v.page===0||v.step>i,6500)
   if(step.mode==='hold')await p.mouse.up()
 }
 write('manual',game,games[game].steps.length)
 await atPage(0,300)
}
async function worker(tag){
 await placeForTest()
 await key('e',600)
 await atPage(7,700)
 await snap(tag+'Talk')
 await key('1')
 await reason(tag)
 await snap(tag+'Halt')
 await atPage(10,720,18000)
 await snap(tag+'Cleared')
 await key('e',710)
 await atPage(0)
}
async function object(tag){
 await placeForTest()
 await snap(tag+'Target')
 await key('e',185)
 await key('e',510)
 await delay(960)
 await snap(tag+'Activate')
 const need=pageIs(9)
 if(need)await reason(tag)
 else if(pageIs(25))await exercise(tag)
 await snap(tag+'Act',630)
 if(need)await atPage(10,620,20000)
 else await delay(3300)
 if(pageIs(10))await key('e',620)
 else if(!pageIs(0))throw Error('Unknown state for '+tag+': '+JSON.stringify(state()))
 await atPage(0)
 await snap(tag+'Next')
}

if(mode==='joinery'){
 // A private, pre-update S20 test slot has both cans stored and the cone
 // placed. Resuming should leave exactly the two manual fence interactions.
 assert.ok(session.native.resume,'Expected the S20 fixture')
 await click('점검 시작하기')
 await p.locator('.route-resume').click()
 await frame()
 await atPage(0,680)
 assert.equal(vu.view.case,20)
 assert.equal(vu.view.mask,129)
 await pod('울타리 어디 있어?')
 assert.equal(vu.view.mistakes,1)
 await object('FoldedFence')
 assert.equal(vu.view.mask,129)
 await placeForTest()
 await key('e',235)
 await key('e',510)
 await atPage(9,400)
 assert.equal(vu.view.mask,129)
 await p.evaluate(()=>{
   const v=document.querySelector('.ue-canvas video')
   window.woodSamples=[]
   const next=(t,f)=>{
     window.woodSamples.push([t,f.presentedFrames])
     window.frameId=v.requestVideoFrameCallback(next)
   }
   window.frameId=v.requestVideoFrameCallback(next)
 })
 await reason('Anchor')
 await atPage(10,300,20000)
 const x=await p.evaluate(()=>{
   document.querySelector('.ue-canvas video').cancelVideoFrameCallback(window.frameId)
   return window.woodSamples
 })
 const seconds=(x.at(-1)[0]-x[0][0])/1000
 const presented=x.at(-1)[1]-x[0][1]
 const gaps=x.slice(1).map(([t],i)=>t-x[i][0])
 assert.ok(seconds>=6)
 assert.equal(vu.view.mask,131)
 write('FENCE',{seconds:+seconds.toFixed(2),presented,fps:+(presented/seconds).toFixed(1),
   longestMs:Math.round(Math.max(...gaps)),over100ms:gaps.filter(t=>t>=100).length})
 await key('e',710)
 await atPage(0)
}
if(mode==='transition'){
 // Observe frames that reach the browser. Capturing screenshots inside the
 // sample would add GPU readback time to the very pauses this test measures.
 const n=Number(process.env.SF_CASE||1)
 assert.ok(Number.isInteger(n)&&n>=1&&n<=24)
 const intro=await p.locator('.assembly-video').elementHandle()
 await go(n,true)
 // Chrome keeps the last currentSrc URL after the media buffer is empty.
 const released=await intro.evaluate(v=>!v.isConnected&&v.paused&&!v.hasAttribute('src')&&
   v.readyState===v.HAVE_NOTHING&&v.networkState===v.NETWORK_EMPTY&&v.buffered.length===0)
 await intro.dispose()
 assert.ok(released,'The menu video must release its decoder before entering the game')
 await atPage(18)
 await p.evaluate(()=>{
   const video=document.querySelector('.ue-canvas video')
   const samples=[]
   const tick=(ts,frame)=>{
     samples.push([ts,frame.presentedFrames])
     callback=video.requestVideoFrameCallback(tick)
   }
   let callback=video.requestVideoFrameCallback(tick)
   window.finishSample=()=>{
     video.cancelVideoFrameCallback(callback)
     return samples
   }
 })
 await atPage(19,680,65000)
 await key('Enter',330)
 await atPage(0,1400,50000)
 await walk('d',1350)
 await walk('a',1350)
 await delay(850)
 const samples=await p.evaluate(()=>window.finishSample())
 assert.ok(samples.length>1,'No decoded frames')
 const seconds=(samples.at(-1)[0]-samples[0][0])/1000
 const frames=samples.at(-1)[1]-samples[0][1]
 const gaps=samples.slice(1).map(([t],i)=>t-samples[i][0])
 write('STATS',{scenario:n,seconds:+seconds.toFixed(2),frames,fps:+(frames/seconds).toFixed(1),
     longestMs:Math.round(Math.max(...gaps)),over150ms:gaps.filter(x=>x>150).length})
 await snap('Field')
 await key('h',540)
 await snap('Hidden')
 await key('h',540)
 await snap('Restored')
 await key('Escape')
 await p.getByRole('dialog',{name:'현장 메뉴'}).waitFor()
 await click('현장 수첩')
 await atPage(1,520)
 await snap('Notes')
 await key('e')
 await atPage(0)
 await key('m')
 await atPage(6,520)
 await snap('Map')
 await key('Escape')
 await atPage(0)
 await key('g')
 await key('j')
 await key('r',650)
 await snap('NoShortcut')
 assert.equal(vu.view.case,n)
 assert.equal(vu.view.page,0)
 assert.equal(vu.view.mistakes,0)
}
if(mode==='work'){
 await go(1)
 await delay(2200);await snap('Press')
 await pod('어디를 먼저 확인할까?')
 assert.equal(vu.view.mistakes,1)
 await worker('A')
 await object('B')
 for(const k of ['C','D','E','F','G','H']){
   if(vu.view.mask===135)break
   await object(k)
 }
 assert.equal(vu.view.mask,135)
 const cost=vu.view.mistakes
 await placeForTest()
 await key('e',620)
 await atPage(11,795)
 await snap('Chief')
 await key('1')
 await reason('Chief')
 await atPage(10,980,18000)
 await key('e',720)
 await waitState('final',(v,s)=>v.finish&&s.assessment)
 await snap('Final')
 const received=vu.assessment
 const correct=await ctx.request.get(root+'/api/exam/'+received)
 const grade=await correct.json()
 write('result',grade.total,grade.channel,grade.cases?.[0]?.actions?.map(e=>e.kind))
 assert.equal(grade.channel,'ue')
 assert.equal(grade.total,Math.max(0,10-vu.view.mistakes))
 assert.equal(grade.cases[0].hints,1)
 assert.equal(grade.cases[0].actions.filter(e=>e.kind==='pick').length,2)
 assert.equal(grade.cases[0].actions.filter(e=>e.kind==='apply').length,3)
 await key('b',1650)
 await snap('Ledger')
 await p.locator('.results').waitFor()
}
if(mode==='capture'){
 await go(1)
 await atPage(0,1100)
 await p.mouse.click(...physical)
 await p.waitForFunction(()=>!!document.pointerLockElement)
 await p.evaluate(()=>{
   window.unlocks=0
   document.addEventListener('pointerlockchange',()=>{if(!document.pointerLockElement)window.unlocks++})
 })
 async function checkLock(tag){
   assert.ok(await captured(),tag+' lost lock')
   assert.equal(await p.evaluate(()=>window.unlocks),0,tag+' released and recaptured')
   assert.equal(await cursor.count(),0,tag+' unexpected cursor')
   await snap(tag,200)
 }
 await placeForTest()
 await key('e')
 await atPage(7,850)
 await checkLock('TalkLocked')
 await p.mouse.down()
 await p.mouse.up()
 await delay(420)
 assert.equal(vu.view.page,7,'a hidden pointer activated the dialogue')
 assert.equal(await cursor.count(),0)
 await panelMove(1030,598)
 await snap('PanelPointer',250)
 await p.mouse.down()
 await p.mouse.up()
 await atPage(9,500)
 await checkLock('ReasonLocked')
 await reason('Worker')
 await atPage(10,720,20000)
 await p.mouse.move(physical[0]+=22,physical[1]+=12)
 await checkLock('ContinueLocked')
 await key('e',650)
 await atPage(0)
 for (const tag of ['FirstItem','SecondItem','Switch']){
   await object(tag)
   await checkLock(tag+'Locked')
 }
 await key('q')
 await waitState('pod',v=>v.pod)
 await p.waitForFunction(()=>!document.pointerLockElement)
 await snap('TextEntryReleased')
 await key('Escape')
 await atPage(0,700)
 assert.ok(await captured(),'closing the pod did not restore capture')
 await snap('TextEntryReturn',120)
 await key('F10',680)
 assert.equal(await captured(),false)
 await p.getByRole('dialog',{name:'현장 메뉴'}).waitFor()
 await snap('MenuReleased')
 const slider=p.getByRole('slider',{name:'현장 음량'})
 const streamLevel=()=>p.evaluate(()=>{
   const el=window.audio.at(-1)
   return [el.volume,el.muted]
 })
 await slider.fill('63')
 assert.deepEqual(await streamLevel(),[.63,true])
 await slider.press('Home')
 assert.equal(await slider.inputValue(),'0')
 assert.deepEqual(await streamLevel(),[.63,true])
 await p.getByRole('button',{name:'현장 소리',pressed:false}).click()
 assert.equal(await slider.inputValue(),'63')
 await snap('MenuVolume')
 await click('계속하기')
 await p.waitForFunction(()=>!!document.pointerLockElement,null,{timeout:3000})
 assert.ok(await captured(),'resuming from the menu did not restore capture')
 assert.deepEqual(await streamLevel(),[.63,false])
 assert.equal(await p.evaluate(()=>window.unlocks),2,'unexpected unlock outside text entry and menu')
 await snap('MenuReturn')
}
if(mode==='mouse'){
 await go(1)
 await delay(2400)
 await snap('Floor')
 await placeForTest()
 await key('e')
 await atPage(7,1200)
 await p.mouse.move(318,437,{steps:4})
 await snap('Dialogue')
 await key('1')
 await reason('Guide')
 await atPage(10,620,20000)
 await key('e',850)
 await atPage(0)
 await placeForTest()
 await snap('Target')
 await key('Tab',420)
 assert.equal(vu.view.pointer,false)
 await p.mouse.dblclick(640,360,{delay:70})
 await delay(420)
 await snap('NoMouseActivation')
 assert.equal(vu.view.page,0)
 assert.equal(vu.view.pointer,false)
 await key('e',180)
 await key('e',510)
 await snap('DoubleE')
 if(pageIs(9))await reason('Power')
 else if(pageIs(25))await exercise('Power')
 await delay(4700)
 await snap('Effect')
}
if(mode==='restore'){
 await go()
 await snap('Gate')
 // The entrance is a saved checkpoint. No gameplay shortcut is used.
 await atPage(0,650)
 const scenario=vu.view.case
 const run=vu.view.key
 await key('m')
 await atPage(6,450)
 await key('Escape')
 await atPage(0,820)
 await snap('Here')
 const sessionId=vu.id
 await p.reload({waitUntil:'domcontentloaded'})
 await p.locator('.ue-canvas video').waitFor({state:'attached'})
 await frame()
 assert.equal(vu.id,sessionId)
 assert.equal(vu.view.case,scenario)
 await snap('Again')
 const previousStream=await p.locator('.ue-canvas video').elementHandle()
 await key('F10',430)
 await p.locator('.ue-pause').waitFor()
 await click('시작 화면으로')
 await p.locator('nav').waitFor()
 const released=await previousStream.evaluate(v=>!v.isConnected&&v.paused&&!v.srcObject)
 await previousStream.dispose()
 assert.ok(released,'A completed game must release the old stream')
 await delay(3200)
 await click('점검 시작하기')
 await p.locator('.route-resume').waitFor()
 await snap('Choose')
 await p.locator('.route-resume').click()
 await waitState('different engine',(v,s)=>s.id&&s.id!==sessionId&&s.running,34000)
 await frame()
 await snap('Restored')
 assert.equal(vu.view.case,scenario)
 assert.equal(vu.view.key,run)
 assert.equal(vu.view.page,0)
 write('Restored exam')
}
if(mode==='visit'){
 await p.setViewportSize({width:1280,height:800})
 await click('점검 시작하기')
 await click('자유 탐방')
 await frame()
 await atPage(0,700)
 assert.equal(vu.view.phase,0)
 for(const height of [800,720,768,800]){
   await p.setViewportSize({width:1280,height})
   await p.waitForFunction(h=>{
     const v=document.querySelector('.ue-canvas video')
     return v?.videoWidth && v.clientWidth===1280 && v.clientHeight===h &&
       Math.abs(v.videoWidth*h-v.videoHeight*1280)<=1280
   },height,{timeout:12000})
 }
 await snap('Visit')
 await walk('w',1750)
 await snap('Walk')
 await key('w',110)
 await p.keyboard.down('w')
 try{
   await snap('Run',1620)
 }finally{
   await p.keyboard.up('w')
 }
 await delay(520)
 await key('m')
 await atPage(6)
 await snap('Map')
 await key('m')
 await atPage(0,400)
 assert.equal(vu.view.phase,0)
 await pod()
 assert.equal(vu.view.mistakes,0)
 await key('F10',750)
 await click('현장 수첩')
 await atPage(1,640)
 await p.locator('.ue-note-list button').filter({hasText:'자유 탐방'}).click()
 await atPage(0,800)
 assert.equal(vu.view.phase,0)
 await snap('Return')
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
