"""Diagnose the notify tracks on the generated takes. This script is read only."""
from pathlib import Path
import unreal as u,json
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
db=json.loads((base/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
al=u.AnimationLibrary
with (base/'Saved/notify-tracks.log').open('w',encoding='utf8') as f:
    print([k for k in dir(al) if 'notify' in k],file=f)
    for key in ('Drive','Feed','First','Runner','Trace'):
        a=u.EditorAssetLibrary.load_asset('/Game/SafeFactory/Press/Crew/'+db['roles'][key]['mesh']+'_Anim')
        events=al.get_animation_notify_events(a)
        report={}
        for n in al.get_animation_notify_track_names(a):
            entries=al.get_animation_notify_events_for_track(a,n)
            report[str(n)]=[len(entries),sorted(set(str(x.notify.attach_name) for x in entries if x.notify))]
        print(key,len(events),report,file=f)
        if key=='Drive' and len(events):print(events[0].export_text()[:790],file=f)
