const {chromium}=require('playwright')
const {resolve,join}=require('node:path')
const {pathToFileURL}=require('node:url')
const fs=require('node:fs')
const assert=require('node:assert/strict')
const {screens,paths}=require('./catalog.cjs')
const root=resolve(__dirname,'../..')
const target=pathToFileURL(join(root,process.env.SF_PREVIEW==='1'?'Saved/UEPicker/review-preview.html':'SafeFactoryUE_UIUX_Picker.html')).href
const output=join(root,'Saved/UEPicker/check')
fs.mkdirSync(output,{recursive:true})
const delay=ms=>new Promise(r=>setTimeout(r,ms))
const issues=[],external=[]
let page,browser
const loc=sel=>page.locator(sel)
const by=(name,scope=page)=>scope.getByRole('button',{name,exact:true})
const button=async(name,scope)=>by(name,scope).first().click()
const click=async sel=>loc(sel).first().click()
const snap=async name=>{await delay(180);await page.screenshot({path:join(output,name+'.jpg'),quality:92,timeout:16000})}
async function open(id){
 await click('.card[data-id="'+id+'"] .openCard')
 await loc('.detail[open]').waitFor()
 await checkStage(id)
}
async function checkStage(id){
 await page.waitForFunction(id=>document.querySelector('.detail[open] .badge')?.textContent===id,id)
 const entry=screens.find(i=>i.id===id)
 if(entry?.kind==='web'&&!(id==='A10'&&await loc('.qualities').count())){
   await loc('.detail iframe.ready').waitFor()
 }else{
   await page.waitForFunction(()=>{
    const p=document.querySelector('.nativePlane')
    const v=p.querySelector('video')
    const imgs=Array.from(p.querySelectorAll('img'))
    return v?v.readyState>=1:imgs.length&&imgs.every(img=>img.complete&&img.naturalWidth>10)
   })
 }
 assert.equal(await loc('.fail').count(),0)
}
async function closeScreen(){
 await button('상세 닫기')
 await loc('.detail').waitFor({state:'detached'})
}
async function fire(fragment=''){
 browser=await chromium.launch({headless:true,channel:'chrome',args:['--disable-background-networking','--disable-extensions','--renderer-process-limit=1','--mute-audio','--js-flags=--optimize-for-size']})
 page=await browser.newPage({viewport:{width:1440,height:900},locale:'ko-KR',acceptDownloads:true})
 page.setDefaultTimeout(9500)
 page.on('pageerror',e=>{if(issues.length<10)console.log('ERROR',e.message.slice(0,210));issues.push(e.message.slice(0,260))})
 page.on('console',m=>{if(['warning','error'].includes(m.type())){const k=m.text().slice(0,260);if(issues.length<10)console.log(m.type(),k);issues.push(k)}})
 page.on('request',r=>{if(/^https?:/i.test(r.url()))external.push(r.url().slice(0,64))})
 await page.route(/^https?:/,route=>route.abort())
 const t=Date.now()
 await page.goto(target+fragment,{waitUntil:'load',timeout:90000})
 await loc('.card').first().waitFor()
 await page.evaluate(()=>document.fonts.ready)
 console.log('Local load ms',Date.now()-t,'screens',await loc('.card').count())
 assert.equal(await loc('.card').count(),screens.length)
}
async function run(){
 const flag=process.argv[2]
 await fire(flag==='links'?'#A10-4':'')

 if(flag==='links'){
   await checkStage('A10')
   await loc('.qualities').waitFor()
   assert.equal(await loc('.fpsNote tbody tr').count(),3)
   assert.deepEqual(await loc('.fpsNote .defaultMode td').allTextContents(),['35.8','30.5','27.0'])
   await snap('link-clarity')
   await page.goto(target+'#B02')
   await checkStage('B02')
   await loc('.overlap').waitFor()
   await page.goto(target+'#B04-2')
   await checkStage('B04')
   assert.equal(await loc('.variants select').inputValue(),'20')
   await page.goto(target+'#S24-3')
   await checkStage('S24')
   await loc('.overlap').waitFor()
   await page.goto(target+'#F03')
   await checkStage('F03')
   for(const key of ['f','w','r']){
     await page.keyboard.press(key)
     assert.equal(await loc('.variants button[aria-pressed=true]').textContent(),'승차장')
   }
   for(const [key,label] of [['e','탑승'],['w','출발'],['v','운전석'],['v','높은 시점'],['v','출발'],
      ['d','주차장 회전'],['w','차단기'],['w','G1 통과'],['d','교차로 우회전'],['w','외부 도로'],
      ['a','좌회전'],['w','해진조선 정문'],['w','입차'],['w','단지 내 주차'],['w','단지 내 주차'],
      ['v','주차 운전석'],['e','하차'],['w','하차 완료']]){
     await page.keyboard.press(key)
     await page.waitForFunction(s=>document.querySelector('.variants button[aria-pressed=true]')?.textContent===s,label)
     await checkStage('F03')
     if(label==='운전석'||label==='G1 통과'||label==='좌회전'||label==='단지 내 주차')await snap('G1-'+key)
   }
   await page.keyboard.press('w')
   await checkStage('F04')
   await closeScreen()
   await page.goto(target+'#A10-9')
   await delay(200)
   assert.equal(await loc('.detail').count(),0)
 }

 if(!flag||flag==='smoke'){
   await snap('home')
   for(const id of ['A01','B02','C01','A10','D02','G04','H04']){
     console.log(id)
     await open(id)
     await snap('preview-'+id)
     if(id==='A01'){
       await button('설정',page.frameLocator('iframe'))
       await checkStage('A05')
       await button('화질 · 화질 우선',page.frameLocator('iframe'))
       await checkStage('A10')
     }
     if(id==='B02'){
       await button('강조 구간')
       await loc('.nativePlane video').waitFor()
       await page.waitForFunction(()=>document.querySelector('.nativePlane video').currentTime>9)
       await snap('impact')
     }
     await closeScreen()
   }
   await button('진행 흐름')
   await snap('path')
   await button('색상·글꼴')
   await snap('colors')
   await button('사례별 재연')
   await snap('cases')
   await open('S24')
   await snap('s24')
   await closeScreen()
 }


 if(flag==='all'){
  let variants=0
  for(const s of screens){
   console.log(s.id,s.shots.length)
   await open(s.id)
   for(let n=0;n<s.shots.length;n++){
    if(n)await loc('.variants button').nth(n).click()
    await checkStage(s.id)
    const state=await page.evaluate(()=>{
      const box=document.querySelector('.nativeBox')?.getBoundingClientRect()
      return [document.querySelector('.variants button[aria-pressed=true]')?.textContent,
       box?.width,box?.height,document.querySelector('iframe')?.contentDocument?.body?.innerText?.length]
    })
    if(!(state[0]&&state[1]>400&&state[2]>230))throw Error('No live frame for '+s.id+' '+n+' '+JSON.stringify(state))
    if(s.kind==='web'&&state[3]<1&&s.id!=='C08'&&s.id!=='A10')throw Error('Blank website '+s.id)
    variants++
   }
   if(s.other){
     await button('나란히',loc('.toolrow'))
     await page.waitForFunction(()=>document.querySelector('.reference img')?.naturalWidth>0)
     await button('참고 화면')
     await button('현재 UE')
   }
   await closeScreen()
  }
  console.log('Screen states',variants)
  await button('사례별 재연')
  assert.equal(await loc('.card').count(),24)
  for(let n=1;n<=24;n++){
   const id='S'+String(n).padStart(2,'0')
   await open(id)
   await button('사고 순간')
   await checkStage(id)
   await page.waitForFunction(()=>{const v=document.querySelector('video');return v&&v.currentTime>7&&v.readyState>=2&&!v.paused})
   const v=await loc('video').evaluate(v=>[v.videoWidth,v.videoHeight,v.duration,v.muted])
   assert.ok(v[0]===960&&v[1]===540&&Math.abs(v[2]-13)<.2&&v[3]===true,id+' duration '+JSON.stringify(v))
   await button('효과 비교')
   await page.waitForFunction(()=>document.querySelectorAll('.overlap img').length===2&&Array.from(document.querySelectorAll('.overlap img')).every(e=>e.naturalWidth>=900))
   await closeScreen()
   if(n%4===0)console.log('Movies',n)
  }
  await button('진행 흐름')
  for(const [i,route] of paths.entries()){
   await loc('.railBody button').nth(i).click()
   assert.equal(await loc('.pathSteps .step').count(),route.ids.length)
   await button('첫 단계 열기')
   await checkStage(route.ids[0])
   await button('다음 화면')
   await checkStage(route.ids[1])
   await closeScreen()
  }
  await button('색상·글꼴')
  assert.equal(await loc('.styleCard').count(),8)
  assert.equal(await loc('.styleCard img').evaluateAll(imgs=>imgs.every(i=>i.complete&&i.naturalWidth>0)),true)
 }

 if(flag==='layout'){
  for(const w of [1920,1366,1100,992,820,760,655,390,320,844]){
   const h=({1920:1080,1366:768,1100:700,992:650,820:1050,760:960,655:880,390:844,320:675,844:390})[w]
   await page.setViewportSize({width:w,height:h})
   await button('화면 모음')
   await delay(140)
   async function layout(title){
    const result=await page.evaluate(()=>{
     const issues=[]
     for(const el of document.querySelectorAll('.brand,.tabs,header,.toolbar,main,.heading,.rail .railBody,.picks,.cardName,.styleCard,.paths,.routeTop,.detailBody,.detailsForm,.inspect,.toolrow,.workbench,.underStage,.actions,.variants,.stageColumn,.drawerSummary,.drawerTools,.selectedList,.summaryLine,.overlayBody')){
       if(el.clientWidth&&el.scrollWidth-el.clientWidth>2)issues.push([el.className,el.clientWidth,el.scrollWidth])
     }
     return [document.documentElement.scrollWidth,innerWidth,issues.slice(0,5)]
    })
    if(result[0]>result[1]+2||result[2].length)console.log('WIDTH',w,title,JSON.stringify(result))
    assert.ok(result[0]<=result[1]+2)
   }
   await layout('grid')
   if([1366,390,320,992].includes(w))await snap('grid'+w)
   await button('목록 보기');await layout('list')
   await button('카드 보기')
   await open('B02')
   await layout('B02')
   if([1366,390,320,992].includes(w))await snap('inspect'+w)
   await button('나란히',loc('.toolrow'));await delay(100)
   await layout('compared')
   if(w===390)await snap('pairPhone')
   await button('현재 UE')
   await button('크게 보기')
   await delay(100)
   if(w===844)await snap('landscape')
   await button('정보 함께 보기')
   await closeScreen()
   await open('A10')
   await button('기존 ↔ 균형')
   await checkStage('A10')
   await layout('A10')
   assert.ok(await loc('.fpsNote').evaluate(el=>el.scrollWidth<=el.clientWidth+1))
   await closeScreen()
   await button('진행 흐름');await layout('paths')
   await button('색상·글꼴');await layout('colors')
   await button('선택 목록 0')
   await layout('drawer')
   await button('닫기',loc('.overlay'))
   await loc('.overlay').waitFor({state:'detached'})
   console.log('Width',w)
  }
 }

 if(flag==='notes'){
  // A temporary Playwright context exercises a real export without touching the owner's profile.
  const src=resolve(process.argv[3])
  const data=JSON.parse(fs.readFileSync(src,'utf8').replace(/^\ufeff/,''))
  assert.ok(data.items.length)
  await loc('.fileBar input').setInputFiles(src)
  await button('불러오기',loc('.overlay'))
  await loc('.overlay').waitFor({state:'detached'})
  await page.reload({timeout:90000})
  await loc('.fileBar .primary').click()
  assert.equal(await loc('.savedRow').count(),data.items.length)
  const [download]=await Promise.all([page.waitForEvent('download'),button('JSON 저장')])
  const dest=join(output,'round-trip.json')
  await download.saveAs(dest)
  const exported=JSON.parse(fs.readFileSync(dest,'utf8'))
  assert.equal(exported.format,data.format)
  assert.equal(exported.items.length,data.items.length)
  for(const item of data.items){
   const updated=exported.items.find(r=>r.id===item.id)
   assert.ok(updated,item.id)
   for(const f of ['ui','ux','note'])assert.equal(updated[f],item[f],item.id+' '+f)
  }
  console.log('Preserved',data.items.length,'notes incl. whitespace')
 }
 if(flag==='revision'){
  const grade=async id=>{await checkStage(id);console.log('→',id)}
  await open('C01')
  for(const k of ['g','j','r']){await page.keyboard.press(k);await grade('C01')}
  await page.keyboard.press('Escape')
  await grade('C07')
  await button('현장 수첩',page.frameLocator('iframe'))
  await grade('C06')
  await button('탐방',loc('.nativePlane'))
  await grade('F05')
  await button('본단지 선택')
  await button('출장 차량에서 출발')
  await grade('F03')
  await page.keyboard.press('f')
  assert.equal(await loc('.variants button[aria-pressed=true]').textContent(),'승차장')
  await page.keyboard.press('e')
  assert.equal(await loc('.variants button[aria-pressed=true]').textContent(),'탑승')
  await closeScreen()
  await open('B01')
  await loc('.nativePlane video').evaluate(async v=>{v.muted=true;await v.play();v.currentTime=v.duration-.3})
  await page.waitForFunction(()=>document.querySelector('.detail[open] .badge')?.textContent==='B04')
  await grade('B04')
  await delay(5550)
  await grade('B04')
  await button('현장 점검 시작',loc('.nativePlane'))
  await grade('C02')
  await closeScreen()
  await open('G01')
  for(const k of ['9','j']){await page.keyboard.press(k);await grade('G01')}
  await page.keyboard.press('n')
  await grade('C01')
  await closeScreen()
 }
 if(flag==='choices'){
  const card=id=>loc('.card[data-id="'+id+'"]')
  await page.keyboard.press('/')
  await page.keyboard.type('B02')
  assert.equal(await loc('.card').count(),1)
  await page.keyboard.press('Escape')
  assert.equal(await loc('.card').count(),screens.length)
  await card('B02').locator('.both').click()
  await card('A01').getByText('UI 디자인').click()
  await open('A10')
  const input=loc('.note textarea')
  const value='표지판 확인 <b>메모</b>\n글씨, UI 검토 ✔'
  await input.fill(value)
  await closeScreen()
  await loc('.fileBar .primary').click()
  assert.equal(await loc('.savedRow').count(),3)
  await snap('drawer')
  await button('텍스트 보기')
  const data=await loc('.selectedList pre').innerText()
  assert.ok(data.includes('B02')&&data.includes('A10')&&data.includes(value)&&data.includes('Film.inl'))
  await button('목록 편집')
  const [download]=await Promise.all([page.waitForEvent('download'),button('JSON 저장')])
  const dest=join(output,'selection.json')
  await download.saveAs(dest)
  const arr=JSON.parse(fs.readFileSync(dest,'utf8')).items
  assert.equal(arr.length,3)
  assert.equal(arr.find(s=>s.id==='A10').note,value)
  await page.reload({timeout:60000})
  await button('선택한 화면 2')
  assert.equal(await loc('.card').count(),2)
  await loc('.fileBar .primary').click()
  await button('비우기');await button('모두 지우기')
  assert.equal(await loc('.savedRow').count(),0)
  await button('닫기',loc('.overlay'))
  await loc('.fileBar input').setInputFiles(dest)
  await button('불러오기',loc('.overlay'))
  await loc('.overlay').waitFor({state:'detached'})
  assert.equal(await loc('.card').count(),2)
  await loc('.fileBar input').setInputFiles({name:'invalid.json',mimeType:'application/json',buffer:Buffer.from('{"items":[{"id":"B02"}]}')})
  await loc('.overlay').getByText('파일을 확인해 주세요.').waitFor()
  await button('닫기',loc('.overlay'))
  assert.equal(await loc('.card').count(),2)
  await button('색상·글꼴')
  await loc('.styleCard .custom button').first().click()
  await loc('.fileBar input').setInputFiles(dest)
  await button('목록 합치기')
  await loc('.fileBar .primary').click()
  assert.equal(await loc('.savedRow').count(),4)
  await button('닫기',loc('.overlay'))
  await loc('.fileBar input').setInputFiles(dest)
  await button('목록 교체')
  await loc('.fileBar .primary').click()
  assert.equal(await loc('.savedRow').count(),3)
  await loc('.savedLink').first().click()
  await checkStage('A01')
  await closeScreen()
 }

 if(flag==='interact'){
   const ui=()=>page.frameLocator('.detail iframe')
   const grade=async id=>{await checkStage(id);console.log('→',id)}
   await open('A01')
   await button('설정',ui())
   await grade('A05')
   await button('화질 · 화질 우선',ui())
   await grade('A10')
   const modes=ui().locator('.quality-list button')
   assert.equal(await modes.last().getAttribute('aria-pressed'),'true')
   assert.equal(await modes.last().locator('b span').innerText(),'기본')
   await modes.nth(1).click()
   await ui().getByText('화질 · 균형',{exact:true}).waitFor()
   assert.equal(await loc('.variants button[aria-pressed=true]').innerText(),'균형')
   await button('기존 ↔ 균형')
   await grade('A10')
   await snap('quality1')
   await button('균형 ↔ 화질 우선')
   await grade('A10')
   await snap('quality2')
   await button('균형')
   await grade('A10')
   await button('관리자 화면',ui())
   await grade('A07')
   await ui().getByRole('searchbox').fill('S20')
   assert.equal(await ui().locator('.admin-row').count(),1)
   await ui().locator('.admin-row button').first().click()
   await grade('S20')
   const video=loc('video')
   await page.waitForFunction(()=>document.querySelector('video')?.currentTime>.2)
   await video.focus()
   await page.waitForFunction(()=>document.querySelector('video')?.currentTime>1.1)
   const before=await video.evaluate(v=>v.currentTime)
   for(const key of ['Space','r','Enter']){
    await page.keyboard.press(key)
    assert.ok(await video.evaluate((v,t)=>!v.paused&&v.currentTime>=t,before),'unexpected replay control '+key)
   }
   await page.waitForFunction(t=>document.querySelector('video')?.currentTime>t+.15,before)
   await button('효과 비교')
   await grade('S20')
   await button('사고 전 안내')
   await grade('B04')
   assert.ok((await loc('.variants select').inputValue())==='20')
   await button('현장 점검 시작',loc('.underStage'))
   await grade('C02')
   await page.keyboard.press('q')
   await grade('D02')
   await button('어디를 먼저 확인할까?')
   const input=loc('input[aria-label="질문 입력 예시"]')
   assert.equal(await input.inputValue(),'어디를 먼저 확인할까?')
   await input.press('Enter')
   await loc('.variants button[aria-pressed=true]').getByText('힌트 수신').or(loc('.variants button[aria-pressed=true]').filter({hasText:'힌트 수신'})).first().waitFor()
   await page.keyboard.press('e')
   await grade('D01')
   await page.keyboard.press('1')
   await grade('D03')
   await page.keyboard.press('1')
   await grade('D04')
   await page.keyboard.press('2')
   await grade('D05')
   await page.keyboard.press('e')
   await grade('E01')
   await closeScreen()
   await open('I02')
   await button('1번 항목 열기')
   await button('2번 항목 열기')
   await grade('S01')
   await closeScreen()
   await open('C07')
   await ui().getByRole('checkbox',{name:'FPS 표시'}).check()
   await button('계속하기',ui())
   await grade('C08')
   assert.ok((await ui().locator('.ue-fps').textContent()).includes('30 FPS'))
   await button('현장 메뉴',ui())
   await grade('C07')
   await button('시작 화면으로',ui())
   await grade('A01')
   await button('내 점검 기록',ui())
   await grade('A04')
   await ui().locator('.record-line button').first().click()
   await grade('G05')
   await closeScreen()
   await open('G04')
   await button('보고서 작성',ui())
   await grade('H01')
   await by('다음 쪽',ui()).click()
   await grade('H02')
   await by('다음 쪽',ui()).click()
   await grade('H03')
   for(let i=0;i<3;i++)await ui().locator('textarea').nth(i).fill('검토 화면에 넣은 예시 의견입니다.')
   await button('보고서 발급',ui())
   await grade('H04')
   await by('인쇄 / PDF 저장',ui()).waitFor()
   await snap('published')
   await button('수정',ui())
   await grade('H03')
   await closeScreen()
 }
 assert.deepEqual(issues,[],'errors: '+issues.slice(0,3).join(' / '))
 assert.deepEqual(external,[])
 console.log('OK',flag||'smoke')
}
run().catch(async e=>{console.error(e.message.slice(0,850),e.stack?.split('\n').slice(-4));if(page&&!page.isClosed())await snap('error').catch(()=>{});process.exitCode=1}).finally(()=>browser?.close())
