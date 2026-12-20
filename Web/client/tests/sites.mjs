import { chromium } from 'playwright-core'
import fs from 'node:fs'
import {resolve,extname,sep} from 'node:path'
import assert from 'node:assert/strict'
const dir=resolve('../../Saved/FieldReview/Tests/PolicyWeb')
const dist=resolve('dist3d')
const origin='http://127.0.0.1:8788'
const mime={'.js':'text/javascript','.css':'text/css','.html':'text/html','.jpg':'image/jpeg','.svg':'image/svg+xml','.woff2':'font/woff2'}
fs.mkdirSync(dir,{recursive:true})
const data=JSON.parse(fs.readFileSync('../academy/data/book.json','utf8'))
const catalogue={
 plants:data.floors.map((p,i)=>({...p,id:i})),
 cases:data.cases.map(r=>Object.fromEntries(['id','number','name','category','typeId','facility','area','caseTitle'].map(k=>[k,r[k]]))),
 types:Object.fromEntries(data.cases.map(c=>[c.typeId,c.category])),count:5,limit:data.pass
}
const path=process.env.SF_CHROME||['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','/usr/bin/google-chrome','/usr/bin/chromium'].find(x=>fs.existsSync(x))
const b=await chromium.launch({executablePath:path,headless:true,args:['--disable-background-networking']})
try{
 const p=await b.newPage({viewport:{width:1280,height:720},locale:'ko-KR',reducedMotion:'reduce'})
 const errors=[],actions=[],policies=[]
 let selected=Object.keys(catalogue.types)
 await p.route('**/*',r=>{
   const u=new URL(r.request().url())
   if(u.origin!==origin)return r.abort()
   if(/^\/media\/stills\/S\d\d-\d\.webp$/.test(u.pathname))
     return r.fulfill({path:resolve('..',u.pathname.slice(1)),contentType:'image/webp'})
   const target=resolve(dist,u.pathname==='/'?'index.html':u.pathname.slice(1))
   if(!target.startsWith(dist+sep)||!fs.existsSync(target))return r.abort()
   return r.fulfill({path:target,contentType:mime[extname(target)]})
 })
 await p.route('**/api/exam-types',r=>{
    selected=r.request().postDataJSON().types
    policies.push(selected)
    return r.fulfill({json:{types:selected}})
 })
 p.setDefaultTimeout(8000)
 p.on('pageerror',e=>errors.push(e.message.slice(0,160)))
 await p.route('**/api/session',r=>r.fulfill({json:{catalogue,types:selected,native:{enabled:true,running:false,stillTitle:true},entries:[],ai:false}}))
 // Intercept every launch here, including unexpected ones. This test verifies
 // button routing without opening the engine or creating an attempt.
 await p.route('**/api/native',r=>{
   actions.push(r.request().postDataJSON())
   return r.fulfill({status:400,json:{error:'테스트 응답'}})
 })
 const click=label=>p.getByRole('button',{name:label,exact:true}).click()
 const snap=async name=>p.screenshot({path:resolve(dir,'SiteUI-'+name+'.jpg'),quality:90})
 async function selection(btn,mode,n){
   await btn.click()
   await p.locator('.global-error').waitFor()
   assert.equal(actions.at(-1).mode,mode)
   assert.equal(actions.at(-1).case,n)
   await p.locator('.global-error button').click()
 }
 await p.goto(origin)
 await click('설정')
 await click('사업장별 연습')
 const groups=p.locator('.practice-type')
 assert.equal(await groups.count(),6)
 await p.evaluate(()=>document.fonts.ready)
 await snap('practice')
 for(let i=0;i<6;i++){
   const panel=groups.nth(i),plant=catalogue.plants[i],expected=catalogue.cases.filter(r=>r.facility===i)
   assert.equal(expected.length,4)
   assert.ok((await panel.innerText()).includes(plant.title))
   if(i)await panel.locator('.practice-head').click()
   const jobs=panel.locator('.practice-cases button')
   assert.equal(await jobs.count(),4)
   for(const [idx,r] of expected.entries()){
     const text=await jobs.nth(idx).innerText()
     for(const part of [r.name,r.id.toUpperCase(),r.area,r.category])assert.ok(text.includes(part),text)
     await selection(jobs.nth(idx),'practice',r.number)
   }
 }
 await snap('yard')
 await p.locator('.panel-practice .title-panel-exam').click()
 assert.equal(await p.locator('.route-list li').count(),5)
 await p.keyboard.press('Escape')
 await click('관리자 화면')
 const rows=p.locator('.admin-row')
 const select=p.getByLabel('사업장 선택')
 const search=p.getByLabel('시나리오 검색')
 assert.equal(await rows.count(),24)
 await snap('manage')
 const policiesUI=p.locator('.exam-types')
 assert.equal(await policiesUI.locator('button[aria-pressed=true]').count(),6)
 await click('전체 해제')
 assert(await p.locator('.policy-actions button').first().isDisabled())
 for(const name of ['전기','추락'])
   await policiesUI.getByRole('button',{name,exact:true}).click()
 assert.match(await p.locator('.type-summary').textContent(),/3건과 2건/)
 await click('유형 저장')
 await p.getByText('저장 완료',{exact:true}).waitFor()
 assert.deepEqual(policies,[[...['전기','추락'].map(name=>data.cases.find(c=>c.category===name).typeId)]])
 await snap('selected')
 await click('점검 시작 화면 →')
 await p.locator('.picked-types').waitFor()
 assert.match(await p.locator('.picked-types').textContent(),/전기.*추락/)
 await p.keyboard.press('Escape')
 await click('관리자 화면')
 assert.equal(await policiesUI.locator('button[aria-pressed=true]').count(),2)
 for(let i=0;i<6;i++){
   await select.selectOption(String(i))
   assert.equal(await rows.count(),4)
   for(const [j,r] of catalogue.cases.filter(r=>r.facility===i).entries()){
     const row=rows.nth(j)
     const text=await row.innerText()
     for(const part of [r.name,r.area,r.category,catalogue.plants[i].code])assert.ok(text.includes(part),text)
     await selection(row.locator('button').first(),'film',r.number)
     await selection(row.locator('.primary'),'field',r.number)
   }
 }
 await p.locator('.admin-chips').getByRole('button',{name:'화학',exact:true}).click()
 await search.fill('CO2 선박')
 assert.equal(await rows.count(),1)
 assert.ok((await rows.first().innerText()).includes('S24'))
 await snap('filter')
 await search.fill('S01')
 assert.equal(await rows.count(),0)
 await click('조건 초기화')
 assert.equal(await rows.count(),24)
 await search.fill('F1 분쇄')
 assert.equal(await rows.count(),2)
 await click('조건 초기화')
 for(const [w,h] of [[1920,1080],[1024,768],[920,735],[768,1024],[390,844],[360,630]]){
    await p.setViewportSize({width:w,height:h})
    const overflow=await p.locator('.panel-admin,.admin-controls,.admin-row,.admin-list,.exam-types,.policy-actions').evaluateAll(rows=>rows.filter(r=>r.scrollWidth-r.clientWidth>2).map(r=>r.className))
    assert.deepEqual(overflow,[],w+' overflow')
    if(w===390)await snap('compact')
 }
 assert.equal(actions.length,72)
 await p.setViewportSize({width:1280,height:720})
 for(const [attempt,scores] of [[1,[10,5,10,10,10]],[2,[6,6,6,6,6]]]){
   const id='d0000000-1111-2222-3333-12345678901'+attempt
   const cases=scores.map((points,i)=>({
     ...catalogue.cases[i],points,wrong:0,missed:0,hints:0,reasons:10-points,
     actions:[],trail:[],advice:[]
   }))
   const passed=scores.every(n=>n>=6)
   const exam={id,phase:'finished',cases,count:cases.length,total:scores.reduce((a,b)=>a+b),passed,
               updated:'2026-12-19T00:00:00+09:00',practice:false,minimum:6}
   await p.route('**/api/exam/'+id,r=>r.fulfill({json:exam}))
   await p.goto(origin+'/#/exam/'+id)
   await p.locator('.result-stamp').filter({hasText:passed?'이수':'재시험'}).waitFor()
   assert.equal(await p.locator('.case-tabs button').count(),5)
   assert.equal(await p.locator('.case-score.improve').count(),passed?0:1)
   assert.equal(await p.locator('#case-preview h2').innerText(),cases[passed?0:1].name)
   assert.match(await p.locator('.pass-line').innerText(),/5건.*6점/)
   await p.locator('#case-preview img').evaluate(img=>img.decode())
   await snap(passed?'pass':'retake')
   await selection(p.locator('.result-nav').getByRole('button',{name:passed?'새 시험 시작':'재시험 시작'}),passed?'exam':'retry',undefined)
   assert.equal(actions.at(-1).assessment,passed?undefined:id)
 }
 assert.deepEqual(errors,[])
 console.log('6 sites, 24 practice jobs, 48 direct launch routes, combined filter/search, 6 screen sizes, 45/50 retry and 30/50 pass OK')
}finally{await b.close()}