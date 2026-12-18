const {chromium}=require('playwright')
const fs=require('node:fs')
const assert=require('node:assert/strict')
const {resolve,join}=require('node:path')
const {pathToFileURL}=require('node:url')
const root=resolve(__dirname,'../..'), dir=join(root,'Saved','ShiftUI','brief-check')
fs.mkdirSync(dir,{recursive:true})
async function main(){
 const browser=await chromium.launch({headless:true,channel:'chrome',args:['--disable-background-networking','--disable-extensions','--disable-gpu','--renderer-process-limit=1','--js-flags=--optimize-for-size']})
 try{
 const page=await browser.newPage({viewport:{width:1440,height:920},reducedMotion:'reduce'})
 page.setDefaultTimeout(12500)
 const errors=[]
 page.on('pageerror',e=>errors.push(e.message))
 page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,170))})
 page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push('Network '+r.url().slice(0,90))})
 await page.goto(pathToFileURL(join(root,'SafeFactoryUE_Tech.html')).href)
 const one=s=>page.locator(s), click=s=>one(s).click()
 const snap=async(id,name)=>{await page.evaluate(id=>{document.querySelector('#'+id).scrollIntoView()},id);await page.screenshot({path:join(dir,name+'.jpg'),quality:89})}
 const bounds=async()=>{const bad=await page.evaluate(()=>Array.from(document.querySelectorAll('body,header,section,article, .path ol, .path li code, .caseR,.node,.apiList button,.photo, .arrow span,h1,h2,h3,.switch')).filter(e=>e.clientWidth>0&&e.scrollWidth>e.clientWidth+3).map(e=>[e.tagName,e.className,e.id,e.scrollWidth,e.clientWidth]));assert.deepEqual(bad,[])}
 for(const w of [1440,1140,900,768,550,390,320]){
  await page.setViewportSize({width:w,height:w>600?930:844})
  await bounds()
  if(w===1440||w===390){for(const id of ['home','data','stack','agents','trace'])await snap(id,w+'-'+id)}
  for(let i=0;i<5;i++){
   await one('#apiList button').nth(i).click()
   assert.equal(await one('.apiCard:visible').count(),1)
   assert.equal(await one('.apiCard:visible').getAttribute('id'),await one('#apiList button').nth(i).getAttribute('aria-controls'))
   await bounds()
  }
  await one('#apiList button').first().click()
  for(const a of ['report','pod']){
   await click('[data-agent="'+a+'"]')
   assert.ok(await one('#'+a).isVisible())
   await bounds()
  }
  for(let n of [2,1,0]){
   await one('#pathSwitch button').nth(n).click()
   assert.equal(await one('.path:visible li').count(),4)
   await bounds()
  }
  console.log(w,'px OK')
 }
 const boards=[]
 for(let i=0;i<24;i++){
  await one('#caseIndex').selectOption(String(i))
  await one('#still').evaluate(img=>img.decode())
  assert.ok(await one('#still').evaluate(img=>img.naturalWidth>320))
  const id=await one('#evidence code').textContent()
  assert.ok((await one('#evidence a').first().getAttribute('href')).endsWith(id))
  assert.ok((await one('#evidence a').last().getAttribute('href')).startsWith('https://www.law.go.kr/'))
  boards.push(id)
  await bounds()
 }
 assert.equal(new Set(boards).size,24)
 await click('#next')
 assert.equal(await one('#caseIndex').inputValue(),'0')
 await click('#trace .photo')
 assert.ok(await one('dialog').isVisible())
 await page.keyboard.press('Escape')
 assert.equal(await one('dialog').isVisible(),false)
 await page.setViewportSize({width:1440,height:940})
 await page.pdf({path:join(dir,'check.pdf'),printBackground:true,preferCSSPageSize:true})
 assert.deepEqual(errors,[])
 console.log('24/24 case links, zoom, request switches, offline OK')
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1})