"""Consolidate world, contact and packaged user input checks for the playable site."""
from pathlib import Path
import json,re,math
root=Path(__file__).resolve().parents[1]
def read(path):return json.loads((root/path).read_text('utf8'))
def packaged(build,site,world):
    base=root/'Builds'/build/'Windows'
    folder=root/'Review'/('Operator-'+build)/'Campus'
    for script,name in [('Play-Windows','Play-SafeFactory'),('Play-Campus','Play-Campus')]:
        assert (base/(name+'.cmd')).read_bytes()==(root/'Tools'/(script+'.cmd')).read_bytes()
    assert (world['revision'],world['portals'],world['access'])==(site['revision'],site['portals'],site['access'])
    assert set(('BP_YardDoor','M_SiteRadarY01','T_SiteRadarY01','T_SiteCodesY01')).issubset(world['assets'])
    from verify_radar import validate
    radar=validate(build)
    controls=read('Review/Campus-Inputs.json')
    assert len(controls)==13 and all(row['pass'] for row in controls.values())
    assert controls['crouchHoldTurn']['pulse']==1
    assert controls['gateRestoresClosed']['gap']==0. and controls['reverseClosing']['gap']==1.
    assert len(world['objects'])==len(site['objects']) and len(world['motion'])==7
    assert world['area_m2']>28000 and world['directoryCount']==10
    assert len(world['access'])==9 and set(world['access'])==set(world['doors'])
    assert len(world['materials'])==11
    trace=read('Review/Campus-Passage.json')
    assert trace['passed'] and not trace['failed'] and trace['gripMaxCm']<1.25 and trace['drift']<.001
    assert len(trace['doors'])==18 and len(trace['routes'])==19 and len(trace['boundaries'])==16
    assert all(x['passed'] and x['errorCm']<61. for x in trace['doors']+trace['routes'])
    assert all(x['blocked'] for x in trace['boundaries'])
    hands=read('Review/Campus-Entrances.json')
    assert hands['passed'] and not hands['failed'] and hands['maxPanelError']<.1 and hands['allClosed']
    assert set(hands['entries'])==set(world['access'])
    total=0;resolution=0
    for k,r in hands['entries'].items():
        for view in ('Body','Eye'):
            name=k+view
            assert 23.<r[name+'Stop']<130.
            for action in ('Open','Close'):
                rec=r[name+action]
                status=action=='Open'
                assert rec['opened']==status and rec['active'] and rec['reached']
                assert rec['maxCm']<4. and rec['alpha']>.96 and len(rec['samples'])>=6
                total+=1
                for item in rec['samples']:
                    if .50<=item['age']<=.85:
                        assert math.dist(item['grip'],item['panel'])<4.
                        assert math.dist(item['target'],item['panel'])<.05
                        resolution+=1
    assert total==36 and resolution>=285
    files={
        'Live':'westReady westHand westOutside',
        'Entrance':'gate plan back gateEye',
        'Inside':'ready align reach grasp slide release open outside',
        'Outside':'front reachEye graspEye slideEye releaseEye openEye insideEye',
        'Exit':'opened button closing closed',
        'Walk':'occupied crossing',
        'Map':'start planShop campus garden',
        'Assembly':'assemblyFront assemblyHand assembly',
        'Office':'officeHand officeSlide lobby',
        'Press':'hold5 hold6'}
    logs=[]
    pics=[]
    for section,keys in files.items():
        path=root/'Saved/Logs'/f'Operator-{build}-Yard{section}.log'
        log=path.read_text('utf8',errors='replace')
        assert 'LogExit: Exiting.' in log and 'OP_READY' in log and 'S01_READY' in log
        assert not any(tok in log for tok in ['Blueprint Runtime Error','Accessed None','Fatal error:',': Error:',
            'Failed to compile Material','SF_DOOR_CANCEL','is not movable','S01_PANEL_OFFLINE'])
        assert log.count('SF_RADAR_READY')==1,section
        if section=='Press':
            assert not 'SF_DOOR_' in log
            for no in ('5','6'):
                for event in ('REQUEST','HOLD','RESTART'):assert log.count('S01_'+event+no)==1
        elif section not in ('Entrance','Map'):
            assert 'S01_REQUEST' not in log
            for event in ('GRASP','OPEN'):
                assert log.count('SF_DOOR_'+event)==1,(section,event)
            if section=='Live':
                assert 'BugItGo' not in log
                finish=float(re.search(r'\.LastX = (-?[0-9.]+)',log).group(1))
                assert finish < -1420.
            if section=='Walk':assert log.count('SF_DOOR_OCCUPIED')==1
            if section=='Exit':
                assert log.count('SF_DOOR_CLOSED')==1 and log.count('SF_DOOR_BUTTON')==1
        else:
            assert 'SF_CAMPUS_GATE' in log and 'SF_MAP_OPEN' in log
        logs.append(path.name)
        pics+=['Campus/'+x for x in keys.split()]
    for item in pics:assert (folder.parent/(item+'.png')).is_file()
    meta=dict(revision=site['revision'],areaM2=site['area'],zones=len(site['buildings']),entrances=len(site['access']),
        static=len(world['objects']),motion=len(world['motion']),mechanisms=total,gripSamples=resolution,westExitX=finish,
        targetToGloveCm=hands['peak'],splitLeafErrorCm=hands['maxPanelError'],routeSegments=len(trace['routes']),
        crossings=len(trace['doors']),fenceTests=len(trace['boundaries']),rollerGripCm=trace['gripMaxCm'],
        shiftClockDrift=trace['drift'],logs=logs,captures=pics,radar=radar,controlTests=len(controls))
    print(total,'door cycles and',len(pics),'packaged views verified')
    return meta
