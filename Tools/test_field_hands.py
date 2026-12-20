"""Run every intervention in an isolated copy with per-frame ownership checks."""
import argparse,json,re,sys,collections,subprocess
from pathlib import Path
from field_motion_reel import jobs,take,event

root=Path(__file__).resolve().parents[1]
base=root/'Saved/FieldReview/Tests'

def series(name,cases,fps,shots=False):
    db=jobs();ops=[event('log','Home',21)]
    wanted=set()
    for case in cases:
        n=abs(case)
        tag=f'S{n:02d}'+('Alt' if case<0 else '')
        blob=db[n]
        acts=blob['objects']
        plan,_=take(n,acts,fps,set(),case<0)
        for op in plan:
            token=op.get('n',-1)
            if op['do']=='tap':
                if shots:ops.append(event('snap',f'{tag}Aim{token:02d}',delay=0))
                wanted.add((n,token))
            if op['do']=='align' and op.get('key')=='worker':
                if shots:ops.append(event('snap',f'{tag}Work'+str(len(ops)),delay=1))
            if op['do']=='await' and op.get('key','').startswith(f'S{n:02d}-'):
                i=int(op['key'].split('-')[1])
                a=acts[i]
                length=(a['frames']-1)/30.
                if shots and not a['take']:
                    cross=a.get('switchAt',a.get('transfer',.5))
                    epoch=min(.88,max(.24,cross))*length
                    for step,ts in enumerate([max(.17,epoch-.23),epoch+.115,length+.22]):
                        suffix=f'{tag}Act{i:02d}P{step}'
                        ops.append(event('grip',suffix,t=ts,max=530,delay=0))
                        ops.append(event('snap',suffix,delay=0))
            ops.append(op)
        if shots:
            x,y,z=blob['lead']
            a,b,c=blob['report']
            dx,dy=a-x,b-y;mag=max(1.,(dx*dx+dy*dy)**.5)
            ops.extend([event('cam',delay=9,fromPt=[x+dx*440/mag,y+dy*440/mag,z+146],to=[x,y,z+151],fov=56.),
                        event('snap',tag+'Chief',delay=1),event('player',delay=3)])
        ops.append(event('log',tag+'All',1))
    ops.append(event('quit'))
    (base/(name+'.json')).write_text(json.dumps(dict(play=ops)),encoding='utf8')
    return wanted

def review(path,wanted):
    raw=path.read_text('utf8',errors='replace')
    issues=[s for s in raw.splitlines() if re.search('SF_(HAND_FAULT|CLASP_FAULT|HAND_BLOCK|MODEL_FAILED)|TIMEOUT_|Fatal error',s)]
    seen=collections.Counter()
    fixed=collections.Counter()
    gripped=collections.Counter()
    verified=0
    for n,slot,j,t,mask,checks,done in re.findall(r'SF_HAND_FRAME S(\d+) token=(\d+) frame=(\d+) t=([\d.]+) mask=(\d+) checked=(\d+) commit=(\d+)',raw):
        piece=(int(n),int(slot))
        seen[piece]+=1;verified+=int(checks)
        if int(done):fixed[piece]+=1
        else:gripped[piece]+=1
    finished={(int(n),int(t)) for n,t in re.findall(r'SF_HAND_END S(\d+) token=(\d+)',raw)}
    clasp=re.findall(r'SF_CLASP S(\d+) token=(\d+) t=([\d.]+) loose=(\d) case=(\d) bow=(\d) fixed=(\d) commit=(\d)',raw)
    latch=sorted({int(x[0]) for x in clasp})
    data=jobs()
    pickups={key for key in wanted if data[key[0]]['objects'][key[1]]['take']}
    # UE logs the frame in the second pair of brackets. Compare every event,
    # including duplicate item types, instead of inferring success from a later slot.
    def frames(event,flag):
        pattern=rf'\]\[\s*(\d+)\]LogTemp: Display: SF_HAND_{event} S(\d+) token=(\d+) {flag}=1\b'
        return [(int(n),int(i),int(f)) for f,n,i in re.findall(pattern,raw)]
    starts=frames('USE','take')
    ends=frames('END','pick')
    if starts!=ends:issues.append('Pickup did not finish in its input frame')
    immediate={(n,i) for n,i,_ in ends}
    if pickups&seen.keys():issues.append('Animated pickups: '+str(sorted(pickups&seen.keys())))
    for n,i,x,y in re.findall(r'SF_POINTER_TOP S(\d+) mode=0 token=(\d+) .*? tag=X=([-\d.]+) Y=([-\d.]+)',raw):
        if (int(n),int(i)) in pickups and (float(x),float(y))!=(-999.,-999.):
            issues.append(f'Unexpected pickup arrow S{n} token={i}')
    missing=sorted((pickups-immediate)|((wanted-pickups)-(fixed.keys()&gripped.keys()&finished)))
    print(path.stem,'checked',len(seen),'motions and',len(immediate),'instant pickups of',len(wanted),'actions,',sum(seen.values()),'frames,',verified,'checks,',len(clasp),'clasp frames',latch,'missing',missing,'issues',len(issues),flush=True)
    if issues:
        print(*issues[:8],sep='\n')
        print(*collections.Counter(re.sub(r' t=[\d.]+','',s[s.index('SF_'):] if 'SF_' in s else s) for s in issues).most_common(14),sep='\n')
    return not missing and not issues

def run(build,name,cases,fps,size,shots,sync,refresh,read):
    assert re.fullmatch('[a-zA-Z0-9_-]{1,58}',name)
    assert all(1<=n<=24 or n==-6 for n in cases)
    if read:
        from field_motion_reel import ordered
        data=jobs()
        desired={(abs(n),a['token']) for n in cases for a in ordered(abs(n),data[abs(n)]['objects'],n<0)}
    else:
        desired=series(name,cases,fps,shots)
        flags='-FieldMenu -FieldLineQA -FieldHandTrace'+(' -FieldPointerTrace' if shots else '')
        cmd=[sys.executable,'-B','Tools/test_field.py',build,name,'--flags='+flags,'--fps='+str(fps),
             '--size='+size,'--seconds='+str(219+186*len(cases))]
        if sync:cmd.append('--sync')
        if refresh:cmd.append('--refresh')
        result=subprocess.run(cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        if result.returncode:print(result.stdout.decode('utf8','replace')[-1337:])
    log=root/'Saved/Logs'/('Field-'+name+'.log')
    if not log.is_file() or not review(log,desired):return 1
    return 0 if read else result.returncode
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('build');ap.add_argument('name')
    ap.add_argument('cases',type=int,nargs='+')
    ap.add_argument('--fps',type=int,default=15);ap.add_argument('--size',default='992x558')
    for name in ['shots','sync','refresh','read']:ap.add_argument('--'+name,action='store_true')
    sys.exit(run(**vars(ap.parse_args())))
