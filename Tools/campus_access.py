"""Compile the original floor character and all bidirectional entrances on L_Press."""
from pathlib import Path
import unreal as u, runpy, json, traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
saved=root/'Saved'
log=saved/'campus-access.log'
log.write_text('Start\n','utf8')
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
def mod(key):return runpy.run_path(str(root/'Tools'/(key+'.py')))
assets=u.EditorAssetLibrary
edit=u.BlueprintEditorLibrary
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
main='/Game/SafeFactory/Press/L_Press'
folder='/Game/SafeFactory/Press/Campus'
db=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))
tool=u.get_default_object(u.BlueprintDslToolset)
def write(obj,text,label,tokens):
    path=saved/(label+'.dsl')
    old=saved/(label+'-applied.dsl')
    ref=obj.get_path_name()
    path.write_text(text,'utf8')
    if old.exists() and old.read_text('utf8')==text:
        previous=str(tool.call_method('Read',args=(ref,'')))
        if all(k in previous for k in tokens):
            note(label,'already installed');return
    note(label,'writing',len(text))
    result=str(tool.call_method('Write',args=(ref,text,'')))
    (saved/(label+'-write.txt')).write_text(result,'utf8')
    assert result and 'revision: "' in result and 'revision: ""' not in result,result[:1100]
    edit.compile_blueprint(obj)
    built=str(tool.call_method('Read',args=(ref,'')))
    (saved/(label+'-read.txt')).write_text(built,'utf8')
    assert all(k in built for k in tokens),[k for k in tokens if k not in built]
    assert assets.save_loaded_asset(obj,False),ref
    old.write_text(text,'utf8')
    note(label,'applied',len(built))
def install():
    assert not ed.get_game_world()
    if ed.get_editor_world().get_path_name()!=main+'.L_Press':lv.load_level(main)
    assert ed.get_editor_world().get_path_name()==main+'.L_Press'
    player=mod('campus_player')
    player['apply'](globals())
    key='BP_YardDoor'
    ref=folder+'/'+key
    if assets.does_asset_exist(ref):
        bp=assets.load_asset(ref)
    else:
        f=u.BlueprintFactory()
        f.set_editor_property('parent_class',u.Actor)
        bp=u.AssetToolsHelpers.get_asset_tools().create_asset(key,folder,u.Blueprint,f)
    assert bp
    prior=set(map(str,edit.list_member_variable_names(bp)))
    note('properties',[p for p in prior if not p.startswith('/')])
    for kind,items in {'int':'DoorNumber Pulse Stage','float':'Seconds Radius Travel BackSwitch Side Gap Age ReturnFrom',
          'bool':'WantsOpen Opened','panel':'LeftPanel RightPanel'}.items():
        pin=edit.get_object_reference_type(u.StaticMeshActor.static_class()) if kind=='panel' else edit.get_basic_type_by_name(kind)
        for v in items.split():
            if v not in prior:
                assert edit.add_member_variable(bp,v,pin),v
                if hasattr(edit,'set_blueprint_variable_instance_editable'):
                    edit.set_blueprint_variable_instance_editable(bp,v,True)
    edit.compile_blueprint(bp)
    tracks=json.loads((root/'SourceArt/Press/Crew/operator.json').read_text('utf8'))['tracks']
    src=mod('campus_interaction')['logic'](tracks)
    assert src.count('(')==src.count(')')
    write(bp,src,'campus-door',['SF_DOOR_GRASP','SF_DOOR_OPEN','SF_DOOR_BUTTON','SF_DOOR_CLEARANCE','PanelTarget','LeftPanel','RightPanel','PlaySoundAtLocation'])
    doors=db['access']
    actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
    cls=bp.generated_class()
    for key,r in doors.items():
        loc=u.Vector(*r['at'])
        rot=u.Rotator(yaw=r['yaw'])
        label='Access_'+key
        a=actors.get(label)
        if not a:
            a=ea.spawn_actor_from_class(cls,loc,rot)
            a.set_actor_label(label)
        assert a.get_class()==cls and a.get_actor_label()==label
        a.modify()
        a.set_folder_path('Press/Campus/Access')
        a.set_editor_property('tags',[label,'Campus','YardDoor'])
        a.set_actor_location_and_rotation(loc,rot,False,True)
        assert (a.get_actor_location()-loc).length()<.05,(label,a.get_actor_location(),loc)
        for k,v in dict(DoorNumber=r['index'],Seconds=r['duration'],Radius=r['range'],Travel=r['travel'],BackSwitch=r['backSwitch'],
                        LeftPanel=actors['Campus_'+r['left']],RightPanel=actors['Campus_'+r['right']]).items():
            a.set_editor_property(k,v)
            value=a.get_editor_property(k)
            assert value==v or isinstance(v,float) and abs(v-value)<1.e-4,(key,k,v,value)
        note(label,a.get_actor_location(),r['index'],r['travel'])
    assert lv.save_current_level()
    note('PASSED',len(doors))
if __name__!='campus_access_library':
    try:install()
    except Exception:note(traceback.format_exc());raise
