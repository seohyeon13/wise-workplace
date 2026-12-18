"""Restore S01 surface data and equipment collision in the generated editor world."""
from pathlib import Path
import hashlib, json, unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
src=root/'SourceArt/Press'
ref=json.loads((src/'reference.json').read_text(encoding='utf8'))
signs=json.loads((src/'Signs/index.json').read_text(encoding='utf8'))
target='/Game/SafeFactory/Press'
folder=target+'/Surfaces'
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
mel=u.MaterialEditingLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name()==target+'/L_Press.L_Press'
actors={a.get_actor_label():a for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()}
assert ref.keys()<=actors.keys()
def existing(name):
    addr=folder+'/'+name
    return assets.load_asset(addr) if assets.does_asset_exist(addr) else None

jobs=[]
for name in sorted(set(signs.values())):
    if existing(name): continue
    task=u.AssetImportTask()
    for k,v in dict(filename=str(src/'Signs'/(name+'.png')),destination_path=folder,automated=True,save=True,replace_existing=False).items():
        task.set_editor_property(k,v)
    jobs.append(task)
if jobs: tools.import_asset_tasks(jobs)
textures={s:existing(s) for s in set(signs.values())}
assert all(textures.values()),'Incomplete PNG import'

def master(name,print_art):
    m=existing(name)
    if m: return m
    m=tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    def node(cls,param,y,pin,**params):
        expr=mel.create_material_expression(m,cls,-350,y)
        expr.set_editor_property('parameter_name',param)
        for k,v in params.items(): expr.set_editor_property(k,v)
        assert mel.connect_material_property(expr,'',getattr(u.MaterialProperty,'MP_'+pin))
    if print_art:
        node(u.MaterialExpressionTextureSampleParameter2D,'Artwork',0,'BASE_COLOR',texture=next(iter(textures.values())))
        m.set_editor_property('two_sided',True)
    else:
        node(u.MaterialExpressionVectorParameter,'Paint',0,'BASE_COLOR',default_value=u.LinearColor(.4,.4,.4,1))
    node(u.MaterialExpressionScalarParameter,'Metal',310,'METALLIC',default_value=0.)
    node(u.MaterialExpressionScalarParameter,'Rough',490,'ROUGHNESS',default_value=.55)
    node(u.MaterialExpressionVectorParameter,'Glow',690,'EMISSIVE_COLOR',default_value=u.LinearColor(0,0,0,1))
    mel.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    return m
parents=[master('M_Factory',False),master('M_Print',True)]
instances={}
def surface(slot,desc):
    tex=signs.get(slot)
    rgb=tuple(round(v,4) for v in desc['rgb'])
    # Most factory GLBs store byte palette values divided by 255.
    if not slot.startswith('Line_'): rgb=tuple(max(.013,v**2.2) for v in rgb)
    rough=round(desc['rough'],3)
    metal=round(desc['metal'],3)
    glow=(0.,0.,0.)
    if 'floor_epoxy' in slot: rgb,rough=(.064,.196,.14),.48
    elif 'lamp_bulb' in slot: glow=(10.,9.5,8.5)
    elif 'Daylight' in slot: glow=(2.6,2.9,3.3)
    elif 'lamp_green_on' in slot: glow=(.05,2.,.09)
    elif 'exit_face' in slot: glow=(.01,.08,.025)
    elif 'press_green' in slot: metal,rough=.18,.43
    if tex: rgb=()
    props=(tex,rgb,rough,metal,glow)
    if props in instances: return instances[props]
    name='MI_'+hashlib.sha256(repr(props).encode()).hexdigest()[:12]
    mi=existing(name) or tools.create_asset(name,folder,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi,parents[int(bool(tex))])
    if tex: mel.set_material_instance_texture_parameter_value(mi,'Artwork',textures[tex])
    else: mel.set_material_instance_vector_parameter_value(mi,'Paint',u.LinearColor(*rgb,1))
    mel.set_material_instance_vector_parameter_value(mi,'Glow',u.LinearColor(*glow,1))
    mel.set_material_instance_scalar_parameter_value(mi,'Metal',metal)
    mel.set_material_instance_scalar_parameter_value(mi,'Rough',rough)
    mel.update_material_instance(mi)
    assets.save_loaded_asset(mi,False)
    instances[props]=mi
    return mi

done=set()
mesh_tools=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
for name,row in ref.items():
    actor=actors[name]
    comp=actor.get_component_by_class(u.StaticMeshComponent)
    mesh=comp.static_mesh
    if mesh.get_name() in done: continue
    for i,s in enumerate(comp.get_material_slot_names()):
        slot=str(s)
        desc=row['surfaces'][slot]
        mesh.set_material(i,surface(slot,desc))
    if name=='Factory_Hall':
        body=mesh.get_editor_property('body_setup')
        body.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    elif row['bounds'][0][2]<260 and row['bounds'][1][2]>25 and 'crane_' not in name:
        if mesh_tools.get_simple_collision_count(mesh)==0:
            assert mesh_tools.add_simple_collisions(mesh,u.ScriptingCollisionShapeType.BOX)>=0
    assets.save_loaded_asset(mesh,False)
    done.add(mesh.get_name())
for i in range(18):
    light=actors['Ceiling_%02d'%i].get_component_by_class(u.PointLightComponent)
    light.set_attenuation_radius(870)
    light.set_intensity(1800)
    light.set_cast_shadows(i==2)
    light.set_editor_property('source_radius',20.)
actors['Hazard_SM_press_0'].set_editor_property('tags',['S01.Target','H-CAUGHT-02','maintenance','power_on'])
actors['Markings_Lines'].get_component_by_class(u.StaticMeshComponent).set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
assert levels.save_current_level()
u.log(f'S01 surfaces {len(instances)} instances, {len(done)} meshes, {len(textures)} images')
