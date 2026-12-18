// Exercise the offline HTML controls without requiring a browser session.
const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path')
const root=path.join(__dirname,'..','Review')
function exists(p){assert.equal(typeof p,'string');assert.ok(fs.statSync(path.join(root,p)).size>0,p)}
class El{
  constructor(){this.children=[];this.style={setProperty:(k,v)=>this[k]=v};this.classList={toggle:(k,on)=>this[k]=on};this.value=50}
  setAttribute(k,v){this[k]=v}
  append(...children){this.children.push(...children)}
  replaceChildren(...children){this.children=[...children]}
  addEventListener(k,f){this['on'+k]=f}
  click(){this.onclick()}
}
function open(p){
  const src=fs.readFileSync(path.join(root,p),'utf8'),map={}
  for(const [,s] of src.matchAll(/\bid="([^"]+)"/g))map[s]=new El()
  for(const [,s] of src.matchAll(/\b(?:href|src)="([^"]+)"/g)){if(!s.startsWith('#'))exists(s)}
  assert.doesNotMatch(src,/https?:\/\//)
  const document=new El()
  Object.assign(document,{getElementById:k=>{assert.ok(map[k],k);return map[k]},createElement:()=>new El(),createTextNode:k=>k})
  const context={document,Image:class {},setInterval(f){context.run=f;return 1},clearInterval(){context.run=null}}
  const code=Array.from(src.matchAll(/<script>([\s\S]*?)<\/script>/g),x=>x[1]).join(';\n')
  vm.runInNewContext(code,context,{timeout:5000})
  return [context,map]
}
{
 const [c,e]=open('shift.html')
 assert.ok(e.chapter.children.length>=14)
 let total=0
 for(let i=0;i<e.chapter.children.length;i++){
  e.chapter.children[i].click()
  const count=e.rows.children.length
  assert.ok(count>=3)
  assert.equal(e.chapter.children[i].current,true)
  for(let j=0;j<count;j++){
    e.rows.children[j].click()
    const p=e.after.src
    exists(e.before.src);exists(p)
    assert.equal(e.updated.href,p)
    assert.equal(e.original.href,e.before.src)
    assert.notEqual(p,e.before.src)
    assert.doesNotMatch(e.pose.textContent,/NaN|undefined|Infinity/)
    e.prev.click();e.next.click()
    assert.equal(e.after.src,p)
    e.both.click();assert.equal(e.frame['--cut'],'50%')
    e.newOnly.click();assert.equal(e.old.hidden,true)
    e.oldOnly.click();assert.equal(e.new.hidden,true)
    e.curtain.oninput({target:{value:73}});assert.equal(e.frame['--cut'],'73%')
    total++
  }
  e.play.click();c.run();assert.equal(e.rows.children[0].current,true)
  e.play.click();assert.equal(c.run,null)
  c.document.onkeydown({target:{tagName:'a'},key:'ArrowLeft'})
  assert.equal(e.rows.children[count-1].current,true)
 }
 console.log('Shift',e.chapter.children.length,'chapters and',total,'scene links OK')
}
{
 const [c,e]=open('stock.html')
 assert.equal(e.cells.children.length,4)
 for(const b of e.cells.children){b.click();exists(e.raw.src);exists(e.formed.src)}
 for(const b of e.modes.children){b.click();exists(e.before.src);exists(e.after.src)}
 e.flat.click();assert.equal(e.span.textContent,'240 × 2 mm')
 for(let i=0;i<91;i++){e.fold.value=i;e.fold.oninput();assert.doesNotMatch(e.wings.d+e.arc.d,/NaN|undefined|Infinity/)}
 e.folded.click();assert.equal(e.span.textContent,'160 × 44 mm')
 console.log('Stock',e.modes.children.length,'stages and 91 angles OK')
}
