"""Publish a self-contained Korean case reference. Raw accident summaries stay out of the site."""
from pathlib import Path
import json
from field_evidence import ROOT,DEST,build
def publish():
    src=build()
    keep='id number name facility category area caseTitle caseURL caseDate reference csvRow speech scope close helper fixes fullMask caseSources referenceList routes'.split()
    src['cases']=[{k:x[k] for k in keep} for x in src['cases']]
    for c in src['cases']:
        for f in c['fixes']+c['helper']:
            f.pop('reason',None)
    for q in ['stop','verify']:
        src[q].pop('options',None)
        src[q].pop('index',None)
    tmp=(ROOT/'Tools/field_index.html').read_text('utf8')
    data=json.dumps(src,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    target=ROOT/'Review/Field-Guide.html'
    target.parent.mkdir(exist_ok=True)
    target.write_text(tmp.replace('__REVIEW_DATA__',data),'utf8')
    print(target,target.stat().st_size)
if __name__=='__main__':publish()
