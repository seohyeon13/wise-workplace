"""Editor-only authoring of the player Blueprint. Runtime uses the cooked class only."""
from pathlib import Path
import json,unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
folder='/Game/SafeFactory/Press/Training'
assets=u.EditorAssetLibrary
editor=u.BlueprintEditorLibrary
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
world=ed.get_editor_world()
assert world.get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
site=json.loads((root/'SourceArt/Press/Flow/site.json').read_text('utf8'))
tool=u.get_default_object(u.BlueprintDslToolset)
log=root/'Saved/walk-build.txt'
log.write_text('Build grounded controller\n','utf8')
def note(text):
    with log.open('a',encoding='utf8') as f:f.write(str(text)+'\n')
def bp(name,parent):
    if assets.does_asset_exist(folder+'/'+name):return assets.load_asset(folder+'/'+name)
    factory=u.BlueprintFactory()
    factory.set_editor_property('parent_class',parent)
    return u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Blueprint,factory)
operator=bp('BP_FloorOperator',u.Character)
name=operator.get_path_name()
# Discrete movement keys are kept independent so arrows and WASD can be mixed.
directions=[('W','Up','Forward',1),('S','Down','Forward',-1),('A','Left','Right',-1),('D','Right','Right',1)]
keys=[p for a,b,_,_ in directions for p in [a,b]]+['LeftShift','RightShift']
known=set(map(str,editor.list_member_variable_names(operator)))
for key in keys:
    var='Held'+key
    if var not in known:
        assert editor.add_member_variable(operator,var,editor.get_basic_type_by_name('bool')),var
editor.compile_blueprint(operator)
assets.save_loaded_asset(operator,False)
script=[]
for key in keys:
    script.append(f"""(event `Key|{key}` (params (Key))
 (: `Pressed` (set `self.Held{key}` true))
 (: `Released` (set `self.Held{key}` false)))""".replace(': ',':'))
script+=['''(event `InputAxisKey|MouseX` (params (AxisValue))
    (`self.AddControllerYawInput` AxisValue))''',
'''(event `InputAxisKey|MouseY` (params (AxisValue))
    (`self.AddControllerPitchInput` (* AxisValue -1.0)))''']
script.append('''(event `self.ReceiveBeginPlay`
  (`KismetSystemLibrary.PrintString` "S01_WALK_READY" false true))
(event `self.ReceiveTick` (params (DeltaSeconds))
  (if (or (`self.HeldLeftShift`) (`self.HeldRightShift`))
    (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 308.0)
    (else (set `CharacterMovementComponent.MaxWalkSpeed` (`self.CharacterMovement`) 172.0)))''')
for a,b,direction,sign in directions:
    script.append(f"""  (if (or (`self.Held{a}`) (`self.Held{b}`))
    (`self.AddMovementInput` (`self.GetActor{direction}Vector`) {sign}.0))""")
script.append(')')
text='\n'.join(script)
(root/'Saved/operator.dsl').write_text(text,'utf8')
def call(k,*args):
    response=tool.call_method(k,args=args)
    note(response)
    return response
result=call('Write',name,text,'')
editor.compile_blueprint(operator)
saved=call('Read',name,'')
assert 'S01_WALK_READY' in str(saved) and 'AddMovementInput' in str(saved) and 'AddControllerYawInput' in str(saved)
assert str(saved).count('AddMovementInput')>=4
cdo=u.get_default_object(operator.generated_class())
cdo.modify()
elev=73.85
for prop,value in [('base_eye_height',elev),('use_controller_rotation_pitch',False),('use_controller_rotation_roll',False),
                   ('use_controller_rotation_yaw',True)]:
    cdo.set_editor_property(prop,value)
move=cdo.get_editor_property('character_movement')
note(move.get_path_name())
assert 'BP_FloorOperator' in move.get_path_name()
move.modify()
for prop,value in [('max_step_height',12.),('max_walk_speed',172.),('max_acceleration',1360.),
                   ('braking_deceleration_walking',1430.),('ground_friction',8.3),('orient_rotation_to_movement',False)]:
    move.set_editor_property(prop,value)
assert assets.save_loaded_asset(operator,False)
mode=assets.load_asset(folder+'/BP_PressMode')
game=u.get_default_object(mode.generated_class())
game.modify()
game.set_editor_property('default_pawn_class',operator.generated_class())
assert assets.save_loaded_asset(mode,False)
start,=[a for a in ea.get_all_level_actors() if isinstance(a,u.PlayerStart)]
start.modify()
spawn=list(site['entry']);spawn[2]=round(spawn[2]-elev,3)
look=u.MathLibrary.find_look_at_rotation(u.Vector(*site['entry']),u.Vector(*site['look']))
start.set_actor_location_and_rotation(u.Vector(*spawn),look,False,True)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
state=dict(spawn=spawn,eye=elev,walk=172,fast=308,operator='BP_FloorOperator_C')
(root/'SourceArt/Press/Flow/walk.json').write_text(json.dumps(state,indent=1),'utf8')
note('saved operator')
# The base walk graph predates the full player. Keep the camera and animation
# controller when the floor layout is reapplied in a project that has the rig.
if assets.does_asset_exist(folder+'/ABP_Operator'):
    import runpy
    runpy.run_path(str(root/'Tools/player_install.py'))
