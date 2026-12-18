"""Check the offline directory controls at phone and desktop widths in isolation."""
from pathlib import Path
import html,subprocess,json,os,sys,re
ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'Review/Field-Work.html'
folder=ROOT/'Saved/FieldReview/Directory'
folder.mkdir(parents=True,exist_ok=True)
chrome=Path(os.getenv('ProgramFiles',r'C:\Program Files'))/'Google/Chrome/Application/chrome.exe'
src=target.read_text('utf8')
cmds=['--headless=new','--disable-gpu','--no-first-run','--no-default-browser-check',
      '--disable-background-networking','--no-pings','--disable-features=OptimizationHints',
      '--disable-extensions','--disable-sync','--user-data-dir='+str(folder/'profile'),
      '--force-device-scale-factor=1','--hide-scrollbars','--virtual-time-budget=1800']
def chrome_run(w,h,work,options,route=''):
    cmd=[str(chrome),*cmds,'--window-size='+str(max(700,w))+','+str(h),*options,work.as_uri()+('#'+route if route else '')]
    r=subprocess.run(cmd,capture_output=True,timeout=130,cwd=folder,creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace')[-600:])
    return r.stdout.decode('utf8',errors='replace')
script="""<script>
try {
 let count=0, photos=0;
 const must=(yes,n)=>{if(!yes)throw Error(n);};
 const width=()=>document.body.scrollWidth<=document.documentElement.clientWidth+1;
 const findRow=id=>document.querySelector('.row[data-ref="'+id+'"]');
 const chooseSite=id=>document.querySelector('[data-site="'+id+'"]').click();
 must(model.plants.length===6&&all.length===74&&width(),'structure');
 if(innerWidth<=720)must($('plants').scrollWidth<=$('plants').clientWidth+1&&[...$('plants').children].every(b=>b.scrollWidth<=b.clientWidth+1),'workplace names');
 for(let part of ['jobs','cases']){
  document.getElementById(part).click();
  for(let p of model.plants){
   chooseSite(p.code);
   const set=model[part].filter(s=>s.plant===p.code);
   must(visible.length===set.length&&set.length>0,'plant '+p.code);
   for(const row of set){
    findRow(row.id).click();
    must($('detail').querySelector('h2').textContent===row.title&&width(),'title or size '+row.id);
    must($('phases').children.length===(row.story||row.marks).length,'timing '+row.id);
    for(const [i,b] of Array.from($('strip').children).entries()){
      b.click();
      must(view===i&&b.getAttribute('aria-pressed')==='true','view '+row.id);
      must($('number').textContent.slice(0,2)===num(i+1),'count');
      must($('photo').getAttribute('src').startsWith('data:image/webp;base64,'),'source '+row.id);
      must(document.querySelectorAll('#phases .on').length===1,'caption '+row.id);
      photos++;
    }
    count++;
   }
   const before=active;
   $('forward').click();$('back').click();
   must(active===before,'next and back '+p.code);
  }
  chooseSite('');
 }
 function search(s){ $('search').value=s; $('search').dispatchEvent(new Event('input')); }
 search('pp 보드');must(active.id==='S12'&&visible.length===1,'Korean search');
 must($('guide').querySelectorAll('kbd').length===3,'keys');
 must($('guide').querySelector('.route').textContent.replace(/[^0-9]/g,'')==='333','route');
 $('openphoto').click();
 must($('zoom').open&&$('photo').src===$('zoomPic').src,'zoom');
 $('zoomNext').click();must(view===1,'zoom next');
 document.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowLeft'}));
 must(view===0,'keyboard');
 $('closeZoom').click();
 $('phases').children[2].firstChild.click();
 must(view===2&&$('phases').children[2].firstChild.getAttribute('aria-pressed')==='true','select caption');
 $('openphoto').click();
 $('closeZoom').click();
 search('zz-unmatched');must(!active&&$('detail').hidden,'empty');
 $('reset').click();
 search('백승원');must(active.id==='S12','worker');
 $('about').click();must($('how').open,'help');$('closeHow').click();
 $('jobs').click();
 search('fl-12');must(active.id==='FL-12','post');
 const related=$('related').querySelector('[data-ref="S12"]');must(related,'cross link');
 related.click();
 must(active.id==='S12','link navigates');
 for (const [frame,label] of [[4,'분쇄물 배출구'],[5,'PP보드 절단면']]){
   const button=$('related').querySelector('[data-ref="FL-12"][data-frame="'+frame+'"]');
   must(button&&button.textContent.includes(label),'material link '+frame);
   button.click();
   must(active.id==='FL-12'&&view===frame-1&&$('caption').textContent.includes(label)&&width(),'material photo '+frame);
   const photo=$('photo').src;
   locationChange(false,'#S12/2');
   must(active.id==='S12'&&view===1,'case deep link');
   locationChange(false,'#fl-12/'+frame);
   must(active.id==='FL-12'&&view===frame-1&&$('photo').src===photo,'post deep link');
   locationChange(false,'#FL-12/99');must(view===0,'bad photo link');
   search('PP 보드');must(active.id==='FL-12','material search');
   $('related').querySelector('[data-ref="S12"]').click();
 }
 $('related').querySelector('[data-work]').click();
 must(choice==='jobs'&&site==='F1'&&visible.length===4,'same plant');
 search('백승원');must(!active,'jobs search');
 $('results').querySelector('.match').click();
 must(active.id==='S12'&&choice==='cases','search switch');
 chooseSite('Y1');
 search('FL12');must(site===''&&choice==='jobs'&&active.id==='FL-12','direct job');
 search('s12');must(choice==='cases'&&active.id==='S12','direct case');
 must(count===74&&photos===264,'counts');
 document.documentElement.dataset.result='PASS '+count+' entries, '+photos+' images';
} catch(e){document.documentElement.dataset.result='FAIL '+e.message;}
</script>"""
def wrap(doc,w,h):
    # Run phone layout inside a fixed-width viewport even on Chrome versions
    # with a minimum desktop window width. Keep a static title for dump-dom.
    return '<!doctype html><html lang="ko"><meta charset="utf-8"><style>body{padding:0;margin:0}iframe{border:0;display:block}</style><body><iframe title="test" width="'+str(w)+'" height="'+str(h)+'" onload="document.title=this.contentDocument.documentElement.dataset.result||\'loaded\'" srcdoc="'+html.escape(doc,quote=True)+'"></iframe></body></html>'
def tiny(m):
    return 'data:image/webp;base64,UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEAAUAmJaQAA3AA/v89WAAAAA=='
fixture=re.sub(r'data:image/webp;base64,[a-zA-Z0-9+/=]+',tiny,src)
fixture=fixture.replace('location.hash=r.id;', 'void 0;').replace('location.hash=active.id;', 'void 0;').replace('history.replaceState(null,\'\',hash);','void 0;')
fixture=fixture.replace('</body>',script+'</body>')
for w,h in [(1440,940),(390,860),(320,710)]:
    work=folder/'Controls.html'
    work.write_text(wrap(fixture,w,h),'utf8')
    content=chrome_run(w,h,work,['--dump-dom'])
    m=re.search(r'<title>([^<]+)</title>',content)
    assert m and m[1].startswith('PASS'),(w,m[1]if m else content[:255])
    print(w,m[1],flush=True)
if '--quick' not in sys.argv:
    for tag,w,h in [('S12',1440,930),('AS-07',1320,884),('S12',390,1000),('FL-12',1440,930),('FL-12',390,1000)]:
        shot=folder/(tag+'-'+str(w)+'.png')
        route=tag+('/5' if tag=='FL-12' else '')
        if w<700:
            doc=src.replace('locationChange(true);',"locationChange(true,'#"+route+"');window.scrollTo(0,0);")
            photo=folder/'Mobile.html'
            photo.write_text(wrap(doc,w,h),'utf8')
            chrome_run(w,h,photo,['--screenshot='+str(shot)])
        else:
            chrome_run(w,h,target,['--screenshot='+str(shot)],route)
        assert shot.stat().st_size>36000,shot
        print(shot.name,round(shot.stat().st_size/1024),'KiB',flush=True)
