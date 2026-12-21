// Build the small alpha atlas for the field navigation labels.
// From the project root: node Tools/UIUX/pack-route.cjs [--verify]
// Use the embedded Korean font from the offline UI catalogue.
const fs = require('node:fs')
const path = require('node:path')
const { pathToFileURL } = require('node:url')
const { deflateSync,inflateSync } = require('node:zlib')
const { chromium } = require('../../Web/client/node_modules/playwright-core')
const root = path.resolve(__dirname,'../..')
const directory = path.join(root,'Content','FieldData')
const target = path.join(directory,'Route.sfhud')
const cases = ['Main','Port'].flatMap(d=>JSON.parse(fs.readFileSync(path.join(directory,d+'.json'),'utf8')).stations)
const titles = [...new Set(cases.map(s=>s.arrival.text.split(' · ')[0].replace(/ +/g,' ')).concat(['공장 출구','G1 승차장','G1 정문 출구','해진조선 정문']))]
const short = [...'0123456789m','M','지도','Q','포드','T']
function hash(t) {
  let h=2166136261
  for(let i=0;i<t.length;i++)h=Math.imul(h^t.charCodeAt(i),16777619)
  return h>>>0
}
async function main(){
  const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',args:['--disable-background-networking','--disable-extensions','--mute-audio']})
  let data
  try{
    const page=await browser.newPage({offline:true,viewport:{width:1280,height:720},deviceScaleFactor:1,reducedMotion:'reduce'})
    page.setDefaultTimeout(95000)
    await page.goto(pathToFileURL(process.env.SF_UI_CATALOGUE || path.join(root,'SafeFactoryUE_UIUX_Candidates.html')).href+'#C01',{waitUntil:'load'})
    await page.waitForSelector('[data-hist="C01"]')
    data=await page.evaluate(async ({titles,short})=>{
      const w=384,h=1536
      const area=document.createElement('canvas')
      area.width=w;area.height=h
      const g=area.getContext('2d',{willReadFrequently:true})
      const face=getComputedStyle(document.body).fontFamily
      await document.fonts.load('800 26px '+face,titles.concat(short).join(''))
      await document.fonts.ready
      const rows=[]
      function label(t,x,y,px,base,max){
        g.font='800 '+px+'px '+face
        g.letterSpacing='-0.2px'
        g.fillStyle='white'
        const width=g.measureText(t).width
        if(width>=max)throw Error(t+' width '+width)
        g.fillText(t,x,y+base)
        rows.push([t,x,y,Math.ceil(width)+1,Math.round(width*256)])
      }
      if(titles.length>28)throw Error('Check new destinations')
      titles.forEach((t,i)=>label(t,2,44*i,26,28,380))
      short.forEach((t,i)=>label(t,2+48*(i%8),1232+44*Math.floor(i/8),i<11?22:t.length===1?18:19,i<11?28:26,45))
      label('튜토리얼',2,1456,19,26,180)
      // Keep the legacy seven chevrons in their original atlas slots. The
      // current compass no longer renders the old C01 option in the catalogue.
      const positions=[[640,598,1],[640,528,.8],[639,470,.64],[637,422,.5],[635,384,.39],[633,354,.3],[632,330,.23]]
      const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
      document.body.appendChild(svg)
      positions.forEach(([cx,cy,z],i)=>{
        const el=document.createElementNS(svg.namespaceURI,'path')
        el.setAttribute('d',`M${cx-34*z} ${cy+17*z}L${cx} ${cy-17*z}L${cx+34*z} ${cy+17*z}`)
        svg.appendChild(el)
        const b=el.getBBox()
        const x=48+96*(i%4),y=1352+64*Math.floor(i/4)
        g.save()
        g.translate(x-b.x-b.width*.5,y-b.y-b.height*.5)
        g.lineCap='round';g.lineJoin='round';g.lineWidth=17*z
        g.strokeStyle='white'
        g.stroke(new Path2D(el.getAttribute('d')))
        g.restore()
      })
      svg.remove()
      g.beginPath();g.arc(336,1416,6,0,Math.PI*2);g.fill()
      const rgba=g.getImageData(0,0,w,h).data,alpha=new Uint8Array(w*h)
      for(let i=0;i<alpha.length;i++)alpha[i]=rgba[i*4+3]
      let s=''
      for(let i=0;i<alpha.length;i+=16384)s+=String.fromCharCode(...alpha.subarray(i,i+16384))
      return {rows,alpha:btoa(s)}
    },{titles,short})
  }finally{await browser.close()}
  const body=Buffer.from(data.alpha,'base64')
  const pixels=deflateSync(body,{level:9})
  const words=[0x31475253,data.rows.length,pixels.length]
  const seen=new Set()
  for(const [t,...args] of data.rows){
    const id=hash(t)
    if(seen.has(id))throw Error('Duplicate label')
    seen.add(id);words.push(id,...args)
  }
  const head=Buffer.alloc(words.length*4)
  words.forEach((v,i)=>head.writeUInt32LE(v,4*i))
  const bytes=Buffer.concat([head,pixels])
  if(body.length!==384*1536||!body.equals(inflateSync(pixels)))throw Error('Bad route atlas')
  const width=t=>data.rows.find(row=>row[0]===t)[4]/256
  const size=50+width('조립 보수동')+[...'176m'].reduce((s,t)=>s+width(t),0)
  if(Math.abs(size-210)>2)throw Error('Unexpected font '+size)
  if(process.argv.includes('--verify')){
    if(!fs.readFileSync(target).equals(bytes))throw Error('Rebuild the route atlas')
  }else{
    const tmp=target+'.'+process.pid+'.new'
    fs.writeFileSync(tmp,bytes,{flag:'wx'})
    fs.renameSync(tmp,target)
  }
  console.log('Route atlas',data.rows.length,'labels,',bytes.length,'bytes, gate width',size)
}
main().catch(e=>{console.error(e);process.exitCode=1})
