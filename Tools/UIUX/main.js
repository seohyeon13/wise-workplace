import {createApp,h} from 'vue'
import Picker from './Picker.vue'
const icons={
 home:'M3 11 12 3l9 8v9a1 1 0 0 1-1 1h-5v-7H9v7H4a1 1 0 0 1-1-1Z',
 grid:'M4 3.5h6V10H3.5V4a.5.5 0 0 1 .5-.5ZM14 3.5h6.5V10H14zM3.5 14H10v6.5H3.5zM14 14h6.5v6.5H14z',
 film:'M4 4h16a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1Zm-1 5h18M7 4l3 5m3-5 3 5m-6 3 4.5 2.5L10 17Z',
 panel:'M4 4h16q1.5 0 1.5 1.5v13Q21.5 20 20 20H4q-1.5 0-1.5-1.5v-13Q2.5 4 4 4ZM3 9h18M9 9v11',
 chat:'M5 4h14q2 0 2 2v10q0 2-2 2h-8l-6 4v-4q-2 0-2-2V6q0-2 2-2ZM8 9h8m-8 4h5',
 hand:'M8 13V5a1.6 1.6 0 1 1 3.2 0v6-2a1.6 1.6 0 1 1 3.2 0v2.2-1a1.6 1.6 0 1 1 3.2 0V13v-1a1.6 1.6 0 1 1 3.2 0v3.1c0 4.8-2.8 6.8-7.2 6.8-3 0-5.1-.6-7-3.1l-3.5-5a1.8 1.8 0 0 1 2.6-2.4L8 13.7Z',
 checklist:'M9 5H6q-2 0-2 2v12q0 2 2 2h12q2 0 2-2V7q0-2-2-2h-3M9 3h6v4H9zM8 14l3 3 5-6',
 file:'M6 2.5h8l5 5v13q0 1-1 1H6q-1 0-1-1v-17q0-1 1-1ZM14 3v5h5M8.5 12h7m-7 4h5',
 x:'M6 6l12 12M6 18 18 6',check:'m5 12 4.5 4.5L19 7',plus:'M12 5v14M5 12h14',minus:'M5 12h14',
 upload:'M12 16V3m-5 5 5-5 5 5M4 15v4q0 2 2 2h12q2 0 2-2v-4',
 download:'M12 3v12m-5-5 5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4',
 inbox:'M3 12 6 4h12l3 8v7q0 2-2 2H5q-2 0-2-2ZM3 12h5l2 3h4l2-3h5',
 info:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM12 11v5M12 7.6v.2',
 help:'M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0ZM9.4 9a2.7 2.7 0 1 1 4.3 2.5c-1.6 1.1-1.7 1.4-1.7 2.2m0 3v.15',
 search:'M18 10.5a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0Zm-2 5.5 5 5',
 list:'M8 5h13M8 12h13M8 19h13M3 5h.5M3 12h.5M3 19h.5',
 corner:'M5 4v9q0 3 3 3h11m-4-4 4 4-4 4',
 folder:'M3 6q0-2 2-2h5l2 3h7q2 0 2 2v9q0 2-2 2H5q-2 0-2-2Z',
 sort:'M4 6h16M4 12h11M4 18h6',
 down:'m6 9 6 6 6-6',up:'M12 20V4m-7 7 7-7 7 7',right:'m9 5 7 7-7 7',left:'m15 5-7 7 7 7',
 columns:'M3 4h18v16H3zM12 4v16',
 pointer:'M4 3l6 17 3.5-6.5L20 10 4 3Zm10 11 6 6',
 expand:'M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5',
 shrink:'M4 9h5V4m6 0v5h5M9 20v-5H4m11 5v-5h5',
 zoom:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6M7 10h6m-3-3v6',
 unzoom:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 6 6M7 10h6',
 refresh:'M3 5v6h6M3.2 10.7A9 9 0 1 1 5 18',
 trash:'M3 6h18m-15 0 1 15h10l1-15M9 6V3h6v3m-5 4v7m4-7v7',
 copy:'M9 9h12v12H9zM5 15H3V3h12v2',
 note:'M5 19l1-5L17 3l4 4-11 11-5 1ZM14 6l4 4M4 22h16',
 code:'m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16',
 arrow:'M6 18 18 6M7 6h11v11',
 color:'M12 3a9 9 0 1 0 0 18h2q2 0 2-2v-2q0-2 2-2 4 0 3-5-2-7-9-7ZM8 9h.3m4-2h.3M6 13h.3M16 9h.3',
 map:'m2.5 5 6-2.5 7 3 6-2.5v16l-6 2.5-7-3-6 2.5zM8.5 2.5v16M15.5 5.5v16',
 route:'M8 5a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0ZM21 19a2.5 2.5 0 1 1-5 0 2.5 2.5 0 0 1 5 0ZM8 5h9a3.5 3.5 0 1 1 0 7H7a3.5 3.5 0 0 0 0 7h9',
 monitor:'M3 3h18v14H3zM8 21h8M12 17v4',
 play:'M6 3.5 20 12 6 20.5Z',
 pause:'M8 4v16M16 4v16',
 mute:'M3 9h4l5-5v16l-5-5H3ZM16 9l5 6M16 15l5-6',
 volume:'M3 9h4l5-5v16l-5-5H3ZM16 8q4 4 0 8M19 5q6 7 0 14',
 menu:'M3 5h18M3 12h18M3 19h18',
 tune:'M3 7h3m4 0h11M3 17h11m4 0h3M10 7a2 2 0 1 1-4 0 2 2 0 0 1 4 0M18 17a2 2 0 1 1-4 0 2 2 0 0 1 4 0',
 move:'M2 12h20M6 8l-4 4 4 4m12-8 4 4-4 4'
}
const app=createApp(Picker)
app.component('Icon',{props:{name:String},setup:props=>()=>h('svg',{
 'aria-hidden':'true',viewBox:'0 0 24 24',fill:'none',stroke:'currentColor','stroke-width':1.8,'stroke-linejoin':'round','stroke-linecap':'round'
},[h('path',{d:icons[props.name]||icons.grid})])})
app.mount('#app')
