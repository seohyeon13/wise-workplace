// Exercise the offline catalogue without using the reviewer's own Chrome profile.
const path=require('node:path'), {pathToFileURL}=require('node:url')
const assert=require('node:assert/strict')
const {chromium}=require('../../Web/client/node_modules/playwright-core')
const file=pathToFileURL(path.resolve(__dirname,'../../SafeFactoryUE_UIUX_Candidates.html')).href
async function test(){
  const context=await chromium.launchPersistentContext('',{channel:'chrome',headless:true,offline:true,
    args:['--disable-gpu','--disable-background-networking','--disable-extensions','--mute-audio'],
    viewport:{width:1440,height:920}})
  try{
    const page=await context.newPage(), $=selector=>page.locator(selector), errors=[]
    page.on('pageerror',e=>errors.push(e.message))
    page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('external request')})
    page.setDefaultTimeout(15000)
    const saved=()=>page.evaluate(()=>JSON.parse(localStorage.getItem('safefactoryue.palette.v1')))
    const first=$('[data-id="web-Start"]')
    await page.goto(file+'#A02',{waitUntil:'domcontentloaded',timeout:90000})
    await first.scrollIntoViewIfNeeded()
    await first.locator('.picture img').evaluate(i=>i.decode())
    assert.equal(await $('.tone-layer').count(),0)
    await first.locator('.needs').check()
    await first.locator('textarea').fill('색상 확인')
    await $('.summary-row [data-tone=gold]').click()
    const hex=$('.tone-hex')
    await $('.tone-sv').click({position:{x:194,y:17}})
    await $('.tone-hue').focus()
    await page.keyboard.press('ArrowRight')
    assert.notEqual((await saved()).gold,'#FFD257')
    await hex.fill('#FA3587')
    await first.locator('.tone-layer').waitFor()
    await $('.tone-tabs [data-tone=white]').click()
    for(const [i,n] of [60,245,220].entries())await $('.tone-rgb').nth(i).fill(String(n))
    assert.equal(await hex.inputValue(),'#3CF5DC')
    await $('.tone-done').click()
    assert.deepEqual(await saved(),{gold:'#FA3587',white:'#3CF5DC'})
    for(const key of ['web-Start','web-ManagerStart']){
      const masks=$('[data-id="'+key+'"] .tone-layer i')
      await masks.first().waitFor()
      const inks=await masks.evaluateAll(nodes=>nodes.map(n=>getComputedStyle(n).backgroundColor))
      assert.deepEqual(inks,['rgb(250, 53, 135)','rgb(60, 245, 220)'])
    }
    await first.locator('.picture').click()
    await $('#pic-wrap .tone-layer').waitFor()
    await $('.zoom-head [data-tone=white]').click()
    await hex.fill('#DDF6FF')
    await page.keyboard.press('Escape')
    assert(await $('#archive-dialog').isVisible())
    await $('#archive-image').click()
    await page.waitForFunction(()=>{
      const im=document.querySelector('#archive-image'), layer=document.querySelector('#pic-wrap .tone-layer')
      return layer&&layer.clientWidth===im.offsetWidth&&layer.clientHeight===im.offsetHeight
    })
    await $('#archive-image').click()
    await page.keyboard.press('ArrowRight')
    await page.waitForFunction(()=>document.querySelector('#pic-wrap .tone-layer')?.dataset.source===document.querySelector('#archive-image').src)
    await page.keyboard.press('Escape')
    for(const width of [1260,1090,970,820,768,570,390,325]){
      await page.setViewportSize({width,height:800})
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'overflow at '+width)
    }
    await page.setViewportSize({width:1440,height:920})
    await page.reload({waitUntil:'domcontentloaded',timeout:90000})
    assert.deepEqual(await saved(),{gold:'#FA3587',white:'#DDF6FF'})
    for(const id of ['03-Here','03-Targets','05-Title','web-Grade','01-Menu','web-History']){
      const card=$('.screen-card[data-id="'+id+'"]')
      await card.evaluate(el=>el.scrollIntoView({block:'center'}))
      await card.locator('.tone-layer').waitFor()
    }
    await $('.summary-row [data-restore]').click()
    assert.equal(await saved(),null)
    assert.equal(await $('.tone-layer').count(),0)
    assert(await first.locator('.needs').isChecked())
    assert.equal(await first.locator('textarea').inputValue(),'색상 확인')
    assert.deepEqual(errors,[])
    console.log('ok palette, live masks, zoom, responsive layout, reload, restore, notes and offline access')
  }finally{await context.close()}
}
test().catch(e=>{console.error(e);process.exitCode=1})
