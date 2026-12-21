// Test the production manager UI without modifying any company or course.
import {chromium} from 'playwright-core'
import {readFile} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import {resolve,sep} from 'node:path'
import assert from 'node:assert/strict'

const dist=fileURLToPath(new URL('../dist3d/',import.meta.url))
const {floors:plants,pass:limit,cases}=JSON.parse(await readFile(new URL('../../academy/data/book.json',import.meta.url),'utf8'))
const origin='http://127.0.0.1:8788'
const types=Object.fromEntries(cases.map(c=>[c.typeId,c.category]))
const catalogue=Object.entries(types).map(([id,name])=>({id,name,cases:cases.filter(c=>c.typeId===id)}))
const company={name:'세이프팩토리',types:[],code:'EXAMPLE',catalogue,minimum:2,size:5}
const failure={passed:false,total:31,maximum:50}
const ongoing={completed:2,count:5}
const sample=[
  {name:'교육생 가',username:'first',current:ongoing,last:failure,finishedCount:1},
  {name:'교육생 나',username:'second',last:{...failure,passed:true,total:43},finishedCount:1},
  {name:'교육생 다',username:'third',last:failure,finishedCount:1},
  {name:'교육생 라',username:'fourth',finishedCount:0}
]
const browser=await chromium.launch({channel:process.env.SF_TEST_BROWSER||'chrome',headless:true,args:['--disable-gpu']})
try{
  const page=await browser.newPage({viewport:{width:1440,height:810},reducedMotion:'reduce',serviceWorkers:'block',offline:true})
  const errors=[],sent=[]
  let trainees=[]
  page.on('pageerror',e=>errors.push(e.message))
  page.setDefaultTimeout(18000)
  await page.route('**/*',route=>{
    const url=new URL(route.request().url())
    if(url.origin!==origin)return route.abort()
    if(url.pathname==='/api/session'||url.pathname==='/api/history')
      return route.fulfill({json:{user:{role:'manager',name:'테스트',company},catalogue:{plants,cases,types,limit},entries:[],native:{stillTitle:true}}})
    if(url.pathname==='/api/company/types'){
      company.types=route.request().postDataJSON().types
      sent.push(company.types)
      return route.fulfill({json:company})
    }
    if(url.pathname==='/api/company')return route.fulfill({json:company})
    if(url.pathname==='/api/company/trainees')return route.fulfill({json:{trainees}})
    const path=resolve(dist,url.pathname==='/'?'index.html':url.pathname.slice(1))
    return path.startsWith(resolve(dist)+sep)?route.fulfill({path}):route.abort()
  })
  await page.goto(origin)
  const tab=name=>page.getByRole('tab',{name})
  const cards=page.locator('.type-card')
  const save=page.getByRole('button',{name:'저장',exact:true})
  const noOverflow=async()=>assert.deepEqual(await page.locator('.role-page,.role-content,.trainee-list,.type-card').evaluateAll(all=>
    all.filter(x=>x.scrollWidth>x.clientWidth+1).map(x=>x.className)),[])
  await cards.first().waitFor()
  assert.equal(await cards.count(),6)
  assert.equal(await page.locator('.type-cases>span').count(),24)
  assert(await tab('교육생 현황').isDisabled())
  await cards.first().click()
  assert(await save.isDisabled())
  await cards.nth(2).click()
  await save.click()
  await page.locator('.role-ok').waitFor()
  assert.deepEqual(sent,[[catalogue[0].id,catalogue[2].id]])
  assert(await save.isDisabled())
  await tab('교육생 현황').click()
  await page.getByText(/아직 가입한 교육생/).waitFor()
  await tab('초대코드').click()
  assert.equal(await page.locator('.invite code').innerText(),company.code)
  trainees=sample
  await tab('교육생 현황').click()
  await page.locator('.role-table').waitFor()
  assert.deepEqual(await page.locator('.trainee-counts dd').allTextContents(),['4명','1명','1명','1명'])
  assert.deepEqual(await page.locator('.trainee-state').allTextContents(),['진행 중','이수','재교육','미시작'])
  assert.equal(await page.locator('.course-track i.filled').count(),2)
  assert.match(await page.locator('tbody tr').first().innerText(),/31 \/ 50점/)
  assert.equal(await tab('교육생 현황').evaluate(el=>getComputedStyle(el).backgroundColor),'rgb(255, 207, 84)')
  assert((await tab('교육생 현황').boundingBox()).x<(await page.locator('.role-heading').boundingBox()).x)
  for(const [width,height] of [[320,670],[390,844],[768,1024],[1024,630],[1280,720],[1920,1080]]){
    await page.setViewportSize({width,height})
    await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))
    await noOverflow()
    await tab('교육 유형 수정').click()
    await noOverflow()
    await tab('교육생 현황').click()
    await page.locator('.role-table').waitFor()
  }
  await page.getByRole('button',{name:'시작 화면',exact:true}).click()
  await page.getByRole('button',{name:'점검 시작하기',exact:true}).waitFor()
  assert.deepEqual(errors,[])
  console.log('Manager UI passed. Saved types, unstarted / active / passed / retry, totals, 6 viewports.')
}finally{await browser.close()}
