"""Packaged motion and obstacle regression for S12, S24 and connected jobs.

Pass a disposable staging archive. Captures play at the game time step and
all prop visibility / latch transitions are verified by the runtime itself.
"""
import sys,os,json,re
from test_field import test,root
from test_field_pp import plan
from test_field_blocking import make,base,review

def rehearse(build,name,width=928,hz=12,sync=False):
    assert re.fullmatch(r'\d{8}-\d{6}',build)
    assert re.fullmatch(r'[A-Za-z0-9]{1,39}',name)
    assert build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    spec=json.loads(sys.stdin.read())
    cameras=spec.pop('_cameras',{})
    spec=dict(sorted(spec.items(),key=lambda pair:int(pair[0])in (6,17,21,24)))
    wanted=make(name,spec,hz)
    action=json.loads((base/(name+'.json')).read_text('utf8'))['play']
    out=plan()[:-2]+action[1:-2]
    out.extend([dict(do='jump',at=[3771.,-9813.,642.],yaw=0,delay=11),
            dict(do='obstacle',at=[4100.,-9813.,642.],key='DeckRun',center=[9018.5,-9813.,675.5],
                 half=[5060.,21.5,33.5],max=33,delay=4),
            dict(do='snap',key='PipeStop',delay=3)])
    if cameras:
        out.extend([dict(do='free',n=1,delay=11),dict(do='quiet',n=1)])
        for key,(eye,to,fov) in cameras.items():
            out.extend([dict(do='cam',fromPt=eye,to=to,fov=fov,delay=8),
                dict(do='snap',key=key,delay=1)])
    out+=action[-2:]
    target=str(width)+'x'+str(round(width*9/32)*2)
    test(out,build,name,'-FieldMenu -FieldLineQA -FieldHandTrace -FieldPointerTrace',
         target,seconds=2150,fps=hz,profile='Equipped',sync=sync)
    p=root/'Saved/Logs'/('Field-'+name+'.log')
    assert review(p,wanted)
    raw=p.read_text('utf8',errors='replace')
    checks=re.findall(r'SF_OBSTACLE (\w+) gap=([.\d]+) r=([.\d]+)',raw)
    assert len(checks)==10 and checks[-1][0]=='DeckRun',checks
    assert all(float(r)-.5<=float(g)<=float(r)+1. for _,g,r in checks),checks
    assert len(re.findall(r'SF_SPACE active=12 checked=([1-9]\d*) .*cramped=0',raw))>=2
    assert 'SF_OBSTACLE_FAULT' not in raw
    print('Clearances in cm',[(k,float(v))for k,v,_ in checks])
    assert all((base/name/(x['key']+'.png')).exists()for x in out if x['do']=='snap')
if __name__=='__main__':
    rehearse(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),'--sync'in sys.argv)
