import test from 'node:test'
import assert from 'node:assert/strict'
import {fitStream,streamSize} from '../src/viewport.js'

test('render at the screen aspect within the selected stream preset', () => {
  for (const w of [960,1024,1088,1152,1280,1600]) {
    assert.deepEqual(streamSize(w,1920,1080),{width:w,height:w*9/16})
    assert.deepEqual(streamSize(w,2560,1600),{width:w,height:w*5/8})
    for (const [x,y] of [[2559,1599],[1645,934],[1280,1024],[3440,1440],[390,844]]) {
      const {width,height}=streamSize(w,x,y)
      assert.equal(width%2+height%2,0)
      assert.ok(width<=w && height<=w*5/8)
      assert.ok(Math.abs(width*y-height*x)<=x+y)
    }
  }
  assert.equal(streamSize(1280,0,0),null)
})

test('resize waits for a stable viewport and retains the original resolution across toggles', () => {
  const fit=fitStream(), commands=[]
  const v={videoWidth:1280,videoHeight:720}, s={clientWidth:2560,clientHeight:1600}
  const ps={emitCommand(c){commands.push([c['Resolution.Width'],c['Resolution.Height']]);return true}}
  fit(v,s,ps,0)
  fit(v,s,ps,155)
  v.videoHeight=800
  fit(v,s,ps,2000)
  s.clientWidth=1750
  fit(v,s,ps,2200)
  s.clientWidth=1600
  fit(v,s,ps,2300)
  fit(v,s,ps,2500)
  v.videoWidth=800
  s.clientWidth=1920
  s.clientHeight=1080
  fit(v,s,ps,2750)
  fit(v,s,ps,3050)
  assert.deepEqual(commands,[[1280,800],[800,800],[1280,720]])
})

test('wait for the video and data channel, then limit retries on a stalled decoder', () => {
  const fit=fitStream(), s={clientWidth:1280,clientHeight:800}
  const v={videoWidth:1280,videoHeight:720}
  let calls=0, open=false
  const ps={emitCommand(){calls++;return open}}
  fit(null,s,ps,0)
  assert.equal(calls,0)
  fit(v,s,ps,5)
  open=true
  for(let time=155;time<=15000;time+=155)fit(v,s,ps,time)
  assert.equal(calls,4)
})
