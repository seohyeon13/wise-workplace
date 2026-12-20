/** Self-contained practice area for the offline candidate catalogue. */
window.ManualGallery=(()=>{
 const byId=key=>document.getElementById('mx-'+key)
 const hash=o=>'#MINI-'+o.code
 const len=(p,q)=>Math.hypot(p[0]-q[0],p[1]-q[1])
 const mix=(a,b,t)=>a.map((x,i)=>x+(b[i]-x)*t)
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v))
 const code=k=>({ArrowRight:'→',ArrowLeft:'←',ArrowDown:'↓',ArrowUp:'↑',Space:'Space'})[k]
 let mode='games',query='',dispose=null,data
 function close(){
   document.getElementById('manual-link')?.removeAttribute('aria-current')
   dispose?.()
   dispose=null
 }
 function payload(){
   return data??=JSON.parse(document.getElementById('manual-payload').textContent)
 }
 function show(main,hashValue){
   close()
   document.getElementById('manual-link').setAttribute('aria-current','page')
   const {games,items,sheets,thumbs,clips}=payload()
   const types=Object.values(games)
   const a=items.find(o=>hash(o)==='#'+hashValue)||items.find(o=>o.id==='clean')
   const game=games[a.id],steps=game.steps
   const next=items[(items.indexOf(a)+1)%items.length]
   const within=items.filter(o=>o.number===a.number)
   main.innerHTML=`<section class="mx">
     <header><div><h1>직접 조작 미니게임</h1>
       <p>${types.length}종 · 사고 ${new Set(items.map(o=>o.number)).size}개 · 조작 ${items.length}개</p></div>
       <select id="mx-select" aria-label="사고 상황 선택">${items.filter((o,i)=>!i||items[i-1].number!==o.number).map(o=>
        '<option value="'+hash(o)+'" '+(o.number===a.number?'selected':'')+'>'+o.code.slice(0,3)+'　'+o.name+'</option>').join('')}</select>
     </header>
     <section class="mxbox" aria-label="조작 연습">
       <div class="mxrow"><div><div class="context"><b>${a.code.slice(0,3)}</b>${a.name}　/　${a.where}</div>
       <h2>${a.verb}</h2></div><button type="button" id="mx-restart">처음부터</button></div>
       <div class="mxgrid"><figure>
       <canvas width="960" height="576" id="mx-board" tabindex="0" aria-label="${game.title}" aria-describedby="mx-help"></canvas>
       <video hidden id="mx-movie" muted controls playsinline preload="none" aria-label="게임 속 조치 장면"></video></figure>
       <div class="side"><div class="mxstep"><span id="mx-state">직접 조작</span><small id="mx-count"></small></div>
         <h3 id="mx-heading"></h3><p class="explain" id="mx-help" aria-live="polite"></p>
         <div class="mxmeter" id="mx-meter" hidden><progress id="mx-progress" max="1" value="0" aria-label="조작 진행률"></progress><b id="mx-amount"></b></div>
         <div class="steps" id="mx-steps"></div>
         <div class="person" ${a.expert?'':'hidden'}>${a.expert}</div>
       </div></div>
       <footer><span id="mx-tip" role="status"></span><span id="mx-keys"></span></footer>
     </section>
     <div class="variants"><b>이 사고의 조작</b>${within.map((o,i)=>'<a href="'+hash(o)+'" '+(o===a?'aria-current="page"':'')+' title="'+o.verb+'">'+(i+1)+'. '+o.label+'</a>').join('')}</div>
     <div class="mxmode"><h2>조작 찾기</h2><button id="mx-games">종류별 ${types.length}</button><button id="mx-cases">사고별 ${items.length}</button><input id="mx-query" type="search" placeholder="사고 번호, 작업, 장비 검색" aria-label="조작 검색"></div>
     <div class="mxlist" id="mx-list"></div>
   </section>`
   byId('select').onchange=e=>location.hash=e.target.value
   function redrawList(){
     for(const key of ['games','cases'])byId(key).setAttribute('aria-pressed',mode===key)
     const found=items.filter(o=>[o.code,o.verb,o.name,o.label,o.where,games[o.id].title,...games[o.id].steps.map(s=>s.label)]
       .join(' ').toLowerCase().replaceAll(' ','').includes(query.toLowerCase().replaceAll(' ','')))
     const rows=mode==='cases'?found:types.map(g=>found.find(o=>o.id===g.id&&o===a)||found.find(o=>o.id===g.id)).filter(Boolean)
     byId('list').innerHTML=rows.map(o=>{
       const used=items.filter(r=>r.id===o.id)
       const cases=[...new Set(used.map(r=>r.code.slice(0,3)))]
       return '<a href="'+hash(o)+'" '+(a===o?'aria-current="page"':'')+'><img alt="" loading="lazy" src="'+thumbs[o.id]+'"><span><b>'+
         (mode==='games'?games[o.id].title:o.verb)+'</b><small>'+
         (mode==='games'?(cases.length>3?cases[0]+' 외 '+(cases.length-1)+'개 사고':cases.join(' · ')):o.code.slice(0,3)+' · '+o.name)+'</small></span></a>'
     }).join('')||'<p>일치하는 조작이 없습니다.</p>'
   }
   byId('query').value=query
   byId('query').oninput=e=>{query=e.target.value;redrawList()}
   for(const k of ['games','cases'])byId(k).onclick=()=>{mode=k;redrawList()}
   redrawList()
   main.scrollTop=0
   window.scrollTo({top:0,behavior:'instant'})
   const board=byId('board'),movie=byId('movie'),ctx=board.getContext('2d'),image=new Image()
   image.src=sheets[a.id]
   const control=new AbortController(),signal=control.signal
   const on=(obj,event,cb)=>obj.addEventListener(event,cb,{signal})
   let index=0,segment=0,progress=0,pointer=null,held='',cursor,previous,missUntil=0,raf=0,last=0,playback=0,status=''
   let wet=[],initialWet=0,angle=0,backtrack=0,onDial=false
   const row=()=>steps[index]
   const points=()=>row()?.points||[]
   const hold=()=>row()?.mode==='hold'
   const tracing=()=>row()?.mode==='trace'
   const wipe=()=>row()?.mode==='wipe'
   const rotate=()=>row()?.mode==='rotate'
   const switching=()=>row()?.mode==='switch'
   const accumulates=()=>wipe()||rotate()
   function key(){
     if(hold()||accumulates()||switching()||!row())return 'Space'
     const [x,y]=points()[segment], [u,v]=points()[segment+1]
     return Math.abs(u-x)>=Math.abs(v-y)?(u>x?'ArrowRight':'ArrowLeft'):(v>y?'ArrowDown':'ArrowUp')
   }
   const loc=e=>{
     const r=board.getBoundingClientRect()
     return [(e.clientX-r.left)*640/r.width,(e.clientY-r.top)*384/r.height]
   }
   function stroke(){
     if(!accumulates())progress=0
     if(!wipe())cursor=previous=points()[0]
     segment=backtrack=0;onDial=false
     held='';pointer=null
   }
   function current(){
     if(hold())return points()[0]
     if(!tracing()&&pointer!==null)return cursor
     return mix(points()[segment],points()[segment+1],progress)
   }
   function showStep(){
     const done=!row()
     stroke()
     angle=progress=0
     cursor=previous=points()[0]
     wet=[]
     if(wipe()){
       const {cell}=row()
       for(const [x,y,end] of row().wet)
         for(let i=x;i<end;i+=cell)wet.push([i+cell/2,y+cell/2])
       initialWet=wet.length
     }
     byId('meter').hidden=!accumulates()
     updateMeter()
     byId('state').textContent=done?'조작 완료':'직접 조작'
     byId('count').textContent=Math.min(index+1,steps.length)+'  /  '+steps.length
     byId('heading').textContent=row()?.label||game.title
     byId('help').textContent=row()?.help||a.result||'조작을 마쳤습니다.'
     byId('steps').innerHTML=steps.map((s,j)=>'<div class="'+(j===index?'on':j<index?'past':'')+'"><b>'+(j<index?'✓':j+1)+'</b>'+s.label+'</div>').join('')
     if(done){
       byId('tip').textContent=clips[a.code]?'실제 게임 속 조치 장면':'조작을 마쳤습니다.'
       byId('keys').innerHTML='<a class="primary" href="'+hash(next)+'">다음 조작 →</a>'
     }
   }
   function updateMeter(){
     if(!accumulates())return
     byId('progress').value=progress
     const label=wipe()?Math.floor(progress*100)+'%':Math.floor(progress*row().turns+.001)+' / '+row().turns+'바퀴'
     if(byId('amount').textContent!==label)byId('amount').textContent=label
   }
   function complete(){
     ++index;missUntil=0;showStep()
     if(!row()&&clips[a.code]){
       playback=setTimeout(()=>{
         if(signal.aborted||row())return
         movie.src=clips[a.code]
         movie.hidden=false;board.hidden=true
         movie.play().catch(()=>{})
       },440)
     }
   }
   function restart(){
     clearTimeout(playback)
     movie.pause();movie.hidden=true;board.hidden=false
     movie.removeAttribute('src');movie.load()
     index=0;missUntil=0;status='';showStep()
   }
   function miss(){stroke();missUntil=performance.now()+1650}
   function wipeTo(p){
     const {r,clearAt}=row(),[x,y]=previous,dx=p[0]-x,dy=p[1]-y
     const d2=Math.max(1,dx*dx+dy*dy)
     // Sweep the whole drag segment, even if only the endpoints arrived.
     wet=wet.filter(([u,v])=>{
       const t=clamp(((u-x)*dx+(v-y)*dy)/d2,0,1)
       return (u-x-t*dx)**2+(v-y-t*dy)**2>r*r
     })
     cursor=previous=p
     progress=1-wet.length/initialWet
     if(progress>=clearAt)complete()
     else updateMeter()
   }
   function rotateTo(p){
     const {inner,outer,turns}=row(),center=points()[0]
     const radius=len(p,center)
     if(radius<inner||radius>outer){onDial=false;return}
     const x=p[0]-center[0],y=p[1]-center[1]
     angle=Math.atan2(y,x)+Math.PI/2
     if(onDial){
       const u=previous[0]-center[0],v=previous[1]-center[1]
       const delta=Math.atan2(u*y-v*x,u*x+v*y)
       if(Math.abs(delta)<=2*Math.PI/3){
         // Reversing the handle and returning to the same angle adds nothing.
         progress+=Math.max(0,delta-backtrack)/(2*Math.PI*turns)
         backtrack=Math.max(0,backtrack-delta)
       }
     }
     previous=p;onDial=true
     if(progress>=1-.015/turns)complete()
     else updateMeter()
   }
   function sample(p){
     const q=points(),s=row()
     if(wipe()){wipeTo(p);return}
     if(rotate()){rotateTo(p);return}
     if(switching()){
       const [cx,cy]=s.pivot,u=q[0][0]-cx,v=q[0][1]-cy,x=p[0]-cx,y=p[1]-cy
       if(Math.hypot(x,y)>18){
         const turn=Math.atan2(u*y-v*x,u*x+v*y)/((s.stop-s.start)*Math.PI/180)
         if(turn>=-.5&&turn<=1.6)progress=clamp(turn,0,1)
       }
       return
     }
     if(hold()){if(len(p,q[0])>(s.r||40)+14)miss();return}
     const projection=(pt,a,b)=>clamp(((pt[0]-a[0])*(b[0]-a[0])+(pt[1]-a[1])*(b[1]-a[1]))/Math.max(1,len(a,b)**2),0,1)
     if(!tracing()){
       progress=projection(p,...q)
       cursor=s.axis?mix(...q,progress):[clamp(p[0],10,630),clamp(p[1],10,374)]
       return
     }
     const count=clamp(Math.ceil(len(previous,p)/7),1,180)
     for(let j=1;j<=count;j++){
        const pos=mix(previous,p,j/count),a=q[segment],b=q[segment+1]
        const t=projection(pos,a,b),r=s.tolerance||38
        if(len(pos,mix(a,b,t))>r+7){miss();return}
        progress=Math.max(progress,t)
        if(segment+2<q.length&&len(pos,b)<Math.min(r*.74,len(a,b)*.48)){segment++;progress=0}
     }
     previous=p
   }
   on(board,'pointerdown',e=>{
     if(!row()||e.button!==0||pointer!==null)return
     e.preventDefault();board.focus({preventScroll:true})
     stroke()
     if(!accumulates()&&len(loc(e),points()[0])>(row().r||40)){miss();return}
     pointer=e.pointerId;board.setPointerCapture(pointer);missUntil=0
     if(accumulates()){previous=loc(e);sample(previous)}
   })
   on(board,'pointermove',e=>{if(e.pointerId===pointer)sample(loc(e))})
   on(board,'pointerup',e=>{
     if(e.pointerId!==pointer)return
     const p=loc(e)
     sample(p)
     if(pointer===null)return
     if(accumulates()){stroke();return}
     if(switching()){if(progress>=.78)complete();else miss();return}
     if(!hold()&&segment+2===points().length&&len(p,points().at(-1))<=(row().snap||(tracing()?27:43)))complete()
     else miss()
   })
   on(board,'lostpointercapture',e=>{if(pointer===e.pointerId)stroke()})
   on(board,'pointercancel',e=>{if(e.pointerId===pointer)stroke()})
   on(window,'blur',stroke)
   on(document,'visibilitychange',stroke)
   on(window,'keydown',e=>{
     if(!row()||e.altKey||e.metaKey||e.ctrlKey||e.target.closest('input,textarea,select,button,dialog,video'))return
     if(!code(e.code))return
     e.preventDefault()
     if(e.repeat||pointer!==null)return
     if(e.code===key()){held=e.code;missUntil=0}
     else missUntil=performance.now()+850
   })
   on(window,'keyup',e=>{if(held===e.code){held='';if(hold())progress=0}})
   byId('restart').onclick=()=>{restart();board.focus({preventScroll:true})}
   const green='#c6ea62',dark='#101c1b'
   function line(p,q,c,w){
     ctx.strokeStyle=c;ctx.lineWidth=w;ctx.beginPath();ctx.moveTo(...p);ctx.lineTo(...q);ctx.stroke()
   }
   function circle(p,r,c,w=0,t=1){
     ctx.beginPath();ctx.arc(...p,r,-Math.PI/2,Math.PI*(2*t-.5))
     if(w){ctx.lineWidth=w;ctx.strokeStyle=c;ctx.stroke()}else{ctx.fillStyle=c;ctx.fill()}
   }
   function paint(t){
     if(!image.complete||!image.naturalWidth||!movie.hidden)return
     ctx.setTransform(1.5,0,0,1.5,0,0)
     ctx.drawImage(image,0,(wipe()?index+1:index)*576,960,576,0,0,640,384)
     if(!row())return
     const s=row(),q=points()
     if(accumulates()){
       const [x,y,w,h]=s.sprite
       let pos=q[0]
       if(wipe()){
         const {cell}=s
         for(let i=0;i<wet.length;){
           let j=i+1
           while(j<wet.length&&wet[j][1]===wet[i][1]&&wet[j][0]===wet[j-1][0]+cell)j++
           const u=wet[i][0]-cell/2,v=wet[i][1]-cell/2,width=(j-i)*cell
           ctx.drawImage(image,u*1.5,v*1.5,width*1.5,cell*1.5,u,v,width,cell)
           i=j
         }
         if(pointer!==null||held)pos=[clamp(cursor[0],62,578),clamp(cursor[1],52,332)]
         else if(progress>.85&&wet.length)circle(wet[0],22+2*Math.sin(t*.004),green,3)
       }else{
         for(let i=0;i<s.turns;i++){
           const fraction=clamp(progress*s.turns-i,0,1)
           if(fraction>0)circle(pos,s.outer-i*8,green,5,fraction)
         }
         if(pointer!==null&&!onDial)circle(pos,s.grip,'#ffcc61',3)
       }
       ctx.save();ctx.translate(...pos);ctx.rotate(angle)
       ctx.drawImage(image,x*1.5,y*1.5,w*1.5,h*1.5,-w/2,-h/2,w,h)
       ctx.restore()
       return
     }
     if(switching()){
       const [x,y,w,h]=s.sprite,[cx,cy]=s.pivot,r=len(q[0],s.pivot)
       const radians=(s.start+(s.stop-s.start)*progress)*Math.PI/180
       const grip=[cx+Math.cos(radians)*r,cy+Math.sin(radians)*r]
       ctx.save();ctx.translate(cx,cy);ctx.rotate(radians)
       ctx.drawImage(image,x*1.5,y*1.5,w*1.5,h*1.5,-w/2,-h/2,w,h)
       ctx.restore()
       circle(q.at(-1),24,green,3)
       circle(grip,27,dark,6);circle(grip,27,pointer!==null||held?'white':green,3)
       return
     }
     const end=q.at(-1),cur=current()
     if(s.extend&&cur[0]>q[0][0]+1){
       if(s.extend==='sheet'){ctx.fillStyle='#238678';ctx.fillRect(q[0][0],76,cur[0]-q[0][0],207)}
       else for(let i=0;i<6;i++){
         const w=(cur[0]-q[0][0])/6,left=q[0][0]+i*w
         line([left,110],[left+w,273],'#ffcb45',11);line([left,273],[left+w,110],'#d94426',11)
       }
     }
     ctx.lineCap='round'
     for(let j=0;j<q.length-1;j++){
       if(j<=segment&&s.trail)line(q[j],j===segment?cur:q[j+1],s.ink?'#175383':'#ffcc50',s.trail)
       if(j<segment)continue
       const p=j===segment?cur:q[j],v=q[j+1]
       for(let i=0;i<len(p,v);i+=19){
         const dot=mix(p,v,i/len(p,v))
         circle(dot,4,dark);circle(dot,2.3,green)
       }
     }
     if(!hold()){
       circle(end,23,dark,7);circle(end,23,green,3)
       const [x,y]=end
       line([x-8,y],[x+8,y],green,3);line([x,y-8],[x,y+8],green,3)
     }
     if(s.dial){line(s.dial,cur,dark,18);line(s.dial,cur,'#ffc94d',10);circle(cur,14,dark)}
     if(s.sprite){
       const [x,y,w,h,dx,dy]=s.sprite
       ctx.drawImage(image,x*1.5,y*1.5,w*1.5,h*1.5,cur[0]+dx-w/2,cur[1]+dy-h/2,w,h)
     }
     const r=Math.min(s.r||40,42)+1.7*Math.sin(t*.004)
     circle(cur,r,dark,7);circle(cur,r,pointer!==null||held?'white':green,3)
     if(hold()&&progress)circle(cur,r,green,7,progress)
   }
   function tick(t){
     if(signal.aborted)return
     const dt=Math.min((t-last)/1000,.1)
     last=t
     if(switching()&&held){
       progress+=dt/.72
       if(progress>=1)complete()
     }else if(wipe()&&held){
       const next=wet.reduce((best,p)=>len(cursor,p)<len(cursor,best)?p:best)
       wipeTo(mix(cursor,next,Math.min(1,dt*420/Math.max(1,len(cursor,next)))))
     }else if(rotate()&&held){
       const turns=dt/row().secondsPerTurn
       angle+=2*Math.PI*turns
       progress+=turns/row().turns
       if(progress>=1)complete()
       else updateMeter()
     }else if(row()&&(pointer!==null?hold():held===key())){
       const duration=hold()?row().duration:clamp(len(points()[segment],points()[segment+1])/312,.13,1.3)
       progress+=dt/duration
       if(progress>=1){
         if(hold()||segment+2===points().length)complete()
         else {segment++;progress=0;if(held!==key())held=''}
       }
     }
     const outside=rotate()&&pointer!==null&&!onDial
     if(row()&&status!==[key(),index,t<missUntil,outside].join()){
       status=[key(),index,t<missUntil,outside].join()
       byId('tip').classList.toggle('mxmiss',outside||t<missUntil)
       byId('tip').textContent=wipe()?'마우스를 떼도 닦은 곳은 그대로 남습니다. 남은 물기만 닦으세요.':
         rotate()?(outside?'초록색 원 안으로 돌아오면 이어서 돌릴 수 있습니다.':'손을 떼어도 돌린 만큼 남습니다. 편한 위치에서 이어서 돌리세요.'):
         switching()?'흰 표시를 잡고 화살표 방향으로 돌린 뒤 OFF에서 놓으세요.':
         t<missUntil?'표시된 시작점에서 다시 시도하세요. 감점은 없습니다.':
         hold()?'원 안을 누른 채로 기다리세요.':'밝은 원을 잡고 점선을 따라 이동한 뒤 십자 표시에서 놓으세요.'
       byId('keys').innerHTML='키보드 <kbd>'+code(key())+'</kbd> 길게 누르기'
     }
     paint(t)
     raf=requestAnimationFrame(tick)
   }
   restart()
   raf=requestAnimationFrame(tick)
   dispose=()=>{control.abort();cancelAnimationFrame(raf);clearTimeout(playback);movie.pause();movie.removeAttribute('src');movie.load()}
 }
 return {show,close,get items(){return payload().items}}
})()
