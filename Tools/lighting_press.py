"""Soft diffuse interior fill without adding a visible sky or exterior."""
import unreal as u
ed=u.get_editor_subsystem(u.EditorActorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
items={a.get_actor_label():a for a in ed.get_all_level_actors()}
sky=items.get('InteriorFill') or ed.spawn_actor_from_class(u.SkyLight,u.Vector(0,0,350))
sky.set_actor_label('InteriorFill')
sky.set_folder_path('Press/Lighting')
comp=sky.get_component_by_class(u.SkyLightComponent)
comp.set_mobility(u.ComponentMobility.MOVABLE)
comp.set_editor_property('source_type',u.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP)
tex=u.EditorAssetLibrary.load_asset('/Engine/EngineResources/GrayLightTextureCube')
assert tex
comp.set_cubemap(tex)
comp.set_intensity(1.3)
comp.set_cast_shadows(False)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()

items={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
pp=items.get('PressExposure') or u.get_editor_subsystem(u.EditorActorSubsystem).spawn_actor_from_class(u.PostProcessVolume,u.Vector(0,0,200))
pp.set_actor_label('PressExposure')
pp.set_folder_path('Press/Lighting')
pp.set_editor_property('unbound',True)
opts=pp.get_editor_property('settings')
opts.set_editor_property('override_auto_exposure_bias',True)
opts.set_editor_property('auto_exposure_bias',0.0)
pp.set_editor_property('settings',opts)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
