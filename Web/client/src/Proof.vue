<script setup>
import Icon from './Icon.vue'
defineProps({items:Array})
</script>
<template>
  <div class="proof-list">
    <details v-for="(f,n) in items" :key="n">
      <summary><Icon name="check" size="16"/><span>{{f.label}}</span><Icon name="down" size="16"/></summary>
      <p>{{f.why}}</p>
      <div v-if="f.refs.length">
        <a v-for="s in f.refs" :key="s.url+s.title" :href="s.url" target="_blank" rel="noopener noreferrer">
          {{s.title}} <Icon name="link" size="12"/>
        </a>
      </div>
      <p v-else class="small muted">{{f.cite}}</p>
    </details>
  </div>
</template>
<style>
.proof-list details{border-bottom:1px solid var(--line);font-size:14px}
.proof-list summary{display:grid;grid-template-columns:18px 1fr 16px;gap:10px;align-items:center;padding:11px 0;cursor:pointer;list-style:none}
.proof-list summary::-webkit-details-marker{display:none}
.proof-list summary svg:first-child{color:var(--lime)}
.proof-list summary svg:last-child{color:var(--muted)}
.proof-list details[open] summary svg:last-child{transform:rotate(180deg)}
.proof-list p,.proof-list details>div{padding:0 12px 10px 28px;color:#bfcec7}
.proof-list details a{display:block;color:#e3f19a;font-size:13px;margin-bottom:4px}
</style>