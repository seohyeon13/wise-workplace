"""Record actual pick, placement and equipment motions for the offline guide.

A deterministic rehearsal is used solely for capture. It uses the same target
projections, double clicks, question states, hand rigs and material transitions
as the assessment. No player preferences, progress or world data are modified.
"""
from field_reel import *
from field_reel import step as event

def jobs():
    stations={a['number']:a for name in ('Main','Port') for a in doc(bank/(name+'.json'))['stations']}
    return stations
def codes(no):
    return f'S{no:02d}'
def meet(no):
    tag=codes(no)
    run=[event('drill',n=no,delay=6),event('enter',delay=8),event('align','worker',10),
         event('press','E',26),event('press','One',6),event('answer',n=0,delay=4)]
    if no==7:
        run+=[event('await','TalkPartner',2,page=0,max=131),event('align','worker',11),
              event('press','E',26),event('press','One',7)]
    run.extend([event('await',tag,1,page=10,max=224),event('press','E',7)])
    return run
def ordered(no,items,alternate=False):
    good=[x for x in items if not x['alternate'] and (no!=6 or not alternate or x['token']!=1)]
    if alternate:
        assert no==6
        good.extend(x for x in items if x['alternate'])
    def priority(x):
        bit=x['bit']
        if x['take']:return 0
        if bit==64:return 2.5 if no==8 else 1
        return 1.+bit
    return sorted(good,key=priority)
def take(no,items,fps=24,selection=None,alternate=False):
    run=meet(no);done=0
    specs=[]
    for x in ordered(no,items,alternate):
        i=x['token']
        grab=x['take']
        key=f'{codes(no)}-{i:02d}'
        done=done if grab else done|(1<<i)
        final=not grab and x['group']&~done==0
        run+=[event('hand',n=i,delay=11),event('tap',n=i,delay=1)]
        if final:run.append(event('answer',n=0))
        if not grab:run.append(event('exercise',key,0,n=i,mouse=bool(i%2)))
        if selection is None or i in selection:
            # Motion begins after turn/stance alignment. Leave the
            # confirmation view visible only where there is a cutaway.
            run.append(event('grip',key,t=.0,max=145))
            run.append(event('quiet',n=1))
            length=(x['frames']-1)/30.
            length+=-.18 if grab else (1.32 if x.get('outcome') else .49)
            n=round(length*fps)
            run+=[event('record',key,n=n),event('quiet',n=0)]
            specs.append(dict(no=no,token=i,code=key,frames=n,fps=fps,
                         title=x['verb'],role=x['label'],tool=x['name'],grab=grab,
                         offset=.13,style=x['style'],expert=x['expert']))
        run+=[event('await',key,1,page=10 if final else 0,max=572),event('checkhand',key,1,n=i)]
        if final:run.append(event('press','E',8))
    return run,specs
def soundtrack(row):
    guide=doc(bank/'FloorAudio.json')
    entry=next(a for a in guide['actions'] if a['no']==row['no'] and a['token']==row['token'])
    with (bank/'FloorAudio.pcm').open('rb') as f:
        f.seek(entry['offset'])
        data=np.fromfile(f,dtype='<i2',count=entry['count'])
    src=data[round(rate*row['offset']):].astype(np.float32)
    n=round(row['frames']*rate/row['fps'])
    wave=np.zeros(n,np.float32)
    wave[:min(n,len(src))]=src[:n]
    fade=np.linspace(0,1,round(rate*.019))
    wave[:len(fade)]*=fade
    wave[-len(fade):]*=fade[::-1]
    assert np.std(wave)>5
    return np.round(wave).astype('<i2')
def encode_action(name,row,keep=False):
    key=row['code'];fps=row['fps']
    assert re.fullmatch('S[0-9]{2}-[0-9]{2}',key)
    assert re.fullmatch('[A-Za-z0-9_-]+',name)
    folder=(root/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests'/name).resolve()
    assert folder.parent==(root/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests').resolve()
    n=row['frames']
    paths=[folder/f'{key}_{i:04d}.png' for i in range(n)]
    assert min(p.stat().st_size for p in paths)>10000
    base=media/key
    tmp=base.with_suffix('.next.mp4')
    wav=folder/(key+'.wav')
    wavfile.write(wav,rate,soundtrack(row))
    run_ffmpeg('-y','-framerate',fps,'-i',folder/(key+'_%04d.png'),'-i',wav,
        '-map','0:v','-map','1:a','-c:v','libx264','-preset','fast','-crf','21','-threads','3',
        '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_trc','bt709',
        '-color_primaries','bt709','-pix_fmt','yuv420p','-g',fps*2,'-c:a','aac','-b:a','72k',
        '-metadata','title='+key+' '+row['title'],'-movflags','+faststart',tmp)
    unique=check_movie(tmp,n)
    meta=dict(**row,take=name,unique=unique,bytes=tmp.stat().st_size,sha256=digest(tmp))
    print(key,n,'frames',unique,'distinct',round(tmp.stat().st_size/1e6,2),'MB',flush=True)
    tmp.replace(base.with_suffix('.mp4'))
    base.with_suffix('.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
    if not keep:
        for target in paths+[wav]:
            assert target.resolve().parent==folder
            target.unlink()
def capture_actions(build,cases,size='960x540',fps=24,keep=False,recover='',alternate=False,selection=None):
    media.mkdir(exist_ok=True,parents=True)
    data=jobs()
    ops=[event('log','Ready',21)]
    shots=[]
    for no in cases:
        run,entries=take(no,data[no]['objects'],fps,selection,alternate)
        ops+=run
        shots+=entries
    ops+=[event('log','Done',12),event('quit')]
    if recover:name=recover
    else:
        name='Motion'+time.strftime('%y%m%d%H%M%S')
        assert not (root/'Saved/FieldReview'/profile/'Saved/FieldReview/Tests'/name).exists()
        assert shutil.disk_usage(root).free>4*1024**3+sum(e['frames'] for e in shots)*2000000
        test(ops,build,name,'-FieldMenu -FieldLineQA',size,180+120*len(cases),fps,profile=profile)
    for row in shots:encode_action(name,row,keep)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('build');ap.add_argument('cases',nargs='+',type=int,choices=range(1,25))
    ap.add_argument('--size',default='960x540')
    ap.add_argument('--fps',type=int,default=24)
    ap.add_argument('--keep',action='store_true')
    ap.add_argument('--recover',default='')
    ap.add_argument('--alternate',action='store_true')
    ap.add_argument('--selection',type=int,nargs='+')
    capture_actions(**vars(ap.parse_args()))
