"""Validate the current Windows cook and summarize a real launch (including startup)."""
from pathlib import Path
import argparse, json
from measure_launch import measure

root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('build')
parser.add_argument('--log',nargs='+',default=[])
parser.add_argument('--stores',action='store_true')
parser.add_argument('--flow',action='store_true')
parser.add_argument('--lesson',action='store_true')
parser.add_argument('--stock',action='store_true')
parser.add_argument('--crew',action='store_true')
args=parser.parse_args()
args.stock=args.stock or args.crew
args.lesson=args.lesson or args.stock
args.flow=args.flow or args.lesson
args.stores=args.stores or args.flow
archive=root/'Builds'/args.build/'Windows'
for file in ('Play-SafeFactory.cmd','SafeFactoryUE.exe','Engine/Binaries/Win64/UnrealGame.exe',
             'SafeFactoryUE/Content/Paks/SafeFactoryUE-Windows.ucas','SafeFactoryUE/Content/Paks/SafeFactoryUE-Windows.utoc'):
    assert (archive/file).stat().st_size>0,file
refs=(root/'Saved/Cooked/Windows/SafeFactoryUE/Metadata/ReferencedSet.txt').read_text('utf8').lower()
names=[a.stem for a in (root/'Content/SafeFactory/Press/Patina').glob('*.uasset')]
names+= [a.stem for a in (root/'Content/SafeFactory/Press/Surfaces').glob('MI_Mill*.uasset')]
assert len(names)>=39
if args.stores:
    # Depot replaces the complete older floor material stack and its baked response.
    retired=['SM_PlateSet','M_SF_Epoxy','T_Foundry','MI_Mill_Epoxy_Jade','MI_Mill_Epoxy_Lines']
    for key in retired:names.remove(key)
    depot=root/'Content/SafeFactory/Press/Stores'
    names += [f'SM_Bay0{i}' for i in range(1,6)]
    names += ['SM_PressTags','SM_Utilities','T_Traffic','T_Depot','T_SupplyID',
              'T_Kraft_Color','T_Kraft_NormalGL','T_Kraft_Roughness','T_Board_Diffuse','T_Board_nor_gl']
    for category in ('StockMetal','StockPaper','StockPrint','StockFilm','Window','Liner','Floor'):
        names.extend(['M_Workshop_'+category,'MI_Depot_'+category])
    names.append('MI_Depot_Floor_Line')
    tickets=json.loads((root/'SourceArt/Press/Stores/tickets.json').read_text('utf8'))
    assert len(set(tickets.values()))==14
    for k in tickets.values():names.extend([k,'MI_'+k[2:]])
    assert depot.is_dir()
    for unused in retired+['SM_Photo_pallet_rack_30','SM_Gallery','SM_BuildingServices']:
        assert '/'+unused.lower() not in refs,unused
if args.flow:
    removed=['SM_Utilities','SM_PressTags','T_Traffic','T_Depot','M_Workshop_Floor','MI_Depot_Floor','MI_Depot_Floor_Line',
             'M_Workshop_Window','MI_Depot_Window','MI_Mill_Cast01_Deep','MI_Mill_Cast01_Enamel']
    for k in removed:
        names.remove(k)
        assert '/'+k.lower() not in refs,k
    validation=json.loads((root/'Review/verification.json').read_text('utf8'))
    if validation['objects']['Prop_027_SM_press_14']['mesh'].startswith('SM_Cast01Frame'):
        names.remove('SM_Cast01')
        assert not any('sm_cast01.' in word for word in refs.split())
    assert validation.get('pawn')=='BP_FloorOperator_C'
    names.append('BP_FloorOperator')
    assert not any(p.name.lower().startswith(('lecture-','safety-','recordings')) for p in archive.rglob('*'))
    for row in validation['process'].values():
        names.append(row['mesh'])
        names.extend(row['materials'])
    for row in validation['objects'].values():
        names.append(row['mesh'])
        names.extend(row['materials'])
    names+=[validation['services']['mesh'],'SM_CellLabels','SM_FlowMark','T_FlowInkC','T_FlowGroundC','T_FlowTrailsC','T_ServiceWearC',
            'M_Process_Coat','M_Process_Ink','M_Process_Slab','M_Process_Iron','M_Process_Glass','BP_PressMode','BP_PressHUD','SM_LoadingShutter']
    names+=validation['door']['materials']+validation['services']['materials']
    if args.lesson:
        panel=json.loads((root/'SourceArt/Press/Lesson/panel.json').read_text('utf8'))
        assert len(validation['lesson'])==15
        for record in validation['lesson'].values():
            names.extend([record['mesh'],*record['materials']])
        names.extend(['BP_Panel'+x for x in ('Live','Stop','Lock','Tag')])
        names.append(panel['atlas'])
    if args.stock:
        batch=json.loads((root/'SourceArt/Press/Stock/sets.json').read_text('utf8'))
        assert batch['version']==validation['stock']['version']
        for key,ticket in tickets.items():
            if key in batch['sets']:
                names.remove(ticket)
                names.remove('MI_'+ticket[2:])
        names.remove('T_FlowGroundC')
        names.remove('M_Process_Slab')
        names.extend([batch['ground'],batch['plate'],'M_Process_SlabUB'+batch['version'],'M_Process_InkUB'+batch['version']])
    if args.crew:
        cfg=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
        assert cfg['version']==validation['shift']['version']
        assert set(validation['shift']['roles'])==set(cfg['roles'])
        for role,meta in validation['shift']['roles'].items():
            assert meta['mesh']==cfg['roles'][role]['mesh']
            names.extend([meta['mesh'],meta['skeleton'],meta['animation'],*meta['materials']])
            for key in ['mesh','skeleton','animation']:
                assert (root/'Content/SafeFactory/Press/Crew'/(meta[key]+'.uasset')).stat().st_size>1024
        for fixture,meta in validation['shift']['fixtures'].items():
            names.extend([meta['mesh'],*meta['materials']])
        names.extend([cfg['atlas'],'BP_ShiftService','BP_ShiftSigned'])
        if 'display' in cfg:names.append(cfg['display'])
        sound_manifest=root/'SourceArt/Press/Audio/events.json'
        if sound_manifest.exists():
            sounds=json.loads(sound_manifest.read_text('utf8'))
            assert cfg['version']==sounds['version']
            names.extend(v['asset'] for v in sounds['sounds'].values())
            names.extend('SA_Floor_'+k for k in sounds['spans'])
            reload=json.loads((root/'Review/shift-reload.json').read_text('utf8'))
            assert all(reload[k]['sounds']==len(sounds['tracks'].get(k,[])) for k in cfg['roles'])
        levels=root/'Review/detail-levels.json'
        if levels.is_file():
            report=json.loads(levels.read_text('utf8'))
            assert cfg['version']==report['version']
            assert set(report['workers'])=={k for k,v in cfg['roles'].items() if 'style' in v}
            for k,row in report['workers'].items():
                assert row['physics']==validation['shift']['roles'][k]['physics']
                names.append(row['physics'])
            for item in report['props']:
                assert item['triangles'][0]>=item['triangles'][-1]
                names.append(item['name'])
        assert 'sk_reacha' not in refs
    names=list(dict.fromkeys(names))
    # Check full path names rather than accepting a retired asset as a substring of its replacement.
    import re
    referenced={s.rsplit('/',1)[-1].split('.')[0] for s in re.split(r'[\s,"]+',refs) if '/safefactory/' in s}
    assert all(n.lower() in referenced for n in names),[n for n in names if n.lower() not in referenced]
    versions=json.loads((root/'SourceArt/Press/Flow/revisions.json').read_text('utf8'))
    for old,current in versions.items():
        assert current.lower() in referenced and old.lower() not in referenced,(old,current)
    if 'Feed' in validation.get('shift',{}).get('roles',{}):
        units=json.loads((root/'SourceArt/Press/Drive/units.json').read_text('utf8'))['units']
        assert len(units)==8 and 'sm_cast01' not in referenced
        for key,u in units.items():
            assert validation['process'][key]['mesh']==u['mesh']
            if 'FlowIron' in u['slots']:assert (u['source']+'C').lower() not in referenced
    assert not referenced.intersection({'t_flowink','t_flowinkb','t_flowground','t_flowgroundb','t_flowtrails','t_servicewear'})
missing=[n for n in names if ('/'+n.lower()) not in refs]
assert not missing,missing
assert '/game/safefactory/press/l_press' in refs
print('Cook verified',len(names),'surface/mesh assets and map')
data={'build':args.build,'cook_assets':sorted(names),'tests':[]}
for log in args.log:
    source=(root/'Saved/Logs'/log).read_text('utf8',errors='replace')
    assert 'BP_PressMode_C' in source and 'S01_READY' in source and '/Game/SafeFactory/Press/L_Press' in source
    if args.flow:assert 'S01_WALK_READY' in source
    if args.lesson:assert 'S01_PANEL_MISSING' not in source
    assert not any(k in source for k in ('DXGI_ERROR_DEVICE','Failed to compile Material','GPU crashed','Fatal error:'))
    result=measure(log)
    result['from_hud_fps']=round(result['frames_from_hud']/result['elapsed_from_hud_s'],1)
    result['api']='D3D11' if 'LogD3D11RHI: Chosen D3D11 Adapter' in source else 'D3D12'
    result['includes_loading']=True
    data['tests'].append(result)
    assert not result['errors'],result
    print(result)
if args.log:(root/'Review'/('crew-test.json' if args.crew else 'stock-test.json' if args.stock else 'lesson-test.json' if args.lesson else 'flow-test.json' if args.flow else 'stores-test.json' if args.stores else 'mill-test.json')).write_text(json.dumps(data,indent=2),'utf8')

