// A UE panel can accept clicks without releasing the browser's mouse lock.
// Only HTML controls need the physical pointer while a session is captured.
export function pointerMode(view,locked,overlay){
  if(overlay||view.pod||view.finish)return 'browser'
  if(!view.pointer)return 'look'
  if(!locked)return 'browser'
  // Game, continue, film and briefing use their existing keyboard prompts.
  return [0,10,18,19].includes(view.page)?'look':'panel'
}

// The locked Pixel Streaming controller adds movementX/Y and then sends
// absolute coordinates for buttons and drags. Keep its position on the video
// instead of letting it wrap across a letterbox or into the opposite edge.
export function movePanelPointer(controller,video,dx,dy,start){
  if(!controller||!Number.isFinite(controller.x)||!Number.isFinite(controller.y)||
     !video?.videoWidth||!video.videoHeight||!(dx||dy))return null
  const {clientWidth:w,clientHeight:h}=video
  if(!w||!h)return null
  const scale=Math.min(w/video.videoWidth,h/video.videoHeight)
  const left=(w-video.videoWidth*scale)/2,top=(h-video.videoHeight*scale)/2
  const x=Math.max(left+1,Math.min(w-left-1,(start?w/2:controller.x)+dx))
  const y=Math.max(top+1,Math.min(h-top-1,(start?h/2:controller.y)+dy))
  controller.x=x-dx
  controller.y=y-dy
  return {x,y}
}
