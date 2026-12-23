// After a client build, run node tests/results.mjs. All responses are local fixtures.
import {chromium} from 'playwright-core'
import {readFile, mkdir} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
import {extname, join, resolve, sep} from 'node:path'
import assert from 'node:assert/strict'

const dist=resolve(process.env.SF_CLIENT_DIST||fileURLToPath(new URL('../dist3d',import.meta.url)))
const shots=fileURLToPath(new URL('../../../Saved/FieldReview/Tests/CourseResults/',import.meta.url))
const {floors:plants,pass:limit,cases}=JSON.parse(await readFile(new URL('../../academy/data/book.json',import.meta.url),'utf8'))
const mime={'.js':'text/javascript','.css':'text/css','.html':'text/html','.jpg':'image/jpeg','.svg':'image/svg+xml','.woff2':'font/woff2'}
const origin='http://127.0.0.1:8788'
const id='11111111-1111-1111-1111-111111111111'
const training={types:['fall'],current:null}
const session={user:{role:'trainee',name:'교육생',company:{name:'테스트',types:training.types}},entries:[],
  catalogue:{plants,limit,cases,types:{fall:'추락'}},native:{enabled:true,stillTitle:true},training}
const exam={id,courseId:'test',phase:'finished',count:5,minimum:limit,practice:false,updated:'2026-12-20T01:00:00Z',
  cases:cases.slice(0,5).map(c=>({...c,caseTitle:c.name,typeId:'fall',points:9,actions:[],advice:[],trail:[],
    missed:0,wrong:0,reasons:0,hints:0}))}
await mkdir(shots,{recursive:true})
const browser=await chromium.launch({channel:process.env.SF_TEST_BROWSER||'chrome',headless:true,args:['--disable-gpu']})
try{
  for(const [name,width,height,passed] of [['Desktop',1440,900,true],['Portrait',390,844,true],['Retry',1280,720,false]]){
    const page=await browser.newPage({viewport:{width,height},reducedMotion:'reduce',serviceWorkers:'block'})
    page.setDefaultTimeout(10000)
    const errors=[]
    page.on('pageerror',error=>{errors.push(error.message);console.error(error.message)})
    exam.passed=passed
    exam.cases[0].points=passed?9:4
    exam.total=passed?45:40
    const game={id:'test',url:'ws://127.0.0.1:8788/stream',running:true,
      view:{page:10,phase:5,course:true,practice:false,finish:false},assessment:null}
    let ends=0,ticks=0
    await page.routeWebSocket(game.url,()=>{})
    await page.route('**/*',async route=>{
      const url=new URL(route.request().url())
      if(url.origin!==origin)return route.abort()
      if(url.pathname==='/api/session')return route.fulfill({json:session})
      if(url.pathname==='/api/history')return route.fulfill({json:{entries:[],native:game}})
      if(url.pathname==='/api/native'){
        const {mode}=route.request().postDataJSON()
        if(mode==='end'){ends++;game.running=false}
        if(mode==='tick')ticks++
        return route.fulfill({json:game})
      }
      if(url.pathname==='/api/course')return route.fulfill({json:training})
      if(url.pathname==='/api/exam/'+id)return route.fulfill({json:exam})
      if(/^\/media\/stills\/S\d{2}-\d+\.webp$/.test(url.pathname)){
        return route.fulfill({path:fileURLToPath(new URL('../..'+url.pathname,import.meta.url)),contentType:'image/webp'})
      }
      const path=resolve(dist,url.pathname==='/'?'index.html':url.pathname.slice(1))
      if(!path.startsWith(dist+sep)||!mime[extname(path)])return route.abort()
      return route.fulfill({path,contentType:mime[extname(path)]})
    })
    if(name==='Desktop'){
      // The final screen may arrive before the assessment has been imported.
      game.view={...game.view,page:13,finish:true}
      await page.goto(origin+'/#/play')
      await page.getByRole('heading',{name:'점검 결과를 불러옵니다'}).waitFor()
      assert.equal(ends,0)
      assert.equal(await page.locator('.ue-finish').count(),0)
      game.assessment=id
    }else if(name==='Retry'){
      // A saved result must not interrupt the explanation of the last case.
      game.assessment=id
      await page.goto(origin+'/#/play')
      await page.waitForResponse(r=>r.url().endsWith('/api/native')&&ticks>=2)
      assert.equal(ends,0)
      game.view={...game.view,page:13,finish:true}
    }else await page.goto(origin+'/#/exam/'+id)
    await page.getByRole('heading',{name:'교육 평가 결과'}).waitFor()
    assert.equal(ends,name==='Portrait'?0:1)
    assert.equal(new URL(page.url()).hash,'#/exam/'+id)
    await page.evaluate(()=>document.fonts.ready)
    assert.equal(await page.locator('.case-tabs button').count(),5)
    await page.locator('.case-tabs button').last().click()
    assert.equal(await page.locator('.case-tabs button').last().getAttribute('aria-pressed'),'true')
    await page.locator('#case-preview img').evaluate(el=>el.decode())
    assert.doesNotMatch(await page.locator('body').innerText(),/이 사례만 연습|다시 연습|내 점검 기록|새 교육 안내/)
    assert.equal(await page.getByRole('button',{name:'보고서 작성'}).count(),1)
    assert.equal(await page.locator('.result-nav').getByText('재교육 안내').count(),passed?0:1)
    await page.screenshot({path:join(shots,name+'.png'),fullPage:true})
    await page.getByRole('button',{name:'시작 화면',exact:true}).click()
    await page.getByRole('button',{name:'설정',exact:true}).click()
    const slider=page.getByRole('slider',{name:'현장 음량'})
    assert.equal(await slider.inputValue(),'100')
    await slider.fill('36')
    await slider.press('ArrowRight')
    assert.equal(await slider.getAttribute('aria-valuetext'),'37%')
    await page.screenshot({path:join(shots,name+'Volume.png')})
    await slider.press('Home')
    assert.equal(await slider.inputValue(),'0')
    await page.reload()
    await page.getByRole('button',{name:'설정',exact:true}).click()
    assert.equal(await slider.inputValue(),'0')
    await page.getByRole('button',{name:/현장 소리.*꺼짐/}).click()
    assert.equal(await slider.inputValue(),'37')
    await slider.press('End')
    assert.equal(await slider.inputValue(),'100')
    assert.deepEqual(errors,[])
    await page.close()
    console.log(name+' passed')
  }
}finally{await browser.close()}
