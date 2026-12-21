import test from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { api, code, still, lessonNote, readPref, readQuality, readVolume, setPref, syncEscape } from '../src/api.js'
import { measureFrames } from '../src/frames.js'

const read=path=>readFile(new URL(path,import.meta.url),'utf8')
test('FPS display counts frames through callback gaps, detects stalls, and stops on pause',t=>{
  let time=0,tick,next,cancelled=false,ended=false
  t.mock.method(performance,'now',()=>time)
  t.mock.method(globalThis,'setInterval',fn=>{tick=fn;return 101})
  t.mock.method(globalThis,'clearInterval',key=>{ended=key===101})
  const video={
    requestVideoFrameCallback(fn){next=fn;return 6},
    cancelVideoFrameCallback(id){cancelled=id===6}
  }
  const values=[]
  const stop=measureFrames(video,x=>values.push(x))
  next(0,{presentedFrames:123})
  time=1000
  next(time,{presentedFrames:157})
  tick()
  time=2000
  tick()
  time=3500
  next(time,{presentedFrames:202})
  tick()
  stop()
  assert.deepEqual(values,[34,0,30])
  assert.ok(cancelled&&ended)
  let total=100
  const fallback=measureFrames({getVideoPlaybackQuality:()=>({totalVideoFrames:total,droppedVideoFrames:1})},x=>values.push(x))
  total+=33
  time+=1000
  tick()
  fallback()
  assert.equal(values.at(-1),33)
})
test('The original 24 cases have matching report thumbnails and five-case exams',async()=>{
  const book=JSON.parse(await read('../../academy/data/book.json'))
  assert.equal(book.cases.length,24)
  assert.equal(book.floors.length,6)
  assert.equal(book.pass,6)
  assert.equal(book.examSize,5)
  for(const current of book.cases){
    assert.equal(code(current.number),current.id.toUpperCase())
    const image=await readFile(new URL('../..'+still(current.number),import.meta.url))
    assert.equal(image.subarray(8,12).toString(),'WEBP')
    assert.ok(current.objects.length)
  }
  assert.equal(new Set(book.cases.map(c=>c.category)).size,6)
  for(const cycle of book.cycles){
    assert.equal(new Set(cycle).size,24)
    for(let i=0;i<24;i+=6){
      const batch=cycle.slice(i,i+6).map(n=>book.cases[n-1])
      assert.equal(new Set(batch.map(v=>v.category)).size,6)
      assert.deepEqual(batch.map(v=>v.facility),[0,1,2,3,4,5])
    }
  }
})
test('No embedded key, score endpoint, or replacement exercise in the live view',async()=>{
  const components=['App.vue','TitleScreen.vue','LiveGame.vue','Result.vue','Report.vue','api.js']
  const ui=(await Promise.all(components.map(p=>read('../src/'+p)))).join('\n')
  assert.match(ui,/new PixelStreaming/)
  assert.match(ui,/api\('native'/)
  assert.doesNotMatch(ui,/OPENAI_API_KEY|GMS_API_KEY|AI_API_KEY|gms\.ssafy\.io|api\.openai\.com|Inspection\.vue|api\('start'|휘도 조절|저화질|고화질/)
  assert.equal(lessonNote(' 현장  기록\n'),'현장 기록')
})
test('The browser sends session CSRF only on JSON POST and reports failures',async t=>{
  const calls=[]
  t.mock.method(globalThis,'fetch',async (path,options)=>{
    calls.push({path,...options})
    if(path.endsWith('session'))return Response.json({csrf:'csrf-test'})
    if(path.endsWith('native'))return Response.json({running:true})
    return Response.json({error:'찾을 수 없습니다.'},{status:404})
  })
  await api('session')
  await api('native',{mode:'visit'})
  await assert.rejects(api('missing'),e=>e.status===404&&e.message.includes('찾을'))
  assert.equal(calls[0].method,'GET')
  assert.equal(calls[1].method,'POST')
  assert.equal(calls[1].path,'/api/native')
  assert.equal(calls[1].credentials,'same-origin')
  assert.equal(calls[1].headers['X-CSRFToken'],'csrf-test')
  assert.deepEqual(JSON.parse(calls[1].body),{mode:'visit'})
  assert.equal(calls[2].headers['X-CSRFToken'],undefined)
})
test('Cookie-only browsers without local storage still open the title',()=>{
  assert.equal(readPref('sound',true),true)
  assert.equal(readVolume(),100)
  assert.equal(readQuality(),'clear')
  assert.doesNotThrow(()=>setPref('sound',false))
})

test('Quality and the last audible volume respect saved choices and ignore invalid values',t=>{
  const original=Object.getOwnPropertyDescriptor(globalThis,'localStorage')
  t.after(()=>{
    if(original)Object.defineProperty(globalThis,'localStorage',original)
    else delete globalThis.localStorage
  })
  const entries=new Map()
  Object.defineProperty(globalThis,'localStorage',{configurable:true,value:{
    getItem:key=>entries.get(key)??null,setItem:(key,value)=>entries.set(key,value)
  }})
  assert.equal(readQuality(),'clear')
  assert.equal(entries.size,0)
  for(const value of [1,37,100]){
    setPref('volume',value)
    setPref('sound',false)
    assert.equal(readVolume(),value)
    assert.equal(readPref('sound',true),false)
  }
  for(const value of [true,'50',-1,0,1.5,101,null]){
    setPref('volume',value)
    assert.equal(readVolume(),100)
  }
  for(const value of ['balanced','performance','clear']){
    setPref('quality',value)
    assert.equal(readQuality(),value)
  }
  for(const invalid of ['"unknown"','broken','{}','null']){
    entries.set('sf.edu.quality',invalid)
    assert.equal(readQuality(),'clear')
  }
})

test('Fullscreen reserves just Escape and releases the key on exit',async t=>{
  const calls=[]
  const nav=Object.getOwnPropertyDescriptor(globalThis,'navigator')
  const doc=Object.getOwnPropertyDescriptor(globalThis,'document')
  t.after(()=>{
    if(nav)Object.defineProperty(globalThis,'navigator',nav)
    else delete globalThis.navigator
    if(doc)Object.defineProperty(globalThis,'document',doc)
    else delete globalThis.document
  })
  globalThis.document={fullscreenElement:{}}
  Object.defineProperty(globalThis,'navigator',{configurable:true,value:{keyboard:{
    lock:async keys=>calls.push(keys),
    unlock:()=>calls.push('release')
  }}})
  assert.equal(await syncEscape(),true)
  document.fullscreenElement=null
  assert.equal(await syncEscape(),false)
  assert.deepEqual(calls,[['Escape'],'release'])
  navigator.keyboard.lock=async()=>{throw Error('denied')}
  document.fullscreenElement={}
  assert.equal(await syncEscape(),false)
  delete navigator.keyboard
  assert.equal(await syncEscape(),false)
})
test('Loading screen does not display key instructions',async()=>{
  const live=await read('../src/LiveGame.vue')
  const load=live.split('class="ue-load"')[1].split('</aside>')[0]
  assert.doesNotMatch(load,/WASD|Q 포드|V 시점|F10|키보드/)
})
test('The commute screen has a home action separate from connection recovery',async()=>{
  const live=await read('../src/LiveGame.vue')
  const load=live.split('class="ue-load"')[1].split('</aside>')[0]
  assert.match(load,/commuting:!ending&&!error/)
  assert.match(load,/class="ue-load-home" @click="leave\(\)"[^\n]*홈으로 돌아가기/)
  assert.match(load,/다시 연결/)
})
