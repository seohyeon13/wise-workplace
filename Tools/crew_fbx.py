"""UE5.9's FBX factory creates the mesh and the matching animation with a shared time range."""
import unreal as u
from pathlib import Path
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'SourceArt/Press/Crew'
assets=u.EditorAssetLibrary
ns='/Game/SafeFactory/Press/Crew'
def options(obj,**kw):
    for k,v in kw.items():obj.set_editor_property(k,v)
    return obj
def note(*args):
    with (root/'Saved/crew-ue.log').open('a',encoding='utf8') as log:log.write(' '.join(map(str,args))+'\n')
def take(name,fps=24,source=source,ns=ns):
    path='/Game/Development/ReachCheck' if name.startswith('SK_Reach') else ns
    if not assets.does_directory_exist(path):assets.make_directory(path)
    file=source/(name+'.fbx')
    assert file.is_file()
    note('reading',name)
    if not assets.does_asset_exist(path+'/'+name):
        opts=options(u.FbxImportUI(),automated_import_should_detect_type=False,
           mesh_type_to_import=u.FBXImportType.FBXIT_SKELETAL_MESH,original_import_type=u.FBXImportType.FBXIT_SKELETAL_MESH,
           import_as_skeletal=True,import_mesh=True,import_animations=True,import_materials=False,import_textures=False,
           create_physics_asset=False)
        options(opts.get_editor_property('skeletal_mesh_import_data'),
           convert_scene=True,force_front_x_axis=False,convert_scene_unit=False,
           import_morph_targets=False,update_skeleton_reference_pose=False,use_t0_as_ref_pose=False,
           normal_import_method=u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)
        options(opts.get_editor_property('anim_sequence_import_data'),convert_scene=True,
           force_front_x_axis=False,convert_scene_unit=False,
           use_default_sample_rate=False,custom_sample_rate=fps,
           animation_length=u.FBXAnimationLengthImportType.FBXALIT_EXPORTED_TIME)
        task=options(u.AssetImportTask(),automated=True,save=True,replace_existing=False,filename=str(file),
            destination_path=path,options=opts)
        u.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
        note('created',task.get_editor_property('imported_object_paths'))
    mesh=assets.load_asset(path+'/'+name)
    assert isinstance(mesh,u.SkeletalMesh),name
    skel=mesh.get_editor_property('skeleton')
    anims=[assets.load_asset(k) for k in assets.list_assets(path,False,False) if k.rsplit('/',1)[1].startswith(name+'_')]
    clips=[v for v in anims if isinstance(v,u.AnimSequence) and v.get_editor_property('skeleton')==skel]
    assert len(clips)==1,anims
    clip=clips[0]
    # The legacy FBX task may save only its primary SkeletalMesh. Its companion
    # assets have to exist on disk before closing the import session or cooking.
    for obj in (skel,clip,mesh):
        assert obj is not None,name
        pkg=obj.get_path_name().split('.')[0]
        disk=root/'Content'/(pkg[len('/Game/'):] + '.uasset')
        if not disk.is_file():
            assert assets.save_loaded_asset(obj,False),pkg
        assert disk.is_file() and disk.stat().st_size>1024,disk
    note('duration',clip.get_play_length(),'s',clip.get_name())
    return mesh,clip
def dress(comp,m,clip,start=0.,running=True):
    comp.set_skeletal_mesh_asset(m)
    comp.set_collision_profile_name('NoCollision')
    comp.set_cast_shadow(False)
    comp.set_animation_mode(u.AnimationMode.ANIMATION_SINGLE_NODE)
    comp.override_animation_data(clip,True,running,start,1.)
def test():
    m,clip=take('SK_ReachA')
    ea=u.get_editor_subsystem(u.EditorActorSubsystem)
    actor=ea.spawn_actor_from_class(u.SkeletalMeshActor,u.Vector(0,0,-2100),u.Rotator(0,0,0),transient=True)
    try:
        comp=actor.get_component_by_class(u.SkeletalMeshComponent)
        dress(comp,m,clip)
        note('slots',list(map(str,comp.get_material_slot_names())),'bones',[str(comp.get_bone_name(i)) for i in range(comp.get_num_bones())])
        note('methods',' '.join(k for k in dir(comp) if any(v in k for v in ['anim','bone','refresh','socket'])))
        note('bounds',actor.get_actor_bounds(False))
        state=comp.get_editor_property('animation_data')
        note('stored',state.export_text())
        for t in [0.,1.,2.,3.]:
            comp.set_position(t,False)
            note(t,*[str(comp.get_socket_transform(n,u.RelativeTransformSpace.RTS_COMPONENT)) for n in ['spine','hand']])
    finally:ea.destroy_actor(actor)
    note('OK reach')

