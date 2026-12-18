"""Unreal Editor commandlet. Card and bark textures, replacement static mesh LODs."""
from pathlib import Path
import unreal as u,sys,runpy,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
sys.path.insert(0,str(root/'Tools'))
from press_fbx import import_model
base=root/'SourceArt/Field/Grove'
out='/Game/SafeFactory/Field'
folder=out+'/Grove'
settings=u.SystemLibrary.get_command_line()
sources=('T_Branch_Normal','T_Branch_Sprays','T_Bark_Normal','T_Bark_Sapwood')
assets=u.EditorAssetLibrary
sub=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
lib=u.AssetToolsHelpers.get_asset_tools()
if not assets.does_directory_exist(folder):assets.make_directory(folder)
track=root/'Saved/Field-Grove.txt'
track.write_text('begin\n','utf8')
def log(*args):
    with track.open('a',encoding='utf8') as f:print(*args,file=f)
def maps():
    tasks=[]
    for name in sources:
        item=u.AssetImportTask()
        for k,v in dict(filename=str(base/'Maps'/(name+'.png')),destination_path=folder,destination_name=name,
                 save=True,automated=True,replace_existing=True).items():
            item.set_editor_property(k,v)
        tasks.append(item)
    lib.import_asset_tasks(tasks)
    for name in sources:
        tex=assets.load_asset(folder+'/'+name)
        assert tex,name
        normal=name.endswith('Normal')
        compression=u.TextureCompressionSettings.TC_NORMALMAP if normal else u.TextureCompressionSettings.TC_DEFAULT
        apply=[('compression_settings',compression),('srgb',not normal),('flip_green_channel',False)]
        if name.endswith('Sprays'):
            apply.extend([('do_scale_mips_for_alpha_coverage',True),('alpha_coverage_thresholds',u.Vector4(0.,0.,0.,.286))])
        for k,v in apply:
            if tex.get_editor_property(k)!=v:tex.set_editor_property(k,v)
        assets.save_loaded_asset(tex)
        log(name,compression)
def assets_for(k):
    main='SM_Park_Grove'+k+'_L0'
    path=base/'Meshes'
    mesh=import_model(path/(main+'.fbx'),folder)
    assert mesh,main
    if '-ResetFieldTrees' in settings and sub.get_lod_count(mesh)>1:sub.remove_lods(mesh)
    for i in range(1,4):
        f=path/('SM_Park_Grove'+k+'_L'+str(i)+'.fbx')
        assert f.exists()
        if sub.get_lod_count(mesh)<=i:
            j=sub.import_lod(mesh,i,str(f))
            log(k,'level',j)
            assert j==i,(k,i,j)
    levels=sub.get_lod_count(mesh)
    assert levels==4
    bindings=mesh.get_editor_property('static_materials')
    assert len(bindings)==2,bindings
    for idx,row in enumerate(bindings):
        role=str(row.get_editor_property('material_slot_name'))
        mat='Bark' if 'Bark' in role else 'Leaves'
        resource=assets.load_asset(out+'/M_Field'+mat)
        assert resource
        mesh.set_material(idx,resource)
        log(k,idx,role,mat)
    sizes=[1.,.552,.261,.094] if k not in ('Fescue','Holly','Hazel') else [1.,.28,.124,.047]
    sub.set_lod_screen_sizes(mesh,sizes)
    stats=[sub.get_number_verts(mesh,i)for i in range(levels)]
    assert stats[0]>stats[1]>stats[2]>=stats[3]>0
    assert assets.save_loaded_asset(mesh,False)
    log(k,'verts',stats,'sizes',list(sub.get_lod_screen_sizes(mesh)))
try:
    if '-OnlyGroveMesh' not in settings:
        maps()
        runpy.run_path(str(root/'Tools/field_materials.py'))
        log('shaders written')
    for kind in ('Lime','Plane','Elm','Fir','Holly','Hazel','Fescue'):
        if '-GrovePilot' in settings and kind!='Lime':continue
        assets_for(kind)
    log('COMPLETE')
except Exception:
    log(traceback.format_exc())
    raise
