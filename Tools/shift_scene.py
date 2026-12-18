"""Produce automatic distance LODs. Preserve LOD0 and the collision mesh. Physics assets
keep worker bounds centred on the moving body where the transport routes span metres.
"""
from pathlib import Path
import unreal as u, json,shutil,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
bind_worker=runpy.run_path(str(root/'Tools/worker_bounds.py'))['bind']
saved=root/'Saved'
cfg=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
logfile=saved/'lod-progress.log'
stage=globals().get('lod_mode') or (saved/'lod-mode.txt').read_text('utf8').strip()
if stage=='test':logfile.write_text('test\n','utf8')
def log(*args):
    with logfile.open('a',encoding='utf8') as f:print(*args,file=f)
log('begin',cfg['version'],stage)
assets=u.EditorAssetLibrary
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
s=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
r=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
assert ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press' and not ed.get_game_world()
room='/Game/SafeFactory/Press/'
directory=room+'Crew/'
names={a.get_actor_label():a for a in ea.get_all_level_actors()}
def protect(obj):
    package=obj.get_path_name().split('.')[0]
    assert package.startswith(room),package
    p=root/'Content'/(package[len('/Game/'):]+'.uasset')
    q=saved/'FlowBackup'/('before-lods-'+cfg['version'])/p.relative_to(root)
    if not q.is_file():
        q.parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(p,q)
def bkp(names):
    for a in names:protect(a)
def get(o,k):return o.get_editor_property(k)
def put(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
    return o
def workers(name,collision=True):
    a=names['Shift_'+name]
    c=a.get_component_by_class(u.SkeletalMeshComponent)
    m=get(c,'skeletal_mesh_asset')
    assert m.get_name()==cfg['roles'][name]['mesh']
    protect(m)
    newpath=directory+'PH_'+m.get_name()[3:]
    log('start',name)
    if not assets.does_asset_exist(newpath):
        result=r.create_physics_asset_at_path(m,newpath,True)
        log('physics asset',result)
    ph=assets.load_asset(newpath)
    assert ph is not None
    ph.modify()
    # Auto fitting adds a large shape at the stationary root and one to each
    # translucent floor decal. These are mesh helpers, never physical bodies.
    physics=u.get_default_object(u.PhysicsAssetToolset)
    def bindings():return list(physics.call_method('GetBodyNames',args=(ph,)))
    virtual={'root','ground','shadeL','shadeR','tablet'}
    for key in bindings():
        if key in virtual:physics.call_method('RemoveBody',args=(ph,key))
    physical=bindings()
    log('body set',name,physical)
    assert not virtual.intersection(physical) and 'vest' in physical and 'head' in physical
    if get(m,'physics_asset')!=ph:
        m.modify();m.set_editor_property('physics_asset',ph)
    assert assets.save_loaded_asset(ph,False)
    if r.get_lod_count(m)<3:
        assert r.regenerate_lod(m,3,False,False)
    assert r.get_lod_count(m)==3
    original=dict(r.get_lod_properties(m,0))
    counts=[r.get_num_verts(m,k) for k in range(3)]
    log(name,'generated',counts)
    update=False
    for i,(size,ratio) in enumerate([(.468,.414),(.222,.151)],1):
        target=dict(r.get_lod_properties(m,i))
        if ('NumOfTrianglesPercentage=%f'%ratio) in target['ReductionSettings'] and 'Default=%f'%size in target['ScreenSize']:continue
        update=True
        reduce='(NumOfTrianglesPercentage=%f,NumOfVertPercentage=%f,bRecalcNormals=False,BaseLOD=0,MaxBonesPerVertex=4)'%(ratio,ratio)
        options={'ScreenSize':'(Default=%f)'%size,'LODHysteresis':'0.017','ReductionSettings':reduce}
        check=r.set_lod_properties(m,i,options)
        log(name,'set detail level',i,str(check)[:136])
    if update:assert r.regenerate_lod(m,3,False,False)
    current=[r.get_num_verts(m,k) for k in range(3)]
    assert current[2]<current[1]<current[0] and current[0]==counts[0],(name,current)
    for i in range(1,3):
        props=dict(r.get_lod_properties(m,i))
        log('applied',name,i,props['ScreenSize'],props['ReductionSettings'],current[i])
    assert dict(r.get_lod_properties(m,0))==original
    assert assets.save_loaded_asset(m,False)
    a.modify();c.modify()
    solid=bind_worker(c,ph,name,collision)
    log('set',name,get(c,'bounds_scale'),a.get_actor_bounds(False))
    return dict(mesh=m.get_name(),physics=ph.get_name(),vertices=current,bodies=physical,collision=solid)
def static_lod(m,sizes=(.54,.252,.114)):
    a=m.get_name()
    protect(m)
    tris=m.get_num_triangles(0)
    ratios=(1.,.573,.278,.124)
    # Very thin cage wires disappear before the blades of the fan. Retain
    # the cage and the skid on the stacks even at the most distant level.
    if 'PressFan' in a or 'SideFan' in a:
        sizes=(.417,.207,.106)
        ratios=(1.,.839,.713,.604)
    if a.startswith('SM_Flow_Packed'):
        sizes=(.425,.206,.104)
        ratios=(1.,.637,.412,.278)
    if 'SM_StationKit' in a:
        sizes=(.403,.193,.078)
        ratios=(1.,.591,.336,.193)
    collision=s.get_simple_collision_count(m)
    raw=list(s.get_lod_screen_sizes(m))
    if len(raw)==4 and all(abs(x-y)<.002 for x,y in zip(raw,(1.,*sizes))):
        values=[m.get_num_triangles(i) for i in range(4)]
        if all(x>=y>0 for x,y in zip(values,values[1:])):
            log('retained',a,values)
            return dict(name=a,triangles=values,sizes=[round(v,4) for v in raw])
    log('reducing',a,tris)
    options=u.StaticMeshReductionOptions()
    put(options,auto_compute_lod_screen_size=False,reduction_settings=[
        put(u.StaticMeshReductionSettings(),percent_triangles=ratio,screen_size=size)
        for size,ratio in zip((1.,*sizes),ratios)])
    total=s.set_lods(m,options)
    assert total==4,(a,total)
    values=[m.get_num_triangles(i) for i in range(4)]
    raw=list(s.get_lod_screen_sizes(m))
    assert values[0]==tris and s.get_simple_collision_count(m)==collision,(a,values,collision)
    assert all(abs(x-y)<.002 for x,y in zip(raw,(1.,*sizes))),(a,raw)
    assert assets.save_loaded_asset(m,False)
    log(a,values,raw)
    return dict(name=a,triangles=values,sizes=[round(v,4) for v in raw])
def eligible():
    specs=json.loads((saved/'shift-cost.json').read_text('utf8'))
    used=set()
    for row in sorted(specs,key=lambda v:-sum(v['tris'])):
        path=row['path']
        if row['human'] or not row['tris'] or row['tris'][0]<4600:continue
        if path in used or not path.startswith(room):continue
        # Fixed type, flat decals, maps of the whole room and procedural surfaces
        # are deliberately kept in full. The distance ruler is local to the prop.
        if '/Crew/' in path and 'SM_StationKit' not in path:continue
        if any(k in path for k in ['_Label','_Signal','_Ink','Annotation','_Arrow','_PanelText','_Floor','/M_Hall','_Marks','_Light','_Text']):continue
        if max(row['half'])>535:continue
        if row['actor'] not in names:continue
        c=names[row['actor']].get_component_by_class(u.StaticMeshComponent)
        if not c:continue
        m=get(c,'static_mesh')
        if not m or m.get_path_name().split('.')[0]!=path:continue
        used.add(path)
        yield row,m
def apply():
    report={'version':cfg['version'],'workers':{},'props':[]}
    main=root/'Content/SafeFactory/Press/L_Press.umap'
    backup=saved/'FlowBackup'/('before-lods-'+cfg['version'])/'L_Press.umap'
    if not backup.is_file():
        backup.parent.mkdir(exist_ok=True,parents=True)
        shutil.copy2(main,backup)
    if stage=='test':
        report['workers']['Press']=workers('Press',False)
        row,m=next((v,m) for v,m in eligible() if 'SM_UBPick' in m.get_name())
        report['props'].append(static_lod(m))
    if stage=='bounds':report['workers']['Press']=workers('Press')
    if stage in ('workers','all'):
        for key,v in cfg['roles'].items():
            if 'style' not in v:continue
            report['workers'][key]=workers(key)
    if stage in ('props','all'):
        for row,m in eligible():
            # Preserve details of a control panel when close enough to operate it.
            t=(.326,.164,.082) if '/Lesson/' in row['path'] or 'Cabinet' in row['path'] else (.449,.231,.109)
            report['props'].append(static_lod(m,t))
    if stage in ('props','workers','all'):
        file=root/'Review/detail-levels.json'
        if file.exists() and stage!='all':
            previous=json.loads(file.read_text('utf8'))
            for k in ('props','workers'):
                if not report[k]:report[k]=previous[k]
        file.write_text(json.dumps(report,indent=1),'utf8')
    assert lv.save_current_level()
    log('PASSED',stage)
apply()
