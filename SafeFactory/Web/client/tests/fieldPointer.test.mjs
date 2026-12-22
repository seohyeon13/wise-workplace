import test from 'node:test'
import assert from 'node:assert/strict'
import {pointerMode,movePanelPointer} from '../src/fieldPointer.js'

test('captured game input survives dialogue, reason, exercise and continue',()=>{
  const modes=[0,7,9,25,0,10,0,11,9,10,0].map(page=>
    pointerMode({page,pointer:page!==0},true,false))
  assert.deepEqual(modes,['look','panel','panel','panel','look','look',
    'look','panel','panel','look','look'])
  assert.equal(pointerMode({page:18,pointer:true},true,false),'look')
  for(const page of [19,27])assert.equal(pointerMode({page,pointer:true},true,false),'panel')
})

test('the menu, text entry and final web report release a locked pointer',()=>{
  assert.equal(pointerMode({page:0},true,true),'browser')
  assert.equal(pointerMode({page:22,pod:true},true,false),'browser')
  assert.equal(pointerMode({page:13,finish:true},true,false),'browser')
  assert.equal(pointerMode({page:1},true,{}),'browser')
})

test('an uncaptured user can still click options and drag in an exercise',()=>{
  for(const page of [7,9,10,11,19,25,27]){
    assert.equal(pointerMode({page,pointer:true},false,false),'browser')
  }
  assert.equal(pointerMode({page:0,pointer:false},false,false),'look')
})

test('panel cursor starts on deliberate motion and follows the streamed position',()=>{
  const video={clientWidth:1280,clientHeight:720,videoWidth:1920,videoHeight:1080}
  const control={x:900,y:200}
  assert.equal(movePanelPointer(control,video,0,0,true),null)
  for(const [dx,dy,first,x,y] of [[30,-10,true,670,350],[-80,40,false,590,390]]){
    const point=movePanelPointer(control,video,dx,dy,first)
    control.x+=dx
    control.y+=dy
    assert.deepEqual(point,{x,y})
    assert.deepEqual(point,control)
  }
})

test('a drag stays inside the image on wide and tall displays',()=>{
  const video={videoWidth:1280,videoHeight:720}
  for(const [w,h,x,y] of [[1600,720,1439,1],[1280,900,1279,91]]){
    const control={x:640,y:360}
    const point=movePanelPointer(control,{...video,clientWidth:w,clientHeight:h},5000,-5000,true)
    assert.deepEqual(point,{x,y})
    assert.deepEqual(point,{x:control.x+5000,y:control.y-5000})
  }
})
