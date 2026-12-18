"""Check current operator and active shift references in the staged Windows cook."""
import hashlib, json, re, struct, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def read(p):return json.loads((root/p).read_text('utf8'))
def verify(build):
    assert re.fullmatch(r'[0-9]{8}-[0-9]{6}',build)
    archive=root/'Builds'/build/'Windows'
    for f in ['Play-SafeFactory.cmd','SafeFactoryUE.exe','Engine/Binaries/Win64/UnrealGame.exe',
              'SafeFactoryUE/Content/Paks/SafeFactoryUE-Windows.ucas','SafeFactoryUE/Content/Paks/SafeFactoryUE-Windows.utoc']:
        assert (archive/f).stat().st_size>0,f
    ref=root/'Saved/Cooked/Windows/SafeFactoryUE/Metadata/ReferencedSet.txt'
    source=ref.read_text('utf8').lower()
    refs={s.rsplit('/',1)[-1].split('.')[0] for s in re.split(r'[\s,"]+',source) if '/safefactory/' in s}
    info=read('SourceArt/Press/Crew/operator.json')
    mesh=info['mesh']
    names={'L_Press','BP_PressMode','BP_PressHUD','BP_FloorOperator','ABP_Operator',mesh,mesh+'_Anim',mesh+'_Skeleton'}
    names.update({'M_OperatorFabric','M_OperatorHair','T_OperatorColor','T_OperatorNormal','T_OperatorORM','T_OperatorHair'})
    verify=read('Review/verification.json')
    shift=read('SourceArt/Press/Crew/shift.json')
    assert verify['pawn']=='BP_FloorOperator_C' and verify['shift']['version']==shift['version']
    assert set(shift['roles'])==set(verify['shift']['roles'])
    if shift.get('castRevision'):
        names.update({'M_ShiftFabric','T_ShiftAltColor','T_ShiftAltNormal','T_ShiftAltORM'})
        if 'uniform' in shift:
            tags='M_SFTrace'+shift['castRevision']
            names.update({'M_ShiftHead',shift['uniform']['atlas'],tags})
            if 'inspection' in shift:
                plant=read('SourceArt/Press/Crew/workcells.json')
                from press_finish import FINISH,ROUGH,METAL,cabinet_part
                colors=verify['pressFinish']
                assert set(colors)=={'CP-01','CP-02','CP-03','CP-04','P-05','P-06'}
                retired={'mi_process_mint','mi_process_light','mi_process_apron2'}
                assert not (refs & retired),sorted(refs & retired)
                for tag,readback in colors.items():
                    if tag.startswith('CP'):
                        assert len(readback)==4
                        paints=[(cabinet_part(s),v) for s,v in readback.items()]
                    else:
                        frame='Crown' if tag=='P-05' else 'Fixture'
                        assert readback['mesh']==plant['meshes'][frame]['mesh']
                        paints=readback['coating'].items()
                        assert all(v['triangles']>0 for k,v in paints)
                    assert {k for k,_ in paints}==set(FINISH),tag
                    for k,v in paints:
                        assert all(abs(a-b)<.0006 for a,b in zip(v['linearRGB'],FINISH[k][0])),(tag,k,v)
                        assert abs(v['metal']-METAL)<.0006 and abs(v['rough']-ROUGH)<.0006,(tag,k,v)
                print('Six press finishes verified')
                names.add(shift['inspection']['atlas'])
                if 'collector' in shift:
                    layout=shift['collector']
                    assert verify['shift']['collector']==layout
                    names.add(layout['atlas'])
                    delivery=read('Review/drive-live.json')['collector']
                    assert delivery['revision']==layout['revision']
                    assert delivery['trays']==layout['trays']==3
                    assert delivery['plates_per_tray']==layout['capacity']==5
                    assert delivery['checked_plates']==list(range(1,16))
                    assert delivery['register']==list(range(1,6))*3
                    assert delivery['all_plates_full_scale'] and delivery['shutters_clear']
                    assert max(delivery['max_stack_error_mm'],delivery['max_fork_error_mm'])<1
                for k,entry in plant['meshes'].items():
                    assert verify['process'][k]['mesh']==entry['mesh'],k
                    names.add(entry['mesh'])
                from press_counts import METERS,cabinet
                for key in ('MillBand','QCRead',*METERS):names.add('M_'+key+plant['revision'])
                for key in METERS:
                    assert verify['lesson'][cabinet(key)]['materials'][0]=='M_'+key+plant['revision']
                assert verify['lesson']['Lesson_Badge2']['materials'][0]=='MI_Process_Coat'
                assert 'M_MillBand'+plant['revision'] in verify['process']['Strip']['materials']
                assert 'M_QCRead'+plant['revision'] in verify['shift']['fixtures']['ReadQC']['materials']
                for label in ('Hazard_SM_press_0','Prop_022_SM_press_14','Prop_027_SM_press_14','Prop_030_SM_press_14'):
                    coat='02' if label.startswith('Hazard') else ''
                    paint={'MI_Process_'+k+coat for k in ('Chalk','Apron')}
                    assert paint.issubset(set(verify['objects'][label]['materials'])),label
                assert len(read('Review/worker-duties.json')['performers'])==9
            assert 'm_shiftcoat' not in refs
            stations=set()
            for job,person in shift['roles'].items():
                if 'style' not in person:continue
                assert person['suit']==shift['uniform']['code'] and 'ShiftFabric' in person['slots'],job
                mats=verify['shift']['roles'][job]['materials']
                assert tags in mats and 'M_ShiftFabric' in mats,job
                if job!='Signed':stations.add(person['station'])
            assert len(stations)==9 and shift['roles']['Signed']['station']==shift['roles']['Service']['station']
        else:names.add('M_ShiftCoat')
        expected={v['mesh'].lower() for v in shift['roles'].values()}
        staged={n for n in refs if re.fullmatch(r'sk_shift[a-z0-9]+',n)}
        assert expected==staged,(expected-staged,staged-expected)
    for key,row in verify['shift']['roles'].items():
        assert row['mesh']==shift['roles'][key]['mesh']
        names.update([row['mesh'],row['skeleton'],row['animation'],*row['materials']])
        if 'style' in shift['roles'][key] and key!='Signed':
            assert row['physics'] and row['profile']!='NoCollision',key
            names.add(row['physics'])
        if key in ('Runner','Dispatch','Trace'):
            assert row['postProcess']=='ABP_Pass'+key+'_C',key
            names.add(row['postProcess'].removesuffix('_C'))
        if key in ('Runner','Dispatch'):
            assert row['blockingBody'].startswith('PH_Aisle'+key),key
            names.add(row['blockingBody'])
    for table in [verify['objects'],verify['process'],verify['shift']['fixtures'],verify['lesson']]:
        for row in table.values():names.update([row['mesh'],*row['materials']])
    audio=read('SourceArt/Press/Audio/events.json')
    assert audio['version']==shift['version']
    names.update(s['asset'] for s in audio['sounds'].values())
    if 'dock' in verify:
        dock=verify['dock']
        rig=read('SourceArt/Press/Crew/dock.json')
        audio_dock=read('SourceArt/Press/Audio/Dock'+rig['sound']+'.json')
        timing=read('Review/dock-contacts.json')
        rail=read('Review/dock-passage.json')
        cycle=read('Review/dock-cycle.json')
        assert cycle['revision']==dock['version'] and cycle['stepHz']==rig['fps']==24
        assert cycle['continuousWrap'] and cycle['samples']>2880 and cycle['maxClockErrorMs']<1.
        assert set(cycle['lots'])==set(timing['lotIds']) and len(cycle['grips'])==3
        for lot in cycle['lots'].values():
            assert lot['loadedSamples']>655 and lot['cargoErrorMm']<2.1
            assert lot['maxStepCm']<10. and max(lot['deckErrorCm'])<.22
        for contact in cycle['grips'].values():
            assert contact['samples']>200 and contact['maxMm']<3.2
        assert cycle['grips']['wheel']['samples']==cycle['samples']
        assert dock['version']==rig['version']==timing['version']
        assert dock['station']==rig['driver']['station']=='FL-01'
        assert rig['driver']['uniform']==shift['uniform']['code']
        assert dock['period']==rig['period']==timing['seconds']==120.
        assert dock['area_m2']==360 and len(dock['lights'])==6 and dock['raisedShutterCm']>410.
        assert len(rail['fence'])==58 and rail['observer'][1]<-2210 and abs(rail['observer'][2]-164)<.6
        assert rail['drift']<1. and rail['heightDelta']<1.
        assert timing['deliveryCycles']==2 and timing['samples']==2881
        assert timing['PIE']['poses']>=40 and timing['PIE']['cargoErrorMmMax']<2.
        assert timing['frontGuardMarginCm']>100. and timing['rearGuardMarginCm']>70.
        assert timing['lotIds']==['A-07','A-08']
        assert len(audio_dock['tracks']['Dock'])==64
        names.update(s['asset'] for s in audio_dock['sounds'].values())
        names.update('SA_Floor_'+s for s in audio_dock['spans'])
        versions={n for n in refs if re.fullmatch(r'sk_dock(driver|truck)[a-z0-9]+',n)}
        assert versions=={rig[k]['mesh'].lower() for k in ('truck','driver')},versions
        names.add('M_Process_SlabDock'+rig['floorVersion'])
        names.update([rig['atlas'],'T_DockSlab'+rig['floorVersion'],'T_DockTracks'+rig['floorVersion']])
        for key,row in dock['vehicles'].items():
            assert row['mesh']==rig[key]['mesh'] and row['duration']==dock['period']
            names.update([row['mesh'],row['skeleton'],row['clip'],*row['materials']])
        for key,row in dock['fixtures'].items():
            portal={'link':'Factory_Hall','bay':'Dock_Bay'}.get(key)
            assert row['mesh']==verify.get('campus',{}).get('portals',{}).get(portal,rig[key] if key=='link' else rig[key]['mesh'])
            names.update([row['mesh'],*row['materials']])
        print('FL-01 transport cycle, driver, gallery, cargo and sound verified')
    if 'campus' in verify:
        site=read('SourceArt/Press/Campus/site.json')
        exterior=verify['campus']
        assert exterior['revision']==site['revision'] and len(exterior['objects'])==len(site['objects'])
        assert exterior['portals']==site['portals'] and exterior['transport']['closed']
        assert set(site['meshes']).issubset(exterior['assets'])
        names.update(exterior['assets'])
    missing=sorted(n for n in names if n.lower() not in refs)
    assert not missing,missing
    active=sorted(n for n in refs if re.fullmatch(r'sk_operator[0-9]+',n))
    assert active==[mesh.lower()],active
    assert 'sk_reacha' not in refs
    print(len(names),'current assets verified')
    path=root/'Saved/Logs'/('Operator-'+build+'.log')
    if not path.exists():
        if shift.get('castRevision'):raise FileNotFoundError('Run Test-OperatorBuild.ps1 before validating this build')
        return
    log=path.read_text('utf8',errors='replace')
    for token in ['S01_READY','OP_READY','OP_FIRST','OP_THIRD','OP_OUTFIT','S01_CONNECTED5','S01_CONNECTED6','LogExit: Exiting.']:
        assert token in log,token
    assert not any(token in log for token in ('Fatal error:','Blueprint Runtime Error','Accessed None',
                   'Failed to compile Material','S01_PANEL_MISSING_',': Error:'))
    folder=root/'Review'/('Operator-'+build)
    extra=path.with_name(path.stem+'-Actions.log')
    actions=extra.read_text('utf8',errors='replace')
    for token in ['OP_WAVE','OP_FIRST','OP_THIRD','OP_POINT','LogExit: Exiting.']:
        assert actions.count(token)==1,token
    assert not any(token in actions for token in ('Fatal error:','Blueprint Runtime Error','Accessed None',
                   'Failed to compile Material','S01_PANEL_MISSING_',': Error:'))
    pictures=['third','first','crouch','walk','standing','wave','jump','point','return']
    crew={}
    if shift.get('castRevision'):
        crew_log=path.with_name(path.stem+'-Crew.log')
        live=crew_log.read_text('utf8',errors='replace')
        for token in ['S01_READY','OP_READY','OP_FIRST','LogExit: Exiting.']:
            assert token in live,token
        assert not any(token in live for token in ('Fatal error:','Blueprint Runtime Error','Accessed None',
                       'Failed to compile Material','S01_PANEL_MISSING_',': Error:','Command not recognized: BugItGo'))
        stations=['Crew/'+name for name in ('station','tablet','aisle','pickup','bench')]
        pictures.extend(stations)
        crew=dict(crewLog=crew_log.name,crewMeshes={k:r['mesh'] for k,r in shift['roles'].items()})
    if 'ABP_PassRunner' in names:
        passage_log=path.with_name(path.stem+'-Passage.log')
        passing=passage_log.read_text('utf8',errors='replace')
        for token in ('S01_READY','OP_READY','LogExit: Exiting.'):
            assert token in passing,token
        assert not any(token in passing for token in ('Fatal error:','Blueprint Runtime Error','Accessed None',
            'Failed to compile Material',': Error:','Command not recognized: BugItGo','Command not recognized: getall'))
        pictures.extend('Passing/'+name for name in ('approach','beside','depart'))
        crew['passageLog']=passage_log.name
        offsets=re.findall(r'\.LaneYRunner\s*=\s*([0-9.]+)',passing)
        assert len(offsets)==1 and 60.<float(offsets[0])<100.,offsets
        crew['runnerSidestepCm']=float(offsets[0])
    if 'inspection' in shift:
        from press_counts import METERS
        crew['strokeReadouts']={k:read('Review/drive-live.json')['readouts'][k] for k in METERS}
        crew['pressFinish']=verify['pressFinish']
        crew['workcellLogs']=[]
        checks=['Bench','Quality','Mill','Paint','Meter']
        if 'collector' in shift:
            from verify_collector import packaged
            crew['collector']=delivery
            crew['deliveryViews']=packaged(folder/'Cells')
            checks+=['Collector','Transfer','Recovery']
            pictures.extend('Cells/'+name for name in ('forkOut','forkDown','fiveUp','trayReady',
                              'trayMoving','trayQueued','trayInside','trayClosed'))
        if 'dock' in verify:
            crew['dock']=dict(operator=dock['station'],version=dock['version'],
                area_m2=dock['area_m2'],loaded=timing['lotIds'],contact=timing['PIE'],cycle=cycle,
                soundEvents=len(audio_dock['tracks']['Dock']),railTraces=len(rail['fence']))
            checks+=['Loading','Dispatch']
            pictures.extend('Cells/dock'+key for key in ('Approach','Lift','Reverse','Back','Aisle',
                                                         'Corner','Arrival','Set','Away'))
        for key in checks:
            record=path.with_name(path.stem+'-'+key+'.log')
            lines=record.read_text('utf8',errors='replace')
            for token in ('OP_FIRST','S01_READY','S01_CONNECTEDQC','S01_PANEL_ONLINEQC','S01_PANEL_ONLINEBand',*('S01_PANEL_ONLINE'+k for k in METERS),'LogExit: Exiting.'):
                assert token in lines,(key,token)
            assert not any(token in lines for token in ('Fatal error:', 'Blueprint Runtime Error',
                       'Accessed None','Failed to compile Material','S01_PANEL_OFFLINE',': Error:'))
            crew['workcellLogs'].append(record.name)
        pictures.extend('Cells/'+name for name in ('drive1','raise','drive2','index','roll1','roll2','roll3',
                        'checklist','measure','accepted','record'))
        pictures.extend('Cells/press0'+str(i) for i in range(1,7))
        pictures.extend('Cells/meter'+k[-2:]+frame for k in METERS for frame in 'ab')
    if 'campus' in verify:
        from verify_campus import packaged as site_checks
        crew['campus']=site_checks(build,site,exterior)
        pictures.extend(crew['campus']['captures'])
    fingerprints=set()
    for key in pictures:
        data=(folder/(key+'.png')).read_bytes()
        assert len(data)>30000 and data[:8]==b'\x89PNG\r\n\x1a\n' and data[-8:-4]==b'IEND',key
        assert struct.unpack('>II',data[16:24])==(1280,720),key
        fingerprints.add(hashlib.sha256(data).digest())
    assert len(fingerprints)==len(pictures),'Repeated game views'
    (folder/'verification.json').write_text(json.dumps(dict(build=build,player=mesh,
        cast=shift.get('castRevision',shift['version']),assets=sorted(names),log=path.name,
        actions=extra.name,captures=pictures,**crew),indent=1),'utf8')
    print('Win64 launches, view changes, action bindings and',len(pictures),'game views verified')
if __name__=='__main__':verify(sys.argv[1])
