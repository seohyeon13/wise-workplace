import unreal as u
def import_model(path,folder):
    assets=u.EditorAssetLibrary
    def asset(p):return assets.load_asset(p) if assets.does_asset_exist(p) else None
    library=u.AssetToolsHelpers.get_asset_tools()

    prev=asset(folder+'/'+path.stem)
    if prev:return prev
    task=u.AssetImportTask()
    for key,value in dict(automated=True,save=True,replace_existing=False,filename=str(path),destination_path=folder).items():
        task.set_editor_property(key,value)
    if path.suffix=='.fbx':
        opt=u.FbxImportUI()
        opt.set_editor_property('automated_import_should_detect_type',False)
        opt.set_editor_property('mesh_type_to_import',u.FBXImportType.FBXIT_STATIC_MESH)
        opt.set_editor_property('import_as_skeletal',False)
        opt.set_editor_property('import_materials',False)
        opt.set_editor_property('import_textures',False)
        data=opt.get_editor_property('static_mesh_import_data')
        for k,v in [('combine_meshes',True),('transform_vertex_to_absolute',True),
                    ('auto_generate_collision',False),('convert_scene',True),
                    ('force_front_x_axis',False),('generate_lightmap_u_vs',False),
                    ('normal_import_method',u.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS)]:
            data.set_editor_property(k,v)
        task.set_editor_property('options',opt)
    library.import_asset_tasks([task])
    result=asset(folder+'/'+path.stem)
    if not result: raise RuntimeError((path,task.get_objects()))
    return result
