"""UE Python commandlet. Update only the dedicated sprint clip and the existing AnimGraph."""
import json
from pathlib import Path
import runpy

import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
out=root/'Saved/RunReview'
data=json.loads((root/'SourceArt/Press/Crew/operator.json').read_text('utf8'))
take=json.loads((out/'Sprint.json').read_text('utf8'))
assert take['mesh']==data['mesh'] and len(take['tracks'])==53
assert all(len(v)==take['fps']+1 and v[0]==v[-1] for v in take['tracks'].values())
log=out/'import.txt'
log.write_text('Sprint import\n',encoding='utf8')

def note(*args):
    with log.open('a',encoding='utf8') as stream:
        print(*args,file=stream)

assets=u.EditorAssetLibrary
edit=u.BlueprintEditorLibrary
base='/Game/SafeFactory/Press/'
crew=base+'Crew'
name='A_OperatorSprint'
path=crew+'/'+name
mesh=assets.load_asset(crew+'/'+take['mesh'])
clip=assets.load_asset(crew+'/'+take['mesh']+'_Anim')
bp=assets.load_asset(base+'Training/ABP_Operator')
skel=mesh.get_editor_property('skeleton')
assert skel and bp.get_editor_property('target_skeleton')==skel
assert clip and abs(clip.get_play_length()-(data['frames']-1)/data['fps'])<.01
assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()

if assets.does_asset_exist(path):
    seq=assets.load_asset(path)
else:
    factory=u.AnimSequenceFactory()
    factory.set_editor_property('target_skeleton',skel)
    seq=u.AssetToolsHelpers.get_asset_tools().create_asset(name,crew,u.AnimSequence,factory)
assert seq and seq.get_editor_property('skeleton')==skel
ctrl=seq.get_editor_property('controller')
model=seq.get_editor_property('data_model_interface')
note(seq,ctrl,model)
seq.modify()
ctrl.open_bracket('Author distance-matched forward sprint',False)
try:
    if model.get_num_bone_tracks():
        ctrl.remove_all_bone_tracks(False)
    ctrl.set_frame_rate(u.FrameRate(take['fps'],1),False)
    frame=u.FrameNumber()
    frame.set_editor_property('value',take['fps'])
    ctrl.set_number_of_frames(frame,False)
    for bone,values in take['tracks'].items():
        ctrl.add_bone_curve(bone,False)
        assert ctrl.set_bone_track_keys(bone,[u.Vector(*v[:3]) for v in values],
                                        [u.Quat(*v[3:7]) for v in values],
                                        [u.Vector(*v[7:]) for v in values],False),bone
    if hasattr(ctrl,'notify_populated'):
        ctrl.notify_populated()
finally:
    ctrl.close_bracket(False)
note('clip',model.get_num_bone_tracks(),model.get_frame_rate(),seq.get_play_length())
assert model.get_num_bone_tracks()==len(take['tracks'])
assert abs(seq.get_play_length()-1.)<.0001
assert assets.save_loaded_asset(seq,False)
# New installations need the graph once. A clip-only iteration preserves
# local blueprint edits and still checks the existing evaluator wiring.
tool=u.get_default_object(u.AnimBlueprintDslToolset)
rewrite_graph='SprintAlpha' not in set(map(str,edit.list_member_variable_names(bp))) or '-RebuildSprintGraph' in u.SystemLibrary.get_command_line()
if rewrite_graph:
    if 'SprintAlpha' not in set(map(str,edit.list_member_variable_names(bp))):
        assert edit.add_member_variable(bp,'SprintAlpha',edit.get_basic_type_by_name('float'))
        edit.compile_blueprint(bp)
    graph=runpy.run_path(str(root/'Tools/player_anim_graph.py'))['graph']
    dsl=graph(clip,data['tracks'],seq)
    (out/'sprint.dsl').write_text(dsl,encoding='utf8')
    result=str(tool.call_method('Write',args=(bp.get_path_name(),dsl,'')))
    (out/'sprint-write.txt').write_text(result,encoding='utf8')
    assert 'revision: "' in result and 'revision: ""' not in result,result[:1200]
    edit.compile_blueprint(bp)
built=str(tool.call_method('Read',args=(bp.get_path_name(),'')))
(out/'sprint-read.txt').write_text(built,encoding='utf8')
assert built.count('SequenceEvaluator')>=26 and built.count('LayeredBoneBlend')>=2 and built.count('TwoBoneIK')>=3
for keyword in ('footGoalL','footGoalR','kneeGuideL','kneeGuideR','LandingOffset','JumpDriveAlpha','SprintAlpha',name):
    assert keyword in built,keyword
if rewrite_graph:
    assert assets.save_loaded_asset(bp,False)
note('Updated',seq,take.get('source'),take.get('sourceSha256'),'verified',bp,'graph rebuilt',rewrite_graph)