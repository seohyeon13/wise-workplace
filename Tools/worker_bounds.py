"""Set the query-only worker body after a fresh import or a repeat install."""
import unreal as u

def aisle_proxy(source):
    """The moving carrier blocks the player with its torso, never a swinging foot.

    Keep the fitted mesh asset intact. Only the component in the level uses
    this second, kinematic query shape.
    """
    lib=u.EditorAssetLibrary
    original=source.get_path_name().split('.')[0]
    target=original.replace('/PH_Shift','/PH_Aisle')
    assert target!=original
    kit=u.get_default_object(u.PhysicsAssetToolset)
    if lib.does_asset_exist(target):
        body=lib.load_asset(target)
    else:
        body=lib.duplicate_asset(original,target)
        assert body and body!=source
        body.modify()
        for key in list(kit.call_method('GetBodyNames',args=(body,))):
            kit.call_method('RemoveBody',args=(body,key))
        kit.call_method('AddBody',args=(body,'belt'))
        kit.call_method('SetCapsule',args=(body,'belt','Core',u.Vector(),u.Rotator(),26.,80.))
        assert lib.save_loaded_asset(body,False)
    assert list(map(str,kit.call_method('GetBodyNames',args=(body,))))==['belt']
    assert len(kit.call_method('GetBodyShapes',args=(body,'belt')))==1
    return body

def bind(c,ph,name,collision=True):
    mobile=collision and name in ('Runner','Dispatch')
    c.set_physics_asset(aisle_proxy(ph) if mobile else ph,True)
    for key,value in dict(bounds_scale=2.7 if mobile else 1.273,component_use_fixed_skel_bounds=False,
                         include_component_location_into_bounds=False,
                         consider_all_bodies_for_bounds=True).items():
        c.set_editor_property(key,value)
    # The two mutually exclusive maintenance takes share a single physical body.
    solid=collision and name!='Signed'
    c.set_collision_profile_name('BlockAllDynamic' if solid else 'NoCollision')
    if solid:
        c.set_editor_property('can_character_step_up_on',u.CanBeCharacterBase.ECB_NO)
        c.set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
        def response(tag):
            return next(getattr(u.CollisionResponseType,v) for v in ('ECR_'+tag,tag)
                        if hasattr(u.CollisionResponseType,v))
        c.set_collision_response_to_all_channels(response('IGNORE'))
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_PAWN,response('BLOCK'))
        # Passing behind the player must not collapse the third-person boom.
        # The room and the equipment still block the camera trace.
        c.set_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA,response('IGNORE'))
    return solid
