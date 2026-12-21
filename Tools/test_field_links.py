"""Run real capsule traversal and the all-pairs route audit on a packaged campus."""
import argparse
import csv
import json
import re
from test_replay_impact import FLAGS, root, test


def export_distances(journeys):
    """Keep the historical speed comparison separate from the live course data."""
    path = root/'Review/Travel/Walkways.csv'
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        out = csv.writer(stream, lineterminator='\n')
        out.writerow(('출발', '도착', '거리(m)', '실외 가속 구간(m)'))
        for source, target, length, outdoor in sorted(journeys):
            out.writerow(('정문' if int(source) == 0 else 'S'+source, 'S'+target, length, outdoor))
    print('Saved', path)


def time_gate(build, name, campus, flags):
    """Time the same 30 m forward input in both baseline and current builds."""
    fps=20
    steps=[]
    def add(op,key='',delay=0,**kw):
        steps.append(dict(do=op,key=key,delay=delay,**kw))
    add('log','Ready',24)
    add('free',delay=24)
    add('await','Exploring',page=0,max=150)
    for gait,seconds in [('Walk',20),('Run',8)]:
        add('go','Gate',20)
        add('look',yaw=-90,pitch=-9,delay=10)
        add('speed',gait+'Start')
        if gait=='Run':
            add('down','W',1)
            add('up','W',1)
        add('down','W')
        for i in range(1,fps*seconds+1):
            add('speed',gait+str(i))
        add('up','W',20)
        add('speed',gait+'Stop')
    add('quit')
    test(steps,build,name,profile=name,flags=flags,fps=fps,size='960x540',seconds=125)
    text=(root/'Saved/Logs'/('Field-'+name+'.log')).read_text('utf8',errors='ignore')
    samples={k:(float(v),int(x),int(y)) for k,v,x,y in re.findall(
        r'SF_CHECK SPEED (\w+) actual=([\d.]+).*?xy=(-?\d+),(-?\d+)',text)}
    for gait,seconds in [('Walk',20),('Run',8)]:
        _,x,y=samples[gait+'Start']
        placed=[samples[gait+str(i)] for i in range(1,fps*seconds+1)]
        assert max(abs(s[1]-x) for s in placed)<3 and samples[gait+'Stop'][0]<1.
        # Each 'speed' op is sampled in one rendered frame. The first
        # press and release of the double tap each last two more frames.
        first=next(i for i,s in enumerate(placed,1) if y-s[2]>=3000)
        elapsed=(first+(4 if gait=='Run' else 0))/fps
        peak=max(s[0] for s in placed)
        expected=(310.,750.) if campus.get('travelLanes') else (164.,462.)
        assert abs(peak-expected[gait=='Run'])<1.,(gait,peak)
        print(f'{build} {gait}: 30 m in {elapsed:.2f} s, top speed {peak:.1f} cm/s')


def plan(campus, routing=True):
    steps=[]
    def add(op,key='',delay=2,**kw):
        steps.append(dict(do=op,key=key,delay=delay,**kw))
    def walk(label,x,y):
        add('walk',label,3,at=[x,y,0],max=720,tolerance=35)
    def view(label,yaw):
        add('look',yaw=yaw,pitch=-9,delay=10)
        add('snap',label)
    add('log','Ready',22)
    add('free',delay=24)
    add('await','Exploring',page=0,max=150)
    if routing:
        add('routes')
    add('press','M',7)
    add('snap','Map')
    add('press','M',7)
    add('await','Back',page=0,max=60)
    # Only initial placement uses the established tour stops. Every
    # threshold crossing below is subject to the normal capsule collision.
    add('go','B2',14)
    view('MillFront',-90)
    walk('NorthInside',-12770,-2825)
    view('NorthExit',-90)
    walk('NorthOutside',-12770,-3570)
    add('walk','F1',5,max=480,tolerance=45)
    view('Recycling',-90)
    add('go','B2',14)
    walk('CrossAisle',-12770,1605)
    view('EastAisle',0)
    walk('EastInside',-10032,1605)
    view('EastExit',0)
    walk('EastOutside',-9340,1605)
    add('walk','A1',6,max=480,tolerance=45)
    view('PressApproach',0)
    for code in ('F2','F3','A1A','Harbour'):
        add('go',code,12)
        view(code,campus['anchors'][code]['yaw'])
    add('go','Gate',12)
    add('look',yaw=-90,pitch=-10,delay=4)
    add('down','W',42)
    add('speed','OutdoorWalk')
    add('up','W',19)
    add('speed','Released')
    add('log','Done')
    add('quit')
    return steps


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('build')
    ap.add_argument('name')
    modes=ap.add_mutually_exclusive_group()
    modes.add_argument('--walk-only',action='store_true')
    modes.add_argument('--pace-only',action='store_true')
    modes.add_argument('--export-distances',action='store_true',
                       help='Write the current course distances after a successful full audit')
    args=ap.parse_args()
    bank=root/'Builds'/args.build/'Windows/SafeFactoryUE/Content/FieldData'
    campus=json.loads((bank/'Campus.json').read_text('utf8'))
    flags=FLAGS.replace('-FieldMovies ','')+' -FieldAllPairs -FieldTravelQA'
    if args.pace_only:
        time_gate(args.build,args.name,campus,flags)
        raise SystemExit(0)
    test(plan(campus,not args.walk_only),args.build,args.name,profile=args.name,
         flags=flags,fps=16,size='1280x720',seconds=360)
    log=(root/'Saved/Logs'/('Field-'+args.name+'.log')).read_text('utf8',errors='ignore')
    if not args.walk_only:
        check=re.search(r'SF_ROUTE_CHECK routes=(\d+).*',log)
        assert check and int(check[1])>24*23
        print(check[0])
        journeys=re.findall(r'SF_TRIP (\d+)\.(\d+) meters=([\d.]+) lane=([\d.]+)',log)
        numbers={s['number'] for s in campus['stations']}
        expected={(i,j) for i in numbers|{0} for j in numbers if i!=j}
        assert len(journeys)==len(expected)
        assert {(int(i),int(j)) for i,j,_,_ in journeys}==expected
        assert all(0.<=float(lane)<=float(length) for _,_,length,lane in journeys)
        mean=lambda col:sum(float(t[col]) for t in journeys)/len(journeys)
        print(f'{len(journeys)} journeys, mean {mean(2):.1f} m, {mean(3):.1f} m on outdoor lanes')
    for step,expected in [('OutdoorWalk',310.),('Released',0.)]:
        m=re.search('SF_CHECK SPEED '+step+r' actual=([\d.]+)',log)
        assert m and abs(float(m[1])-expected)<1.,(step,m[1] if m else 'absent')
    if args.export_distances:
        export_distances(journeys)
