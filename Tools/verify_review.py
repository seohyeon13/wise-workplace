"""Offline check of the saved inspection data, assets, comparison gallery and PIE test."""
from pathlib import Path
import ast, json, re
root=Path(__file__).resolve().parents[1]
review=root/'Review'
art=root/'SourceArt/Press'
assets=root/'Content/SafeFactory/Press'
def load(file):return json.loads(file.read_text(encoding='utf8'))
scene=load(art/'scene.json')
readback=load(review/'verification.json')
flow='process' in readback
steel=load(art/'Stock/sets.json') if 'stock' in readback else None
batch=steel['sets'] if steel else {}
variant='UB'+steel['version'] if steel else ''
if steel:
    assert len(batch)==9 and readback['stock']['profile']==steel['profile']
    assert steel['profile']['unit_ratio']==[1,1] and steel['profile']['unfolded_mm']==240
    assert all((assets/'Stock'/(steel[s]+'.uasset')).is_file() for s in ['ground','plate'])
if flow:
    scene=load(art/'Flow/site.json')
    variants=load(art/'Flow/revisions.json') if (art/'Flow/revisions.json').exists() else {}
    process=load(art/'Flow/models.json')
    charted=load(art/'Flow/atlas.json')['machines'] if (art/'Flow/atlas.json').is_file() else []
    assert readback['entry']==scene['entry']
    if (art/'Flow/walk.json').exists():
        standing=load(art/'Flow/walk.json')
        assert readback['pawn']==standing['operator']
        assert max(abs(a-b) for a,b in zip(readback['spawn'],standing['spawn']))<.1
        report=load(review/'walk-test.json')
        assert report['controller']==readback['pawn'] and report['after_reset']==0
        assert report['length_m']>12 and max(report['height_range_cm'])-min(report['height_range_cm'])<3.5
        assert report['max_speed_cm_s']['normal']==standing['walk']
        assert report['max_speed_cm_s']['faster']==standing['fast']
        floorplan=(review/'layout.html').read_text('utf8')
        assert '/*LEVEL*/' not in floorplan
        for name in re.findall('"(?:(?:before)|(?:after))":"([^"]+[.]png)"',floorplan):
            assert (review/name).is_file(),name
        assert 'http://' not in floorplan and 'https://' not in floorplan
    assert len(readback['process'])==readback['flow_label_count']==len(process)
    for k,row in process.items():
        live=readback['process'][k]
        added=batch.get('Flow_'+k)
        assert live['mesh']==(added['name'] if added else variants.get(row['mesh'],row['mesh'])),(k,live['mesh'])
        assert (assets/('Stock' if added else 'Flow')/(live['mesh']+'.uasset')).is_file()
        assert live['error_cm']<.5 and live['position']==row['pos'],k
        assert len(live['materials'])==row['sections']
        if k in charted:assert live['materials'][0]=='MI_Process_Iron' and live['slots'][0]=='FlowIron',k
        assert all(m.startswith('MI_Process_') and (assets/'Surfaces'/(m+'.uasset')).is_file() for m in live['materials'])
        if row['physics']=='none':assert live['profile']=='NoCollision',k
        else:assert live['profile']=='BlockAll',k
        if row['physics']=='box':assert live['simple_shapes']>0,k
        if row['physics']=='complex':assert 'CTF_USE_COMPLEX_AS_SIMPLE' in live['collision'],k
    checks=load(review/'ue-routes.json')
    assert not checks['failed'] and len(checks['passed'])==len(scene['checks'])+5
    routes=load(review/'routes.json')
    assert set(checks['passed'])==set(routes['paths']) and routes['map_source']=='saved UE level'
    assert checks['sweeps']==3*sum(len(a['points'])-1 for a in routes['paths'].values())
    assert routes['connected_mesh_crossings']==0
    assert checks['controls']==['Hazard_SM_press_0','Flow_Crown','Prop_051_SM_pallet_rack_30']
ref=load(art/'reference.json')
catalog=load(art/'Catalog/models.json') if 'door' in readback else {}
if catalog:
    prior=load(art/'Catalog/prior.json')['objects']
    assert readback['door']['mesh']=='SM_LoadingShutter'
    assert (assets/'Catalog/SM_LoadingShutter.uasset').is_file()
    assert len(catalog)==32
stores=flow or readback.get('services',{}).get('mesh')=='SM_Utilities'
bays=load(art/'Stores/bays.json') if stores else {}
if 'printing' in readback:
    assert readback['printing']==dict(mesh='SM_CellLabels' if flow else 'SM_PressTags' if stores else 'SM_PlateSet',materials=['MI_Mill_Print_Type'])
    catalog.update(load(art/'Patina/models.json'))
    for key in ['T_Imprint','T_Foundry','T_Fretting','T_Cast01_AO','T_Cast02_AO','SM_PlateSet']:
        assert (assets/'Patina'/(key+'.uasset')).is_file()
assert len(readback['objects'])==len(scene['actors'])==54 and not readback['missing']
assert readback['starts']==readback['cameras']==1
meshes=set()
for a in scene['actors']:
    name=a['key']+'_'+a['asset']
    meshes.add(a['asset'])
    obj=readback['objects'][name]
    if flow:assert obj['scale']==a.get('scale',[1.,1.,1.]),name
    assert obj['error_cm']<0.5 and obj['position']==a['xyz'],name
    assert abs((obj['yaw']-a['yaw']+180)%360-180)<.01,name
    detail=readback.get('services') and a['asset'] in ('SM_press_0','SM_press_14')
    trim={'TrimEnamel','TrimJoint','TrimOchre','TrimNickel'} if detail else set()
    if name in batch:
        record=batch[name]
        assert obj['mesh']==record['name'] and (assets/'Stock'/(record['name']+'.uasset')).is_file()
        assert set(obj['slots'])==set(record['new_slots'])=={'StockCoat','StockInk'}
        assert obj['simple_shapes']>0 and obj['profile']=='BlockAll'
        assert set(obj['materials'])=={'MI_Process_Coat','MI_Process_Ink'+variant}
    elif a['asset'] in catalog:
        record=bays.get(name,catalog[a['asset']])
        assert obj['mesh']==record['name'],name
        folder='Stores' if name in bays else ('Patina' if obj['mesh'].startswith('SM_Cast0') else 'Catalog')
        assert (assets/folder/(obj['mesh']+'.uasset')).is_file()
        assert set(record['new_slots'])<=set(obj['slots']),name
        assert set(obj['slots'])<=set(ref[name]['surfaces'])|set(record['new_slots']),name
        assert bool(obj['simple_shapes'])==bool(prior[name]['simple_shapes']),name
        for s in prior[name]['slots']:
            if any(t in s for t in ('sign_','_tag_','_face','_label','_lbl_','_board_','_text','_rating')):
                assert s in obj['slots'],(name,s)
    elif flow and name=='Markings_Lines':
        assert obj['mesh']=='SM_FlowMark'
        assert set(obj['slots'])==set(load(art/'Flow/marks.json')['new_slots'])
    else:
        assert set(obj['slots'])==set(ref[name]['surfaces'])|trim,name
    if detail and not catalog:
        assert obj['mesh']==('SM_ForgedTraining' if name.startswith('Hazard') else 'SM_ForgedLine')
        assert (assets/'Detail'/(obj['mesh']+'.uasset')).is_file()
        assert abs(obj['bounds'][1][2]-280.06)<.01
        assert obj['simple_shapes']>0
    assert len(obj['slots'])==len(obj['materials'])
    for m in obj['materials']:
        assert m.startswith('MI_') and (assets/'Surfaces'/(m+'.uasset')).is_file(),m
assert len(meshes)==34
if stores:
    for label,ticket in load(art/'Stores/tickets.json').items():
        if label in batch:
            assert batch[label]['lot']=='L126-%dB'%batch[label]['line']
            assert batch[label]['quantity']>0
            continue
        assert 'MI_'+ticket[2:] in readback['objects'][label]['materials']
    assert len(bays)==5 and len(set(x['name'] for x in bays.values()))==5
    assert ('MI_Process_Slab'+variant if flow else 'MI_Depot_Floor') in readback['objects']['Factory_Hall']['materials']
    assert ('MI_Process_Glass' if flow else 'MI_Depot_Window') in readback['objects']['Factory_Hall']['materials']
    assert set(readback['objects']['Markings_Lines']['materials'])==({'MI_Process_Amber'+variant,'MI_Process_White'+variant} if flow else {'MI_Depot_Floor_Line'})
    for n in ['SM_Utilities','SM_PressTags','T_Depot','T_Traffic','T_SupplyID']:
        assert (assets/'Stores'/(n+'.uasset')).is_file()
if 'services' in readback:
    service_name='SM_ServiceFlow' if flow else 'SM_Utilities' if stores else 'SM_Gallery'
    if flow:
        active=json.loads((root/'SourceArt/Press/Flow/revisions.json').read_text('utf8'))
        service_name=active.get(service_name,service_name)
    service_name=readback.get('campus',{}).get('portals',{}).get('Factory_Overhead',service_name)
    assert readback['services']['mesh']==service_name
    assert all(m and m.startswith('MI_Shop_') for m in readback['services']['materials'])
    for file in ('T_Slab','M_Shop_floor','M_Shop_wall','M_Shop_coating','SM_Gallery'):
        assert (assets/'Detail'/(file+'.uasset')).is_file()
for mesh in meshes:
    assert (assets/'Meshes'/mesh/(mesh+'.uasset')).is_file(),mesh
assert len(readback['lights'])==len(scene['lights'])==18
for i,(x,y,z) in enumerate(scene['lights']):
    lamp=readback['lights']['Ceiling_%02d'%i]
    lights=load(art/'Flow/lighting.json') if flow and (art/'Flow/lighting.json').is_file() else None
    assert lamp['xyz']==[x,y,z-26] and lamp['radius']==(lights['radius'][i] if lights else 870)
    if lights:assert lamp['intensity']==lights['intensity'][i]
assert 'CTF_USE_COMPLEX_AS_SIMPLE' in readback['objects']['Factory_Hall']['collision']
assert readback['objects']['Hazard_SM_press_0']['simple_shapes']>0
for name in ['BP_PressMode','BP_PressHUD']:
    assert (assets/'Training'/(name+'.uasset')).is_file()
for texture in set(load(art/'Signs/index.json').values()):
    assert (assets/'Surfaces'/(texture+'.uasset')).is_file()
assert (assets/'L_Press.umap').is_file()
html=(review/'index.html').read_text(encoding='utf8')
files=re.findall(r'<img [^>]*src="([^"]+)"',''.join(re.findall(r'<section>(.*?)</section>',html,flags=re.S)))
for link in re.findall(r'(?:src|href)="([^"]+)"',html):
    if link.startswith('#'):
        assert 'id="'+link[1:]+'"' in html
    elif not link.startswith(('https://','http://')):
        assert (review/link).is_file(),link
assert files and len(files)%2==0
for a,b in zip(files[::2],files[1::2]):
    p,q=[(review/f).read_bytes() for f in (a,b)]
    assert p!=q and p[16:24]==q[16:24] and min(len(p),len(q))>20000,(a,b)
log=(root/'Saved/pie.txt')
if log.is_file():
    assert log.read_text(encoding='utf8').strip().endswith('PASSED'), 'The latest editor test did not finish'
    events=[ast.literal_eval(x) for x in log.read_text(encoding='utf8').splitlines() if x.startswith('[')]
    assert len(events)==10 and events[-1][2:]==[0,0,0]
    (review/'input-test.json').write_text(json.dumps([dict(zip(['frame','key','step','mistakes','notice'],row)) for row in events],indent=2),encoding='utf8')
assert len(load(review/'input-test.json'))==10
print('S01 OK',len(meshes),'original meshes,',len(readback.get('process',{})),'extra groups,',len(files)//2,'image pairs, 10 PIE inputs')
