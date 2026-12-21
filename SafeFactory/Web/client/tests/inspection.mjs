// Inspect the production Vue app without starting a game or touching a user profile.
// From Web/client, run npm run build followed by node tests/inspection.mjs.
import {chromium} from 'playwright-core'
import {readFile, mkdir} from 'node:fs/promises'
import {existsSync} from 'node:fs'
import {fileURLToPath} from 'node:url'
import {join, extname, resolve, sep} from 'node:path'
import assert from 'node:assert/strict'

const dev=existsSync(new URL('../../game-build.txt',import.meta.url))
const dist=fileURLToPath(new URL(dev?'../dist3d/':'../dist/',import.meta.url))
const shots=fileURLToPath(new URL('../../../Saved/FieldReview/Tests/InspectionWeb/',import.meta.url))
const {floors:plants,pass:limit,cases}=JSON.parse(await readFile(new URL('../../academy/data/book.json',import.meta.url),'utf8'))
const mime={'.js':'text/javascript','.css':'text/css','.html':'text/html','.jpg':'image/jpeg','.svg':'image/svg+xml','.woff2':'font/woff2'}
const origin='http://127.0.0.1:8788'
await mkdir(shots,{recursive:true})
const browser=await chromium.launch({channel:process.env.SF_TEST_BROWSER||'chrome',headless:true,args:['--disable-gpu']})
try{
  for(const [name,completed,action,width,height] of [
    ['Start',0,'exam',1280,720],['Continue',2,'resume',1440,810],
    ['Restart',2,'exam',1280,720],['Running',3,'exam',1366,768],
    ['Portrait',4,'visit',390,844],['Small',2,'resume',960,540]
  ]){
    const page=await browser.newPage({viewport:{width,height},reducedMotion:'reduce',serviceWorkers:'block'})
    page.setDefaultTimeout(15000)
    const errors=[],requests=[],running=name==='Running'
    page.on('pageerror',error=>errors.push(error.message))
    const native={enabled:true,stillTitle:true,running,resume:!!completed,completed,currentCase:21,completedCases:[9,6,16,12].slice(0,completed),scores:[9,8,0,10,7].slice(0,completed)}
    await page.route('**/*',async route=>{
      const url=new URL(route.request().url())
      if(url.origin!==origin)return route.abort()
      if(url.pathname==='/api/session'||url.pathname==='/api/history')
        return route.fulfill({json:{user:{role:'manager',name:'관리자',company:{name:'테스트',types:['elec','fall']}},catalogue:{plants,limit,cases,types:{elec:'전기',fall:'추락'}},types:['elec','fall'],entries:[],native}})
      if(url.pathname==='/api/native'){
        requests.push(route.request().postDataJSON().mode)
        // Capture the loader while the local session is still being created.
        return
      }
      const path=resolve(dist,url.pathname==='/'?'index.html':url.pathname.slice(1))
      if(!path.startsWith(resolve(dist)+sep))return route.abort()
      return route.fulfill({path,contentType:mime[extname(path)]})
    })
    await page.goto(origin)
    await page.getByRole('button',{name:'점검 시작하기'}).click()
    await page.locator('.route-panel').waitFor()
    await page.evaluate(()=>document.fonts.ready)
    const group=page.locator('.route-list')
    assert.equal(await group.locator('li').count(),5)
    assert.deepEqual(await group.locator('.done b').allTextContents(),native.scores.map(score=>score+'점'))
    assert.equal(await group.locator('[aria-current] strong').textContent(),String(completed+1).padStart(2,'0'))
    const bounds=await page.locator('.panel-start').evaluate(el=>[el.clientWidth,el.scrollWidth,el.clientHeight,el.scrollHeight])
    assert.ok(bounds[1]<=bounds[0]+1,name+' overflowing horizontally '+bounds)
    assert.ok(bounds[3]<=bounds[2]+1,name+' overflowing vertically '+bounds)
    if(name==='Restart'){
      const restart=page.getByRole('button',{name:'처음부터 새로'})
      await restart.click()
      await page.keyboard.press('Escape')
      await restart.click()
      assert.equal(await page.locator('.title-panel-exam b').textContent(),'처음부터 시작')
    }
    await page.screenshot({path:join(shots,name+'.png')})
    await page.locator(action==='visit'?'.resume-native':'.title-panel-exam').click()
    await page.locator('.session-start').waitFor()
    const headline=page.locator('.session-start h2')
    assert.equal(await headline.textContent(),'교육동으로 이동중')
    const size=await headline.evaluate(el=>parseFloat(getComputedStyle(el).fontSize))
    assert.ok(size<Math.max(32,Math.min(width*.0515,height*.0915,96)),name+' loading heading size '+size)
    assert.ok(await headline.evaluate(el=>el.offsetHeight<1.5*parseFloat(getComputedStyle(el).fontSize)),name+' loading heading wraps')
    if(name==='Start')await page.screenshot({path:join(shots,'Loading.png')})
    assert.deepEqual(requests,[action])
    assert.deepEqual(errors,[])
    console.log(name,action,bounds,'ok')
    await page.close()
  }
}finally{await browser.close()}
