from pathlib import Path
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
tool=u.get_default_object(u.BlueprintDslToolset)
with (root/'Saved/lesson-probe.txt').open('w',encoding='utf8') as f:
    for item in ['Actor.SetActorHiddenInGame','GameplayStatics.GetActorOfClass','KismetSystemLibrary.IsValid']:
        try:f.write(str(tool.call_method('Schema',args=('/Game/SafeFactory/Press/Training/BP_PressHUD.BP_PressHUD',item)))+'\n')
        except Exception as exc:f.write(str(exc)+'\n')
    for method in [u.Actor.set_actor_hidden_in_game,u.GameplayStatics.get_actor_of_class]:
        f.write(str(method.__doc__)+'\n')
    for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
        if not a.get_actor_label().startswith('Hazard'):continue
        f.write(str(a.get_editor_property('hidden'))+'\n')
        c=a.get_component_by_class(u.StaticMeshComponent)
        f.write(str([m.get_name() for m in c.get_materials()])+'\n')

