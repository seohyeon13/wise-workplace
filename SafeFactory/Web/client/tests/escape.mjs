import {chromium} from 'playwright-core'
import fs from 'node:fs'
import assert from 'node:assert/strict'
const path=['C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(x=>fs.existsSync(x))
const b=await chromium.launch({executablePath:path,headless:true,args:['--disable-background-networking']})
try{
 const p=await b.newPage({viewport:{width:1280,height:720}})
 const errors=[]
 p.on('pageerror',err=>errors.push(String(err).slice(0,130)))
 await p.route('**/api/session',r=>r.fulfill({json:{user:{role:'manager',name:'관리자',company:{name:'테스트',types:['elec','fall']}},catalogue:{cases:[],plants:[],types:{elec:'전기',fall:'추락'},count:5,limit:6},native:{enabled:true,running:false},entries:[],ai:false}}))
 await p.addInitScript(()=>{
    window.receipts=[]
    if(navigator.keyboard?.lock){
       const lock=navigator.keyboard.lock.bind(navigator.keyboard),unlock=navigator.keyboard.unlock.bind(navigator.keyboard)
       navigator.keyboard.lock=async(keys)=>{try{const res=await lock(keys);window.receipts.push(['ok',...keys]);return res}catch(e){window.receipts.push(['error',e.name]);throw e}}
       navigator.keyboard.unlock=()=>{window.receipts.push(['released']);return unlock()}
    }
 })
 await p.goto(process.env.SF_QA_URL||'http://127.0.0.1:8788/')
 const menu=p.getByRole('button',{name:'설정',exact:true})
 await menu.click()
 await p.getByRole('button',{name:'사례별 체험'}).click()
 await p.locator('.admin-search').waitFor()
 await p.keyboard.press('Alt+Enter')
 await p.waitForFunction(()=>!!document.fullscreenElement,{},{timeout:3400})
 await p.waitForTimeout(390)
 console.log('enter',await p.evaluate(()=>[!!document.fullscreenElement,window.receipts]))
 await p.keyboard.press('Escape')
 await p.waitForTimeout(370)
 console.log('first esc',await p.evaluate(()=>[!!document.fullscreenElement,!!document.querySelector('.admin-search')]))
 assert.equal(await p.evaluate(()=>!!document.fullscreenElement),true)
 await p.keyboard.press('Escape')
 await menu.waitFor({timeout:2900})
 assert.equal(await p.evaluate(()=>!!document.fullscreenElement),true)
 await p.keyboard.press('Alt+Enter')
 await p.waitForFunction(()=>!document.fullscreenElement,{},{timeout:3500})
 await p.waitForTimeout(310)
 const actual=await p.evaluate(()=>[!!document.fullscreenElement,window.receipts])
 console.log('exit',actual,'browser',b.version(),errors)
 assert.equal(actual[0],false)
 assert.deepEqual(actual[1],[['ok','Escape'],['released']])
 assert.deepEqual(errors,[])
}finally{await b.close()}