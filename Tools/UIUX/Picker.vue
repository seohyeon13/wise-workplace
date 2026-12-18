<script setup>
import {ref,computed,watch,onMounted,onBeforeUnmount,nextTick} from 'vue'
import Detail from './Detail.vue'
import Drawer from './Drawer.vue'
import {screens,cases,styles,paths,groups,labels,mark,sample,book,groupName,find,thumbs,chosen,selected,picks,selectBoth,matches,toast,notify,copy,version,failed,parseFile} from './model.js'
const tabs=[['screens','화면 모음'],['paths','진행 흐름'],['movies','사례별 재연'],['styles','색상·글꼴']]
const page=ref('screens'),group=ref(''),type=ref(''),scope=ref(false),list=ref(false),sort=ref('main'),plant=ref(''),route=ref(0)
const search=ref(''),rail=ref(false),detail=ref(null),overlay=ref(''),input=ref(),query=ref(),imported=ref(null)
const mainIds=['A01','B02','C01','D01','E03','A10','C03','D02','G04','A07','F07','E07','D03','C07','F02','H04']
function rank(s){const pos=mainIds.indexOf(s.id);return pos===-1?100:pos}
const films=computed(()=>page.value==='movies')
const gallery=computed(()=>films.value||page.value==='screens')
const pool=computed(()=>films.value?cases:screens)
const currentRoute=computed(()=>paths[route.value])
const title=computed(()=>films.value?plant.value?sample.catalogue.plants.find(p=>p.code===plant.value)?.title:'사례별 재연':group.value?groupName[group.value]:'전체 화면')
const counts=computed(()=>pool.value.filter(i=>chosen(i.id)).length)
const filtered=computed(()=>{
 let rows=pool.value.filter(i=>(films.value?(!plant.value||plant.value===i.plant):(!group.value||group.value===i.group)&&(!type.value||i.kind===type.value))&&(!scope.value||chosen(i.id))&&matches(search.value,i))
 if(sort.value==='abc')return rows.sort((a,b)=>a.name.localeCompare(b.name,'ko'))
 if(sort.value==='main'&&!films.value)return rows.sort((a,b)=>rank(a)-rank(b))
 return rows
})
const usedColors=ref({})
const styleOnly=ref(false)
function scrollTop(){window.scrollTo({top:0,behavior:'instant'})}
function clear(){group.value='';scope.value=false;search.value='';plant.value='';type.value='';rail.value=false;scrollTop()}
function show(next){clear();page.value=next;styleOnly.value=false}
function filter(key,value){key.value=value;rail.value=false;scrollTop()}
function chooseGroup(value){filter(group,value)}
function choosePlant(value){filter(plant,value)}
function chooseType(value){filter(type,type.value===value?'':value)}
function chooseRoute(value){filter(route,value)}
function open(id,mode='',initialIndex=0){
 const pathsMode=page.value==='paths'&&mode!=='one'
 const ids=pathsMode?currentRoute.value.ids:mode==='one'||!gallery.value?pool.value.map(x=>x.id):filtered.value.map(x=>x.id)
 detail.value={initial:id,initialIndex,group:ids.includes(id)?ids:(id[0]==='S'?cases:screens).map(x=>x.id),journey:pathsMode?currentRoute.value.name:''}
 rail.value=false
}
function basket(){overlay.value='basket';rail.value=false}
async function load(e){
 const file=e.target.files?.[0]
 e.target.value=''
 if(!file)return
 try{imported.value=await parseFile(file);overlay.value='load'}
 catch{overlay.value='error'}
}
async function fromDrawer(item){
 overlay.value=''
 if(item.kind==='style'){
  detail.value=null;show('styles')
  await nextTick()
  document.getElementById('card-'+item.id)?.scrollIntoView({block:'center'})
 }else{
  detail.value=null
  await nextTick()
  open(item.id,'one')
 }
}
function pickRoute(){
 const entries=currentRoute.value.ids.map(id=>picks[id])
 for(const p of entries)p.ui=p.ux=true
 notify('이 경로의 '+entries.length+'개 화면을 선택했습니다.')
}
function saveSwatch(item){
 const hex=usedColors.value[item.id]||item.colors[0]
 const p=picks[item.id],text='강조색 후보 '+hex.toUpperCase()
 if(p.note.includes(text)){notify('이미 메모에 저장한 색상입니다.');return}
 if(p.note.length+text.length>1499){notify('메모를 조금 줄인 뒤 다시 저장하세요.');return}
 p.note=[p.note.trim(),text].filter(Boolean).join('\n')
 p.ui=true
 notify(text+'을 선택 목록에 저장했습니다.')
}
function key(e){
 if(e.isComposing||e.defaultPrevented||e.ctrlKey||e.metaKey||e.altKey||detail.value||overlay.value)return
 if(e.key==='Escape'){
  if(rail.value)rail.value=false
  else if(document.activeElement===query.value){search.value='';query.value.blur()}
 }else if(e.key==='/'&&gallery.value&&!e.target.closest('input,textarea,select')){
  e.preventDefault();query.value.focus()
 }
}
watch(()=>!!detail.value||!!overlay.value||rail.value,on=>document.body.classList.toggle('locked',on))
// Document links use a stable card ID and optional one-based state, e.g. #A10-4.
async function followLink(){
 const target=/^#([A-IS]\d{2})(?:-([1-9]\d?))?$/.exec(location.hash)
 if(!target||overlay.value)return
 const [,id,state='1']=target
 const index=Number(state)-1
 if(!find[id]?.shots?.[index])return
 detail.value=null
 show(id[0]==='S'?'movies':'screens')
 await nextTick()
 open(id,'',index)
}
onMounted(()=>{
 window.addEventListener('keydown',key)
 window.addEventListener('hashchange',followLink)
 followLink()
})
onBeforeUnmount(()=>{
 window.removeEventListener('keydown',key)
 window.removeEventListener('hashchange',followLink)
})
</script>

<template>
 <header class="topbar">
  <button class="brand" @click="show('screens')" aria-label="SafeFactoryUE 홈"><img :src="mark" alt=""><b>SafeFactory<span>UE</span></b></button>
  <nav class="tabs" aria-label="검토 방식">
   <button v-for="[key,label] in tabs" :key="key" :aria-current="key===page?'page':null" @click="show(key)">{{label}}</button>
  </nav>
  <div class="fileBar">
   <input hidden type="file" accept=".json,application/json" ref="input" @change="load">
   <button class="bring" title="선택 JSON 불러오기" aria-label="불러오기" @click="input.click()"><Icon name="upload"/><span>불러오기</span></button>
   <button class="primary" @click="basket"><Icon name="inbox"/><span>선택 목록</span><b class="counter">{{selected.length}}</b></button>
  </div>
 </header>
 <div v-if="rail" class="railOverlay" @click="rail=false"></div>
 <aside class="rail" :class="{opened:rail}">
  <div class="railBody">
   <template v-if="page==='screens'">
    <h3>화면 분류</h3>
    <button :aria-pressed="!group" @click="chooseGroup('')"><Icon name="grid"/>전체 화면 <small>{{screens.length}}</small></button>
    <button v-for="g in groups" :key="g.id" :aria-pressed="group===g.id" @click="chooseGroup(g.id)"><Icon :name="g.icon"/>{{g.name}}<small>{{screens.filter(i=>i.group===g.id).length}}</small></button>
    <hr><h3>미리보기 방식</h3>
    <button v-for="(name,k) in labels" :key="k" :aria-pressed="type===k" @click="chooseType(k)"><i class="typeDot" :class="k"></i>{{name}}<small>{{screens.filter(i=>i.kind===k&&(!group||group===i.group)).length}}</small></button>
   </template>
   <template v-if="films">
    <h3>사업장</h3>
    <button :aria-pressed="!plant" @click="choosePlant('')"><Icon name="film"/>전체 재연 <small>{{cases.length}}</small></button>
    <button v-for="p in sample.catalogue.plants" :key="p.code" :aria-pressed="plant===p.code" @click="choosePlant(p.code)"><b class="codePlain">{{p.code}}</b>{{p.title}}<small>{{p.choices.length}}</small></button>
    <hr><h3>재연 화면</h3>
    <button @click="open('B02','one')"><Icon name="columns"/>사고 효과 비교<small>↗</small></button>
    <button @click="open('B04','one')"><Icon name="panel"/>사고 전 안내<small>↗</small></button>
   </template>
   <template v-if="page==='paths'">
    <h3>진행 경로</h3>
    <button v-for="(p,k) in paths" :key="k" :aria-pressed="k===route" @click="chooseRoute(k)"><b class="codePlain">0{{k+1}}</b>{{p.name}}<small>{{p.ids.length}}</small></button>
   </template>
   <template v-if="page==='styles'">
    <h3>화면 스타일</h3>
    <button v-for="s in styles" :key="s.id" @click="styleOnly=false;rail=false;nextTick(()=>document.getElementById('card-'+s.id)?.scrollIntoView({block:'start'}))"><b class="codePlain">{{s.id}}</b>{{s.name}}</button>
   </template>
  </div>
  <footer class="railFooter">
   <button @click="overlay='help';rail=false"><Icon name="help"/>사용 방법</button>
   <hr>
   <div><Icon name="folder"/>SafeFactoryUE</div><div><Icon name="corner"/><b>UI/UX 화면 모음</b></div>
  </footer>
 </aside>
 <main>
  <div class="mobileTools"><button @click="rail=true"><Icon name="menu"/>{{page==='paths'?currentRoute.name:page==='styles'?'스타일 목록':title}}<Icon name="down"/></button><button class="ic" aria-label="사용 방법" @click="overlay='help'"><Icon name="help"/></button></div>
  <div v-if="failed" role="alert" class="alert">자동 저장을 사용할 수 없습니다. 선택 목록에서 JSON 파일로 저장해 주세요.</div>
  <template v-if="gallery">
   <div class="heading">
    <div>
     <h1>{{title}} <b class="count">{{filtered.length}}</b></h1>
     <p>{{films?'24개 현장의 실제 재연 영상에서 사고 순간과 강조 효과를 비교하세요.':'화면을 열어 체험하고, 검토할 디자인과 동작을 따로 선택하세요.'}}</p>
    </div>
    <label class="search"><Icon name="search"/><input ref="query" aria-label="화면 검색" v-model="search" :placeholder="films?'사례 번호, 작업, 사고 유형 검색':'화면, 조작, 파일 검색'"><button v-if="search" aria-label="검색어 지우기" @click="search='';query.focus()"><Icon name="x"/></button><kbd v-else>/</kbd></label>
   </div>
   <div class="toolbar">
    <button class="pill" :aria-pressed="!scope" @click="scope=false">전체</button>
    <button class="pill" :aria-pressed="scope" @click="scope=true"><Icon name="check"/>선택한 화면 <span>{{counts}}</span></button>
    <button class="pill filterTag" v-if="type" @click="chooseType(type)">{{labels[type]}}<Icon name="x"/></button>
    <span class="sep"></span>
    <label class="sort"><Icon name="sort"/><select v-model="sort" aria-label="정렬"><option value="main">{{films?'사례 번호순':'주요 화면 먼저'}}</option><option v-if="!films" value="id">화면 번호순</option><option value="abc">이름순</option></select><Icon name="down"/></label>
    <div class="viewSwitch"><button :aria-pressed="!list" aria-label="카드 보기" @click="list=false"><Icon name="grid"/></button><button :aria-pressed="list" aria-label="목록 보기" @click="list=true"><Icon name="list"/></button></div>
   </div>
   <div v-if="filtered.length" class="gallery" :class="{asList:list}">
    <article class="card" v-for="s of filtered" :key="s.id" :data-id="s.id" :class="{picked:chosen(s.id)}">
     <button class="openCard" @click="open(s.id)" :aria-label="s.id+' '+s.name+' 열기'">
      <div class="picture">
       <img :src="thumbs[s.id]" :loading="filtered.indexOf(s)<6?'eager':'lazy'" alt="">
       <span v-if="films" class="duration"><Icon name="play"/>0:13</span>
       <span v-if="picks[s.id].note" class="noted"><Icon name="note"/></span>
       <span class="hovered"><Icon :name="s.kind==='film'?'play':s.kind==='web'?'pointer':'expand'"/>{{labels[s.kind]}}</span>
      </div>
      <div class="cardContent">
       <div class="cardName"><span class="badge">{{s.id}}</span><h2>{{s.name}}</h2><Icon name="arrow"/></div>
       <p>{{s.short}}</p>
       <span v-if="list" class="smallLabel"><i class="typeDot" :class="s.kind"></i>{{groupName[s.group]}} · {{labels[s.kind]}}</span>
      </div>
     </button>
     <div class="picks"><label><input type="checkbox" v-model="picks[s.id].ui">UI 디자인</label>
      <label><input type="checkbox" v-model="picks[s.id].ux">UX 동작</label>
      <button class="both" @click="selectBoth(s.id)"><template v-if="picks[s.id].ui&&picks[s.id].ux"><Icon name="minus"/>둘 다 해제</template><template v-else><Icon name="plus"/>둘 다 선택</template></button>
     </div>
    </article>
   </div>
   <div v-else class="empty">
    <Icon :name="scope?'inbox':'search'"/><h3>{{scope?'여기서 선택한 화면이 없습니다.':'일치하는 화면이 없습니다.'}}</h3>
    <p>{{scope?'화면 카드에서 UI 디자인이나 UX 동작을 골라 주세요.':'짧은 검색어를 쓰거나 분류를 바꿔 보세요.'}}</p>
    <button class="secondary" @click="clear">전체 보기</button>
   </div>
  </template>

  <template v-if="page==='paths'">
   <div class="heading">
    <div><h1>진행 흐름 <b class="count">{{paths.length}}</b></h1>
    <p>시작 화면부터 결과까지, 각 단계의 디자인과 조작을 순서대로 확인하세요.</p></div>
   </div>
   <div class="routeTop">
    <div><span class="overline">0{{route+1}} · {{currentRoute.name}} · {{currentRoute.ids.length}}단계</span><h2>{{currentRoute.title}}</h2><p>{{currentRoute.note}}</p></div>
    <div class="routeTools"><button class="secondary" @click="pickRoute"><Icon name="plus"/>경로 전체 선택</button>
     <button class="primary" @click="open(currentRoute.ids[0])"><Icon name="play"/>첫 단계 열기</button></div>
   </div>
   <ol class="pathSteps">
    <li v-for="(id,k) in currentRoute.ids" :key="k">
     <div class="spine"><b>{{String(k+1).padStart(2,'0')}}</b></div>
     <div class="step">
      <button @click="open(id)" :aria-label="(k+1)+'단계 '+find[id].name"><img :src="thumbs[id]" alt="">
       <span><small>{{id}} · {{groupName[find[id].group]}}</small><b>{{find[id].name}}</b><p>{{find[id].short}}</p></span><Icon name="arrow"/>
      </button>
      <div class="picks"><label><input type="checkbox" v-model="picks[id].ui">UI 디자인</label><label><input type="checkbox" v-model="picks[id].ux">UX 동작</label></div>
     </div>
    </li>
   </ol>
  </template>
  <template v-if="page==='styles'">
   <div class="heading"><div><h1>색상·글꼴 <b class="count">{{styles.length}}</b></h1>
   <p>색상 코드를 눌러 복사하거나 원하는 강조색을 메모에 추가하세요.</p></div>
    <button class="pill" :aria-pressed="styleOnly" @click="styleOnly=!styleOnly"><Icon name="check"/>선택한 스타일 {{styles.filter(s=>chosen(s.id)).length}}</button>
   </div>
   <div class="styleGrid">
    <article v-for="s in styles.filter(s=>!styleOnly||chosen(s.id))" :key="s.id" class="styleCard" :id="'card-'+s.id">
     <button class="styleSample" @click="open(s.example,'one')" :aria-label="s.example+' 예시 화면 보기'"><img :src="thumbs[s.example]" alt=""><span>{{s.example}} · {{find[s.example].name}}<Icon name="arrow"/></span></button>
     <div class="styleForm">
      <div class="cardName"><span class="badge">{{s.id}}</span><h2>{{s.name}}</h2></div>
      <p>{{s.design}}</p>
      <div class="swatches">
       <button v-for="c in s.colors" :key="c" :title="c+' 복사'" @click="copy(c,c+' 복사 완료')"><span :style="{background:c}"></span>{{c}}</button>
      </div>
      <div class="typeface"><b>Aa</b><span>{{s.font}}</span></div>
      <div class="custom"><label><input type="color" :value="usedColors[s.id]||s.colors[0]" @input="usedColors[s.id]=$event.target.value">강조색 후보</label>
       <span>{{(usedColors[s.id]||s.colors[0]).toUpperCase()}}</span><button class="textButton" @click="saveSwatch(s)"><Icon name="plus"/>메모에 추가</button>
      </div>
      <div class="picks"><label><input type="checkbox" v-model="picks[s.id].ui">UI 디자인</label><button class="textButton" @click="copy(s.source.join('\n'),'파일 경로를 복사했습니다.')"><Icon name="code"/>소스 경로 복사</button></div>
     </div>
    </article>
   </div>
   <div v-if="styleOnly&&!styles.some(s=>chosen(s.id))" class="empty"><Icon name="color"/><h3>선택한 스타일이 없습니다.</h3><button class="secondary" @click="styleOnly=false">전체 보기</button></div>
  </template>
 </main>
 <Detail v-if="detail" v-bind="detail" @done="detail=null" @basket="basket"/>
 <Drawer v-if="overlay" :mode="overlay" :loaded="imported" @done="overlay=''" @open="fromDrawer" @load="input.click()"/>
 <div v-if="toast&&!detail&&!overlay" class="toast" role="status">{{toast}}</div>
</template>
