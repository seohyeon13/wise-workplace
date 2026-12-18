"""Inspect generated body bindings before enabling proximity collisions."""
from pathlib import Path
import unreal as u,json
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
a=next(a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors() if a.get_actor_label()=='Shift_Press')
c=a.get_component_by_class(u.SkeletalMeshComponent)
ph=c.get_editor_property('physics_asset_override') or c.get_skeletal_mesh_asset().get_editor_property('physics_asset')
with (root/'Saved/contacts-apis.log').open('w',encoding='utf8') as f:
    def note(*v):print(*v,file=f)
    note('response',*[k for k in dir(u.CollisionResponse) if not k.startswith('_')])
    note('channel',*[k for k in dir(u.CollisionChannel) if not k.startswith('_')])
    note(c.set_collision_response_to_all_channels.__doc__)
    note(c.set_collision_response_to_channel.__doc__)
    note('names',*[n for n in dir(u) if 'CollisionResponse' in n])
    kit=u.get_default_object(u.PhysicsAssetToolset)
    note('bodies',list(kit.call_method('GetBodyNames',args=(ph,))))
    note([k for k in dir(ph) if not k.startswith('_')])
    note([k for k in dir(u) if 'PhysicsAsset' in k or 'SkeletalBody' in k])
    for obj,keys in [(c,('include_component_location_into_bounds','component_use_fixed_skel_bounds','consider_all_bodies_for_bounds','bounds_scale','physics_asset_override')),(ph,('bounds_bodies','skeletal_body_setups','constraint_setup'))]:
        for k in keys:
            try:
                v=obj.get_editor_property(k)
                note(k,str(v)[:279])
                if k=='skeletal_body_setups':
                    for setup in v:
                        note(setup.get_editor_property('bone_name'),setup.get_editor_property('consider_for_bounds'))
            except Exception as e:note(k,e)
    for o in [getattr(u,'PhysicsAssetEditorSubsystem',None),getattr(u,'PhysicsAssetToolset',None),getattr(u,'SkeletalBodySetup',None)]:
        if o:note(o,[k for k in dir(o) if not k.startswith('_')])
    note('complete')
