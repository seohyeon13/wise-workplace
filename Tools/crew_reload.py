"""Reload the map from disk after releasing the original world and check animation references."""
from pathlib import Path
import unreal as u,runpy,json
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
assets=u.EditorAssetLibrary
safe='/Game/SafeFactory/Press/L_Press'
assert not ed.get_game_world()
assert ed.get_editor_world().get_path_name()==safe+'.L_Press'
ls.load_level('/Engine/Maps/Entry')
assert 'Entry' in ed.get_editor_world().get_path_name()
ls.load_level(safe)
assert ed.get_editor_world().get_path_name()==safe+'.L_Press'
cfg=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
report={}
for k,d in cfg['roles'].items():
    comp=actors['Shift_'+k].get_component_by_class(u.SkeletalMeshComponent)
    mesh=comp.get_skeletal_mesh_asset()
    clip=comp.get_editor_property('animation_data').get_editor_property('anim_to_play')
    assert mesh and mesh.get_name()==d['mesh'],k
    skel=mesh.get_editor_property('skeleton')
    assert skel and clip and clip.get_editor_property('skeleton')==skel,k
    assert abs(clip.get_play_length()-cfg['period_s'])<.03,k
    size={}
    for obj in [mesh,skel,clip]:
        p=obj.get_path_name().split('.')[0][len('/Game/'):]
        size[obj.get_name()]=(root/'Content'/(p+'.uasset')).stat().st_size
    report[k]={'files':size,'bones':comp.get_num_bones(),'seconds':clip.get_play_length()}
    sounds=root/'SourceArt/Press/Audio/events.json'
    if sounds.exists():
        spec=json.loads(sounds.read_text('utf8'))
        if spec['version']==cfg['version']:
            actual=[]
            for event in u.AnimationLibrary.get_animation_notify_events(clip):
                n=event.get_editor_property('notify')
                if not isinstance(n,u.AnimNotify_PlaySound):continue
                sound=n.get_editor_property('sound')
                assert sound and n.get_editor_property('follow')
                spatial=sound.get_editor_property('attenuation_settings')
                assert spatial and spatial.attenuation.spatialize
                actual.append([sound.get_name(),str(n.get_editor_property('attach_name'))])
            want=[[spec['sounds'][v['sound']]['asset'],v['bone']] for v in spec['tracks'].get(k,[])]
            assert sorted(actual)==sorted(want),(k,len(actual),len(want))
            report[k]['sounds']=len(actual)
runpy.run_path(str(root/'Tools/check_press.py'))
(root/'Review/shift-reload.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')

