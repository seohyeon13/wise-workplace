"""Trace actual collision on the saved L_Press level. Do not infer reachability from actor centres alone."""
import unreal as u,json
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
installed=any(a.get_actor_label()=='Station_Triage' for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors())
path=root/('Review/routes.json' if installed else 'SourceArt/Press/Flow/probes.json')
probes=json.loads(path.read_text('utf8'))
if installed:assert probes['map_source']=='saved UE level'
channels=u.TraceTypeQuery.TRACE_TYPE_QUERY1
def sweep(a,b,h,r):
    result=u.SystemLibrary.sphere_trace_single(world,u.Vector(*a,h),u.Vector(*b,h),float(r),channels,False,[],u.DrawDebugTrace.NONE,True)
    if result is None:return None
    if hasattr(result,'to_tuple'):rec=result.to_tuple()
    elif hasattr(result,'break_hit_result'):rec=result.break_hit_result()
    else:raise ValueError((str(result),[k for k in dir(result) if not k.startswith('_')]))
    if not rec[0]:return None
    actor=next((o for o in rec if isinstance(o,u.Actor)),None)
    return actor.get_actor_label() if actor else 'world'
data={'failed':[],'passed':[],'sweeps':0}
for name,rec in probes['paths'].items():
    points=rec['points']
    clear=True
    for a,b in zip(points,points[1:]):
        for h in [39.,90.,155.]:
            contact=sweep(a,b,h,35)
            data['sweeps']+=1
            if contact:
                data['failed'].append([name,a,b,h,contact]);clear=False
    if clear:data['passed'].append(name)
# Positive controls, one new machine, the training press and the closed end of the aisle.
data['controls']=[sweep([-310,-400],[-640,-400],131,35),sweep([-281,-472],[-16,-472],116,35),
                  sweep([280,1310],[280,1900],100,35)]
(root/'Review/ue-routes.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
assert data['controls']==['Hazard_SM_press_0','Flow_Crown','Prop_051_SM_pallet_rack_30'],data['controls']
assert not data['failed'],data['failed'][:6]

