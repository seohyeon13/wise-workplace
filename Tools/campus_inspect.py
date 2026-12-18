"""Inspect actual physical obstructions with UE's line trace in the saved level."""
from pathlib import Path
import json,unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=ed.get_editor_world()
assert not ed.get_game_world()
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
log=root/'Saved/campus-inspect.log'
log.write_text('','utf8')
def note(*a):
    with log.open('a',encoding='utf8') as f:print(*a,file=f)
for k in ('r.ShadowQuality','sg.ShadowQuality','r.Shadow.Virtual.Enable','r.Shadow.CSM.MaxCascades','r.ViewDistanceScale','r.Shadow.MaxResolution','r.DetailMode','r.Fog'):
    note(k,u.SystemLibrary.get_console_variable_float_value(k))
sun=actors['Campus_Sun']
c=sun.get_component_by_class(u.DirectionalLightComponent)
note(sun.get_actor_rotation(),sun.get_actor_forward_vector())
for k in ['intensity','cast_shadows','cast_dynamic_shadows','dynamic_shadow_distance_movable_light','dynamic_shadow_cascades']:
    note(k,c.get_editor_property(k))
for k in ['Campus_Platforms','Campus_G1Entrance','Campus_TruckWing','Campus_CarGraphite','Campus_Atmosphere','Factory_Hall']:
    c=actors[k].get_component_by_class(u.StaticMeshComponent)
    note(k,c.get_editor_property('cast_shadow'),c.get_editor_property('cast_dynamic_shadow'),c.get_editor_property('cached_max_draw_distance'))
for key,a,b in [
        ('east',(921.,1100.),(1418.,1100.)),
        ('west',(-938.,1100.),(-1360.,1100.)),
        ('dispatch',(901.,-2143.),(1416.,-2143.)),
        ('B1',(-3450.,1100.),(-3952.,1100.)),
        ('G1',(1373.,5558.),(865.,5558.))]:
    for z in (8.,46.,75.,99.,145.,174.,201.):
        for c,d in ((a,b),(b,a)):
            hit=u.SystemLibrary.line_trace_single(world,u.Vector(*c,z),u.Vector(*d,z),
                u.TraceTypeQuery.TRACE_TYPE_QUERY1,True,[],u.DrawDebugTrace.NONE,True)
            if hit:
                o=u.GameplayStatics.break_hit_result(hit)
                note(key,z,c,'hit',o[9].get_actor_label() if o[9] else None, str(o[4]))
            else:note(key,z,c,'clear')
note('PASSED')
