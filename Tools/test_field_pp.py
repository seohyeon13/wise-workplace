"""Reproduce the PP tray collision on a packaged build with forward input.
Run this using a local QA profile, e.g. python Tools/test_field_pp.py ARCHIVE.
Do not pass the end user save or any sync flag to this check.
"""
import re,sys
from test_field import test,root

# Positions relative to the S12 machine. The tester starts in the clear,
# then moves toward the tray under the actual character movement component.
APPROACH={
    "Front":((-46,473),(-46,232),-90),
    "Lip":((-20,474),(-20,201),-90),
    "Seam":((12,474),(12,211),-90),
    "Corner":((140,357),(-136,268),-157),
    "Right":((121,284),(-176,284),180),
    "Side":((115,247),(-186,247),180)}
def pos(q):return [q[0]-11046.,q[1]-10289.,q[2] if len(q)>2 else 0.]
def plan():
    steps=[dict(do="log",key="Begin",delay=24),dict(do="drill",n=12,delay=14),
           dict(do="enter",key="gate",delay=12),dict(do="align",key="worker",delay=12),
           dict(do="clearance"),dict(do="snap",key="Worker",delay=5)]
    for working in (True,False):
        for name,(entry,goal,yaw) in APPROACH.items():
            if working and name not in ("Front","Lip","Seam"):continue
            key=("Duty" if working else "Clear")+name
            steps.extend([dict(do="jump",at=pos(entry),yaw=yaw,delay=11),
                dict(do="obstacle",at=pos(goal),key=key,center=pos((-158.,253.75,54.25)),
                     half=[210.5,93.25,54.25],max=36,delay=10),dict(do="snap",key=key,delay=3)])
        if working:
            steps.extend([dict(do="align",key="worker",delay=12),dict(do="press",key="E",delay=26),
                dict(do="press",key="One",delay=7),dict(do="answer",n=0,delay=4),
                dict(do="await",page=10,max=266,delay=3),dict(do="press",key="E",delay=11),
                dict(do="clearance")])
    return steps+[dict(do="log",key="EndCheck"),dict(do="quit")]
# Test real input as well as the directional obstacle probes. Jump in the
# plan below places a test pawn at a start point only. The airborne movement
# is triggered by SpaceBar, with the regular controller running the entire way.
MOVES=[
    ('Reverse','S',90.,-32.,465.),
    ('BackStep','S',90.,-19.,473.),
    ('Walk','W',-90.,-19.,495.),
    ('Across','D',180.,-10.,471.),
    ('SideStep','D',180.,-18.,465.),
    ('Crouch','W',-90.,-14.,473.),
    ('First','W',-90.,-27.,473.),
    # The tool cart runs from y 598.5 through 665.5. Start both sprint
    # tests in the unobstructed aisle on the tray side of that cart.
    ('RunW','W',-90.,-21.,551.),
    ('RunArrow','Up',-90.,-23.,554.),
    ('Leap','W',-90.,-29.,467.)]
def keys():
    items=[dict(do='log',key='Home',delay=24),dict(do='drill',n=12,delay=12),
           dict(do='enter',key='gate',delay=13),dict(do='quiet',n=1)]
    def add(cmd,key='',d=0,**kwargs):items.append(dict(do=cmd,key=key,delay=d,**kwargs))
    def tap(code):add('down',code,1);add('up',code,14)
    def still(tag,a,b,fov):
        add('cam',d=5,fromPt=pos(a),to=pos(b),fov=fov)
        add('snap',tag,1)
        add('player',d=4)
    for label,key,yaw,x,y in MOVES:
        add('jump',at=pos((x,y,0.)),yaw=yaw,d=15)
        option='V' if label in ('First','BackStep','SideStep') else 'C' if label=='Crouch' else None
        if option:tap(option)
        add('log',label+'Begin')
        if label.startswith('Run'):
            add('down',key)
            add('up',key)
        # The unfocused third-person S input rotates the body first. Sample
        # actual travel only after the turn. V + S keeps the back to the lip.
        add('down',key,12 if label=='Reverse' else 7)
        add('speed',label)
        if label=='Leap':add('down','SpaceBar',2)
        for j in range(18):add('log',label+'Sample'+str(j),1)
        if label=='Leap':add('up','SpaceBar')
        add('speed',label+'Brake')
        add('pose',label,2)
        add('up',key,14)
        add('log',label+'Finish',1)
        add('snap',label,2)
        if option:tap(option)
        if label in ('Reverse','BackStep','Walk','SideStep','Leap'):
            still(label+'Profile',(x-228.,399.,154.),(x,342.,98.),53.)
            if label=='BackStep':
                still(label+'Overhead',(x+10.,542.,307.),(x,343.,105.),51.)
                still(label+'Face',(x,535.,211.),(x,342.,93.),54.)
            else:still(label+'Overhead',(x+53.,566.,294.),(x,345.,98.),51.)
    add('log','Finished');add('quit')
    return items
def inspect_inputs(raw):
    def find(key):
        hit=re.search(r'SF_CHECK '+key+r' act=12 .+?X=([-\d.]+) Y=([-\d.]+) Z=([-\d.]+)',raw)
        assert hit,key
        return [float(hit[1])+11046.,float(hit[2])+10289.,float(hit[3])]
    for name,key,yaw,x,y in MOVES:
        a=find(name+'Begin');b=find(name+'Finish')
        samples=[find(name+'Sample'+str(i)) for i in range(18)]
        speed=re.search(r'SF_CHECK SPEED '+name+r' actual=([\d.]+) cap=([\d.]+) sprint=(\d+)',raw)
        stopped=re.search(r'SF_CHECK SPEED '+name+r'Brake actual=([\d.]+)',raw)
        # Physical collision at the outer rim of the drip channel.
        gaps=[q[1]-347. for q in samples+[b]]
        assert min(q[1]-323.57 for q in samples+[b])>56.,name
        print(name,'drift',round(b[0]-x,2),'travel',round(a[1]-b[1],2),'speed',speed.groups() if speed else '?',
              'max Z',round(max(z for u,v,z in samples),1),'minimum clearance',round(min(gaps),3))
        assert abs(a[0]-x)<1. and abs(b[0]-x)<1. and abs(a[1]-y)<1. and a[1]-b[1]>70.
        assert min(gaps)>=33.65 and max(gaps[-3:])<35.
        assert stopped and float(stopped[1])<1. and speed and float(speed[1])>35.
        if name.startswith('Run'):assert speed[3]=='1' and float(speed[1])>380.
        if name=='Leap':
            assert any(z>139. and v-347.<35 for u,v,z in samples) and b[2]<93.
        if name in ('First','BackStep','SideStep'):
            assert 'SF_CHECK CAMERA '+name+' first=1' in raw
        if name in ('BackStep','SideStep'):
            heading=float(re.search(r'SF_CHECK '+name+r'Sample12 .+?yaw=([-\d.]+)',raw)[1])
            assert abs((heading-yaw+180.)%360.-180.)<1.,heading
        if name=='Crouch':assert 'SF_CHECK CAMERA Crouch first=0 crouch=1' in raw
    print('All',len(MOVES),'controller approaches passed')

def play_input(build,name='CheckTrayKeys'):
    assert build not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    test(keys(),build,name,flags='-FieldMenu -FieldLineQA',size='1056x594',fps=24,
         profile='TrayContact',seconds=390)
    inspect_inputs((root/f'Saved/Logs/Field-{name}.log').read_text('utf8',errors='ignore'))

if __name__=="__main__":
    assert sys.argv[1] not in (root/'Play-SafeFactory.cmd').read_text('ascii')
    if '--controls' in sys.argv:
        play_input(sys.argv[1]);sys.exit(0)
    name="CheckTray"
    test(plan(),sys.argv[1],name,flags="-FieldMenu -FieldLineQA",size="1152x648",fps=18,
         profile="TrayContact",seconds=495)
    log=(root/("Saved/Logs/Field-"+name+".log")).read_text("utf8",errors="ignore")
    checks=re.findall(r"SF_OBSTACLE (\w+) gap=([.\d]+) r=([.\d]+)",log)
    assert len(checks)==9,checks
    assert all(float(r)-.5<=float(g)<=float(r)+1. for _,g,r in checks)
    assert len(re.findall(r"SF_SPACE active=12 checked=[1-9]\d* .*cramped=0",log))==2
    print("Tray approaches",len(checks),"min/max (cm)",min(float(g) for _,g,_ in checks),max(float(g) for _,g,_ in checks))
