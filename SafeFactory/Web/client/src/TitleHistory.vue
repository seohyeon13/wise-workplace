<script setup>
import {computed, ref, watch} from 'vue'
import Icon from './Icon.vue'

const props=defineProps({session:Object,trainee:Boolean})
const emit=defineEmits(['resume','report','start','close'])
const tab=ref('all'),list=ref(null)
const examTitle=computed(()=>props.trainee?'정식 평가':'종합 점검')
const tabs=computed(()=>[['all','전체'],['exam',examTitle.value],['practice','연습']])

// Earlier courses may have a summary without a linked five-case paper.
// Keep that summary, but never count it twice or send it to the result viewer.
const records=computed(()=>{
  const entries=(props.session?.entries||[]).filter(r=>r.phase==='finished')
  const courses=new Set(entries.filter(r=>r.courseId&&!r.practice).map(r=>r.courseId))
  const legacy=props.trainee?(props.session?.training?.history||[]).filter(c=>!courses.has(c.id)):[]
  return [...entries,...legacy.map(c=>({...c,legacy:true,updated:c.finished}))].map(r=>{
    const practice=r.practice&&!r.courseId
    const previous=r.courseId&&r.practice
    const time=new Date(r.updated)
    const valid=Number.isFinite(time.valueOf())
    const pad=n=>String(n).padStart(2,'0')
    const title=r.legacy?'교육 과정 · '+r.cases.map(c=>c.category).filter((v,i,a)=>a.indexOf(v)===i).join(', '):
      previous?'이전 교육 · '+r.title:practice?r.title:examTitle.value+' · '+r.count+'건'
    return {
      ...r,title,kind:practice?'practice':'exam',max:r.maximum??r.count*10,
      state:practice?'연습':previous?'이전 교육':r.passed?'이수':props.trainee?'재교육':'재시험',
      icon:practice||previous?'rewind':r.passed?'verified':'flag',
      stamp:valid?time.valueOf():0,
      month:valid?time.getFullYear()+'년 '+(time.getMonth()+1)+'월':'날짜 미상',
      date:valid?pad(time.getMonth()+1)+'. '+pad(time.getDate())+'.':'—',
      clock:valid?pad(time.getHours())+':'+pad(time.getMinutes()):''
    }
  }).sort((a,b)=>b.stamp-a.stamp)
})
const filtered=computed(()=>records.value.filter(r=>tab.value==='all'||r.kind===tab.value))
const months=computed(()=>{
  const groups=new Map()
  for(const row of filtered.value){
    if(!groups.has(row.month))groups.set(row.month,[])
    groups.get(row.month).push(row)
  }
  return groups
})
watch(tab,()=>{if(list.value)list.value.scrollTop=0})
</script>

<template>
  <aside class="catalog-panel panel-history" aria-label="내 점검 기록">
    <header class="catalog-heading">
      <div><span><Icon name="clock"/>점검 기록</span><h2>나의 활동</h2></div>
      <small aria-live="polite">{{filtered.length}}건</small>
      <button class="catalog-close" aria-label="닫기" @click="emit('close')"><Icon name="close" :size="26"/></button>
    </header>
    <div class="record-filters" role="group" aria-label="기록 구분">
      <button v-for="[id,label] in tabs" :key="id" :aria-pressed="tab===id" @click="tab=id">{{label}}</button>
    </div>
    <div class="record-list" ref="list">
      <section v-for="[month,rows] in months" :key="month">
        <h3>{{month}}</h3>
        <div class="record-timeline">
          <div v-for="r in rows" :key="(r.legacy?'course-':'paper-')+r.id" class="record-line">
            <button class="record-open" :disabled="r.legacy" @click="emit('resume',r.id)">
              <span class="record-date">{{r.date}}<small>{{r.clock}}</small></span>
              <span class="record-detail">
                <span :class="{passed:r.icon==='verified'}"><Icon :name="r.icon"/>{{r.state}}</span>
                <b>{{r.title}}</b>
              </span>
              <strong>{{r.total}}<small> / {{r.max}}점</small></strong>
              <Icon v-if="!r.reportId&&!r.legacy" name="chevron" :size="24"/>
            </button>
            <button v-if="r.reportId" class="report-link" @click="emit('report',r.reportId)"><Icon name="file"/>보고서</button>
          </div>
        </div>
      </section>
      <div v-if="!filtered.length" class="record-empty">
        <Icon name="clipboard" :size="64"/>
        <h3>{{records.length?'이 항목에 기록이 없습니다':'아직 점검 기록이 없습니다'}}</h3>
        <p>{{records.length?'전체 탭에서 다른 기록을 확인해 보세요.':(trainee?'교육':'점검')+'이나 연습을 마치면 이곳에서 결과를 볼 수 있어요.'}}</p>
        <button v-if="records.length" class="catalog-action" @click="tab='all'">전체 기록 보기 <Icon name="arrow"/></button>
        <button v-else class="catalog-action" @click="emit('start')">{{trainee?'교육':'점검'}} 시작하기 <Icon name="arrow"/></button>
      </div>
    </div>
    <footer v-if="filtered.length" class="catalog-footer">
      <p><Icon name="info"/>기록을 선택하면 상세 결과를 볼 수 있습니다.</p><Icon name="clipboard" :size="24"/>
    </footer>
  </aside>
</template>
