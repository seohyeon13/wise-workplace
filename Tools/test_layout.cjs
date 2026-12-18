// Local data and interaction test. No browser, network, or dependencies.
const assert = require('node:assert/strict'), fs = require('node:fs'), path = require('node:path'), vm = require('node:vm');
const root = path.join(__dirname,'..','Review');
const doc = fs.readFileSync(path.join(root,'layout.html'),'utf8');
const elements = {};
class Control {
  constructor(){ this.children=[]; this.style={setProperty:(k,v)=>this[k]=v}; this.dataset={}; }
  append(item){this.children.push(item)}
  setAttribute(key,v){this[key]=v}
}
for (const [,id] of doc.matchAll(/\bid="([^"]+)"/g)) elements[id]=new Control();
const helpers = {
  document: {getElementById(id){assert.ok(elements[id],id);return elements[id]},querySelectorAll(){return []},createElement(){return new Control()}},
  Option: class {constructor(t,v){this.text=t;this.value=v}}
};
const script=doc.split('<script>')[1].split('</script>')[0];
const data = vm.runInNewContext(script+'\nd;',helpers,{timeout:4000});
assert.equal(Object.keys(data.paths).length,19);
assert.equal(data.views.length,elements.spots.children.length);
assert.equal(data.views.length,28);
for(const [key,entry] of Object.entries(data.paths)) {
  elements.old.onclick();
  assert.equal(elements.split.value,100);
  assert.ok(!elements.path.innerHTML);
  elements.routes.value=key;elements.routes.onchange();
  assert.equal(elements.split.value,35);
  assert.equal(elements.routeTitle.textContent,data.routeNames[key]);
  assert.equal(elements.cams.value,data.cameras[key]);
  assert.match(elements.path.innerHTML,/polyline/);
  assert.doesNotMatch(elements.path.innerHTML+elements.focus.innerHTML+elements.machines.innerHTML,/NaN|undefined|Infinity/);
  assert.equal(elements.probes.textContent,Object.values(data.paths).reduce((n,r)=>n+(r.points.length-1)*3,0)+'회');
  assert.ok(entry.min_clearance>=35 && !Number.isNaN(entry.min_clearance));
}
for (const [i,view] of data.views.entries()){
  elements.spots.children[i].onclick();
  assert.equal(elements.cams.value,view.id);
  assert.ok(fs.existsSync(path.join(root,elements.openPre.href)));
  assert.ok(fs.existsSync(path.join(root,elements.openPost.href)));
  elements.next.onclick();
  assert.equal(elements.cams.value,data.views[(i+1)%data.views.length].id);
  elements.prev.onclick();
  assert.equal(elements.cams.value,view.id);
}
elements.new.onclick();
assert.equal(elements.split.value,0);
assert.ok(!elements.post.hidden);
console.log(data.views.length,'cameras,',Object.keys(data.paths).length,'routes,',data.views.length*2,'linked captures OK');
