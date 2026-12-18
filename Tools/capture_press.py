"""Render a repeatable pair of views in the running editor without viewport overlays."""
from pathlib import Path
import json, unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
scene=json.loads((root/'SourceArt/Press/scene.json').read_text())
label=(root/'Saved/capture.txt').read_text().strip()
assert label.isidentifier()
expansion=[
    ('dies',[752,-552,130],[970,-400,82]),
    ('work',[480,-743,148],[660,-991,93]),
    ('truck',[-235,1465,129],[-433,1665,52]),
    ('cart',[125,1670,105],[-65,1800,60]),
    ('fire',[-916,-1442,98],[-1030,-1590,61]),
    ('wall',[-762,1484,164],[-1000,1845,116]),
    ('goods',[-425,-538,119],[-590,-645,49]),
    ('tools',[544,-1364,106],[418,-1490,51]),
    ('crane',[318,-1020,306],[158,-1400,436]),
    ('stock',[-412,-722,108],[-590,-855,38]),
    ('door',[182,-1592,140],[320,-1950,126]),
    ('racks',[-792,499,177],[-1040,685,172])
] if label.startswith('catalog') else []
if label.startswith('catalogStores'):
    expansion.extend([
        ('aisle',[-336,136,158],[-606,-545,130]),
        ('loading',[-833,-600,162],[-1036,-790,164]),
        ('glass',[-877,1275,151],[-1180,1495,168]),
        ('travel',[91,940,142],[-55,-760,81])
    ])
if label.startswith('catalogFlow'):
    expansion=[(k,p,t) for k,caption,p,t in json.loads((root/'SourceArt/Press/Flow/views.json').read_text('utf8'))]
more=label=='catalogFlow1Extras'
if more:expansion=expansion[22:]
for suffix in ([] if more else ['line','press'])+[v[0] for v in expansion]:
    dest=root/'Review'/f'{label}_{suffix}.png'
    if dest.exists(): raise FileExistsError(dest)
actors=u.get_editor_subsystem(u.EditorActorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
rl=u.RenderingLibrary
cam=actors.spawn_actor_from_class(u.SceneCapture2D,u.Vector(*scene['camera']),transient=True)
comp=cam.get_component_by_class(u.SceneCaptureComponent2D)
rt=rl.create_render_target2d(world,960,540,u.TextureRenderTargetFormat.RTF_RGBA8)
comp.set_editor_property('texture_target',rt)
comp.set_editor_property('capture_source',u.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
comp.set_editor_property('fov_angle',76.094)
comp.set_editor_property('capture_every_frame',False)
comp.set_editor_property('always_persist_rendering_state',True)
views=[('line',scene['camera'],scene['target']),('press',[-342,-245,165],[-635,-380,145])]
if more:views=[]
views.extend(expansion)
frame=0
def capture(dt):
    global frame
    name,p,t=views[0]
    if frame==0:
        pos=u.Vector(*p)
        cam.set_actor_location_and_rotation(pos,u.MathLibrary.find_look_at_rotation(pos,u.Vector(*t)),False,True)
    frame+=1
    comp.capture_scene()
    if frame<45: return
    rl.export_render_target(world,rt,str(root/'Review'),label+'_'+name+'.png')
    views.pop(0)
    frame=0
    if not views:
        u.unregister_slate_post_tick_callback(handle)
        actors.destroy_actor(cam)
        rl.release_render_target2d(rt)
        if label.startswith('catalogFlow'):
            (root/'Saved'/(label+'.complete')).write_text('OK')
handle=u.register_slate_post_tick_callback(capture)
