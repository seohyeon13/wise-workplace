// Refresh the two offline UI scripts without re-encoding screenshots or videos.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const root=path.resolve(__dirname,'../..')
const target=path.join(root,'SafeFactoryUE_UIUX_Candidates.html')
const original=fs.readFileSync(target)
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8').trim().replace(/\r\n/g,'\n')
const start='<!-- SCREEN-PALETTE -->',end='<!-- /SCREEN-PALETTE -->'
const ui=start+'\n<style>\n'+read('palette.css')+'\n</style>\n<script>\n'+read('palette.js')+'\n</script>\n'+end
const offset=original.indexOf('<!-- MANUAL-GALLERY -->')
const manual=original.indexOf('/** Self-contained practice area',offset)
const close=original.indexOf('</script>',manual)
assert(offset>0 && manual>offset && close>manual && close<original.indexOf('<!-- /MANUAL-GALLERY -->'))
const anchor=original.lastIndexOf('</body>')
const from=original.lastIndexOf(start)
const to=original.lastIndexOf(end)
assert(anchor>close && ((from<0&&to<0)||(from>close&&to>from&&to<anchor)))
const result=Buffer.concat([
  original.subarray(0,manual),Buffer.from(read('../Manual/catalogue.js')+'\n'),
  original.subarray(close,from<0?anchor:from),Buffer.from(ui),
  original.subarray(to<0?anchor:to+end.length)
])
if(process.argv.includes('--verify')){
  assert(result.equals(original),'Run node Tools/UIUX/pack-palette.cjs to refresh the offline catalogue')
}else if(!result.equals(original)){
  const staged=target+'.palette-writing'
  fs.writeFileSync(staged,result,{flag:'wx'})
  fs.renameSync(staged,target)
}
console.log('Offline UI palette and manual controls ready',result.length)
