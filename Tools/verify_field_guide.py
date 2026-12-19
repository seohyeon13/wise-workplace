"""Exercise the built, offline reference in a temporary Chrome profile with no remote debugging port."""
from pathlib import Path
import subprocess,json,os,re,sys
root=Path(__file__).resolve().parents[1]
chrome=Path(os.getenv('ProgramFiles',r'C:\Program Files'))/'Google/Chrome/Application/chrome.exe'
target=root/'Review/Field-Guide.html'
test=root/'Saved/FieldReview/Guide'
test.mkdir(parents=True,exist_ok=True)
src=target.read_text('utf8')
checks="""<script>
try {
 function assertOk(yes,note) {if(!yes)throw Error(note)}
 const btn=(k)=>document.querySelector('[data-step="'+k+'"]');
 let count=0,quiz=0;
 assertOk(all.length===24,'total');
 for(const c of all) {
    show(c.number);
    assertOk(document.querySelector('h1').textContent===c.name,'title');
    assertOk(document.querySelectorAll('.row').length===c.fixes.length+c.helper.length+2,'row');
    for (const p of c.routes) {
      $('clear').click();
      btn(p[0]).click();assertOk(mask===0,'stop first');
      btn(128).click();
      for(const x of p)btn(x).click();
      btn(512).click();assertOk(mask===(128|512|c.fullMask),'route '+c.number);
      count++;
    }
 }
 for(let name of kinds) {
    document.querySelector('[data-type="'+name+'"]').click();
    assertOk($('cases').querySelectorAll('.case').length===4,'category filter');
 }
 type='전체';$('search').value='제628조';$('search').dispatchEvent(new Event('input'));
 assertOk(which===24,'article query');
 $('cycle').click();
 const choice=i=>document.querySelector('[data-r="'+i+'"]');
 for(let bits=1;bits<(1<<kinds.length);bits++){
   const selected=kinds.filter((_,i)=>bits&(1<<i));
   const active=i=>choice(i).getAttribute('aria-pressed')==='true';
   // Add first since the last remaining type cannot be deselected.
   kinds.forEach((_,i)=>{if((bits&(1<<i))&&!active(i))choice(i).click()});
   kinds.forEach((_,i)=>{if(!(bits&(1<<i))&&active(i))choice(i).click()});
   assertOk(kinds.every((_,i)=>active(i)===!!(bits&(1<<i))),'selected types');
   for(let repeat=0;repeat<2;repeat++){
     const ids=[...document.querySelectorAll('#overview .ticket')].map(q=>+q.dataset.n);
     const cases=ids.map(get);
     assertOk(ids.length===5&&cases.every(c=>selected.includes(c.category)),'five selected cases');
     const counts=selected.map(t=>cases.filter(c=>c.category===t).length);
     assertOk(Math.max(...counts)-Math.min(...counts)<=1,'balanced allocation');
     if(selected.length===1){
       assertOk(new Set(ids.slice(0,4)).size===4&&ids.slice(0,3).includes(ids[4]),'single type');
       choice(kinds.indexOf(selected[0])).click();
       assertOk(active(kinds.indexOf(selected[0])),'one required');
     }else assertOk(new Set(ids).size===5,'unique cases');
     quiz++;
     $('reroll').click();
   }
 }
 show(1);
 assertOk(document.body.scrollWidth<=innerWidth,'case width '+innerWidth);
 plane();
 assertOk(document.body.scrollWidth<=innerWidth,'grid width '+innerWidth);
 document.body.setAttribute('data-qa','all-'+count+'-orders-'+quiz+'-exams');
} catch (error) {document.body.setAttribute('data-qa','error-'+error.message)}
</script>"""
import html
def embed(name,w,markup):
    h='<body style="margin:0"><iframe style="border:none" width="%d" height="850" srcdoc="%s" onload="document.body.setAttribute(\'data-result\',this.contentDocument.body.getAttribute(\'data-qa\'))"></iframe></body>'%(w,html.escape(markup,quote=True))
    (test/name).write_text(h,'utf-8')
(test/'qa.html').write_text(src.replace('</body>',checks+'</body>'),'utf8')
def chrome_run(args,page):
    opts=['--headless=new','--no-first-run','--no-default-browser-check','--disable-gpu','--disable-background-networking','--no-pings','--disable-features=OptimizationHints','--disable-extensions','--disable-sync','--user-data-dir='+str(test/'profile'),'--force-device-scale-factor=1','--hide-scrollbars']
    r=subprocess.run([str(chrome),*opts,*args,page.as_uri()],capture_output=True,cwd=test,timeout=185,creationflags=subprocess.CREATE_NO_WINDOW)
    if r.returncode:raise RuntimeError(r.stderr.decode(errors='replace')[-520:])
    return r.stdout.decode('utf-8',errors='replace')
for size in ('1380,940','390,860'):
    w=size.split(',')[0]
    embed('frame.html',int(w),src.replace('</body>',checks+'</body>').replace("history.replaceState(null,'','#s'+z(n))",""))
    out=chrome_run(['--window-size='+size,'--dump-dom'],test/'frame.html')
    result=re.search('data-result="(.*?)"',out)
    assert result,out[:348]
    print(size,result[1],flush=True)
    assert result[1].startswith('all-43-orders-126-exams')
    if '--quick' not in sys.argv:
        shot=test/('Field'+size.split(',')[0]+'.png')
        page=target
        if w=='390':
            embed('mobile.html',390,src.replace("history.replaceState(null,'','#s'+z(n))",""))
            page=test/'mobile.html'
        chrome_run(['--window-size='+size,'--screenshot='+str(shot)],page)
        assert shot.stat().st_size>24000
print('verified',flush=True)
