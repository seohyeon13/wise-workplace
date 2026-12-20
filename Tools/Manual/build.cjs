/** Make each live interaction a small layered sprite sheet. The native renderer
 * and the offline design catalogue consume the same frames and input rules.
 * Usage: node Tools/Manual/build.cjs (sharp on NODE_PATH).
 */
const fs=require('node:fs'), path=require('node:path'), assert=require('node:assert/strict')
const sharp=require('sharp')
sharp.cache(false)
sharp.concurrency(1)
const out=path.resolve(__dirname,'../../Content/FieldData')
const read=key=>JSON.parse(fs.readFileSync(path.join(out,key+'.json'),'utf8').replace(/^\ufeff/,''))
const W=640,H=384, K=1.5
const DIR=path.join(out,'Manual')
fs.mkdirSync(DIR,{recursive:true})
const games={}, drawings={}
const color = {
  bg:['#465654','#202e31','#101a20'], panel:['#879898','#596b6f','#36454a'],
  aluminium:['#edf4ee','#b5c5c6','#85979d'], steel:['#a1afb1','#62747a','#26363d'],
  deep:['#344850','#26353a','#111e23'], well:['#0b151c','#293c3e','#495d5f'],
  silver:['#495a62','#f7ffff','#879da7','#e7eeeb','#535e67'],
  yellow:['#ffea8e','#f7b928','#c47c0b'], red:['#ff7565','#ed402a','#941b17'],
  ruby:['#e94730','#a82113','#590f0c'], lime:['#eafa96','#bfdf4f','#64831f'],
  teal:['#71e4cf','#29a991','#136054'], blue:['#7edaff','#3b93c6','#225074'],
  paper:['#fffdf3','#e5e8d9'], black:['#415056','#18232a','#0c1619']
}
const paint=s=>color[s]?`url(#${s})`:s
const metal='#162b34', ink='#19282d', light='#ecf6ed', mint='#c9eb62', gold='#ffcd56', dim='#8ca3a6'
const at=(x,y,svg,angle=0,scale=1)=>`<g transform="translate(${x} ${y}) rotate(${angle}) scale(${scale})">${svg}</g>`
const alpha=(s,a)=>`<g opacity="${a}">${s}</g>`
const rect=(x,y,w,h,fill,r=0,s='none',t=1)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${paint(fill)}" stroke="${paint(s)}" stroke-width="${t}"/>`
const circle=(x,y,r,c,s='none',t=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${paint(c)}" stroke="${paint(s)}" stroke-width="${t}"/>`
const line=(pts,c,w=2,fill='none',extra='')=>`<path d="M${pts.map(q=>q.join(' ')).join('L')}" stroke="${paint(c)}" stroke-width="${w}" fill="${paint(fill)}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`
const dash=(pts,c=gold,w=2)=>line(pts,c,w,'none','stroke-dasharray="6 7"')
const repeat=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('')
const txt=(s,x,y,size=15,col=light,weight=700,space=1)=>`<text x="${x}" y="${y}" fill="${col}" font-family="Segoe UI,Arial,sans-serif" font-weight="${weight}" font-size="${size}" text-anchor="middle" letter-spacing="${space}">${s}</text>`
const cross=(x,y,r=7)=>circle(x,y+2,r+1,'#0e1920')+circle(x,y,r,'aluminium','#253941',1)+at(x,y,rect(-r*.75,-1,r*1.5,2,ink,1),-38)
const studs=(x,y,w,h,r=5)=>cross(x,y,r)+cross(x+w,y,r)+cross(x,y+h,r)+cross(x+w,y+h,r)
const plate=(x,y,w,h,c='panel',r=9)=>rect(x-1,y+5,w+2,h+1,'#0f1d22',r)+rect(x,y,w,h,c,r,'#293b42',1.4)+alpha(rect(x+1.6,y+1.6,w-3.2,h-3.2,'none',r-1,'#e5f2f3'),.39)
const label=(s,x,y,w,fill='deep',c=light)=>rect(x-w/2,y-15,w,30,fill,4)+txt(s,x,y+5,14,c)
const led=(x,y,on=true)=>circle(x,y,12,'black')+circle(x,y,8,on?'lime':'#b35145',ink)+circle(x-2,y-3,2.6,'#fff')
const checks=(x,y)=>line([[x-9,y],[x-2,y+7],[x+12,y-9]],mint,5)
const dot=(x,y)=>circle(x,y,5,ink)+circle(x,y,3.5,'#405559')
const hazard=(x,y,w)=>rect(x,y,w,12,'#17272c',1)+repeat(Math.floor((w-14)/22),i=>line([[x+i*22+4,y+11],[x+i*22+13,y+1],[x+i*22+23,y+1],[x+i*22+14,y+11]],gold,.5,gold))
const bolt=(x,y,ok=false,s=1)=>at(x,y,circle(0,3,24,'black')+circle(0,0,24,'steel')+line([[18,0],[9,16],[-9,16],[-18,0],[-9,-16],[9,-16],[18,0]],ink,2,'aluminium')+circle(0,0,9,'well')+(ok?checks(0,0):''),0,s)
const handle=(x,y,h=80,c='yellow')=>at(x,y,plate(-25,-h/2,50,h,c,9)+repeat(4,j=>rect(-16,j*7-11,32,3,'#161c21',2)))
const defs='<defs>'+Object.entries(color).map(([id,cs])=>`<linearGradient id="${id}" x1="0" y1="0" x2="${id==='silver'?1:.12}" y2="${id==='silver'?0:1}">`+
 cs.map((c,j)=>`<stop offset="${j/(cs.length-1)}" stop-color="${c}"/>`).join('')+'</linearGradient>').join('')+
 '<pattern id="mesh" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M0 0V12H12" fill="none" stroke="#e5f1e7" stroke-width="2"/></pattern></defs>'
const base=rect(0,0,W,H,'bg')+alpha(repeat(21,i=>line([[32*i,0],[32*i,H]],'#bec9bc',.6))+repeat(13,i=>line([[0,32*i],[W,32*i]],'#bec9bc',.6)),.12)+
 studs(17,18,606,347,4)
const arc=(x,y,r,start,degrees,count=7)=>Array.from({length:count},(_,i)=>[Math.round(x+r*Math.cos((start+i*degrees/(count-1))*Math.PI/180)),Math.round(y+r*Math.sin((start+i*degrees/(count-1))*Math.PI/180))])
const action=(mode,label,help,points,opts={})=>({mode,label,help,points,...opts})
const hold=(label,help,x,y,duration=.56,r=40)=>action('hold',label,help,[[x,y]],{duration,r})
const move=(label,help,x,y,tx,ty,piece,opts={})=>action('move',label,help,[[x,y],[tx,ty]],{piece,...opts})
const trace=(label,help,points,piece,opts={})=>action('trace',label,help,points,{piece,...opts})
const sprite=(svg,w=180,h=180,dx=0,dy=0)=>({svg,w,h,dx,dy})
const pad=(x,y,w,h)=>rect(x-w/2,y-h/2,w,h,'well',9,'#96aeb3',2)+studs(x-w/2+12,y-h/2+12,w-24,h-24,3)
function game(id,title,steps,draw){
 assert(!games[id]&&steps.length)
 let height=H*(steps.length+1)
 const layers=[]
 for(let i=0;i<=steps.length;i++)layers.push(at(0,H*i,base+draw(i)))
 for(const step of steps){
   assert(step.points.length>=1 && step.points.every(([x,y])=>x>=15&&x<=625&&y>=16&&y<=368))
   let p=step.piece
   if(!p)continue
   step.sprite=[0,height,p.w,p.h,p.dx,p.dy]
   layers.push(at(p.w/2,height+p.h/2,p.svg))
   height+=p.h
   delete step.piece
 }
 games[id]={id,title,steps,height}
 assert(height*K<4096)
 drawings[id]=Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${W*K}" height="${height*K}" viewBox="0 0 ${W} ${height}">${defs}${layers.join('')}</svg>`)
}

// Mechanical controls
game('press','정지 버튼 누르기',[
 hold('정지 버튼 누르기','빨간 정지 버튼을 표시가 찰 때까지 누르세요.',320,202,.52,79)
], i=>plate(118,30,404,318,'panel',22)+studs(139,50,359,274,7)+
 circle(320,202,131,'deep')+circle(320,199,125,'yellow','#513e16',2)+
 circle(320,201,98,'black')+circle(320,204,82,'ruby')+circle(320,i?203:185,78,i?'ruby':'red','#761d14',3)+
 circle(320,i?203:185,63,'none','#ff8970',2)+txt('STOP',320,i?211:194,25)+led(481,78,i))
// The red disconnects in the hand tracks turn a quarter turn. CP-02 has a
// different starting position and a separate indicator check.
const switchGrip=circle(0,3,56,'black')+circle(0,0,53,'ruby',ink,2)+circle(0,0,45,'red')+
  rect(-96,-20,196,48,'ruby',9,ink,2)+rect(-96,-24,196,44,'red',9,'#83241b',2)+
  rect(-81,-19,148,3,'#ff9881',1)+repeat(5,j=>rect(-78+j*9,-11,4,24,'#9c2018',2))+
  rect(68,-17,17,30,'paper',3)+bolt(0,0,false,.77)
for(const cp of [false,true]){
 const start=cp?-90:0,stop=cp?0:-90
 const points=arc(320,196,80,start,stop-start,7)
 const knob=action('switch','스위치 돌리기',cp?'빨간 손잡이의 흰 표시를 위에서 오른쪽 OFF 위치로 돌리세요.':
   '빨간 손잡이의 흰 표시를 오른쪽에서 위쪽 OFF 위치로 돌리세요.',points,
   {pivot:[320,196],start,stop,r:94,piece:sprite(switchGrip,224,224)})
 const steps=[knob]
 if(cp)steps.push(hold('표시등 확인','오른쪽 표시등을 길게 눌러 담당자와 상태를 확인하세요.',523,113))
 game(cp?'isolate':'selector',cp?'주전원 손잡이 돌리기':'차단 스위치 돌리기',steps,i=>
   plate(71,17,498,344,'aluminium',16)+studs(92,37,456,304,6)+
   circle(320,196,139,'black')+circle(320,193,132,'yellow',ink,2)+
   repeat(32,j=>at(320,196,rect(-1,-126,3,j%4?7:13,ink,1),j*11.25))+
   circle(320,196,110,'steel',metal,3)+circle(320,196,103,'well')+
   label(cp?'ON':'OFF',320,44,69,cp?'deep':'lime',cp?light:ink)+
   label(cp?'OFF':'ON',496,196,64,cp?'lime':'deep',cp?ink:light)+
   label(cp?'CP-02':'POWER',156,195,93)+led(523,113,!i)+
   (i?at(320,196,switchGrip,stop)+checks(509,278):
     line(arc(320,196,89,-65,40,10),mint,5)+at(383,133,line([[-13,-10],[1,0],[-13,10]],mint,5),cp?45:225)))
}
{
 const knob=circle(0,0,86,'none','#721411',23)+circle(0,-3,86,'none','red',19)+
   repeat(4,i=>at(0,0,rect(-10,-84,20,80,'red',7),90*i))
 const points=arc(320,196,86,-90,90,8)
 game('turn','밸브 돌리기',[
   trace('손잡이 돌리기','위쪽 손잡이를 잡고 곡선을 따라 오른쪽 표시까지 돌리세요.',points,null,{dial:[320,196],r:38}),
   hold('위치 확인','오른쪽 표시등을 길게 눌러 담당자와 상태를 확인하세요.',520,196)
 ], i=>plate(5,140,630,112,'aluminium')+repeat(2,j=>plate(139+j*328,118,36,150,'steel'))+
 circle(320,196,137,'deep')+circle(320,196,129,'steel',ink,2)+circle(320,196,115,'well')+
 repeat(13,j=>at(320,196,rect(-1,-127,2,8,light),j*7.5))+
 at(320,196,knob+bolt(0,0,i>1,.88),i?90:0)+
 rect(493,169,54,54,'deep',9)+led(520,196,i>0)+label('VALVE',321,348,113))
}
const lockBody=plate(-53,-39,106,78,'red',11)+rect(-47,-15,94,30,'paper',3)+txt('LOCK',0,6,19,ink)+
  circle(0,26,5,ink)
// One stationary shackle. The casing slides up the captive leg in step two.
// Center the asymmetric first sprite in its own atlas cell with padding on
// all sides, then compensate the same amount at the cursor.
const bow='<path d="M-32 -34 V-110 a32 32 0 0 1 64 0 V-84" stroke="url(#silver)" fill="none" stroke-width="14"/>'
game('lock','자물쇠 채우기',[
 move('고리에 걸기','열린 자물쇠를 오른쪽 고리로 끌어 놓으세요.',136,272,417,272,sprite(at(0,52,bow+lockBody),132,218,0,-52),{r:58,axis:true,snap:52}),
 move('본체 밀어 잠그기','빨간 본체를 위로 밀어 은색 걸쇠를 잠그세요.',417,272,417,222,sprite(lockBody,132,108),{r:48,axis:true,snap:24})
],i=>plate(252,25,322,324,'panel',14)+studs(272,46,282,278,6)+
  plate(363,44,107,118,'steel')+rect(386,68,62,68,'deep',11)+cross(416,62)+
  rect(376,105,82,63,'aluminium',24,ink,2)+rect(391,121,52,32,'well',14)+
  (i?at(417,272,bow):'')+(i===2?at(417,222,lockBody)+checks(417,304):'')+
  label('LOTO',131,70,124))
const shelf=(s,x=418)=>plate(x-133,43,266,291,'panel',12)+studs(x-112,65,224,250)+
  rect(x-90,79,180,197,'well',10)+label(s,x,309,155)
const sign=(t)=>rect(-61,-65,122,138,'paper',6,ink,2)+rect(-56,-57,112,35,'red',3)+
  txt(t,0,-34,17,light,800,0)+circle(0,19,30,'none','#c02823',7)+line([[-21,-3],[21,39]],'#c02823',7)+circle(0,-60,4,ink)
for(const [id,word,title] of [['tag','DO NOT USE','조작 금지 표지 부착'],['fall','FALL','추락 주의 표지 부착'],['danger','KEEP OUT','출입 제한 표지 부착']]){
 game(id,title,[
   move('표지 걸기','표지를 오른쪽 부착판에 걸어 주세요.',121,192,418,189,sprite(sign(word),140,162),{r:63}),
   hold('고정 확인','표지 위쪽 고정 핀을 눌러 부착을 마치세요.',418,126,.4,32)
 ],i=>shelf('NOTICE')+hazard(311,286,214)+cross(418,119,9)+(i?at(418,189,sign(word)):'')+(i>1?bolt(418,126,true,.62):''))
}
// Keep the full turn in bounds, including for the bolts at the edge of a part.
// The enlarged socket on the left is the control. The leader marks its location.
const socket=[155,192], inner=24, outer=136, grip=86, turns=2
const wrench=rect(-11,-91,22,95,'silver',8,ink,2)+rect(-17,-114,34,64,'yellow',12,ink,3)+
  repeat(5,j=>rect(-11,-100+j*8,22,3,'#805119',1.5))+circle(0,1,28,'steel',ink,3)+
  circle(0,0,23,'deep')+bolt(0,0,false,.82)+rect(-2,-21,4,8,gold,1)
const fasten=(side='')=>action('rotate',side+'볼트 조이기',
  '왼쪽 초록색 원 안을 잡고 시계 방향으로 '+turns+'바퀴 돌리세요.',[socket],
  {inner,outer,grip,turns,secondsPerTurn:1.2,piece:sprite(wrench,240,240)})
const dialFace=circle(0,2,145,'black')+circle(0,0,141,'deep','#879895',2)+
  circle(0,0,outer,'#244e44','#a7d963',2)+circle(0,0,inner,'well')+
  repeat(48,j=>at(0,0,rect(-1,-130,2,j%4?5:10,j%4?'#608978':'#b1d991',1),j*7.5))+
  circle(0,0,grip,'none','#79aa87',2)+
  repeat(4,j=>at(0,0,line([[-10,-96],[3,-86],[-10,-76]],mint,5),j*90+45))
const socketView=(x,y)=>line([[155,192],[x-32,y],[x,y]],ink,7)+line([[155,192],[x-32,y],[x,y]],gold,2)+
  circle(x,y,26,'none',ink,6)+circle(x,y,26,'none',gold,3)+at(...socket,dialFace)
game('bolt','연결부 볼트 조이기',[fasten('왼쪽 '),fasten('오른쪽 ')],i=>
 plate(4,123,632,132,'aluminium')+repeat(2,j=>plate(427+42*j,70,33,240,'steel')+
 repeat(3,k=>bolt(443+42*j,108+80*k,false,.54)))+
 repeat(2,j=>circle(362+204*j,190,54,'deep')+bolt(362+204*j,190,i>j,.86))+
 (i<2?socketView(362+204*i,190):''))
const pin=rect(-91,-12,146,24,'aluminium',8)+rect(-54,-8,116,16,'paper',5)+circle(76,0,23,'none','yellow',11)
game('pin','안전핀 걸기',[
 move('안전핀 맞추기','노란 고리를 잡고 핀을 왼쪽 잠금부에 밀어 넣으세요.',531,190,306,190,sprite(pin,218,72,-75,0),{axis:true}),
 hold('기동부 확인','고리를 누른 채로 담당자의 확인을 기다리세요.',306,190)
],i=>shelf('CO2',203)+rect(135,121,140,132,'steel',8)+circle(212,190,36,'well')+(i?at(230,190,pin):'')+(i>1?checks(306,190):''))

// Marking, cleaning, signing and communication
const baseFloor=rect(28,28,584,328,'steel',7)+
  repeat(5,i=>line([[30+i*145,29],[30+i*145,354]],'#543f37',1))+
  repeat(3,i=>line([[29,31+i*161],[610,31+i*161]],'#313f42',1))+
  studs(47,48,544,289,5)
const roll=circle(0,0,31,'yellow',ink,2)+circle(0,0,18,'paper',metal)+circle(0,0,10,'deep')
const lanes=[[[104,247],[224,247],[320,247],[417,247],[538,247]],[[538,138],[417,138],[320,138],[224,138],[104,138]]]
game('line','보행로 구획선 긋기',lanes.map((q,j)=>
 trace(j?'위쪽 경계선 긋기':'아래쪽 경계선 긋기',j?'테이프를 오른쪽에서 왼쪽으로 이어 붙이세요.':'왼쪽 롤을 잡고 오른쪽 끝까지 선을 그으세요.',q,sprite(roll,72,72),{trail:16,r:38,tolerance:36})),
 i=>baseFloor+rect(100,137,440,113,'#257362')+repeat(3,j=>at(203+j*112,192,line([[-25,-15],[0,0],[-25,15]],light,8)))+
   lanes.map((q,j)=>j<i?line(q,gold,16):dash(q,'#e5e8d9',4)).join('')+hazard(175,63,290)+hazard(175,309,290))
// The water's alpha defines what has to be wiped. Dry floor and overlapping
// splashes cannot add progress. Both renderers reveal the matching dry frame.
const spill=(d,shine)=>`<path d="${d}" fill="#195f81" stroke="#163f51" stroke-width="6"/>
 <path d="${d}" fill="url(#blue)" fill-opacity=".82" stroke="#a5e7fa" stroke-width="2"/>
 <path d="${shine}" fill="none" stroke="#defaff" stroke-opacity=".9" stroke-width="4" stroke-linecap="round"/>`
const water=spill('M97 149 C72 109 147 78 191 94 S253 72 302 106 S281 164 319 180 S346 234 302 249 S229 221 197 250 S106 268 121 226 S68 201 97 149Z',
  'M117 113 Q137 99 166 103 M180 106 L187 108 M231 113 Q258 97 282 109 M138 247 Q159 254 178 240')+
  spill('M386 130 C417 97 450 126 473 105 S548 100 531 148 S569 198 535 226 S484 211 456 235 S370 252 388 213 S343 176 386 130Z',
  'M389 143 Q400 129 419 129 M431 130 L440 130 M487 108 Q505 98 519 113 M406 235 L414 236')+
  [[84,222,9],[111,261,6],[216,85,6],[246,260,8],[342,122,10],[357,142,5],[358,236,6],[446,93,8],[547,164,5],[485,255,12],[509,248,5],[551,238,8]].map(
    ([x,y,r])=>circle(x,y+2,r+1,'#183e4b')+circle(x,y,r,'blue','#b5eeff',1.5)+circle(x-r*.26,y-r*.35,r*.26,'#eaffff')).join('')
const cloth=rect(-60,-49,120,98,'paper',14,'#52666a',3)+rect(-53,-43,106,86,'none',10,'#95b0b5',2)+plate(-42,-26,84,52,'blue',9)+repeat(5,i=>rect(-29+13*i,-18,6,36,'#155476',3))
game('clean','흡수 패드로 물기 닦기',[
 action('wipe','물기 닦기','파란 물기 위를 자유롭게 문지르세요. 어디서 시작해도 됩니다.',[[109,301]],
   {piece:sprite(cloth,136,118),r:66,cell:4,clearAt:.98})
],i=>baseFloor+label('FLOOR',321,323,104)+(i?'':water))
async function waterMask(step){
 const {cell}=step
 const alpha=await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="${W*K}" height="${H*K}" viewBox="0 0 ${W} ${H}">${defs}${water}</svg>`))
   .extractChannel('alpha').raw().toBuffer()
 // Include the anti-aliased rim of each drop in the same cells as its fill.
 const occupied=new Uint8Array(W*H/(cell*cell))
 for(let y=0;y<H*K;y++)for(let x=0;x<W*K;x++){
   if(alpha[y*W*K+x])occupied[Math.floor(y/(cell*K))*(W/cell)+Math.floor(x/(cell*K))]=1
 }
 step.wet=[]
 for(let y=0;y<H;y+=cell){
   let start=-1
   for(let x=0;x<=W;x+=cell){
     if(x<W&&occupied[(y/cell)*(W/cell)+x/cell]){if(start<0)start=x}
     else if(start>=0){step.wet.push([start,y,x]);start=-1}
   }
 }
 assert(step.wet.length>0)
}
const sig=[[326,273],[361,220],[352,276],[397,249],[384,278],[456,262]]
const pen=at(0,0,rect(-6,-71,12,62,'blue',4)+line([[-5,-10],[0,0],[5,-10]],metal,2,'aluminium'),36)
for(const [id,title,token] of [['log','작업 기록 대조','RECORD'],['permit','작업허가서 서명','PERMIT']]){
 const signJob=id==='permit'
 game(id,title,[
   hold('기록 대조','왼쪽 원본의 확인 칸을 길게 눌러 두 기록을 대조하세요.',151,255,.46),
   signJob?trace('확인 서명','점선을 따라 서명하세요. 연습용 서명입니다.',sig,sprite(pen,72,84,24,-34),{trail:4,ink:true,tolerance:30,r:26,snap:14}):
      hold('대조란 확인','오른쪽 대조표의 확인 칸을 눌러 체크하세요.',431,251,.44)
 ],i=>plate(52,50,194,269,'steel')+rect(61,65,176,240,'paper',5)+rect(78,81,143,32,'deep',3)+txt('REF  ·  01',151,103,15)+
   rect(128,231,46,46,'none',6,ink,2)+(i?checks(151,254):'')+
   plate(271,26,309,325,'deep',17)+rect(285,43,281,287,'paper',4)+plate(367,24,119,32,'aluminium')+
   txt(token,425,106,24,ink)+repeat(3,j=>rect(83,137+26*j,126-j*21,8,'#60767d',2)+rect(315,137+26*j,189-j*27,8,'#60767d',2))+
   (signJob?line([[311,290],[539,290]],ink,2)+(i>1?line(sig,'#145584',5):dash(sig,'#748e93',2)):
     rect(407,226,48,48,'none',6,ink,2)+(i>1?checks(431,250):'')))
}
const radio=plate(196,55,251,290,'black',23)+plate(223,13,23,53,'steel')+plate(379,36,42,33,'deep')+plate(235,87,173,73,'well')+
 repeat(6,j=>rect(233,197+18*j,108,7,'#10171d',4))
game('signal','담당자에게 무전 요청',[
 hold('무전 요청 보내기','송신 버튼을 누른 채 요청 신호를 보내세요.',212,202,.88,46),
 hold('응답 확인','수신 표시가 켜지면 확인 버튼을 누르세요.',388,261,.35,40)
],i=>radio+plate(187,158,45,85,i?'teal':'yellow')+txt(i?'RX  ·  OK':'PTT',300,131,21,mint)+
 repeat(5,j=>rect(349+j*9,141-j*7,5,7+j*7,i?mint:dim,1))+circle(388,261,31,'steel',ink,2)+txt('OK',388,268,18)+
 led(384,190,i>0)+(i>1?checks(507,126):''))

// Movable equipment and the storage bay
const can=plate(-35,-41,70,99,'yellow',10)+rect(-28,-58,27,18,'ruby',4)+rect(6,-57,26,20,'none',5,gold,7)+
 rect(-26,-20,52,54,'paper',3)+at(0,7,rect(-14,-14,28,28,'none',0,'#ab2822',3),45)+txt('!',0,13,20,ink)
const rag=at(0,0,rect(-38,-28,88,55,'aluminium',7)+rect(-34,-13,73,32,'#8294a3',7)+
  repeat(3,j=>circle(j*22-21,2+j%2*8,9,'#4e5a64')),-20)
const cone=rect(-55,56,110,21,'black',6)+line([[-42,56],[-12,-71],[12,-71],[42,56]],'#743223',2,'red')+
  line([[-27,-5],[-20,-32],[20,-32],[27,-5]],'#ddddcc',1,'paper')
const padCan=plate(293,53,291,277,'steel')+rect(305,66,267,250,'black',4)+rect(313,166,251,11,'aluminium')+rect(313,294,251,11,'aluminium')+
  label('STORE',437,115,202)+hazard(323,306,211)
for(const [id,title,thing,what,x,y] of [
 ['store','희석제 통 넣기',can,'희석제 통을 보관함 안쪽으로 옮기세요.',437,236],
 ['waste','오염된 천 회수하기',rag,'천을 전용 회수통의 입구로 옮기세요.',434,133],
 ['place','안전콘 놓기',cone,'안전콘을 바닥의 지정 위치에 놓으세요.',454,197]]){
  game(id,title,[
    move(title,what,124,224,x,y,sprite(thing,150,168),{r:52}),
    hold(id==='waste'?'뚜껑 닫기':'배치 확인',id==='waste'?'회수통 위쪽 손잡이를 눌러 닫으세요.':'표시된 고정 위치를 눌러 마무리하세요.',x,id==='waste'?79:y+48,.37,41)
  ],i=>(id==='waste'?plate(326,110,215,207,'teal',19)+rect(335,99,198,61,'deep',20)+
    label('WASTE',434,238,138)+plate(318,i>1?103:58,232,33,'aluminium')+handle(434,i>1?112:79,25):
    id==='place'?baseFloor+hazard(287,64,279)+rect(357,108,194,180,'none',5,gold,6):padCan)+
    (i&&!(id==='waste'&&i>1)?at(x,y,thing):'')+(i>1?checks(x,56):''))
}
const rail=(w,c='yellow')=>plate(-w/2,-12,w,22,c,5)
const frame=(w=148,h=100)=>rect(-w/2,-h/2,w,h,'none',6,'aluminium',11)+
  repeat(4,j=>rect(-w/2+19+j*(w-38)/3,-h/2+5,5,h-10,'silver',2))
const guard=rect(-92,-71,184,142,'url(#mesh)',3)+rect(-92,-71,184,142,'none',5,'yellow',12)+studs(-85,-65,170,130,4)
const basePart=plate(-93,-43,186,86,'aluminium',6)+repeat(6,j=>rect(-84+30*j,-39,17,78,'#53696e',2))
const blower=plate(-66,46,132,27,'steel')+circle(0,0,67,'blue',ink,3)+circle(0,0,56,'deep')+
  repeat(6,j=>at(0,0,rect(-7,-48,19,43,'aluminium',7),j*60))+bolt(0,0,false,.64)
const hose=line([[-77,28],[-65,-29],[-32,-34],[37,24],[78,17]],metal,27)+
 line([[-77,28],[-65,-29],[-32,-34],[37,24],[78,17]],'#6bb9bd',17)+rect(66,-4,27,43,'silver',3)
const dust=plate(-43,-59,86,127,'teal',19)+plate(-53,-76,106,35,'steel')+rect(-48,12,96,13,'aluminium')+repeat(2,j=>circle(-41+j*82,72,14,'black'))
const stage=frame(128,118)+rail(172)+at(0,-68,rail(168))+repeat(2,j=>bolt(-61+j*122,61,false,.67))
const shield=rect(-86,-70,172,140,'blue',7,metal,6)+line([[-70,0],[-23,-49]],'#aeedff',9)+line([[-65,26],[12,-51]],'#aeedff',6)+studs(-77,-60,154,120)
const jig=plate(-89,23,178,34,'steel')+plate(-66,-34,26,65,'yellow')+plate(19,-34,26,65,'yellow')+rect(-43,-16,65,17,'aluminium')+bolt(52,-7,false,.61)
const cover=plate(-96,-55,192,111,'yellow',4)+hazard(-88,-40,175)+hazard(-88,26,175)+txt('COVER',0,6,20,ink)
const breaker=plate(-52,-72,104,144,'paper',8)+repeat(3,j=>rect(-46+j*31,-62,27,126,'aluminium',3)+cross(-32+31*j,-47)+cross(-32+31*j,48))+
  plate(-40,-12,80,21,'black',4)
const prop=at(0,0,line([[-86,40],[-63,-40],[0,10],[64,-40],[86,40],[-86,40]],ink,4,'yellow')+bolt(-66,24,false,.5)+bolt(66,24,false,.5))
const install=[
 ['guard','방호덮개 고정',guard,'덮개를 회전부 앞의 프레임에 맞추세요.','가드 고정',0],
 ['deck','발판 모듈 고정',basePart,'모듈을 빈 발판 자리에 맞추세요.','발판 고정',1],
 ['cover','개구부 덮개 고정',cover,'덮개를 개구부 위에 맞추세요.','덮개 고정',1],
 ['roof','통로 발판 고정',basePart,'통로 발판을 양쪽 받침 사이에 맞추세요.','발판 고정',1],
 ['stage','작업발판 설치',stage,'발판을 표시된 작업 위치로 옮기세요.','바퀴 고정',1],
 ['shield','차폐문 맞추기',shield,'차폐문을 프레임에 끼우세요.','고정 상태 확인',0],
 ['fan','송풍기 연결',blower,'송풍기를 표시된 외부 덕트에 맞추세요.','연결부 고정',2],
 ['hose','세정 장비 연결',hose,'세정 호스를 오른쪽 연결구에 맞추세요.','연결부 고정',2],
 ['dust','집진기 고정',dust,'집진기를 작업 위치에 맞추세요.','바퀴 고정',1],
 ['tool','연마 지그 장착',jig,'연마 지그를 고정대에 맞추세요.','장착 확인',0],
 ['breaker','보호기기 인계',breaker,'담당자에게 전달할 장치를 점검대에 놓으세요.','담당자 확인',2],
 ['cradle','코일 받침대 고정',prop,'받침대를 코일 아래 지지 위치에 맞추세요.','받침 고정',3]
]
for(const [id,title,thing,hint,check,kind] of install){
 const y=kind===3?248:193, grips=kind===2?[539]:[331,528]
 const steps=[move('위치 맞추기',hint,130,211,430,y,sprite(thing,221,186),{r:65})]
 const bolted=['guard','deck','cover','roof','shield','fan','hose','tool','cradle'].includes(id)
 const gripY=kind===2?194:y+75
 grips.forEach((x,j)=>{
   const side=grips.length>1?(j?'오른쪽 ':'왼쪽 '):''
   steps.push(bolted?fasten(side):hold(side+check,
     id==='breaker'?'확인 표시를 눌러 담당자의 응답을 확인하세요.':'표시된 지점을 길게 눌러 고정 상태를 확인하세요.',x,gripY,.39,36))
 })
 game(id,title,steps,i=>
   (kind===1?baseFloor:'')+ (kind===2?rect(464,154,170,77,'aluminium',5)+plate(527,125,36,131,'steel'):'')+
   pad(430,y,259,187)+
   (kind===0?circle(431,181,66,'steel')+repeat(8,j=>at(431,181,rect(-10,-75,20,65,'aluminium',3),j*45))+bolt(431,181):'')+
   (kind===3?circle(430,138,98,'aluminium',metal,4)+repeat(8,j=>circle(430,138,36+j*8,'none',metal,2))+circle(430,138,27,ink):'')+
   (i?at(430,y,thing):alpha(at(430,y,thing),.22))+
   grips.map((x,j)=>bolt(x,gripY,i>=j+2,.78)).join('')+
   (id==='roof'||id==='cover'?hazard(303,72,256):'')+
   (bolted&&i>0&&i<steps.length?socketView(grips[i-1],gripY):''))
}

// Barriers, lanyards and replacement leads
for(const [id,title] of [['barrier','접이식 펜스 펼치기'],['barricade','출입 통제 펜스 설치'],['curtain','차단막 펼치기']]){
 const shade=id==='curtain'
 game(id,title,[
   move(shade?'차단막 펴기':'펜스 펼치기','왼쪽 손잡이를 잡고 오른쪽 잠금부까지 당기세요.',163,191,507,191,sprite(handle(0,0,116),74,134),{r:48,axis:true,extend:shade?'sheet':'fence'}),
   move('걸쇠 잠그기','걸쇠를 아래로 밀어 끝단을 고정하세요.',531,127,531,239,sprite(handle(0,0,53,'red'),68,76),{axis:true,snap:26})
 ],i=>baseFloor+repeat(2,j=>plate(88+420*j,69,47,245,'aluminium')+plate(69+420*j,293,84,25,'deep'))+
   (shade?plate(92,57,460,19,'steel')+rect(116,75,i?401:48,210,'teal')+repeat(i?16:2,j=>rect(119+25*j,76,9,207,'#329283',4)):
   repeat(6,j=>at(112+j*(i?67:8),110,line([[0,0],[i?67:10,163]],gold,13)+line([[0,163],[i?67:10,0]],'#e04b31',13)+cross(i?33:5,81,5))))+
   (i?handle(501,191,116):'')+rect(525,116,12,150,'deep',6)+(i===2?handle(531,239,53,'red'):''))
}
const hook=`<path d="M32 -20 V-39 C32 -88 -35 -81 -35 -35 V32 C-35 79 33 82 33 27" stroke="#e4e9df" stroke-width="15" fill="none" stroke-linecap="round"/>`+
  at(29,6,rect(-8,-28,16,54,'yellow',5),-18)
game('harness','안전대 고리 연결',[
  move('고리 연결','안전대 고리를 오른쪽 부착설비에 걸어 주세요.',150,200,446,178,sprite(hook,105,160),{r:53}),
  move('잠금 확인','노란 잠금 부분을 위로 밀어 고정하세요.',477,214,477,161,sprite(handle(0,0,35),62,54),{axis:true,snap:16})
],i=>plate(279,55,279,95,'steel')+studs(299,70,238,63)+circle(444,128,45,'none','aluminium',18)+
 line([[152,365],[155,310],[i?442:149,257]],gold,30)+(i?at(444,186,hook):'')+(i>1?checks(476,184):''))
game('sling','인양 용구 교체 요청',[
   move('마모품 분리','마모된 용구를 분리함으로 옮겨 표시하세요.',296,176,111,247,sprite(at(0,0,hook,0,.74),90,134),{r:49}),
   move('교체 용구 인계','교체용 용구를 가운데 인계대에 놓으세요.',507,176,296,176,sprite(at(0,0,hook,0,.74),90,134),{r:49})
],i=>plate(43,171,136,147,'ruby')+label('OUT',111,141,98)+shelf('IN',307)+
 (i?at(111,247,hook,0,.74):'')+(i>1?at(296,176,hook,0,.74)+checks(368,236):'')+led(505,92,i===2))
const plug=rect(-19,-21,38,57,'yellow',7)+rect(-16,-34,11,16,'aluminium')+rect(5,-34,11,16,'aluminium')+rect(-14,25,28,12,'deep',4)
game('cable','교체 전선 인계',[
 move('기존 전선 분리 보관','담당자가 분리한 전선을 회수함으로 옮기세요.',316,230,107,209,sprite(plug,58,86),{r:42}),
 move('교체 전선 인계','교체 전선을 중앙 인계대에 놓으세요.',524,223,316,230,sprite(plug,58,86),{r:42})
],i=>repeat(3,j=>pad(107+208*j,214,153,194)+label(['OUT','CHECK','NEW'][j],107+208*j,84,135))+
 repeat(3,j=>circle(107+208*j,210,61,'none',j===0?'#c65039':'#547889',9))+(i?at(107,209,plug):'')+(i>1?at(316,230,plug)+checks(316,140):''))

const meter=plate(-49,-57,98,134,'yellow',13)+rect(-38,-41,76,60,'deep',5)+txt('REF',0,-4,19,mint)+
  circle(0,47,18,'deep')+rect(-13,-90,26,31,'steel',5)
for(const [id,word,title,who] of [
 ['air','AIR','외부 공기 측정 확인','측정 담당자'],['gauge','PRESS','잔압계 대조','운전 담당자'],
 ['therm','TEMP','온도 기록 확인','담당자'],['co2','CO2','가스 평가 기록 확인','감시인'],
 ['gas','GAS','측정 기록 대조','측정 담당자'],['test','VOLT','무전압 확인 결과 대조','전기 담당자']]){
 const record=['co2','gas','test'].includes(id)
 game(id,title,[
   move(record?'측정 기록 맞추기':'계측 위치 맞추기',record?'담당자의 측정 기록을 오른쪽 대조판으로 옮기세요.':'계측기를 표시 위치에 맞춰 기록을 불러오세요.',125,221,422,222,
     sprite(record?rect(-58,-68,116,136,'paper',7)+txt(word,0,-35,17,ink)+repeat(4,j=>rect(-39,-12+j*16,77-8*j,6,'#75858a',2)):meter,140,191),{r:59}),
   hold('기록 확인',who+'와 대조한 뒤 확인 버튼을 길게 누르세요.',504,267,.64,38)
 ],i=>shelf(word)+circle(422,152,66,'aluminium',ink,4)+circle(422,152,53,'deep')+
   repeat(11,j=>at(422,152,rect(-1.5,-48,3,9,light),-105+j*21))+at(422,152,line([[0,0],[0,-34]],i?mint:gold,5),i?52:-87)+circle(422,152,8,'steel')+
   (i?rect(352,197,140,47,'deep',5)+txt(word+'  /  REF',422,227,15,mint):rect(354,192,137,53,'none',7,dim,2))+
   circle(504,267,26,i?'teal':'well',ink,2)+txt('OK',504,272,14)+(i===2?checks(424,265):''))
}
const operations={}
for(const area of ['Main','Port']){
 const {stations,meshes}=read(area)
 for(const site of stations){
   const number=site.number
   for(const part of site.objects){
     if(part.take)continue
     const {token,style,item,verb,expert,result,label,where}=part
     let id=style
     if(style==='lever'||style==='isolate'){
       const keys=part.rig.map(r=>meshes[r.mesh].key)
       assert(keys.some(k=>k.endsWith('rotary disconnect')||k.endsWith('CP02 rotary grip')),number+'/'+token+' switch rig')
       id=style==='lever'?'selector':'isolate'
     }
     if(['frame','deck','tag','fit','measure','verify'].includes(style))id=item
     if(style==='log'&&number===23)id='permit'
     assert(games[id],number+'/'+token+': '+id)
     operations[number+'/'+token]={id,number,token,verb,expert,result,label,where:where||label}
   }
 }
}
assert.equal(new Set(Object.values(operations).map(a=>a.id)).size,Object.keys(games).length)
assert.equal(new Set(Object.values(operations).map(a=>a.number)).size,24)
async function main(){
 await waterMask(games.clean.steps[0])
 for(const [key,source] of Object.entries(drawings)){
    await sharp(source).png({compressionLevel:9,palette:true,colours:256,dither:0,effort:5}).toFile(path.join(DIR,key+'.png'))
 }
 fs.writeFileSync(path.join(out,'Manual.json'),JSON.stringify({version:1,width:W,height:H,games,operations},null,1)+'\n')
 console.log(Object.keys(games).length+' games, '+Object.keys(operations).length+' operations, '+Object.values(games).reduce((n,x)=>n+x.steps.length,0)+' steps.')
}
main().catch(e=>{console.error(e);process.exitCode=1})
