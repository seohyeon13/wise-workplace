"""Run named offline regression checks on an archived Windows build."""
from pathlib import Path
import argparse,json,subprocess,shutil,os,re,sys,hashlib,time
root=Path(__file__).resolve().parents[1]
def test(plan,build,name,flags='-Field',size='1280x720',seconds=240,fps=24,sync=False,refresh=False,audio=False,more='',profile='Player',launcher=''):
    assert re.fullmatch('[a-zA-Z0-9_-]+',name)
    assert re.fullmatch('[0-9]{8}-[0-9]{6}',build)
    loose=root/('Builds/'+build+'/Windows/SafeFactoryUE')
    exe=loose/'Binaries/Win64/SafeFactoryUE.exe'
    assert re.fullmatch('[a-zA-Z0-9_-]{1,55}',profile)
    work=root/'Saved/FieldReview'/profile
    saved=work/'Saved/FieldReview/Tests'
    log=root/('Saved/Logs/Field-'+name+'.log')
    output=root/'Saved/FieldReview/Tests'/name
    output.mkdir(exist_ok=True,parents=True)
    saved.mkdir(exist_ok=True,parents=True)
    src=root/'Content/FieldData'
    dest=loose/'Content/FieldData'
    if sync:
        dest.mkdir(parents=True,exist_ok=True)
        for p in src.rglob('*'):
            if not p.is_file() or p.name.endswith('.tmp'):continue
            v=dest/p.relative_to(src)
            v.parent.mkdir(parents=True,exist_ok=True)
            if not v.exists() or v.stat().st_mtime_ns!=p.stat().st_mtime_ns:shutil.copy2(p,v)
    if refresh:
        print('Refreshing the QA copy of the runtime executable.')
        shutil.copy2(root/'Binaries/Win64/SafeFactoryUE.exe',exe)
    assert exe.exists(),exe
    (saved/(name+'.json')).write_text(json.dumps({'play':plan},ensure_ascii=False),'utf8')
    sx,sy=map(int,size.split('x'))
    duration=int(seconds)
    args=[str(exe),'-unattended','-NoSplash','-NoCrashDialog','-NoLiveCoding','-NoAnalytics','-NoPause','-windowed','-d3d11',
      '-nosound' if not audio else '-AllowAudioPlayback','-ResX='+str(sx),'-ResY='+str(sy),'-ForceRes','-seconds='+str(duration),
      '-UserDir='+str(work),'-abslog='+str(log),'-ExecCmds=t.MaxFPS 45,t.OverrideFPS '+str(fps)+',DisableAllScreenMessages'+more,
      '-FieldTest='+name,*flags.split(' ')]
    if launcher:
        assert launcher in ['SafeFactory','Exam','Shipyard','Original','Campus']
        assert not sync and not refresh
        start_script=loose.parent/('Play-'+launcher+'.cmd')
        assert start_script.is_file()
        args[0]=str(start_script)
    env=os.environ.copy()
    env.pop('SAFEFACTORY_START',None)
    env['TEMP']=env['TMP']=str(root/'Saved/Tmp')
    info=subprocess.STARTUPINFO()
    info.dwFlags|=subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow=subprocess.SW_HIDE
    print(name,build,len(plan),size,flush=True)
    start=time.time()
    launch=dict(cwd=loose.parent,env=env,startupinfo=info,creationflags=subprocess.CREATE_NO_WINDOW)
    if launcher:
        proc=subprocess.run(args,**launch,timeout=max(500,duration*12),capture_output=True)
    else:
        # A QA process is intentionally expendable. On a low-memory PC,
        # yield to a user starting a real play session, including in mid-test.
        try:
            import psutil
        except ImportError:
            psutil=None
        def player():
            if psutil is None:return False
            return any(p.info['name'] and p.info['name'].lower()=='safefactoryue.exe'
                       and p.pid!=getattr(proc,'pid',-1) for p in psutil.process_iter(['name']))
        proc=None
        if player():raise SystemExit('Player active. QA did not launch.')
        with subprocess.Popen(args,**launch,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL) as proc:
            while proc.poll() is None:
                if player() or time.time()-start>max(500,duration*12):
                    print('Yielding the QA viewport.',flush=True)
                    proc.terminate()
                    proc.wait()
                    break
                try:proc.wait(timeout=1.)
                except subprocess.TimeoutExpired:pass
    print('exit',proc.returncode,'after',round(time.time()-start,2),'seconds',flush=True)
    txt=log.read_text('utf8',errors='ignore') if log.is_file() else ''
    checks=[line.split('SF_CHECK ')[-1] for line in txt.splitlines() if 'SF_CHECK ' in line]
    err=[r.split(']')[-1] for r in txt.splitlines() if re.search(r'Fatal error:|Blueprint Runtime Error|Accessed None|: Error:|SF_CHECK (?:TIMEOUT|WALK_BLOCKED)|SF_PATH_FAILED|SF_FIELD_ERROR|SF_MODEL_FAILED|SF_MISSING|SF_BADGE_MISSING|SF_DOOR_TEMPLATE|LogStreaming: Warning: Failed to load |Couldn.t find file for package|Fatal:|Ensure condition failed|Failed to compile Material|SF_CHECKPOINT_FAILED|SF_SHOT_(?:PART|MISSING|FX_FAILED)|SF_WORK_(?:BAD|FILE|MISSING)|SF_PREVENT_(?:BAD|FAIL)|SF_CAST_FAILED|SF_REPLAY_UNAVAILABLE|SF_(?:CURVE|TREE)_MISSING|SF_(?:POD|OBSTACLE|HAND|CLASP)_FAULT|SF_CRAMPED|SF_SPACE .*cramped=[1-9]',r)]
    print('\n'.join([r.split(']')[-1] for r in txt.splitlines() if re.search('SF_QA |SF_DISTRICT |SF_FIELD_VIEWPORT|SF_ASSESSMENT_DONE|SF_FIELD_IMAGE|SF_SUPPORT',r)])[:1050])
    if err:print('\n'.join(err[:9])[:900])
    result=[q for q in plan if q.get('do')=='snap']
    for row in result:
        p=saved/name/(row['key']+'.png')
        if p.exists() and p.stat().st_mtime>=start-1:
            shutil.copy2(p,output/p.name)
        else:err.append('Missing screenshot '+str(p))
    (output/'summary.txt').write_text('\n'.join(checks+err),'utf8')
    print(len(result),'shots |',len(checks),'assertion points,',len(err),'errors')
    print('\n'.join(checks[:5]+(checks[-2:] if len(checks)>5 else [])))
    if err:print(err[0][:275])
    if proc.returncode or err or not checks or not checks[-1].startswith('END '):
        print('\n'.join(txt.splitlines()[-4:])[:545]);sys.exit(1)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('build');parser.add_argument('name')
    parser.add_argument('--flags',default='-Field');parser.add_argument('--size',default='1280x720')
    parser.add_argument('--seconds',type=int,default=240);parser.add_argument('--fps',type=int,default=24)
    for k in ('sync','refresh','audio'):parser.add_argument('--'+k,action='store_true')
    parser.add_argument('--profile',default='Player')
    parser.add_argument('--launcher',default='')
    cfg=parser.parse_args()
    doc=json.loads((root/'Saved/FieldReview/Tests'/(cfg.name+'.json')).read_text('utf8'))
    test(**vars(cfg),plan=doc['play'],more=doc.get('commands',''))
