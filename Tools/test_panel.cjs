// Exercise the offline viewer against the captured image manifest.
const path=require('node:path'),fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const root=path.join(__dirname,'..','Review')
const html=fs.readFileSync(path.join(root,'panel.html'),'utf8')
const data=JSON.parse(fs.readFileSync(path.join(root,'panel-check.json'),'utf8'))
const nodes={}
class Node {
 constructor(){this.children=[];this.style={setProperty:(k,v)=>this[k]=v}}
 append(item){this.children.push(item)}
 setAttribute(k,v){this[k]=v}
}
for(const [,id] of html.matchAll(/\bid="([^"]+)"/g))nodes[id]=new Node()
const controls=[100,50,0].map(pct=>Object.assign(new Node(),{dataset:{pct}}))
const document={getElementById:id=>nodes[id],querySelectorAll:()=>controls,createElement:()=>new Node()}
const names=vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+'\n[...states,...row].map(v=>v[0])',{document},{timeout:2000})
const list=[...nodes.steps.children,...nodes.row.children]
assert.equal(list.length,13)
for(const [i,b] of list.entries()){
 b.onclick()
 const state=data.control[names[i]]||data.workshop[names[i]]
 assert.equal(nodes.pre.src,state.before);assert.equal(nodes.post.src,state.after)
 for(const ctrl of controls){
  ctrl.onclick()
  assert.equal(nodes.canvas['--pct'],ctrl.dataset.pct+'%')
  assert.equal(nodes.full.href,ctrl.dataset.pct===100?state.before:state.after)
  assert.ok(fs.existsSync(path.join(root,nodes.full.href)))
 }
 nodes.scrub.oninput({target:{value:23}})
 assert.equal(nodes.canvas['--pct'],'23%')
 assert.equal(list.filter(v=>v['aria-pressed']==='true').length,1)
}
console.log('Panel viewer OK',names.length,'states, full-size links and overlap slider checked')

