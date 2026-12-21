<script setup>
defineProps({value:{type:Number,required:true}})
const emit=defineEmits(['change'])
</script>
<template>
  <label class="volume-control">
    <span>음량</span>
    <input type="range" min="0" max="100" step="1" :value="value" aria-label="현장 음량"
      :aria-valuetext="value+'%'" :style="{'--level':value+'%'}"
      @input="emit('change',$event.target.valueAsNumber)">
    <strong aria-hidden="true">{{value}}%</strong>
  </label>
</template>
<style>
.volume-control{display:flex;gap:.65em;align-items:center;white-space:nowrap;cursor:pointer}
.volume-control strong{min-width:3em;text-align:right;font-variant-numeric:tabular-nums}
.volume-control input{appearance:none;cursor:pointer;background:transparent;padding:0;margin:0;border:0;height:2em;min-height:32px;accent-color:var(--volume-color,#ffda60)}
.volume-control input:focus-visible{outline:2px solid var(--volume-color,#ffda60);outline-offset:3px;border-radius:3px}
.volume-control input::-webkit-slider-runnable-track{height:5px;border-radius:4px;background:linear-gradient(to right,var(--volume-color,#ffda60) var(--level),#ffffff57 var(--level))}
.volume-control input::-webkit-slider-thumb{appearance:none;width:16px;height:16px;margin-top:-5.5px;border-radius:50%;background:var(--volume-color,#ffda60);box-shadow:0 1px 4px #0006}
.volume-control input::-moz-range-track{height:5px;border-radius:4px;background:#ffffff57}
.volume-control input::-moz-range-progress{height:5px;background:var(--volume-color,#ffda60)}
.volume-control input::-moz-range-thumb{width:16px;height:16px;border:0;border-radius:50%;background:var(--volume-color,#ffda60)}
</style>
