"""Bind the already fitted shift bodies without rebuilding NPC models or their LODs."""
from pathlib import Path
import unreal as u,runpy,json,shutil
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not ed.get_game_world() and ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
assets=u.EditorAssetLibrary
bind=runpy.run_path(str(root/'Tools/worker_bounds.py'))['bind']
db=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))
log=root/'Saved/operator-contacts.log'
kit=u.get_default_object(u.PhysicsAssetToolset)
items=[]
with log.open('w',encoding='utf8') as f:
    for role,spec in db['roles'].items():
        if 'style' not in spec or role=='Signed':continue
        a=actors['Shift_'+role]
        c=a.get_component_by_class(u.SkeletalMeshComponent)
        m=c.get_skeletal_mesh_asset()
        assert m.get_name()==spec['mesh']
        path='/Game/SafeFactory/Press/Crew/PH_'+m.get_name()[3:]
        if not assets.does_asset_exist(path):
            api=u.get_editor_subsystem(u.SkeletalMeshEditorSubsystem)
            assert api.create_physics_asset_at_path(m,path,False)
            ph=assets.load_asset(path)
            ph.modify()
            for k in kit.call_method('GetBodyNames',args=(ph,)):
                if str(k) in {'root','ground','shadeL','shadeR','tablet'}:
                    kit.call_method('RemoveBody',args=(ph,k))
            assert assets.save_loaded_asset(ph,False)
        ph=assets.load_asset(path)
        assert ph,role
        bones=list(map(str,kit.call_method('GetBodyNames',args=(ph,))))
        print(role,c.get_collision_profile_name(),m.get_editor_property('physics_asset'),bones,file=f,flush=True)
        assert {'vest','head'}.issubset(bones) and not {'root','ground','shadeL','shadeR'}.intersection(bones),role
        items.append((role,a,c,m,ph))
    for role,a,c,m,ph in items:
        if not m.get_editor_property('physics_asset'):
            rel=Path('Content/SafeFactory/Press/Crew')/(m.get_name()+'.uasset')
            copy=root/'Saved/FlowBackup/prePlayer'/rel
            if not copy.is_file():
                copy.parent.mkdir(parents=True,exist_ok=True)
                shutil.copy2(root/rel,copy)
            m.modify()
            m.set_editor_property('physics_asset',ph)
            assert assets.save_loaded_asset(m,False)
        a.modify()
        c.modify()
        assert bind(c,ph,role)
        assert 'BLOCK' in str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN))
        assert 'IGNORE' in str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA))
        print('attached',role,file=f,flush=True)
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
    print('saved',file=f)
