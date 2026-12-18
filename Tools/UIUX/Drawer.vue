<script setup>
import {computed,ref,onMounted,watch} from 'vue'
import {book,selected,annotated,present,output,clearRow,notify,picks,toast,thumbs,importFile,copy,download,failed,describe} from './model.js'
const props=defineProps({mode:String,loaded:Object})
const emit=defineEmits(['done','load','open'])
const dialog=ref(),confirm=ref(false),text=ref(false)
const heading=computed(()=>({basket:'선택 목록',help:'사용 방법',load:'선택 목록 불러오기',error:'파일을 확인해 주세요.'})[props.mode])
function clear(){for(const item of book)clearRow(item.id);confirm.value=false;text.value=false;notify('선택과 메모를 모두 지웠습니다.')}
function apply(replace){importFile(props.loaded,replace);emit('done')}
onMounted(()=>dialog.value.showModal())
watch(()=>props.mode,()=>{confirm.value=false;text.value=false})
</script>
<template>
 <dialog ref="dialog" class="overlay" :class="{drawer:mode==='basket'}" aria-labelledby="drawerTitle" @click.self="dialog.close()" @close="emit('done')">
  <section class="overlayBody">
   <header class="modalHead"><h2 id="drawerTitle">{{heading}}</h2><b v-if="mode==='basket'" class="count">{{selected.length}}</b><span class="sep"></span><button class="ic outline" aria-label="닫기" @click="dialog.close()"><Icon name="x"/></button></header>
   <template v-if="mode==='basket'">
    <div class="drawerSummary">
     <div class="summaryLine"><span>UI 디자인 <b>{{selected.filter(s=>picks[s.id].ui).length}}</b></span>
      <span>UX 동작 <b>{{selected.filter(s=>picks[s.id].ux).length}}</b></span><span>메모만 <b>{{annotated.length}}</b></span>
      <span class="sep"></span><button class="textButton" @click="emit('load')"><Icon name="upload"/>불러오기</button>
     </div>
     <div class="summaryLine"><span class="muted">{{failed?'자동 저장 불가 · JSON으로 저장하세요.':'이 브라우저에 자동 저장됩니다.'}}</span><span class="sep"></span>
      <button v-if="present.length" class="textButton" @click="text=!text">{{text?'목록 편집':'텍스트 보기'}}</button>
     </div>
    </div>
    <div v-if="!present.length" class="empty"><Icon name="inbox"/><h3>아직 선택한 화면이 없습니다.</h3><p>화면 카드에서 디자인이나 동작을 선택하세요.</p><button class="secondary" @click="dialog.close()">화면으로 돌아가기</button></div>
    <div v-else class="selectedList">
     <pre v-if="text">{{output}}</pre>
     <article v-else v-for="s in present" :key="s.id" class="savedRow">
      <div class="rowHeading">
       <button class="savedLink" @click="emit('open',s)"><img :src="thumbs[s.example||s.id]" alt=""><span><small>{{s.id}} · {{describe(s)}}</small><b>{{s.name}}</b></span></button>
       <button class="ic" :title="s.id+' 제거'" :aria-label="s.id+' 제거'" @click="clearRow(s.id)"><Icon name="trash"/></button>
      </div>
      <label class="miniOption"><input type="checkbox" v-model="picks[s.id].ui"><span><b>UI 디자인</b>{{s.design}}</span></label>
      <label v-if="s.kind!=='style'" class="miniOption"><input type="checkbox" v-model="picks[s.id].ux"><span><b>UX 동작</b>{{s.behavior}}</span></label>
      <textarea rows="2" maxlength="1500" v-model="picks[s.id].note" :aria-label="s.id+' 메모'" placeholder="메모를 남겨 주세요."></textarea>
     </article>
    </div>
    <div v-if="present.length" class="drawerTools">
     <div v-if="confirm" class="confirm">
      <p>선택과 메모를 모두 지울까요?</p>
      <button class="secondary" @click="confirm=false">취소</button><button class="secondary danger" @click="clear">모두 지우기</button>
     </div>
     <template v-else>
      <button class="primary" @click="copy(output,'검토 목록을 복사했습니다.')"><Icon name="copy"/>검토 목록 복사</button>
      <div class="summaryLine">
       <button class="secondary" @click="download(false)"><Icon name="download"/>JSON 저장</button>
       <button class="secondary" @click="download(true)"><Icon name="file"/>TXT 저장</button>
       <span class="sep"></span><button class="textButton" @click="confirm=true">비우기</button>
      </div>
     </template>
    </div>
   </template>
   <div v-else-if="mode==='help'" class="explain">
    <h3>검토할 화면을 찾으세요.</h3>
    <p>왼쪽 분류나 검색창에서 화면 이름, 단축키, 소스 파일을 검색할 수 있습니다. 진행 흐름에서는 각 단계를 순서대로 열 수 있습니다.</p>
    <h3>세 가지 방식으로 체험할 수 있습니다.</h3>
    <p><b>직접 조작</b>은 현재 웹 화면에 예시 데이터를 넣었습니다. 결과와 보고서는 예시이며 게임에 저장되지 않습니다.</p>
    <p><b>장면 탐색</b>은 실행판에서 촬영한 사진입니다. 아래 버튼이나 표시된 키로 장면을 바꿀 수 있습니다. 이동, 점수 계산과 실시간 대화는 게임에서 지원합니다.</p>
    <p><b>영상 재생</b>에서는 재연 24편과 효과 적용 전후를 볼 수 있습니다. Space로 멈추고 R로 처음부터 재생합니다.</p>
    <h3>디자인과 동작을 따로 선택하세요.</h3>
    <p>선택 목록에서 메모를 편집하고 텍스트로 복사할 수 있습니다. 다른 브라우저에서 계속하려면 JSON을 저장해 불러오세요. 참고 프로젝트의 선택 파일과 구분됩니다.</p>
    <div class="actions"><kbd>/</kbd>검색<kbd>←</kbd><kbd>→</kbd>이전·다음 화면<kbd>Esc</kbd>닫기</div>
   </div>
   <div v-else-if="mode==='load'" class="explain">
    <p>선택 파일에서 {{loaded.size}}개 항목을 찾았습니다.</p>
    <p>합치면 같은 화면의 선택과 메모가 합쳐집니다. 교체하면 현재 목록 전체가 파일 내용으로 바뀝니다.</p>
    <div class="summaryLine"><button class="secondary" @click="dialog.close()">취소</button><span class="sep"></span>
     <button v-if="present.length" class="secondary" @click="apply(true)">목록 교체</button><button class="primary" @click="apply(false)">{{present.length?'목록 합치기':'불러오기'}}</button></div>
   </div>
   <div v-else class="explain"><p>SafeFactoryUE 화면 모음에서 저장한 선택 JSON 파일을 사용해 주세요. 기존 선택은 유지됩니다.</p><button class="secondary" @click="emit('load')">다시 선택</button></div>
   <div v-if="toast" role="status" class="toast">{{toast}}</div>
  </section>
 </dialog>
</template>
