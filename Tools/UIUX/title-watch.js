// Runs in the preview bundle only.
const demo=window.preview
watch([page,panel],()=>{
 if(panel.value==='quality'){
   demo.inside('A10',demo.qualityModes.indexOf(props.quality))
   return
 }
 const id=panel.value==='practice'?'A06':panel.value==='admin'?'A07':panel.value==='start'?'A02':page.value==='settings'?'A05':page.value==='history'?'A04':'A01'
 demo.inside(id,0)
})
