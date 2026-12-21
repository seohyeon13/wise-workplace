/* Palette preview for the local screenshot gallery. The source images stay intact. */
;(() => {
  const storageKey = 'safefactoryue.palette.v1'
  const defaults = {gold:'#FFD257', white:'#FFFFFF'}
  const labels = {gold:'노란색', white:'하얀색'}
  const valid = v => typeof v === 'string' && /^#[0-9a-f]{6}$/i.test(v)
  const clamp = x => Math.min(1, Math.max(0, x))
  const hex = channels => '#' + channels.map(x => Math.round(x).toString(16).padStart(2,'0')).join('').toUpperCase()
  const rgb = value => value.slice(1).match(/../g).map(s => parseInt(s,16))
  function readPalette(){
    const result = {...defaults}
    try {
      const saved = JSON.parse(localStorage.getItem(storageKey))
      for(const k of Object.keys(defaults)) if(valid(saved?.[k])) result[k]=saved[k].toUpperCase()
    }catch{}
    return result
  }
  let colors=readPalette(), active='gold', h=0, s=0, v=1, trigger
  function save(){
    try{
      if(changed()) localStorage.setItem(storageKey,JSON.stringify(colors))
      else localStorage.removeItem(storageKey)
    }catch{storageError()}
  }
  function changed(){return colors.gold!==defaults.gold || colors.white!==defaults.white}
  function fromHex(value){
    const [r,g,b]=rgb(value).map(x=>x/255)
    v=Math.max(r,g,b)
    const delta=v-Math.min(r,g,b)
    s=v ? delta/v : 0
    if(delta) h=((v===r?(g-b)/delta:v===g?(b-r)/delta+2:(r-g)/delta+4)*60+360)%360
  }
  function fromHSV(){
    const f=n=>{
      const k=(n+h/60)%6
      return v*(1-s*clamp(Math.min(k,4-k)))*255
    }
    return hex([f(5),f(3),f(1)])
  }
  const panel=document.createElement('section')
  panel.id='ui-palette'
  panel.hidden=true
  panel.setAttribute('role','dialog')
  panel.setAttribute('aria-label','전체 화면 UI 색상')
  panel.innerHTML='<div class="tone-top"><strong>UI 색상</strong><small>전체 화면에 적용</small><button type="button" class="tone-close" aria-label="색상판 닫기">×</button></div>'+
    '<div class="tone-tabs">'+Object.keys(defaults).map(k=>'<button type="button" data-tone="'+k+'"><i></i>'+labels[k]+'</button>').join('')+'</div>'+
    '<div class="tone-sv" tabindex="0" role="group" aria-label="채도와 밝기. 좌우 키로 채도, 위아래 키로 밝기 조절"><i></i></div>'+
    '<input type="range" min="0" max="360" step="0.1" aria-label="색조" class="tone-hue">'+
    '<div class="tone-values"><label>HEX<input class="tone-hex" spellcheck="false" maxlength="7" autocomplete="off"></label>'+
    ['R','G','B'].map(c=>'<label>'+c+'<input class="tone-rgb" type="number" min="0" max="255" step="1" inputmode="numeric"></label>').join('')+'</div>'+
    '<div class="tone-bottom"><button type="button" data-restore>두 색 모두 초기화</button><button type="button" class="tone-done">완료</button></div>'
  const get=sel=>panel.querySelector(sel)
  const sv=get('.tone-sv'), hue=get('.tone-hue'), code=get('.tone-hex')
  const fields=Array.from(panel.querySelectorAll('.tone-rgb'))
  function controls(){
    const bar=document.createElement('div')
    bar.className='tone-controls'
    bar.setAttribute('role','group')
    bar.setAttribute('aria-label','전체 화면 UI 색상')
    bar.innerHTML='<strong>UI 색상</strong>'+Object.keys(defaults).map(k=>
      '<button type="button" data-tone="'+k+'" aria-haspopup="dialog" aria-controls="ui-palette"><i></i><span>'+labels[k]+'</span></button>').join('')+
      '<button type="button" data-restore title="두 색 모두 초기화" aria-label="두 색 모두 초기화"><svg viewBox="0 0 24 24" class="ui-icon"><path d="M3 5v6h6M3.5 11a8.3 8.3 0 1 1 2 6"/></svg></button>'
    return bar
  }
  function syncControls(){
    for(const b of document.querySelectorAll('.tone-controls [data-tone],.tone-tabs [data-tone]')){
      const k=b.dataset.tone, title=labels[k]+' 변경 · '+colors[k]
      b.querySelector('i').style.backgroundColor=colors[k]
      b.title=title
      b.setAttribute('aria-label',title)
      if(panel.contains(b)) b.setAttribute('aria-pressed',String(active===k))
      else b.setAttribute('aria-expanded',String(!panel.hidden && k===active && b.parentElement===trigger?.parentElement))
    }
    for(const b of document.querySelectorAll('[data-restore]')) b.disabled=!changed()
  }
  function drawPanel(except){
    const value=colors[active]
    sv.style.backgroundColor='hsl('+h+' 100% 50%)'
    const mark=sv.firstElementChild
    mark.style.left=s*100+'%'
    mark.style.top=(1-v)*100+'%'
    mark.style.backgroundColor=value
    sv.setAttribute('aria-label','채도 '+Math.round(s*100)+'%, 밝기 '+Math.round(v*100)+'%. 방향키로 조절')
    hue.value=h
    if(except!==code)code.value=value
    const channels=rgb(value)
    fields.forEach((f,i)=>{if(f!==except)f.value=channels[i]})
    syncControls()
  }
  function setColor(value,except){
    if(value){
      colors[active]=value
      fromHex(value)
    }else colors[active]=fromHSV()
    drawPanel(except)
    display()
    save()
  }
  function position(){
    if(panel.hidden || !trigger)return
    const rect=trigger.parentElement.getBoundingClientRect()
    const top=rect.bottom+9
    panel.style.left=Math.max(8,Math.min(innerWidth-panel.offsetWidth-8,rect.right-panel.offsetWidth))+'px'
    panel.style.top=Math.max(8,Math.min(top,innerHeight-panel.offsetHeight-8))+'px'
  }
  function close(restoreFocus=false){
    if(panel.hidden)return
    panel.hidden=true
    if(restoreFocus)trigger?.focus({preventScroll:true})
    trigger=null
    syncControls()
  }
  function select(k){
    active=k
    fromHex(colors[k])
    drawPanel()
  }
  function open(button){
    const k=button.dataset.tone
    if(!panel.hidden && trigger===button && active===k){close();return}
    trigger=button
    const container=button.closest('dialog')||document.body
    container.append(panel)
    panel.hidden=false
    select(k)
    position()
    sv.focus({preventScroll:true})
  }
  function reset(){
    colors={...defaults}
    select(active)
    display()
    save()
  }
  function move(e){
    const box=sv.getBoundingClientRect()
    s=clamp((e.clientX-box.left)/box.width)
    v=clamp(1-(e.clientY-box.top)/box.height)
    setColor()
  }
  sv.onpointerdown=e=>{
    if(e.button!==0||!e.isPrimary)return
    sv.setPointerCapture(e.pointerId)
    move(e)
  }
  sv.onpointermove=e=>{if(sv.hasPointerCapture(e.pointerId))move(e)}
  sv.onkeydown=e=>{
    const d=e.shiftKey ? .1 : .01
    if(e.key==='ArrowLeft')s=clamp(s-d)
    else if(e.key==='ArrowRight')s=clamp(s+d)
    else if(e.key==='ArrowUp')v=clamp(v+d)
    else if(e.key==='ArrowDown')v=clamp(v-d)
    else return
    e.preventDefault()
    setColor()
  }
  hue.oninput=()=>{
    h=Number(hue.value)
    setColor()
  }
  code.oninput=()=>{
    const value='#'+code.value.trim().replace(/^#/,'')
    if(valid(value))setColor(value.toUpperCase(),code)
  }
  fields.forEach(f=>f.oninput=()=>{
    if(fields.every(x=>x.value!==''&&x.validity.valid))setColor(hex(fields.map(x=>Number(x.value))),f)
  })
  for(const f of [code,...fields])f.onblur=()=>drawPanel()
  panel.onkeydown=e=>{
    if(e.key==='Enter'&&e.target.matches('input')){e.preventDefault();close(true)}
    e.stopPropagation()
  }
  get('.tone-close').onclick=get('.tone-done').onclick=()=>close(true)
  document.addEventListener('keydown',e=>{
    if(!panel.hidden&&e.key==='Escape'){e.preventDefault();e.stopImmediatePropagation();close(true)}
  },true)
  document.addEventListener('pointerdown',e=>{
    if(!panel.hidden&&!panel.contains(e.target)&&!e.target.closest('.tone-controls'))close()
  },true)
  document.addEventListener('click',e=>{
    const b=e.target.closest('button')
    if(!b||!b.closest('.tone-controls,#ui-palette'))return
    if(b.hasAttribute('data-restore'))reset()
    if(b.dataset.tone)panel.contains(b)?select(b.dataset.tone):open(b)
  })
  window.addEventListener('resize',position)
  window.addEventListener('hashchange',()=>close())
  window.addEventListener('storage',e=>{
    if(e.key!==storageKey && e.key!==null)return
    colors=readPalette()
    select(active)
    display()
  })
  document.getElementById('archive-dialog').addEventListener('close',()=>close())

  // Each rectangle is in a 240 by 135 reference frame. Limit matching to UI
  // surfaces so that machinery, hard hats and lighting keep their own colors.
  const regions=new Map()
  const set=(keys,...rects)=>keys.split(' ').forEach(k=>regions.set(k,rects))
  const full=[0,0,240,135], left=[6,2,83,128], panelRight=[88,5,231,129]
  const top=[0,0,240,11], bottom=[0,111,240,135], hud=[85,105,155,135]
  const corners=[200,117,240,135], compass=[73,118,167,135]
  const rightMenu=[139,2,235,129], pause=[9,13,91,100]
  set('web-Trainee web-Manager web-Settings web-ManagerSettings',left)
  set('web-Start web-ManagerStart web-Resume web-ManagerResume web-NeedsSetup web-ManagerRestart',left,rightMenu)
  set('web-History web-ManagerHistory web-ExamHistory web-PracticeHistory web-EmptyHistory',left,panelRight)
  set('web-Quality',left,[88,5,231,31],[88,62,231,129])
  set('web-Plants web-Practice web-ManagerPractice',left,[88,5,231,34],[88,46,231,58],
      [88,70,231,82],[88,92,231,129],[91,31,105,109],[218,31,229,109])
  set('web-Experience web-Filtered',left,[78,5,235,49],[151,49,235,130],[78,109,231,129])
  set('web-ManagerFirst web-Admin web-Trainees web-Code web-Loading web-Broken',full)
  set('web-Login web-Join web-JoinManager',left,[153,4,224,130])
  set('web-Menu web-Meter web-PauseCase 01-Menu',pause,bottom,top)
  set('web-Notebook web-CourseNote web-SavedNote 08-ActiveNote',pause,[94,11,194,108],bottom)
  set('08-NewCheck 08-Between CourseWalkd4cc8c4e-Gate 01-Gate CompassAngleTest-Front CompassAngleTest-L60 CompassAngleTest-R60 01-Door',top,compass,corners)
  set('05-Types 04-EntranceMap 06-FieldDrills 06-FieldHelp 08-CurrentAction 07-DrillActions web-OriginalG02',[18,3,222,132])
  set('04-Entrance 05-First 05-Show 05-Hide',top,corners)
  for(let i=0;i<6;i++)set('06-Plant'+i,[24,3,214,33],[29,30,46,110],[31,49,209,68],[31,88,209,129])
  set('08-CurrentRecord',[28,12,212,54],[86,54,212,96],[28,96,212,126])
  set('08-CurrentProof 07-DrillProof 01-Stopped 07-Done71 07-Done79 07-Done87',[20,4,220,132])
  set('07-DrillRecord CourseWalkd4cc8c4e-Result1 CourseWalkd4cc8c4e-Result5',[65,6,175,129])
  set('01-Task 03-Here 03-Targets 04-Detector 04-DetectorTaken 01-NearItem 01-SecondE 01-NearSwitch 08-Status24 08-Status29 03-Penalty',top,hud,corners,[51,63,99,92],[111,26,157,42])
  set('01-Map',[38,1,201,133])
  set('03-Subtitle 03-S01Peak 03-S01Clear 03-S01Brief 01-Worker 01-Chief',[0,101,240,135],[0,0,57,10])
  set('04-Approach',top,hud,corners,[144,53,207,66])
  set('01-Pod 01-PodReply',[85,10,233,132],[7,109,47,133])
  set('01-Before 01-Correct 01-Wrong 01-HandoverCorrect',[9,2,233,27],[0,52,240,132])
  set('web-Grade web-Retry web-RegularPass web-RegularRetry CourseWalkd4cc8c4e-Final web-PracticeEnd',
      [8,5,141,130],[144,50,235,131])
  set('web-Details web-Basis web-Trail',[9,4,230,132])
  set('web-Report1 web-Report2 web-Report3 web-Report4',[69,3,197,131],[0,0,64,12])
  set('05-Title',[5,2,111,134],[146,109,225,135])
  set('05-Exit',[61,34,180,99])

  // Make two transparent masks from the unmodified pixels only once. A color
  // drag then changes CSS variables, without repainting 113 full-size bitmaps.
  const masks=new Map(), inView=new Set()
  function makeMask(im,key){
    const w=im.naturalWidth, height=im.naturalHeight
    const c=document.createElement('canvas')
    c.width=w;c.height=height
    const ctx=c.getContext('2d',{willReadFrequently:true})
    ctx.drawImage(im,0,0)
    const pixels=ctx.getImageData(0,0,w,height).data
    const gold=ctx.createImageData(w,height),white=ctx.createImageData(w,height)
    const paper=/^(web-(Grade|Retry|Regular|PracticeEnd|Details|Basis|Trail|Report)|CourseWalk.*-(Result|Final)|07-DrillRecord)/.test(key)
    for(const [x,y,right,bottom] of regions.get(key)||[full]){
      const ex=Math.round(right*w/240),ey=Math.round(bottom*height/135)
      for(let j=Math.round(y*height/135);j<ey;j++){
        for(let i=(j*w+Math.round(x*w/240))*4,end=(j*w+ex)*4;i<end;i+=4){
          const r=pixels[i],g=pixels[i+1],b=pixels[i+2]
          const light=Math.min(r,g,b),delta=Math.max(r,g,b)-light
          // Soft edges retain the original anti-aliasing on fonts and icons.
          const yellow=clamp((r-89)/117)*clamp((g-b-11)/62)*clamp((r-g+5)/23)*clamp((95-r+g)/28)
          if(yellow>0)gold.data[i+3]=255*yellow
          else if(paper && r>212 && g>201 && b>135 && r>b+23 && g>b+14){
            gold.data[i+3]=255*clamp((g-b-14)/55)
          }else if(paper && light>227 && delta<24){
            white.data[i+3]=255*clamp((light-227)/22)
          }else if(!paper && light>112 && delta<51){
            white.data[i+3]=255*clamp((light-112)/111)*clamp((51-delta)/35)
          }
        }
      }
    }
    const encode=layer=>new Promise(resolve=>{
      ctx.putImageData(layer,0,0)
      c.toBlob(blob=>resolve(blob?URL.createObjectURL(blob):''))
    })
    return Promise.all([encode(gold),encode(white)])
  }
  const zoomImage=document.getElementById('archive-image')
  function resizeZoom(){
    const layer=zoomImage.nextElementSibling
    if(!layer?.classList.contains('tone-layer'))return
    Object.assign(layer.style,{width:zoomImage.offsetWidth+'px',height:zoomImage.offsetHeight+'px',
      top:zoomImage.offsetTop+'px',left:zoomImage.offsetLeft+'px'})
  }
  new ResizeObserver(resizeZoom).observe(zoomImage)
  function clearLayer(im){
    if(im.nextElementSibling?.classList.contains('tone-layer'))im.nextElementSibling.remove()
  }
  async function tint(im){
    if(!im.complete||!im.naturalWidth||!im.isConnected||!changed())return
    const src=im.src
    if(im.nextElementSibling?.dataset.source===src)return
    const key=im.dataset.img||Array.from(cache).find(([,url])=>url===src)?.[0]
    if(!key)return
    if(!masks.has(key))masks.set(key,makeMask(im,key))
    const urls=await masks.get(key)
    // Encoding may finish after the user has already scrolled past a card.
    if(!inView.has(im)||!im.isConnected||im.src!==src||!changed()||im.nextElementSibling?.dataset.source===src)return
    const layer=document.createElement('div')
    layer.className='tone-layer'
    layer.dataset.source=src
    layer.setAttribute('aria-hidden','true')
    for(const [i,k] of ['gold','white'].entries()){
      if(!urls[i])continue
      const mask=document.createElement('i')
      mask.style.maskImage='url("'+urls[i]+'")'
      mask.style.backgroundColor='var(--preview-'+k+')'
      layer.append(mask)
    }
    clearLayer(im)
    im.after(layer)
    if(im===zoomImage)resizeZoom()
  }
  const observer=new IntersectionObserver(entries=>{
    for(const e of entries){
      const im=e.target
      if(e.isIntersecting && im.isConnected){inView.add(im);tint(im)}
      else{inView.delete(im);clearLayer(im)}
    }
  },{rootMargin:'240px 0px'})
  function display(){
    const root=document.documentElement
    for(const k of Object.keys(defaults)){
      root.style.setProperty('--preview-'+k,colors[k]===defaults[k]?'transparent':colors[k])
    }
    if(!changed())document.querySelectorAll('.tone-layer').forEach(layer=>layer.remove())
    else for(const im of inView)tint(im)
  }
  function attach(){
    const header=document.querySelector('.summary-row')
    if(header&&!header.querySelector('.tone-controls'))header.querySelector('.lookup').before(controls())
    if(!document.querySelector('.zoom-head .tone-controls'))document.querySelector('.zoom-head h2').after(controls())
    for(const im of inView)if(!im.isConnected)inView.delete(im)
    observer.disconnect()
    for(const im of document.querySelectorAll('.picture img,#archive-image,.op-real'))observer.observe(im)
    syncControls()
  }
  document.addEventListener('load',e=>{
    if(e.target instanceof HTMLImageElement && inView.has(e.target))tint(e.target)
  },true)
  new MutationObserver(()=>clearLayer(zoomImage)).observe(zoomImage,{attributes:true,attributeFilter:['src']})
  const mount=new MutationObserver(records=>{
    if(records.some(r=>r.target===main || [...r.addedNodes].some(n=>n.matches?.('.op-real'))))attach()
  })
  mount.observe(document.querySelector('main'),{childList:true})
  mount.observe(document.getElementById('op-zoom-content'),{childList:true})
  attach()
  display()
})()
