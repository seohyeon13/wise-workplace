"""S12 roller discharge, shutdown and disabled replay key regression in a QA profile.
Use a packaged build with the current field runtime, no user saves or sync.
"""
from test_field import root,test
from test_field_pp import pos
from field_motion_reel import jobs,take
import re,sys

def plan(fps):
    route,_=take(12,jobs()[12]['objects'],fps,set(),False)
    ops=[dict(do='log',key='Start',delay=24)]
    def do(cmd,key='',d=1,**kw):ops.append(dict(do=cmd,key=key,delay=d,**kw))
    def watch(tag,num=1):
        for i in range(num):do('discharge',tag+str(i),0)
    def cam(key,a,b,f):
        do('cam',d=7,fromPt=pos(a),to=pos(b),fov=f)
        do('snap',key,3)
    def snaps(tag):
        do('quiet',d=1,n=1)
        for k,eye,aim,fov in (
            ('Close',(-128.,377.,146.),(-193.,231.,121.),49.),
            ('Wide',(-231.,441.,166.),(-239.,251.,118.),59.),
            ('Cut',(-74.,359.,161.),(-77.,275.,106.),42.),
            ('Feed',(-219.,193.,533.),(-175.,-8.,384.),65.),
            ('Wet',(-995.,416.,291.),(-815.,145.,141.),54.),
            ('Lip',(-949.,416.,159.),(-817.,294.,123.),51.),
            ('Water',(-793.,222.,229.),(-823.,148.,141.),69.)):
            cam(tag+k,eye,aim,fov)
        do('player',d=4);do('quiet',d=2,n=0)
    for op in route:
        ops.append(op)
        if op['do']=='enter':
            do('await','Entry',page=18,max=180)
            watch('Film',5)
            do('press','Tab',5)
            do('await','Before',page=19,max=180)
            do('press','E',17)
            do('await','Menu',page=0,max=180)
            do('log','View')
            do('snap','Landing',2)
            do('roster')
            watch('Run',24)
            snaps('Run')
        if op['do']=='tap' and op['n']==4:
            do('grip','Switch',0,t=.71,max=260)
            watch('Switch',round(3.6*fps))
        if op['do']=='checkhand' and op['n']==4:break
    assert ops[-1]['do']=='checkhand' and ops[-1]['n']==4
    do('log','Stopped',round(2.1*fps))
    watch('Off',18)
    snaps('Off')
    do('press','R',13)
    do('await','NoReplay',page=0,max=45)
    watch('NoReplay',10)
    do('press','Tab',7)
    do('await','Back',page=0,max=196)
    watch('Return',24)
    do('roster')
    do('log','EndCheck')
    do('quit')
    return ops

def verify(name,fps):
    raw=(root/'Saved/Logs'/('Field-'+name+'.log')).read_text('utf8',errors='replace')
    assert 'SF_CHECK TIMEOUT' not in raw and 'SF_BADGE_MISSING' not in raw
    assert 'SF_REPLAY_END id=12' in raw and 'recap=1' not in raw
    p=r'SF_DISCHARGE (\w+?)\d+ streams=(\d+) live=(\d+) falling=(\d+) spin=(\d+) v=([\d.]+) error=([\d.]+) dz=([\d.]+) dy=([\d.]+)'
    stages={}
    for tag,total,live,fall,spin,v,err,dz,dy in re.findall(p,raw):
        active=int(live)
        assert int(total)==38 and float(err)<.04 and float(dz)<60. and float(dy)<61.
        if tag in ('Film','Run'):
            assert active>0 and float(v)>.99 and int(fall)>0 and int(spin)>0
        if tag in ('Off','NoReplay','Return'):assert active==0 and float(v)==0.,tag
        stages.setdefault(tag,[]).append((active,float(v),float(dz),float(dy)))
    assert {k:len(v) for k,v in stages.items()}==dict(Film=5,Run=24,Switch=round(3.6*fps),Off=18,NoReplay=10,Return=24)
    pipe=(r'SF_RINSE (\w+?)\d+ total=(\d+) floating=(\d+) draining=(\d+) falling=(\d+) submerged=(\d+) '
          r'x=([\d.]+) y=([\d.]+) z=([\d.]+) lift=([\d.]+) travel=([\d.]+) crests=(\d+)')
    flows={}
    for tag,all_,rafts,slope,drops,buried,x,y,z,h,sum_,crests in re.findall(pipe,raw):
        assert int(all_)==39 and int(all_)==sum(map(int,(rafts,slope,drops,buried)))
        assert float(x)<16. and float(y)<956. and float(z)<=38. and float(h)<.18
        assert int(rafts)>25,tag
        if tag in ('Off','NoReplay','Return'):
            assert int(slope)==int(drops)==int(crests)==0
        if tag=='Run':
            assert int(crests)==12
        flows.setdefault(tag,[]).append((float(sum_),int(slope),int(drops)))
    assert {k:len(v)for k,v in flows.items()}=={k:len(v)for k,v in stages.items()}
    for tag in ('Off','NoReplay','Return'):
        assert len({r[0] for r in flows[tag]})==1,tag
    work=flows['Run']
    assert sum(x[1] for x in work)>0 and sum(x[2] for x in work)>0
    assert len({r[0] for r in flows['Run']})>=22
    print('Water',sum(map(len,flows.values())),'frames, 39 groups, draining',sum(x[1]for x in work),
          'falling',sum(x[2] for x in work),'coast and stop verified through R and Tab')
    coast=stages['Switch']
    assert any(.12<m[1]<.89 for m in coast)
    assert all(a[1]>=b[1] for a,b in zip(coast,coast[1:]))
    for k,r in stages.items():
        print(k,len(r),'frames, clusters',min(i[0]for i in r),max(i[0]for i in r),
              'speed',r[0][1],r[-1][1],'max distance',max(i[2]for i in r),max(i[3]for i in r))

if __name__=='__main__':
    build,name=sys.argv[1:3]
    assert re.fullmatch(r'\d{8}-\d{6}',build) and build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    assert re.fullmatch('[A-Za-z0-9]{2,36}',name)
    fps=18
    if '--report'not in sys.argv:
        test(plan(fps),build,name,'-FieldMenu -FieldMovies -FieldLineQA -FieldHandTrace -FieldPointerTrace',
            '1024x576',seconds=660,fps=fps,profile='FlakeWatch',refresh='--refresh' in sys.argv)
    verify(name,fps)
