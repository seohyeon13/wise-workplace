// Run from the repository root. The assembled HTML needs no server or adjacent files.
const fs=require('node:fs')
const path=require('node:path')
const assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../..'),web=path.join(root,'Web/client'),tmp=path.join(root,'Saved/UEPicker')
const fromWeb=require('node:module').createRequire(path.join(web,'package.json'))
const {parse,compileScript}=fromWeb('@vue/compiler-sfc'),esbuild=fromWeb('esbuild')
const sharp=require('sharp'), {chromium}=require('playwright')
sharp.concurrency(1);sharp.cache(false)
const catalog=require('./catalog.cjs')
const read=p=>fs.readFileSync(p,'utf8').replace(/^\ufeff/,'').replaceAll('\r\n','\n')
const here=name=>read(path.join(__dirname,name))
const src=name=>read(path.join(web,'src',name))
const asset=(p,mime='image/webp')=>'data:'+mime+';base64,'+fs.readFileSync(p).toString('base64')
const safe=v=>JSON.stringify(v).replace(/</g,'\\u003c')
const book=JSON.parse(read(path.join(root,'Web/academy/data/book.json')))
const timeline=JSON.parse(read(path.join(root,'Content/FieldData/Shots.json'))).sequences
const example=JSON.parse(read(path.join(tmp,'example.json')))
const wx=path.join(tmp,'web')
const poster=path.join(tmp,'poster')
const original=path.join(root,'SafeFactory_UIUX_Picker.html')
const code=n=>'S'+String(n).padStart(2,'0')
const rel=n=>path.join(root,n)
const actual=book.cases.map(c=>{const id=code(c.number),film=timeline[id],site=book.floors[c.facility]
 return {id,name:c.name,group:'S',number:c.number,kind:'film',area:c.area,plant:site.code,facility:c.facility,
  site:site.title,category:c.category,short:site.title+' · '+c.category,project:c.caseTitle,
  design:'상단을 비우고 재연 장면 아래에 자막과 진행선을 표시합니다. 사고 순간에는 영상 가장자리가 붉어집니다.',
  behavior:'재연이 시작된 뒤 '+film.impact.toFixed(2)+'초에 사고가 발생합니다. Tab으로 사고 직전 안내를 열고 점검 시작을 누릅니다.',
  guide:'진행 막대의 붉은 구간을 누르거나 효과 비교로 같은 시각의 화면을 살펴보세요.',lines:film.lines,
  impact:film.impact,duration:film.duration,shots:[{title:'재생'},{title:'사고 순간'},{title:'효과 비교'}],
  source:['Source/SafeFactoryUE/Field/Film.inl','Content/FieldData/Shots.json','Content/FieldData/Cues/'+id+'.pose','Content/FieldData/Cues/'+id+'.pcm'],
  actions:[['B04','사고 전 안내'],['C02','조치 현장 열기']]}
})
const prefixes={p:'Web/runtime/proofs/',u:'Saved/FieldReview/Tests/KeyScreensD/',phone:'Saved/FieldReview/Tests/KeyCallC/',j:'Saved/FieldReview/Tests/JoineryFinal/',ride:'Review/Drive/',
    before:'Saved/FieldReview/Tests/ShiftBaseline24/',now:'Saved/FieldReview/Tests/KeyImpact24/'}
function resolveImage(name){
 const [group,id]=name.split(':')
 if(group==='still')return rel('Web/media/stills/'+id+'-1.webp')
 if(group==='web')return path.join(wx,id+'.webp')
 if(group==='poster')return path.join(poster,id+'.webp')
 if(!prefixes[group])throw Error(name)
 return rel(prefixes[group]+id+(group==='p'?'.jpg':'.png'))
}
function validate(){
 const all=[...catalog.screens,...actual,...catalog.styles]
 const ids=new Set(all.map(o=>o.id))
 assert.equal(ids.size,all.length)
 for(const page of all){
   assert(page.name&&page.design&&page.source.length)
   for(const p of page.source)assert(fs.existsSync(rel(p)),p)
   for(const [target] of page.actions||[])assert(ids.has(target.split(':')[0]),target)
 }
 for(const route of catalog.paths)for(const id of route.ids)assert(ids.has(id),id)
 for(const c of actual)assert(c.lines.length&&c.impact<c.duration)
}
async function bundle(entry,preview=false){
 const styles=[]
 const patch=(name,s)=>{
   if(!preview)return s
   // Leave all project source files untouched. Replace only transport, seed data
   // and state reporting while compiling the isolated preview.
   if(name==='TitleScreen.vue'){
     s=s.replace("v.src='/assembly-hall.mp4'","v.src=window.preview.movie('title')")
     s=s.replace('</script>',here('title-watch.js')+'\n</script>')
   }
   if(name==='Report.vue'){
     s=s.replace('page=ref(0),scale','page=ref(window.preview.startPage),scale')
        .replace('</script>',"watch(page,i=>window.preview.inside('H0'+(i+1),i===3?(editing.value?1:0):i===2&&!data.feeling?1:0))\n</script>")
   }
   if(name==='LiveGame.vue')s=s.replace(/<script setup>[\s\S]*?<\/script>/,()=>'<script setup>\n'+here('live-adapter.js')+'\n</script>')
   return s
 }
 const result=await esbuild.build({entryPoints:[path.join(__dirname,entry)],bundle:true,write:false,
   charset:'utf8',target:'es2021',platform:'browser',format:'iife',minify:true,legalComments:'none',
   nodePaths:[path.join(web,'node_modules')],
   define:{'process.env.NODE_ENV':'"production"',__VUE_OPTIONS_API__:'false',__VUE_PROD_DEVTOOLS__:'false',__VUE_PROD_HYDRATION_MISMATCH_DETAILS__:'false'},
   plugins:[{name:'ue-picker',setup(b){
    b.onResolve({filter:/^\.\/api$/},()=>({path:path.join(__dirname,'sample-api.js')}))
    b.onResolve({filter:/\.css$/},()=>({path:'empty',namespace:'omit'}))
    b.onLoad({filter:/.*/,namespace:'omit'},()=>({contents:'',loader:'js'}))
    b.onLoad({filter:/\.vue$/},({path:filename})=>{
      const source=patch(path.basename(filename),read(filename))
      const {descriptor,errors}=parse(source,{filename})
      if(errors.length)throw errors[0]
      const script=compileScript(descriptor,{id:'picker-'+path.basename(filename),inlineTemplate:true})
      styles.push(...descriptor.styles.map(s=>s.content))
      return {contents:script.content,loader:'js',resolveDir:path.dirname(filename)}
    })
   }}]
 })
 return {js:result.outputFiles[0].text,css:styles.join('\n')}
}
function fontCSS(){
 const folder=path.join(web,'node_modules/@fontsource-variable/noto-serif-kr')
 return read(path.join(folder,'index.css')).replace(/url\(([^)]+)\)/g,(_,f)=>'url('+asset(path.resolve(folder,f),'font/woff2')+')')
}
async function previewBundle(){
 const game=await bundle('preview.js',true)
 const css=['typography','base','titleScreen','live','report'].map(f=>src(f+'.css')).join('\n')
     .replace(/@import[^;]+;/g,'').replace('/assembly-hall.jpg',asset(path.join(web,'public/assembly-hall.jpg'),'image/jpeg'))
 const extra='body{margin:0;background:#14241f}html{scrollbar-width:thin} .ue-canvas{background-size:cover} @media print{body{background:white}}'
 return {css:css+'\n'+game.css+'\n'+extra, js:game.js, font:fontCSS()}
}
const rawImages = [...new Set(catalog.screens.flatMap(i=>i.shots.map(v=>v.key)).filter(k=>k&&!k.startsWith('case')))]
async function webShots(){
 fs.mkdirSync(wx,{recursive:true})
 const pack=await previewBundle()
 const assets=Object.fromEntries(actual.map(x=>[x.id,asset(resolveImage('still:'+x.id))]))
 const back=asset(resolveImage('u:Press'),'image/png')
 const browser=await chromium.launch({headless:true,channel:'chrome',args:['--disable-background-networking','--disable-extensions','--renderer-process-limit=1']})
 try{
  const page=await browser.newPage({viewport:{width:1280,height:720},locale:'ko-KR',reducedMotion:'reduce'})
  const issues=[]
  page.on('pageerror',err=>{console.error(err.message);issues.push(err.message)})
  for(const s of catalog.screens.filter(s=>s.kind==='web')){
    console.log('Capture',s.id)
    await page.goto('about:blank')
    await page.setContent('<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><div id="app"></div></html>')
    await page.addStyleTag({content:pack.css+pack.font})
    await page.evaluate(({id,sample,assets,back})=>{
      const noop=()=>{}
      window.preview={id,index:0,back,shot:true,still:k=>assets[k],sample,prefs:{},go:noop,notify:noop,inside:noop,close:noop}
    },{id:s.id,sample:example,assets,back})
    await page.addScriptTag({content:pack.js})
    await page.waitForSelector('body[data-ready="yes"]',{state:'attached',timeout:8500})
    await page.evaluate(()=>document.fonts.ready)
    await page.waitForTimeout(350)
    assert.deepEqual(issues,[],s.id+': '+issues.join(','))
    await sharp(await page.screenshot()).webp({quality:91,smartSubsample:true}).toFile(path.join(wx,s.id+'.webp'))
  }
 }finally{await browser.close()}
}

const cache=path.join(tmp,'images')
const dedup=arr=>[...new Set(arr)]
const file=(key,thumb=false)=>path.join(cache,(thumb?'card_':'full_')+key.replaceAll(':','_')+'.webp')
function indexImages(){
 const refs=dedup(catalog.screens.map(i=>i.other).filter(Boolean))
 const cards=Object.fromEntries(catalog.screens.map(i=>[i.id,i.kind==='web'?'web:'+i.id:i.id==='B02'?'poster:impact':i.id==='B01'?'poster:entry':i.id==='B03'?'now:S01Peak':i.id==='B04'?'now:S01Brief':i.id==='C02'?'now:S01Duty':i.shots[0].key]))
 for(const reel of actual)cards[reel.id]='poster:'+reel.id
 return {refs,cards,high:dedup([...rawImages,'u:Press',...actual.flatMap(({id})=>['before:'+id+'Peak','now:'+id+'Peak','now:'+id+'Brief','now:'+id+'Duty','still:'+id])])}
}
async function makeImages(){
 fs.mkdirSync(cache,{recursive:true})
 fs.mkdirSync(poster,{recursive:true})
 const batches={"ShiftClipA":[1],"ShiftClipB":[2,3,4,5],"ShiftClipC":[7,8,9,10,11],"ShiftClipD":[12,13,14,15,16],"ShiftClipE":[18,19,20,22,23],"ShiftClipY":[6,17,21,24]}
 for(const [batch,ids] of Object.entries(batches)){
  const dir=rel('Saved/FieldReview/'+batch+'/Saved/FieldReview/Tests/'+batch)
  async function frame(id,name,n){
    const p=path.join(dir,id+'_'+String(n).padStart(4,'0')+'.png')
    const out=resolveImage('poster:'+name)
    if(!fs.existsSync(p)&&fs.existsSync(out))return
    await sharp(p).resize(720).webp({quality:91,smartSubsample:true}).toFile(out)
  }
  for(const n of ids){
   const id=code(n)
   await frame(id,id,177)
   if(n===1){
     await frame(id,'impact',1+Math.round(actual[0].impact*24))
     await frame(id,'entry',84)
   }
  }
 }
 const {cards,high}=indexImages()
 const errors=dedup([...high,...Object.values(cards)]).filter(k=>!fs.existsSync(resolveImage(k)))
 if(errors.length)throw Error('Missing captures '+errors.join(', '))
 for(const [thumb,images] of [[true,dedup(Object.values(cards))],[false,high]]){
  for(const key of images){
   const input=resolveImage(key),out=file(key,thumb)
   if(fs.existsSync(out)&&fs.statSync(out).mtimeMs>=fs.statSync(input).mtimeMs)continue
   if(!thumb&&key.startsWith('still:'))fs.copyFileSync(input,out)
   else await sharp(input).resize({width:thumb?704:1440,withoutEnlargement:true}).webp({quality:thumb?87:91,smartSubsample:true}).toFile(out)
  }
 }
}

function reference(){
 const html=read(original)
 function data(id){
  const start='id="'+id+'">'
  const at=html.indexOf(start)+start.length
  assert(at>start.length)
  return JSON.parse(html.substring(at,html.indexOf('</script>',at)))
 }
 const {thumbs}=data('pictures'),names=data('catalog-data').items
 const {refs}=indexImages()
 const comparison=Object.fromEntries(refs.map(id=>{
   assert(thumbs[id],id)
   return [id,{name:names.find(x=>x.id===id).name,img:thumbs[id]}]
 }))
 const fonts=html.match(/@font-face\{\s*font-family:FS;[^}]*\}/g)
 assert.equal(fonts?.length,2)
 const license=html.slice(html.lastIndexOf('<!--')+4,html.lastIndexOf('-->'))
 return {fonts:fonts.join('\n'),comparison,license}
}
const encoded=p=>fs.readFileSync(p).toString('base64')
async function emit(){
 const ref=reference(), runtime=await previewBundle(),app=await bundle('main.js')
 const {cards,high}=indexImages()
 const meta={...catalog,cases:actual,version:'2026. 12. 18.',mark:asset(path.join(web,'public/mark.svg'),'image/svg+xml')}
 const out=process.argv.includes('--preview')?path.join(tmp,'review-preview.html'):rel('SafeFactoryUE_UIUX_Picker.html')
 const temp=path.join(tmp,'assembly-'+process.pid+'.html')
 fs.writeFileSync(temp,'<!doctype html>\n<html lang="ko"><head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n<meta name="theme-color" content="#163e36">\n')
 const add=str=>fs.appendFileSync(temp,str)
 add('<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data: blob:; style-src \'unsafe-inline\'; font-src data: blob:; script-src \'unsafe-inline\'; frame-src \'self\' about: blob:; media-src data: blob:; connect-src \'none\'; object-src \'none\'; base-uri \'none\'; form-action \'none\'">\n')
 add('<title>SafeFactoryUE · UI/UX 화면 모음</title>\n<link rel="icon" href="'+meta.mark+'">\n')
 add('<style>'+ref.fonts+'\n'+here('picker.css')+'\n'+app.css+'</style>\n</head><body>\n<div id="app"><div class="loading">SafeFactoryUE 화면을 불러오는 중입니다.</div></div>\n')
 const json=(id,obj)=>add('<script type="application/json" id="'+id+'">'+safe(obj)+'</script>\n')
 json('project',meta)
 json('compared',ref.comparison)
 json('examples',example)
 json('preview',runtime)
 json('thumbnails',Object.fromEntries(Object.entries(cards).map(([id,k])=>[id,asset(file(k,true))])))
 const raw=(id,src)=>add('<script type="application/octet-stream" id="'+id+'">'+encoded(src)+'</script>\n')
 for(const k of high)raw('image-'+k,file(k))
 for(const name of ['performance','balanced','clear'])raw('image-quality:'+name,rel('Review/Clarity/S20-'+name+'.png'))
 raw('movie-title',path.join(web,'public/assembly-hall.mp4'))
 for(const r of actual)raw('movie-'+r.id,path.join(tmp,'movies',r.id+'.mp4'))
 // A fast first click must always find the complete clip, even on a slow drive.
 assert(!/<\/script/i.test(app.js))
 add('<script>'+app.js+'</script>\n')
 const notices=[ref.license,read(path.join(web,'node_modules/vue/LICENSE')),read(path.join(web,'node_modules/@fontsource-variable/noto-serif-kr/LICENSE'))].join('\n')
 add('\n<!--\n'+notices.replaceAll('--','—')+'\n--></body></html>')
 fs.renameSync(temp,out)
 console.log('Built '+out+' · '+(fs.statSync(out).size/1048576).toFixed(1)+' MiB · '+catalog.screens.length+' screens · '+actual.length+' films · '+high.length+' stills')
}
async function main(){
 validate()
 if(process.argv.includes('--check')){reference();return}
 if(process.argv.includes('--web'))await webShots()
 if(process.argv.includes('--assets'))await makeImages()
 if(!process.argv.includes('--only'))await emit()
}
main().catch(e=>{console.error(e);process.exitCode=1})
