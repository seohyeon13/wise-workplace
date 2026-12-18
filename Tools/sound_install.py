"""Attach spatial mono cues to the animated machine or shoe that makes them.
Rerunnable. Only our own notify lane is replaced on the current version's clips.
"""
from pathlib import Path
import unreal as u,json
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'SourceArt/Press'
folder='/Game/SafeFactory/Press/Audio'
cfg=globals().get('audio_config') or json.loads((source/'Crew/shift.json').read_text('utf8'))
spec=globals().get('audio_spec') or json.loads((source/'Audio/events.json').read_text('utf8'))
tag=globals().get('audio_tag','shift')
assert spec['version']==cfg['version']
log=root/'Saved'/(tag+'-sound.log')
log.write_text('version '+cfg['version']+'\n','utf8')
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
manager=u.AssetToolsHelpers.get_asset_tools()
assets=u.EditorAssetLibrary
lib=u.AnimationLibrary
if not assets.does_directory_exist(folder):assets.make_directory(folder)
def fetch(name):
    p=folder+'/'+name
    return assets.load_asset(p) if assets.does_asset_exist(p) else None
def opt(o,**kw):
    for k,v in kw.items():o.set_editor_property(k,v)
    return o
def get(o,k):return o.get_editor_property(k)
# Use text import for the reflected FSoundAttenuationSettings inherited values
# so LPF and shape properties do not depend on the Python acronym convention.
regions={}
reuse=globals().get('existing_sounds',False)
for group,(radius,falloff) in spec['spans'].items():
    name='SA_Floor_'+group
    if reuse:
        regions[group]=fetch(name)
        assert regions[group],name
        continue
    obj=fetch(name) or manager.create_asset(name,folder,u.SoundAttenuation,u.SoundAttenuationFactory())
    obj.modify()
    setting=u.SoundAttenuationSettings()
    setting.import_text('(bSpatialize=True,bAttenuate=True,bAttenuateWithLPF=True,bEnableOcclusion=False,'+
        'AttenuationShape=Sphere,DistanceAlgorithm=Linear,AttenuationShapeExtents=(X=%f,Y=0.0,Z=0.0),'%radius+
        'FalloffDistance=%f,NonSpatializedRadiusStart=6.0,NonSpatializedRadiusEnd=31.0,'%falloff+
        'LPFRadiusMin=%f,LPFRadiusMax=%f,LPFFrequencyAtMin=18600.0,LPFFrequencyAtMax=3190.0)'%(radius+falloff*.17,radius+falloff*.908))
    opt(obj,attenuation=setting)
    current=get(obj,'attenuation')
    assert current.attenuate and current.spatialize and current.attenuate_with_lpf
    assert abs(current.attenuation_shape_extents.x-radius)<.1
    assert abs(get(current,'falloff_distance')-falloff)<.1
    assert assets.save_loaded_asset(obj,False)
    regions[group]=obj
    note(name,radius,falloff)
pending=[]
for k,row in spec['sounds'].items():
    name=row['asset']
    if not fetch(name):
        wav=source/'Audio'/(name+'.wav')
        assert wav.is_file()
        task=opt(u.AssetImportTask(),filename=str(wav),destination_path=folder,destination_name=name,
            automated=True,replace_existing=False,save=True)
        pending.append(task)
if pending:manager.import_asset_tasks(pending)
sounds={}
for k,row in spec['sounds'].items():
    obj=fetch(row['asset'])
    assert isinstance(obj,u.SoundWave),(k,obj)
    if reuse:
        assert get(obj,'attenuation_settings')==regions[row['range']]
        sounds[k]=obj
        continue
    obj.modify()
    atten=regions[row['range']]
    opt(obj,attenuation_settings=atten,looping=False)
    assert get(obj,'attenuation_settings')==atten
    assert assets.save_loaded_asset(obj,False)
    sounds[k]=obj
note(len(sounds),'mono samples')
lane='SF_Floor' if tag=='shift' else 'SF_'+tag
report=dict(version=cfg['version'],spans=spec['spans'],sounds=len(sounds),clips={},total=0)
def owned(obj):
    return isinstance(obj,u.AnimNotify_PlaySound) and get(obj,'sound') in sounds.values()
def validate(a,events):
    # UE moves simultaneous notifies to adjacent lanes. Inspect the complete
    # sequence to include both ventilation fans, which start at the same time.
    actual=[e for e in lib.get_animation_notify_events(a) if owned(get(e,'notify'))]
    assert len(actual)==len(events),(a,len(actual),len(events))
    def count(e):
        obj=get(e,'notify')
        assert isinstance(obj,u.AnimNotify_PlaySound)
        assert get(obj,'follow')
        return (str(get(obj,'attach_name')),get(obj,'sound').get_name(),round(get(obj,'volume_multiplier'),4))
    observed=sorted(count(e) for e in actual)
    want=sorted((e['bone'],sounds[e['sound']].get_name(),round(e['gain'],4)) for e in events)
    assert all(a[:2]==b[:2] and abs(a[2]-b[2])<.0002 for a,b in zip(observed,want))
    return len(observed)
for role,events in spec['tracks'].items():
    path='/Game/SafeFactory/Press/Crew/'+cfg['roles'][role]['mesh']+'_Anim'
    a=assets.load_asset(path)
    assert isinstance(a,u.AnimSequence)
    if reuse and role not in globals()['new_clips']:
        report['clips'][role]=validate(a,events)
        report['total']+=len(events)
        continue
    original=list(map(str,lib.get_animation_notify_track_names(a)))
    note('start',role,len(events),original)
    a.modify()
    for track in original:
        existing=lib.get_animation_notify_events_for_track(a,track)
        if any(owned(get(e,'notify')) for e in existing):
            assert all(owned(get(e,'notify')) for e in existing),('mixed notify lane',track)
            lib.remove_animation_notify_events_by_track(a,track)
    if lane in original:
        assert not lib.get_animation_notify_events_for_track(a,lane)
        lib.remove_animation_notify_track(a,lane)
    lib.add_animation_notify_track(a,lane)
    pair=lane+'_Fan'
    if any(e['bone']=='PressFanRotor' for e in events) and pair not in original:
        lib.add_animation_notify_track(a,pair)
    for i,e in enumerate(events):
        n=lib.add_animation_notify_event(a,pair if e['bone']=='PressFanRotor' else lane,e['t'],u.AnimNotify_PlaySound)
        assert n is not None,(role,i)
        opt(n,follow=True,attach_name=e['bone'],sound=sounds[e['sound']],volume_multiplier=e['gain'],pitch_multiplier=e['pitch'])
    count=validate(a,events)
    assert assets.save_loaded_asset(a,False)
    report['clips'][role]=count
    report['total']+=count
    note('saved',role,count)
(root/'Review'/(tag+'-sound.json')).write_text(json.dumps(report,indent=1),'utf8')
note('PASSED',report['total'])
