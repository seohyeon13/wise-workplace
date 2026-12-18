"""Inspect available local UE Python bindings. No asset mutations."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
with (root/'Saved/sound-apis.txt').open('w',encoding='utf8') as f:
    def note(*args):print(*args,file=f)
    for k in ['AnimationLibrary','AnimationBlueprintLibrary','AnimNotify_PlaySound','SoundAttenuation','SoundAttenuationSettings','SoundAttenuationFactory','SoundFactory','SoundWave','SoundWaveLoadingBehavior','SoundDistanceModel','AttenuationShape','AudioComponent','AudioMixerBlueprintLibrary','GameplayStatics','AnimSequence','SkeletalMeshComponent','AnimNotifyEvent','KismetSystemLibrary','BlueprintDslToolset','BlueprintEditorLibrary']:
        cls=getattr(u,k,None)
        if not cls:
            note(k,'-');continue
        relevant=('notify','notifies','record','sound','attenuation','wave','play','rate','tag','component','mix','audio','graph','pause','pos','volume','attenuate','rolloff','loop','pitch','mono','stop','follow','attach','spatial','concurrency','time','blueprint','class')
        note(k,*[n for n in dir(cls) if not n.startswith('_') and any(w in n for w in relevant)])
        if k in ['SoundAttenuationSettings','AnimNotifyEvent']:
            try:note(cls().export_text())
            except Exception as e:note(e)
        for m in ['add_animation_notify_event','add_animation_notify_track','remove_animation_notify_track','get_animation_notify_events','get_animation_notify_event_names','get_notify_event_trigger_time','get_audio_component','play_sound_at_location','set_play_rate','set_position','get_position','start_recording_output','stop_recording_output']:
            if hasattr(cls,m):note(getattr(cls,m).__doc__)
    note('Related classes:',*[k for k in dir(u) if 'Attenuation' in k or 'SoundWave' in k or 'AnimationLibrary' in k])
