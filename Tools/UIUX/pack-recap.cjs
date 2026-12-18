// Repack each case's existing game still for the split view and the six-site results sheet.
// The packaged runtime reads only the requested frame, with no WebP dependency.
const fs=require('node:fs'), path=require('node:path'), zlib=require('node:zlib')
const sharp=require('sharp')
const project=path.resolve(__dirname,'../..')
const target=path.join(project,'Content/FieldData/Debrief.sfrecap')
async function pack(){
 const book=JSON.parse(fs.readFileSync(path.join(project,'Content/FieldData/Training.json'),'utf8'))
 const count=book.cases.length, index=Buffer.alloc(8+count*16), parts=[index]
 if(count!==24)throw Error('Unexpected case count')
 index.write('SFR2',0)
 index.writeUInt32LE(count,4)
 let at=index.length
 // Plane 0 is greyscale, plane 1 is a small RGB contact print.
 for(const summary of [false,true])for(let i=0;i<count;i++){
   const id='S'+String(i+1).padStart(2,'0')
   const image=sharp(path.join(project,'Web/media/stills',id+(summary?'-1.webp':'-3.webp')))
   const {width,height}=await image.metadata()
   if(!summary&&(width!==1024||height!==576))throw Error('Unexpected frame size for '+id)
   const frame=summary?await image.removeAlpha().resize(416,208).toColourspace('srgb').raw().toBuffer()
                      :await image.removeAlpha().greyscale().raw().toBuffer()
   if(frame.length!==(summary?416*208*3:width*height))throw Error('Incorrect plane for '+id)
   const slot=summary?i+count:i
   const data=zlib.deflateSync(frame)
   if(!zlib.inflateSync(data).equals(frame))throw Error(id)
   index.writeUInt32LE(at,8+8*slot)
   index.writeUInt32LE(data.length,12+8*slot)
   parts.push(data);at+=data.length
 }
 const content=Buffer.concat(parts)
 if(process.argv.includes('--verify')){
   if(!fs.readFileSync(target).equals(content))throw Error('Rebuild Debrief.sfrecap')
 }else{
   const pending=target+'.'+process.pid+'.tmp'
   fs.writeFileSync(pending,content,{flag:'wx'})
   fs.renameSync(pending,target)
 }
 console.log('SFR2',count,'pairs,',at,'bytes')
}
pack().catch(e=>{console.error(e.message);process.exitCode=1})
