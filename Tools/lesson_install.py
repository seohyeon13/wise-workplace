"""UE editor. Import only versioned pieces, leaving the existing CP-02 mesh untouched."""
from pathlib import Path
import unreal as u,json,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'SourceArt/Press/Lesson'
meta=json.loads((art/'panel.json').read_text('utf8'))
log=root/'Saved/lesson-install.txt'
def note(text):
    with log.open('a',encoding='utf8') as f:f.write(str(text)+'\n')
base='/Game/SafeFactory/Press/'
folder=base+'Training'
pack=base+'Lesson'
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
ls=u.get_editor_subsystem(u.LevelEditorSubsystem)
assert not ed.get_game_world() and ed.get_editor_world().get_path_name()==base+'L_Press.L_Press'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
editor=u.BlueprintEditorLibrary
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
def asset(path):return assets.load_asset(path) if assets.does_asset_exist(path) else None
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
hazard=actors['Hazard_SM_press_0']
assert (hazard.get_actor_location()-u.Vector(-640,-400,0)).length()<.1
note('begin '+meta['version'])
if not assets.does_directory_exist(pack):assets.make_directory(pack)
def label_material():
    mel=u.MaterialEditingLibrary
    name='M_CabinetPrint'+meta['version']
    tex=fetch(art/(meta['atlas']+'.png'),pack)
    assert tex
    prev=asset(pack+'/'+name)
    if prev:return prev
    m=tools.create_asset(name,pack,u.Material,u.MaterialFactoryNew())
    sample=mel.create_material_expression(m,u.MaterialExpressionTextureSample,-650,-230)
    sample.set_editor_property('texture',tex)
    sample.set_editor_property('sampler_type',u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    rough=mel.create_material_expression(m,u.MaterialExpressionConstant,-365,176)
    rough.set_editor_property('r',.442)
    assert mel.connect_material_property(sample,'RGB',u.MaterialProperty.MP_BASE_COLOR)
    assert mel.connect_material_property(rough,'',u.MaterialProperty.MP_ROUGHNESS)
    mel.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    return m
c=hazard.get_component_by_class(u.StaticMeshComponent)
green=next(m for s,m in zip(c.get_material_slot_names(),c.get_materials()) if str(s).endswith('lamp_green_on'))
mats={'PanelGlow':green,'PanelInk':label_material(),'PanelCoat':asset(base+'Surfaces/MI_Process_Coat')}
assert all(mats.values()),mats
def actor_type(name):
    if name=='Cabinet' or name.startswith('Badge'):return u.StaticMeshActor
    label='BP_Panel'+name
    bp=asset(folder+'/'+label)
    if not bp:
        maker=u.BlueprintFactory()
        maker.set_editor_property('parent_class',u.StaticMeshActor)
        bp=tools.create_asset(label,folder,u.Blueprint,maker)
        assert bp
        editor.compile_blueprint(bp)
        assert assets.save_loaded_asset(bp,False)
    return bp.generated_class()
ready={}
for name,row in meta['meshes'].items():
    mesh=fetch(art/(row['mesh']+'.fbx'),pack)
    slots=[str(item.get_editor_property('material_slot_name')) for item in mesh.get_editor_property('static_materials')]
    mesh_api=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
    assert set(slots)==set(row['slots']),(name,slots)
    if hasattr(mesh_api,'get_num_uv_channels'):assert mesh_api.get_num_uv_channels(mesh,0)>=4,name
    ready[name]=(mesh,[mats[k] for k in slots],actor_type(name))
    note('ready '+name+' '+str(slots))
def place(name,unit):
    row=meta['meshes'][name]
    offset=origins[unit]-origins[2]
    mesh,skins,cls=ready[name]
    k='Lesson_'+name
    if unit!=2:
        cls=u.StaticMeshActor
        k+='_P0'+str(unit)
    p=u.Vector(*row['pos'])+offset
    t=actors.get(k) or ea.spawn_actor_from_class(cls,p)
    assert t,k
    t.modify()
    t.set_actor_label(k)
    t.set_folder_path('Press/Training')
    t.set_actor_location_and_rotation(p,u.Rotator(),False,True)
    t.set_actor_scale3d(u.Vector(1.,1.,1.))
    part=t.get_component_by_class(u.StaticMeshComponent)
    part.modify()
    part.set_editor_property('override_materials',[])
    part.set_static_mesh(mesh)
    for i,m in enumerate(skins):part.set_material(i,m)
    part.set_collision_profile_name('NoCollision')
    part.set_cast_shadow(False)
    hidden=name in ('Stop','Lock','Tag')
    t.set_actor_hidden_in_game(hidden)
    t.set_is_temporarily_hidden_in_editor(hidden)
    bound=part.get_component_bounds() if hasattr(part,'get_component_bounds') else t.get_actor_bounds(False)
    ctr,extent=bound[0],bound[1]
    for v,w in zip([ctr-extent,ctr+extent],row['bounds']):
        assert (v-u.Vector(*w)-offset).length()<.9,(name,v,w)
    note('placed '+k+' '+t.get_class().get_name())
origins={2:hazard.get_actor_location()}
for unit,label in [(1,'Prop_022_'),(3,'Prop_027_'),(4,'Prop_030_')]:
    target,=[a for s,a in actors.items() if s.startswith(label)]
    assert abs(target.get_actor_rotation().yaw+90)<.1
    origins[unit]=target.get_actor_location()
for name in ready:
    if name.startswith('Badge'):place(name,int(name[-1]))
    elif name in ('Cabinet','Live') and 'Badge1' in ready:
        for unit in [1,2,3,4]:place(name,unit)
    else:place(name,2)
note('install HUD')
runpy.run_path(str(root/'Tools/training_press.py'))
mode=asset(folder+'/BP_PressMode')
cdo=u.get_default_object(mode.generated_class())
pawn=asset(folder+'/BP_FloorOperator')
if cdo.get_editor_property('default_pawn_class')!=pawn.generated_class():
    cdo.modify();cdo.set_editor_property('default_pawn_class',pawn.generated_class())
    assert assets.save_loaded_asset(mode,False)
assert ls.save_current_level()
note('saved cabinet '+meta['version'])
