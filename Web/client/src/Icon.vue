<script setup>
defineProps({name:String,size:{type:[String,Number],default:20}})
const paths={
  book:'M5 3h15v18H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Zm2 0v18M12 8h4m-4 4h4',
  gauge:'M3 18a10 10 0 1 1 18 0H3Zm9-4 5-5M6 12h.5m5.5-5v.5M18 12h.5',
  print:'M6 9V3h12v6m-12 9H3v-8h18v8h-3m-12-4h12v7H6zm11-2h1',
  pen:'m4 16 13-13 4 4-13 13-5 1zm10-10 4 4',
  home:'M3 11 12 3l9 8v10h-6v-7H9v7H3Z',
  arrow:'M3 12h17m-7-7 7 7-7 7',
  back:'M21 12H4m7 7-7-7 7-7',
  down:'M5 9l7 7 7-7',
  close:'m5 5 14 14M19 5 5 19',
  sound:'M3 9h4l5-5v16l-5-5H3zM16 8q4 4 0 8m3-11q7 7 0 14',
  mute:'M3 9h4l5-5v16l-5-5H3zM16 10l5 5m0-5-5 5',
  play:'M6 4 20 12 6 20Z',
  pause:'M8 5v14M16 5v14',
  rewind:'M3 12A9 9 0 1 0 7 5M3 4v6h6',
  screen:'M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5',
  bag:'M3 9h18v12H3zM8 9V5h8v4M3 14h18m-11 0v2h4v-2',
  check:'m4 13 5 5L20 6',
  info:'M12 3a9 9 0 1 0 .001 0M12 11v6m0-10v.5',
  chat:'M4 4h16a1 1 0 0 1 1 1v11a1 1 0 0 1-1 1h-8l-6 4v-4H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1m4 6h8',
  worker:'M4 21v-1c0-5 16-5 16 0v1M4 10h16M6 10V8a6 6 0 0 1 12 0v2M10 3v3m4-3v3M8 10a4 4 0 0 0 8 0',
  tag:'M6 3h12v18H6zM9 8h6M9 12h6m-6 4h4',
  cross:'M12 4a8 8 0 1 0 .01 0M12 1v6m0 10v6M1 12h6m10 0h6',
  tool:'M13 12a6 6 0 0 0 8-7l-4 4-3-3 4-4a6 6 0 0 0-8 7L3 16a3 3 0 0 0 4 4Z',
  phone:'M4 3h4l2 5-2 3q2 4 6 5l2-2 5 2v4c0 4-17 1-18-15Z',
  send:'M3 3l18 9-18 9 3-9zM6 12h14',
  dot:'M12 5a7 7 0 1 0 .01 0',
  link:'M11 4H4v16h16v-7M14 3h7v7M21 3 10 14',
  cc:'M2 5h20v14H2zM10 10a3 3 0 1 0 0 4M18 10a3 3 0 1 0 0 4'
}
</script>
<template><svg :width="size" :height="size" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path :d="paths[name]"/></svg></template>
