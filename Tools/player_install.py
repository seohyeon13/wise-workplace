"""Author the existing Character and its camera, rig, AnimGraph and input graph."""
from pathlib import Path
import json, runpy, unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
log=saved/'player-build.log'
log.write_text('Operator build\n','utf8')
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
def prop(obj,**kw):
    obj.modify()
    for k,v in kw.items():
        obj.set_editor_property(k,v)
    return obj
def get(obj,k):return obj.get_editor_property(k)
assets=u.EditorAssetLibrary
edit=u.BlueprintEditorLibrary
manager=u.AssetToolsHelpers.get_asset_tools()
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert not ed.get_game_world()
base='/Game/SafeFactory/Press/'
training=base+'Training'
pawn=assets.load_asset(training+'/BP_FloorOperator')
data=json.loads((root/'SourceArt/Press/Crew/operator.json').read_text('utf8'))
fbx=runpy.run_path(str(root/'Tools/crew_fbx.py'))
mesh,clip=fbx['take'](data['mesh'],data['fps'])
assert abs(clip.get_play_length()-(data['frames']-1)/data['fps'])<.01
note('import',mesh,clip.get_play_length())
skel=get(mesh,'skeleton')
abname='ABP_Operator'
if assets.does_asset_exist(training+'/'+abname):
    ab=assets.load_asset(training+'/'+abname)
    if get(ab,'target_skeleton')!=skel:prop(ab,target_skeleton=skel)
else:
    maker=u.AnimBlueprintFactory()
    maker.set_editor_property('target_skeleton',skel)
    ab=manager.create_asset(abname,training,u.AnimBlueprint,maker)
assert ab
anim=u.get_default_object(u.AnimBlueprintDslToolset)
bp=u.get_default_object(u.BlueprintDslToolset)
def write(tool,obj,text,label):
    (saved/(label+'.dsl')).write_text(text,'utf8')
    result=tool.call_method('Write',args=(obj.get_path_name(),text,''))
    (saved/(label+'-write.txt')).write_text(str(result),'utf8')
    note(label,str(result)[-700:])
    assert result and 'revision: "' in str(result) and 'revision: ""' not in str(result),str(result)[:1200]
    edit.compile_blueprint(obj)
    built=tool.call_method('Read',args=(obj.get_path_name(),''))
    (saved/(label+'-read.txt')).write_text(str(built),'utf8')
    return str(built)
def fields(asset,**names):
    known=set(map(str,edit.list_member_variable_names(asset)))
    structs={'vector':u.Vector,'rotator':u.Rotator}
    for typ,vs in names.items():
        pin=edit.get_struct_type(structs[typ].static_struct()) if typ in structs else edit.get_basic_type_by_name(typ)
        for v in vs.split():
            if v not in known:
                assert edit.add_member_variable(asset,v,pin),v
            elif typ in structs and edit.get_member_variable_type(asset,v)!=pin:
                edit.change_member_variable_type(asset,v,pin)
    edit.compile_blueprint(asset)
for typ in ['SequenceEvaluator','TwoWayBlend','LayeredBoneBlend','TwoBoneIK','ModifyBone','LocalToComponentSpace','ComponentToLocalSpace']:
    schema=anim.call_method('Schema',args=(ab.get_path_name(),typ))
    (saved/('player-'+typ+'.txt')).write_text(str(schema),'utf8')
note('ab',ab)
def component(key,cls,parent):
    sm=u.get_engine_subsystem(u.SubobjectDataSubsystem)
    lib=u.SubobjectDataBlueprintFunctionLibrary
    def nodes():
        return {str(lib.get_variable_name(lib.get_data(h))):h for h in sm.k2_gather_subobject_data_for_blueprint(pawn)}
    items=nodes()
    if key not in items:
        params=u.AddNewSubobjectParams(parent_handle=items[parent],new_class=cls,blueprint_context=pawn)
        handle,err=sm.add_new_subobject(params)
        assert lib.is_handle_valid(handle),err
        assert sm.rename_subobject(handle,key),key
        edit.compile_blueprint(pawn)
    item=lib.get_data(nodes()[key])
    result=lib.get_object_for_blueprint(item,pawn)
    note(key,result,lib.get_variable_name(lib.get_data(lib.get_parent_handle(item))))
    assert isinstance(result,cls)
    return result
component('ViewArm',u.SpringArmComponent,'CapsuleComponent')
component('OperatorCamera',u.CameraComponent,'ViewArm')
note('components ready')

tracks=data['tracks']
anim_vars=('BreathTime StepPhase MoveAlpha RunAlpha LowAlpha AirAlpha AirPhase JumpDriveAlpha LeadRightAlpha GatherAlpha LandAlpha LandPhase '
           'BackAlpha SideAlpha RightAlpha TurnAlpha TurnPhase TurnRightAlpha '
           'ActionTime ActionAlpha BodyAlpha PreviousTime PreviousAlpha ReachAlpha AimAlpha')
angles='LookBias PointAim BodyLean'
locations='WristTarget LandingOffset StepShiftL StepShiftR HipShift'
fields(ab,float=anim_vars,rotator=angles,vector=locations)

graph=runpy.run_path(str(root/'Tools/player_anim_graph.py'))['graph']
sprint_path=base+'Crew/A_OperatorSprint'
sprint=None
if assets.does_asset_exist(sprint_path):
    sprint=assets.load_asset(sprint_path)
    assert sprint and get(sprint,'skeleton')==skel
    fields(ab,float='SprintAlpha')
built=write(anim,ab,graph(clip,tracks,sprint),'operator-motion')
if sprint:assert 'SprintAlpha' in built and 'A_OperatorSprint' in built
assert built.count('SequenceEvaluator')>=22 and built.count('LayeredBoneBlend')>=2 and data['mesh'] in built
assert built.count('TwoBoneIK')>=3 and all(b in built for b in ('footGoalL','footGoalR','kneeGuideL','kneeGuideR'))
assert 'LandingOffset' in built
assert assets.save_loaded_asset(ab,False)
note('anim ready')

g=runpy.run_path(str(root/'Tools/player_graph.py'))
passing=runpy.run_path(str(root/'Tools/aisle_graph.py'))
runpy.run_path(str(root/'Tools/aisle_install.py'))['install'](root,passing,pawn,write,fields,note)
fields(pawn,bool=g['flags']+' '+' '.join('Held'+k for k in g['held']),float=anim_vars+' '+g['numbers'],rotator=angles,vector=locations+' PanelTarget GripPad PlantAnchor')
built=write(bp,pawn,g['source'](tracks,' '.join((anim_vars,angles,locations)),training+'/'+abname,data['strides'],passing),'operator-input')
assert 'OP_READY' in built and 'HideBoneByName' in built
assert built.count('GetPostProcessInstance')>=3 and 'PassRunner' in built and 'PassTrace' in built
arm=component('ViewArm',u.SpringArmComponent,'CapsuleComponent')
cam=component('OperatorCamera',u.CameraComponent,'ViewArm')
prop(arm,target_arm_length=320.,socket_offset=u.Vector(0,44,-5),target_offset=u.Vector(0,0,32),
     use_pawn_control_rotation=True,do_collision_test=True,probe_size=13.,enable_camera_lag=False)
prop(cam,relative_location=u.Vector(),relative_rotation=u.Rotator(),field_of_view=84.,use_pawn_control_rotation=False)
p=u.get_default_object(pawn.generated_class())
prop(p,use_controller_rotation_yaw=False,base_eye_height=73.85)
movement=p.character_movement
agent=get(movement,'nav_agent_props')
agent.set_editor_property('can_crouch',True)
prop(movement,nav_agent_props=agent,crouched_half_height=69.,max_walk_speed_crouched=93.,
     jump_z_velocity=375.,air_control=.37,rotation_rate=u.Rotator(yaw=372.),orient_rotation_to_movement=True,
     max_walk_speed=164.,max_acceleration=815.,braking_deceleration_walking=742.,
     ground_friction=8.65,braking_friction_factor=.38104)
rig=p.mesh
rig.modify()
rig.set_skeletal_mesh_asset(mesh)
rig.set_collision_profile_name('NoCollision')
prop(rig,relative_location=u.Vector(0,0,-90.1),relative_rotation=u.Rotator(),bounds_scale=1.33,
     enable_update_rate_optimizations=False,
     visibility_based_anim_tick_option=u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
rig.set_animation_mode(u.AnimationMode.ANIMATION_BLUEPRINT)
rig.set_anim_instance_class(ab.generated_class())
version=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))['version']
wardrobe=runpy.run_path(str(root/'Tools/player_materials.py'))['make'](root,base+'Crew')
materials={k:wardrobe[k] if k in wardrobe else assets.load_asset(base+'Crew/M_'+k+version)
           for k in map(str,rig.get_material_slot_names())}
assert set(wardrobe)<=set(materials) and all(materials.values()),materials
slots=list(get(mesh,'materials'))
for slot in slots:slot.set_editor_property('material_interface',materials[str(get(slot,'material_slot_name'))])
prop(mesh,materials=slots)
assert assets.save_loaded_asset(mesh,False)
for i,k in enumerate(rig.get_material_slot_names()):rig.set_material(i,materials[str(k)])
note('operator',rig,get(rig,'anim_class'),get(rig,'relative_location'),rig.get_materials())
assert get(rig,'anim_class')==ab.generated_class() and get(rig,'skeletal_mesh_asset')==mesh
assert assets.save_loaded_asset(pawn,False)
note('player ready')
runpy.run_path(str(root/'Tools/training_press.py'),init_globals={'refresh_operator_hud':True})
note('HUD ready')
if ed.get_editor_world().get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press':
    runpy.run_path(str(root/'Tools/player_contacts.py'))
