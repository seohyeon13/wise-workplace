"""Study and apply distance-based detail levels on local duplicated assets."""
import unreal as u,json
from pathlib import Path
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=base/'Saved'
assets=u.EditorAssetLibrary
s=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
r=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
def log(*v):
    with (saved/'lod-analysis.txt').open('a',encoding='utf8') as f:print(*v,file=f)
def describe(obj):
    return ' '.join(k for k in dir(obj) if not k.startswith('_'))
def probe():
    a=json.loads((saved/'shift-cost.json').read_text('utf8'))
    body=assets.load_asset(next(v['path'] for v in a if v['actor']=='Shift_Press'))
    log('APIs',describe(r))
    log('LOD0',dict(r.get_lod_properties(body,0)))
    for k in ('set_lod_count','get_lod_info','generate_lods','get_lod_properties','set_lod_properties','set_lods','set_lods_with_notification','get_lod_screen_sizes'):
        m=getattr(r,k,None) or getattr(s,k,None)
        if m:log(k,m.__doc__)
    x=u.StaticMeshReductionOptions()
    log('Static options',x.export_text(),describe(x))
    y=u.StaticMeshReductionSettings()
    log('Reduction',y.export_text(),describe(y))
    log('complete')
probe()
