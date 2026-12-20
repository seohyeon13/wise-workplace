const path=require('node:path'),fs=require('node:fs'),{pathToFileURL}=require('node:url')
const {chromium}=require('playwright'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../..'),file=pathToFileURL(path.join(root,'SafeFactoryUE_UIUX_Candidates.html')).href
const out=path.join(root,'Saved/Manual')
const book=JSON.parse(fs.readFileSync(path.join(root,'Content/FieldData/Manual.json'),'utf8'))
const all=process.argv.includes('--all')
async function test(){
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-background-networking','--disable-gpu','--disable-extensions','--renderer-process-limit=1']})
 try{
  const page=await browser.newPage({viewport:{width:1440,height:920}})
  const errors=[]
  page.on('pageerror',e=>{errors.push(String(e).slice(0,180));console.error('Page error:',String(e).slice(0,180))})
  page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push('external '+req.url().slice(0,100))})
  page.setDefaultTimeout(12000)
  await page.goto(file+'#C06',{waitUntil:'domcontentloaded'})
  await page.locator('#manual-link').click()
  const board=page.locator('#mx-board')
  await board.waitFor()
  await page.waitForTimeout(600)
  await page.screenshot({path:path.join(out,'gallery.png')})
  assert.equal(await page.locator('#mx-list a').count(),42)
  assert.equal(await board.getAttribute('aria-label'),book.games.clean.title)
  assert.equal(Object.values(book.operations).filter(op=>op.id==='selector').length,9)
  assert.equal(Object.values(book.operations).filter(op=>op.id==='lever').length,0)
  await page.locator('#mx-query').fill('볼트조이기')
  assert.equal(await page.locator('#mx-list a').count(),10)
  await page.locator('#mx-cases').click()
  assert.equal(await page.locator('#mx-list a').count(),12)
  await page.locator('#mx-query').fill('')
  assert.equal(await page.locator('#mx-list a').count(),84)
  await page.locator('#mx-query').fill('S24')
  assert.equal(await page.locator('#mx-list a').count(),4)
  await page.locator('#mx-query').fill('')
  const codes=await page.locator('#mx-list a').evaluateAll(xs=>xs.map(x=>x.hash))
  const list=all||process.argv.includes('--inputs')?codes:['#MINI-S09-09','#MINI-S08-09','#MINI-S02-05','#MINI-S11-06','#MINI-S03-02','#MINI-S01-03','#MINI-S01-02','#MINI-S19-02','#MINI-S23-06']
  const meter=()=>page.locator('#mx-progress').evaluate(p=>p.value)
  const shot=async name=>{
    await page.waitForTimeout(110)
    await page.locator('.mxbox').screenshot({path:path.join(out,name+'.png')})
  }
  for(const hash of list){
    const [n,k]=hash.slice(7).split('-').map(Number)
    const op=book.operations[n+'/'+k],game=book.games[op.id]
    await page.evaluate(h=>location.hash=h,hash)
    await page.waitForFunction(code=>document.querySelector('.variants [aria-current]')?.hash===code,hash)
    assert.equal(await page.locator('.mxbox h2').textContent(),op.verb)
    await board.waitFor()
    const box=await board.boundingBox()
    const pos=([x,y])=>[box.x+box.width*x/640,box.y+box.height*y/384]
    const drag=async points=>{
      await page.mouse.move(...pos(points[0]))
      await page.mouse.down()
      for(const p of points.slice(1))await page.mouse.move(...pos(p))
      await page.mouse.up()
    }
    if(hash==='#MINI-S03-02'){
      await page.mouse.click(...pos([98,41]))
      await page.waitForSelector('.mxmiss')
      await page.mouse.move(...pos([104,247]));await page.mouse.down()
      await page.mouse.move(...pos([250,73]));await page.mouse.up()
      assert.equal(await page.locator('#mx-count').textContent(),'1  /  2')
    }
    for(const [j,s] of game.steps.entries()){
      if(s.mode==='wipe'){
        assert.equal(game.steps.length,1)
        await drag([[65,7],[570,7]])
        assert.equal(await meter(),0)
        await drag([[562,217],[74,217]])
        const partial=await meter()
        assert(partial>.25&&partial<.75)
        await drag([[74,217],[562,217]])
        assert.equal(await meter(),partial)
        await shot('wipe-partial')
        await page.locator('#mx-restart').click()
        assert.equal(await meter(),0)
        // Independent vertical passes in arbitrary order, with no fixed origin.
        for(const x of [310,520,110,419,210])await drag([[x,274],[x,85]])
      }else if(s.mode==='rotate'){
        assert.equal(s.turns,2)
        assert(s.outer-s.inner>=100)
        const [x,y]=s.points[0]
        const point=(t,r=s.grip)=>[x+r*Math.cos(t),y+r*Math.sin(t)]
        const lap=start=>Array.from({length:17},(_,i)=>point(start+i*Math.PI/8,i%2?124:39))
        if(game.id==='bolt'&&j===0){
          // A diameter, a counterclockwise lap, and a series of wobbles
          // cannot substitute for clockwise turns.
          await drag([point(0),point(Math.PI),point(0)])
          await drag(lap(.5).reverse())
          await drag(Array.from({length:18},(_,i)=>point(i%2?-.7:0)))
          assert((await meter())<.01)
          await shot('bolt-start')
        }
        await drag([...lap(.4),[x,y],point(1,151),point(.9)])
        assert.equal(await page.locator('.steps .past').count(),j)
        assert(Math.abs(await meter()-.5)<.01)
        if(game.id==='guard'&&j===1||game.id==='bolt'&&j===0)await shot(game.id+'-one-turn')
        await drag(lap(3.6))
      }else if(s.mode==='switch'){
        if(game.id==='isolate'||hash==='#MINI-S19-02'){
          await drag([s.points[0],[320,300]])
          assert.equal(await page.locator('.steps .past').count(),0,'a downward pull cannot turn off the switch')
          await shot(game.id+'-start')
        }
        await drag([s.points[0],s.points.at(-1)])
      }else{
        if(hash==='#MINI-S01-03')await shot('lock-step-'+j)
        await page.mouse.move(...pos(s.points[0]))
        await page.mouse.down()
        if(s.mode==='hold')await page.waitForFunction(i=>document.querySelectorAll('.steps .past').length>i,j,{timeout:6000})
        else for(const p of s.points.slice(1))await page.mouse.move(...pos(p),{steps:2})
        await page.mouse.up()
      }
      assert.equal(await page.locator('.steps .past').count(),j+1,hash+' '+s.label)
    }
    assert.equal(await page.locator('#mx-state').textContent(),'조작 완료')
    if(hash==='#MINI-S01-03'||hash==='#MINI-S19-02')await shot(game.id+'-done')
    if(all){
      await page.waitForFunction(()=>{
        const video=document.querySelector('#mx-movie')
        return !video.hidden&&video.readyState>=2&&video.currentTime>0&&!video.error
      })
      const video=await page.locator('#mx-movie').evaluate(v=>[v.videoWidth,v.videoHeight,v.duration])
      assert(video[0]>=640&&video[2]>1,hash)
    }
    console.log('ok',hash,game.id)
  }
  for(const id of ['clean','bolt']){
    const code=id==='clean'?'#MINI-S09-09':'#MINI-S08-09'
    await page.evaluate(h=>location.hash=h,code)
    await page.waitForFunction(h=>document.querySelector('.variants [aria-current]')?.hash===h,code)
    await board.focus()
    await page.keyboard.down('Space')
    await page.waitForFunction(()=>document.querySelector('#mx-progress').value>.12)
    await page.keyboard.up('Space')
    const saved=await meter()
    assert(saved>0&&saved<1)
    await page.waitForTimeout(150)
    assert.equal(await meter(),saved)
    for(let j=0;j<book.games[id].steps.length;j++){
      await page.keyboard.down('Space')
      await page.waitForFunction(i=>document.querySelectorAll('.steps .past').length>i,j)
      await page.keyboard.up('Space')
    }
    assert.equal(await page.locator('#mx-state').textContent(),'조작 완료')
    console.log('ok keyboard',id)
  }
  // Keyboard-only play, including a short press that cannot finish a hold.
  for(const [id,key] of [['selector','Space'],['press','Space']]){
    const op=Object.values(book.operations).find(x=>x.id===id)
    const hash='#MINI-S'+String(op.number).padStart(2,'0')+'-'+String(op.token).padStart(2,'0')
    await page.evaluate(h=>location.hash=h,hash)
    await page.waitForFunction(h=>document.querySelector('.variants [aria-current]')?.hash===h,hash)
    await board.focus()
    await page.keyboard.press('ArrowUp')
    await page.locator('.mxmiss').waitFor()
    if(key==='Space'){
      await page.keyboard.press(key,{delay:90})
      assert.equal(await page.locator('.steps .past').count(),0)
    }
    await page.keyboard.down(key)
    await page.waitForFunction(()=>document.querySelector('#mx-state').textContent==='조작 완료')
    await page.keyboard.up(key)
    await page.locator('#mx-restart').click()
    assert.equal(await page.locator('.steps .past').count(),0)
    assert.equal(await board.isVisible(),true)
  }
  for(const width of [1024,800,390]){
   await page.setViewportSize({width,height:900})
   await page.waitForTimeout(120)
   await page.screenshot({path:path.join(out,`catalogue-${width}.png`)})
   assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'width '+width)
  }
  await page.setViewportSize({width:1440,height:920})
  await page.locator('#all-link').click()
  await page.locator('#catalog-find').waitFor()
  assert.equal(await page.locator('.mx').count(),0)
  await page.locator('#catalog-find').fill('자유 탐방 시작 지점')
  assert.equal(await page.locator('#catalog-all .s14-sample').count(),1)
  await page.locator('#catalog-all a[href="#F05"]').click()
  await page.locator('.s14-orig[data-hist="F05"]').waitFor()
  await page.locator('.s14-orig img').evaluate(el=>el.decode())
  await page.screenshot({path:path.join(out,'F05.png')})
  await page.locator('.s14-orig[data-hist="F05"]').click()
  const current=page.locator('#archive-image')
  await current.evaluate(el=>el.decode())
  assert.deepEqual(await current.evaluate(el=>[el.naturalWidth,el.naturalHeight,getComputedStyle(el).objectFit]),[1280,800,'contain'])
  assert.equal(await page.locator('#archive-tab button').count(),2)
  assert.match(await page.locator('#archive-tab button[aria-pressed=true]').innerText(),/본단지 입구/)
  await page.screenshot({path:path.join(out,'F05-dialog.png')})
  await page.keyboard.press('ArrowLeft')
  await current.evaluate(el=>el.decode())
  assert.equal(await current.evaluate(el=>el.naturalWidth),2559)
  await page.keyboard.press('Escape')
  await page.evaluate(()=>location.hash='F05-1')
  await page.locator('#archive-dialog[open]').waitFor()
  await current.evaluate(el=>el.decode())
  assert.equal(await current.evaluate(el=>el.naturalWidth),1280)
  await page.keyboard.press('Escape')
  await page.evaluate(()=>location.hash='E01')
  await page.locator('.s14-orig[data-hist="E01"]').waitFor()
  await page.locator('.capture-list [data-hpos="1"]').click()
  await current.evaluate(el=>el.decode())
  assert.match(await page.locator('#archive-tab button[aria-pressed=true]').innerText(),/즉시 획득/)
  await page.keyboard.press('ArrowRight')
  await current.evaluate(el=>el.decode())
  assert.deepEqual(await current.evaluate(el=>[el.naturalWidth,el.naturalHeight,getComputedStyle(el).objectFit]),[808,190,'contain'])
  await page.keyboard.press('Escape')
  await page.evaluate(()=>location.hash='E01-3')
  await page.locator('#archive-dialog[open]').waitFor()
  await current.evaluate(el=>el.decode())
  assert.match(await page.locator('#archive-tab button[aria-pressed=true]').innerText(),/검전기 집기/)
  await page.keyboard.press('Escape')
  for(const id of ['C05','E06']){
    await page.evaluate(id=>location.hash=id,id)
    await page.locator('.s14-orig[data-hist="'+id+'"]').waitFor()
    const states=page.locator('main button[data-st]')
    if(id==='E06'){
      assert.deepEqual(await states.allTextContents(),['감점'])
      assert.equal(await page.locator('main button[data-ref]').count(),1)
      assert.equal(await page.locator('main .rg-kind').innerText(),'감점')
      await page.locator('main button[data-big="E06,1"]').click()
      assert.deepEqual(await page.locator('dialog[open] button[data-bst]').allTextContents(),['감점'])
      assert.match(await page.locator('dialog[open] .bw').innerText(),/−1점/)
      await page.keyboard.press('Escape')
    }
    await states.last().click()
    assert(!(await page.locator('main').innerText()).includes('담당 작업'))
  }
  console.log('ok F05, E01, C05, E06')
  assert.deepEqual(errors,[])
 }finally{await browser.close()}
}
test().catch(err=>{console.error(err);process.exitCode=1})
