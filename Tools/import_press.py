"""Run in a fresh Unreal Editor session with -ExecutePythonScript, not system Python."""
from pathlib import Path
import json
import unreal as ue

ROOT=Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
SRC=ROOT/'SourceArt/Press'
SCENE=json.loads((SRC/'scene.json').read_text(encoding='utf8'))
TARGET='/Game/SafeFactory/Press'
LEVEL=TARGET+'/L_Press'
assets=ue.EditorAssetLibrary
actors=ue.get_editor_subsystem(ue.EditorActorSubsystem)
levels=ue.get_editor_subsystem(ue.LevelEditorSubsystem)
if assets.does_asset_exist(LEVEL) or (ROOT/'Content/SafeFactory/Press/L_Press.umap').exists():
    raise RuntimeError('Existing L_Press is protected. Open it in Content Browser.')
library=ue.AssetToolsHelpers.get_asset_tools()

def load_module(name):
    folder=TARGET+'/Meshes/'+name
    existing=[assets.load_asset(p) for p in assets.list_assets(folder)] if assets.does_directory_exist(folder) else []
    meshes=[m for m in existing if isinstance(m,ue.StaticMesh)]
    if not meshes:
        source=SRC/(name+'.fbx')
        if not source.is_file():raise FileNotFoundError(source)
        opt=ue.FbxImportUI()
        opt.set_editor_property('automated_import_should_detect_type',False)
        opt.set_editor_property('mesh_type_to_import',ue.FBXImportType.FBXIT_STATIC_MESH)
        opt.set_editor_property('import_as_skeletal',False)
        # Surface parameters and embedded signs are restored by finish_press.py.
        opt.set_editor_property('import_materials',False)
        opt.set_editor_property('import_textures',False)
        data=opt.get_editor_property('static_mesh_import_data')
        for k,v in [('combine_meshes',True),('transform_vertex_to_absolute',True),
                    ('auto_generate_collision',False),('convert_scene',True),
                    ('force_front_x_axis',False),('generate_lightmap_u_vs',True)]:
            data.set_editor_property(k,v)
        job=ue.AssetImportTask()
        for k,v in [('filename',str(source)),('destination_path',folder),('automated',True),
                    ('replace_existing',False),('save',True),('options',opt)]:
            job.set_editor_property(k,v)
        library.import_asset_tasks([job])
        meshes=[m for m in job.get_objects() if isinstance(m,ue.StaticMesh)]
    if len(meshes)!=1:
        raise RuntimeError(f'Expected one combined static mesh for {name}, got {len(meshes)}.')
    return meshes[0]

models={k:load_module(k) for k in sorted({r['asset'] for r in SCENE['actors']})}
if (len(models),len(SCENE['actors']),len(SCENE['lights'])) != (34,54,18):
    raise RuntimeError('Incomplete S01 scene')
import uuid
draft='/Game/BuildScratch/Press_'+uuid.uuid4().hex[:10]
if not levels.new_level(draft):
    raise RuntimeError('Unable to create '+draft)
origin=ue.Vector(*SCENE['camera'])
look=ue.MathLibrary.find_look_at_rotation(origin,ue.Vector(*SCENE['target']))
for row in SCENE['actors']:
    actor=actors.spawn_actor_from_class(ue.StaticMeshActor,ue.Vector(*row['xyz']),ue.Rotator(yaw=row['yaw']))
    if not actor: raise RuntimeError('Spawn failed '+row['key'])
    component=actor.get_component_by_class(ue.StaticMeshComponent)
    component.set_static_mesh(models[row['asset']])
    if not component.static_mesh: raise RuntimeError('Missing mesh '+row['asset'])
    actor.set_actor_label(row['key']+'_'+row['asset'])
    actor.set_folder_path('Press/Factory')
for i,pt in enumerate(SCENE['lights']):
    x,y,z=pt
    lamp=actors.spawn_actor_from_class(ue.PointLight,ue.Vector(x,y,z-26))
    lamp.set_actor_label('Ceiling_%02d'%i)
    lamp.set_folder_path('Press/Lighting')
    bulb=lamp.get_component_by_class(ue.PointLightComponent)
    bulb.set_mobility(ue.ComponentMobility.MOVABLE)
    bulb.set_cast_shadows(False)
    bulb.set_intensity(1600)
    bulb.set_attenuation_radius(1050)
    bulb.set_light_color(ue.LinearColor(1,.91,.79,1) if i%3==1 else ue.LinearColor(.84,.92,1,1))
player=actors.spawn_actor_from_class(ue.PlayerStart,origin,look)
cam=actors.spawn_actor_from_class(ue.CameraActor,origin,look)
cam.set_actor_label('PressCamera')
cam.get_component_by_class(ue.CameraComponent).set_field_of_view(76.094)
if not player: raise RuntimeError('Missing player start')
ue.get_editor_subsystem(ue.UnrealEditorSubsystem).set_level_viewport_camera_info(origin,look)
world=ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
if not ue.EditorLoadingAndSavingUtils.save_map(world,LEVEL):
    raise RuntimeError('Map save failed')
if not levels.load_level(LEVEL): raise RuntimeError('Cannot reopen '+LEVEL)
assets.delete_asset(draft)
ue.log('Generated '+LEVEL)
