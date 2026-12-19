/** Refresh only the marked additions to the existing offline HTML. */
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict')
const sharp=require('sharp')
sharp.concurrency(1);sharp.cache(false)
const root=path.resolve(__dirname,'../..')
const read=p=>fs.readFileSync(p,'utf8').replace(/^\ufeff/,'')
const target=path.join(root,'SafeFactoryUE_UIUX_Candidates.html')
const field=path.join(root,'Content/FieldData')
const work=path.join(root,'Saved/Manual')
fs.mkdirSync(work,{recursive:true})
const pad=n=>String(n).padStart(2,'0')
const asset=(mime,buf)=>'data:'+mime+';base64,'+buf.toString('base64')
const {games,operations}=JSON.parse(read(path.join(field,'Manual.json')))
const book=JSON.parse(read(path.join(root,'Web/academy/data/book.json')))
const items=Object.values(operations).sort((a,b)=>a.number-b.number||a.token-b.token).map(op=>({
 ...op,where:op.where||op.label,code:'S'+pad(op.number)+'-'+pad(op.token),name:book.cases.find(x=>x.number===op.number).name
}))
const source=fs.readFileSync(target)
const backup=path.join(work,'prior-candidates.html')
const mark='<!-- MANUAL-GALLERY -->',end='<!-- /MANUAL-GALLERY -->'
const cut=(blob,a,b)=>{const i=blob.indexOf(a),j=blob.indexOf(b,i);assert(i>=0&&j>i);return Buffer.concat([blob.subarray(0,i),blob.subarray(j+b.length)])}
async function run(){
 let buf=source,previous={}
 const reentry=buf.indexOf(mark)>=0
 const opening='<script type="application/json" id="manual-payload">'
 if(reentry){
    const i=buf.indexOf(opening)+opening.length,j=buf.indexOf('</script>',i)
    assert(i>=opening.length&&j>i)
    previous=JSON.parse(buf.subarray(i,j).toString('utf8')).clips
    buf=cut(buf,mark,end)
 }else if(!fs.existsSync(backup))fs.writeFileSync(backup,source)
 const sheets={},thumbs={},clips={}
 for(const [id,game] of Object.entries(games)){
    const png=fs.readFileSync(path.join(field,'Manual',id+'.png'))
    const image=sharp(png)
    const meta=await image.metadata()
    assert(meta.width===960&&Math.abs(meta.height-game.height*1.5)<=.5,id)
    sheets[id]=asset('image/png',png)
    const thumb=await image.extract({left:0,top:game.steps.length*576,width:960,height:576}).resize(190,114).webp({quality:80}).toBuffer()
    thumbs[id]=asset('image/webp',thumb)
 }
 for(const a of items){
   const filename=path.join(work,'Clips',a.code+'.mp4')
   if(fs.existsSync(filename)){
     const raw=fs.readFileSync(filename)
     assert(raw.length>4000&&raw.subarray(4,8).toString()==='ftyp')
     clips[a.code]=asset('video/mp4',raw)
   }else if(previous[a.code])clips[a.code]=previous[a.code]
 }
 if(!process.argv.includes('--preview'))assert.equal(Object.keys(clips).length,items.length,'Missing native captures')
 const inject=(before,content)=>{
   const at=buf.indexOf(before)
   assert(at>0,before)
   buf=Buffer.concat([buf.subarray(0,at),Buffer.from(content),buf.subarray(at)])
 }
 if(!reentry){
   inject('<a id="all-link"', '<a href="#MINI" id="manual-link">직접 조작 미니게임<span>'+Object.keys(games).length+'종</span></a>\n')
   inject('clear();rail()',`window.ManualGallery.close()
if(/^MINI(?:-S\\d\\d-\\d\\d)?$/.test(h)){view='MINI';clear();rail();window.ManualGallery.show(main,h);return}
`)
 }
 assert(buf.includes('window.ManualGallery.show(main,h)'))
 const content=[mark,'<style>',read(path.join(__dirname,'catalogue.css')),'</style>',opening,
 JSON.stringify({games,items,sheets,thumbs,clips}).replaceAll('<','\\u003c'),'</script><script>',
 read(path.join(__dirname,'catalogue.js')),'</script>',end].join('\n')
 inject('<nav aria-label="후보 목록">',content)
 const staging=target+'.writing'
 fs.writeFileSync(staging,buf)
 fs.renameSync(staging,target)
 console.log('Catalogue',items.length,'actions,',Object.keys(games).length,'games,',Object.keys(clips).length,'clips,',buf.length,'bytes')
}
run().catch(error=>{console.error(error);process.exitCode=1})
