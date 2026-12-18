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
 for(let r=0;r<5;r++) {
   let seen=new Set();
   for(let i=0;i<4;i++){
      document.querySelector('[data-r="'+i+'"]').click();
      const choices=[...document.querySelectorAll('td .active')].map(q=>get(+q.dataset.n));
      assertOk(new Set(choices.map(c=>c.category)).size===6 && new Set(choices.map(c=>c.facility)).size===6,'balance');
      choices.forEach(c=>seen.add(c.number));
      quiz++;
   }
   assertOk(seen.size===24,'coverage');
   $('reroll').click();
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
    assert result[1].startswith('all-43-orders-20-exams')
    if '--quick' not in sys.argv:
        shot=test/('Field'+size.split(',')[0]+'.png')
        page=target
        if w=='390':
            embed('mobile.html',390,src.replace("history.replaceState(null,'','#s'+z(n))",""))
            page=test/'mobile.html'
        chrome_run(['--window-size='+size,'--screenshot='+str(shot)],page)
        assert shot.stat().st_size>24000
print('verified',flush=True)
