// The preset limits the size sent by the encoder, not the aspect ratio of
// the player's screen. Use even dimensions for the 4:2:0 video planes.
export function streamSize(presetWidth, width, height) {
  if (!(presetWidth > 0 && width > 0 && height > 0)) return null
  const even = n => Math.max(2, 2 * Math.round(n / 2))
  const scale = Math.min(presetWidth / width, presetWidth * 5 / (8 * height))
  return {width:even(width * scale), height:even(height * scale)}
}

// Use the initial quality preset even when toggling fullscreen several times.
// A resize is complete only when the decoder actually presents the new size.
export function fitStream() {
  let presetWidth, pending = '', since = 0, retry = 0
  return (video, surface, player, now) => {
    if (!video?.videoWidth || !video.videoHeight || !surface || !player) return
    presetWidth ||= video.videoWidth
    const size = streamSize(presetWidth, surface.clientWidth, surface.clientHeight)
    if (!size) return
    const key = size.width + 'x' + size.height
    if (key !== pending) {
      since = pending ? now + 180 : now
      pending = key
      retry = 0
    }
    if (video.videoWidth === size.width && video.videoHeight === size.height) {
      retry = 0
      return
    }
    if (now < since || retry >= 3) return
    if (player.emitCommand({'Resolution.Width':size.width, 'Resolution.Height':size.height})) {
      retry++
      since = now + 1800
    }
  }
}
