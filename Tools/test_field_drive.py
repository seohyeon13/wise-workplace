"""G1 campus drive, from the public explore menu or a private completed-five-factories checkpoint."""
import argparse
from pathlib import Path
import json,re
from test_replay_impact import FLAGS,test,root

def run_plan(fps=30,mode='guide',quiet=False,record=False,formal=False,offset=0.,duration=0.):
    q=[]
    def a(op,key='',delay=0,**kw):q.append(dict(do=op,key=key,delay=delay,**kw))
    def seconds(t):return max(0,round(fps*t)-1)
    def wait(t):a('log','wait',seconds(t))
    def shot(key,t=.12):a('snap',key,seconds(t))
    def key(k,t=.06):
        a('down',k)
        a('up',k,seconds(t))
    def view(tag,x,y,z,to=(0.,0.,66.),fov=53.):
        # Positive local x points out the nose; +Y is toward the transfer agent.
        def pt(delta):return [-1208.+delta[1],4594.-delta[0],delta[2]]
        a('cam',fromPt=pt((x,y,z)),to=pt(to),fov=fov,delay=14)
        shot(tag)
    a('log','boot',27)
    if formal:a('resume',delay=22)
    else:a('free',delay=22,n=0)
    a('quiet',n=int(quiet or mode=='studio'))
    if mode=='studio':
        view('Front',725,-524,164,fov=32.)
        view('Passenger',628.230476,311.437483,123.256000,to=(19.,-20.,57.6),fov=32.724823)
        view('Side',44,-792,110,fov=36.)
        view('Rear',-607,-424,209,fov=43.)
        view('Face',512,22,105,to=(154,0,59),fov=43.)
        view('Wheel',214,-223,51,to=(131,-82,47),fov=43.)
        view('Rim',143,-231,43,to=(130.,-86.,35.),fov=52.)
        view('Badge',314,0,55,to=(223,0,49.5),fov=14.)
        view('Back',-519,8,108,to=(-164,0,69),fov=44.)
        for value in (3.,5.,8.,11.):
            a('paintcheck',gain=value,glass=value*.72)
            view('Finish'+str(int(value)),696,-532,148,fov=33.)
        a('player')
        a('quit');return q
    if not formal:
        for keyname in ['Escape','One','Two','One']:
            a('press',keyname,delay=6)
    else:a('log','TransferReady',delay=8)
    if not formal and not record:shot('Places',.12)
    if not formal:a('press','Nine',delay=15)
    a('log','atDoor',26)
    if not record:shot('Park',.07)
    elif mode=='manual':a('record','Park',n=round(fps*1.06))
    if mode=='controls':
        for alt in ['F','Enter','SpaceBar']:
            key(alt,.16)
            a('carcheck','IgnoreOnFoot'+alt,n=0)
        wait(1.55)
    key('E')
    if record:
        a('record','Board',n=round(fps*5.29))
    else:
        wait(1.22)
        shot('WalkToCar',.71)
        shot('Open',.57)
        shot('Threshold',.39)
        shot('Sit',.60)
        shot('Close',.68)
        shot('Wheel',.71)
    a('carcheck','Boarded',n=3)
    if mode=='controls':
        key('F',.21)
        a('carcheck','IgnoreFInside',n=3)
        key('V',.34);shot('InCab')
        key('V',.36);shot('High')
        key('V',.35)
        a('down','S',seconds(.43))
        a('up','S')
        a('down','SpaceBar',seconds(.31))
        a('up','SpaceBar')
        a('down','W',seconds(.76))
        a('up','W')
        a('down','SpaceBar',seconds(.48))
        a('up','SpaceBar')
        key('Escape',.14);shot('Pause')
        key('Escape')
        key('R',.34)
        key('E',1.1);shot('Leave',1.77)
        a('carcheck','Left',n=0)
        shot('Foot',.11)
        key('E',3.14)
        a('carcheck','BackIn',n=3)
        a('down','W',seconds(7.3))
        a('carcheck','VisibleRail',n=3,minY=3190,maxY=3280,blocked=True)
        shot('Blocked')
        a('up','W')
        key('R',.28)
        shot('Recovered')
        a('carcheck','Reset',n=3)
    elif mode=='detour':
        # Drive out, release steering assistance, ignore the turn and follow
        # the other branch until the visible construction barrier.
        a('down','G');a('down','W',seconds(13.21))
        a('up','G')
        shot('WrongRoad',10.4)
        a('carcheck','NotYard',n=3,minY=12400,maxY=15000,minX=-245,maxX=-71)
        shot('Roadworks',7.22)
        a('carcheck','RealBarrier',n=3,minY=15700,maxY=16500,blocked=True)
        a('up','W')
        key('R',.45)
        a('carcheck','BackAtG1',n=3,minY=4593,maxY=4595)
        shot('BackAtG1')
    elif mode=='manual':
        # W/D/A only. The test turns the wheel in real time, without
        # supplying a destination transform or steering assistance.
        def stretch(name,frames):
            if record:a('record',name,n=frames)
            else:a('snap',name,frames-1)
        a('down','W')
        stretch('Roll',seconds(offset or 2.64))
        a('down','D')
        stretch('Arc',seconds(duration or 4.08))
        a('up','D')
        stretch('Lane',round(1.25*fps))
        a('press','V')
        stretch('Cabin',round(2.05*fps))
        a('press','V')
        stretch('High',round(1.14*fps))
        a('press','V')
        stretch('Exit',seconds(7.90)-round(1.25*fps)-round(2.05*fps)-round(1.14*fps)-3)
        a('down','D')
        stretch('Right',seconds(59/30))
        a('up','D')
        stretch('Street',seconds(306/30))
        a('down','A')
        stretch('Left',seconds(59/30))
        a('up','A')
        stretch('Approach',seconds(5.02))
        stretch('Entry',round(4.09*fps))
        a('up','W')
    else:
        a('down','G')
        a('down','W')
        if record:
            a('record','Road',n=round(fps*39.))
        else:
            wait(1.83);shot('PickUp',1.32)
            shot('TurnIn',1.76);shot('Round',2.12);shot('LineUp',1.23)
            shot('Exit',1.33);shot('Barrier',1.18);shot('Through',1.46)
            shot('Gate',.85);shot('Cross',1.8)
            a('carcheck','OutsideG1',n=3)
            shot('Right',1.1);shot('Street',2.2)
            if mode=='roadstop':
                a('up','W');a('up','G')
                a('down','SpaceBar',seconds(1.15))
                a('up','SpaceBar')
                shot('OutsideStop',.3)
                key('E',2.6)
                a('carcheck','OutsideFoot',n=0)
                shot('OutsideFoot',.35)
                key('E',4.)
                a('carcheck','OutsideBack',n=3)
                a('down','G');a('down','W')
                a('press','V')
            shot('Public',2.64);shot('Yard',2.46);shot('Turn',2.47)
            shot('Left',1.98);shot('Entry',2.09);shot('Entrance',1.76)
            a('carcheck','BeforeY1',n=3)
            shot('ShipArm',1.1);shot('Y1',1.14);shot('InGate',.66);shot('Fade',.78)
            wait(3.62)
        a('up','W')
        a('up','G',seconds(.57))
    if mode not in ('controls','studio','detour'):
        a('carcheck','Shipyard',n=6,yard=True)
        if record:
            a('record','Parked',n=round(1.2*fps))
            a('down','E')
            a('record','Leave',n=round(3.1*fps))
            a('up','E')
        else:
            shot('Arrival',.43)
            a('down','W',seconds(.8))
            a('up','W')
            a('carcheck','StillParked',n=6,yard=True)
            key('V',.32);shot('ParkCabin')
            key('V',.32);shot('ParkHigh')
            key('V',.25)
            key('E',.94);shot('LeavePort',.28)
            shot('OutPort',1.65)
        a('carcheck','WalkPort',n=0,yard=True)
        shot('FootPort',.17)
        if formal and not record:
            a('hike','AssignedSite',max=5701,jam=98)
            shot('AssignedSite',.28)
    a('log','EndDrive')
    a('quit')
    return q

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('build')
    ap.add_argument('name')
    ap.add_argument('--mode',choices=['guide','manual','controls','studio','roadstop','detour'],default='guide')
    ap.add_argument('--fps',type=int,default=30)
    ap.add_argument('--offset',type=float,default=0.)
    ap.add_argument('--duration',type=float,default=0.)
    ap.add_argument('--size',default='1280x720')
    ap.add_argument('--scale',type=int,default=70)
    ap.add_argument('--profile')
    for flag in ('quiet','formal','record','audio'):ap.add_argument('--'+flag,action='store_true')
    o=ap.parse_args()
    base=FLAGS.replace('-FieldMovies ','').replace('r.ScreenPercentage=72','r.ScreenPercentage='+str(o.scale)).replace('r.Streaming.MipBias=2','r.Streaming.MipBias=1')
    if o.formal:
        # An isolated copy of the rehearsal checkpoint; never use the browser's active slot.
        slot=o.profile or o.name
        assert re.fullmatch('[a-zA-Z0-9_-]{1,55}',slot)
        target=root/'Saved/FieldReview'/slot/'Saved/Field/QATraining.json'
        if not target.exists():
            template=root/'Saved/FieldReview/FourKit/Saved/Field/QATraining.json'
            doc=json.loads(template.read_text('utf8'))
            assert doc['stage']==5 and len(doc['completed'])==6
            doc.update(stage=4,completed=doc['completed'][:5],current=dict(site=5,id=0,mask=0,trail=[]))
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_text(json.dumps(doc,ensure_ascii=False),'utf8')
        assert json.loads(target.read_text('utf8'))['stage']==4
        base+=' -FieldPersistQA'
    test(run_plan(o.fps,o.mode,o.quiet,o.record,o.formal,o.offset,o.duration),o.build,o.name,
        flags=base,size=o.size,fps=o.fps,profile=o.profile or o.name,seconds=210,audio=o.audio)
