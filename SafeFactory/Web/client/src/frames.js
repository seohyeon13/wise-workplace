// Count presented video frames on the browser side. A busy main thread can
// miss callbacks, so the number of callbacks itself is not a frame count.
export function measureFrames(video,show){
  let callback,active=true,count=null,previous=null,at=performance.now()
  const frames=typeof video.requestVideoFrameCallback==='function'
  function next(_,meta){
    if(!active)return
    count=meta.presentedFrames
    if(previous===null){
      previous=count
      at=performance.now()
    }
    callback=video.requestVideoFrameCallback(next)
  }
  function fallback(){
    const q=video.getVideoPlaybackQuality?.()
    return q?q.totalVideoFrames-q.droppedVideoFrames:null
  }
  if(frames)callback=video.requestVideoFrameCallback(next)
  else previous=fallback()
  const timer=setInterval(()=>{
    const now=performance.now()
    if(!frames)count=fallback()
    if(previous===null||now-at<500)return
    if(count>=previous)show(Math.round((count-previous)*1000/(now-at)))
    previous=count
    at=now
  },1000)
  return ()=>{
    active=false
    clearInterval(timer)
    if(frames)video.cancelVideoFrameCallback(callback)
  }
}
