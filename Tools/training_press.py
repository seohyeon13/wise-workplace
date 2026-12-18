from pathlib import Path
import unreal as u,runpy
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
tool=u.get_default_object(u.BlueprintDslToolset)
folder='/Game/SafeFactory/Press/Training'
assets=u.EditorAssetLibrary
editor=u.BlueprintEditorLibrary
def get_bp(name,parent):
    asset=folder+'/'+name
    if assets.does_asset_exist(asset): return assets.load_asset(asset)
    factory=u.BlueprintFactory()
    factory.set_editor_property('parent_class',parent)
    bp=u.AssetToolsHelpers.get_asset_tools().create_asset(name,folder,u.Blueprint,factory)
    assets.save_loaded_asset(bp,False)
    return bp
probe=globals().get('probe_only',False)
hud=get_bp('BP_PressGraphProbe' if probe else 'BP_PressHUD',u.HUD)
path=hud.get_path_name()
def call(method,*args):
    return tool.call_method(method,args=args)
import json
spec=json.loads((root/'Reference/shared/scenarios/s01.json').read_text(encoding='utf8'))
assert spec['hazard']['ordered']
assert [x['action'] for x in spec['hazard']['fix']]==['power_off','lock','tag']
# The four mesh actors exist once in the current lesson. Keep the bootstrap
# script usable on the very first map, before the cabinet has been imported.
parts=['Live','Stop','Lock','Tag']
panel=all(assets.does_asset_exist(folder+'/BP_Panel'+key) for key in parts)
crew=all(assets.does_asset_exist(folder+'/BP_Shift'+key) for key in ['Service','Signed'])
controls=probe or globals().get('refresh_operator_hud',False) or any(a.get_actor_label()=='Shift_Hydro' for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors())
if controls:
    line=runpy.run_path(str(root/'Tools/line_hud.py'))
    line['add'](editor,u,hud)
campus=controls and (globals().get('refresh_campus',False) or any(a.get_actor_label()=='Campus_Sun' for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()))
if campus:
    park=json.loads((root/'SourceArt/Press/Campus/site.json').read_text('utf8'))
    overlay=runpy.run_path(str(root/'Tools/campus_overlay.py'))
    overlay['variables'](editor,hud)
def show_parts(entry,changes):
    if not panel:return ''
    code=[]
    for key,visible in changes.items():
        v='_part'+entry+key
        name=('BP_Shift' if key in ('Service','Signed') else 'BP_Panel')+key
        cls=folder+'/'+name+'.'+name+'_C'
        code.append(f'''(bind {v} (`GameplayStatics.GetActorOfClass` "{cls}"))
        (if (`KismetSystemLibrary.IsValid` {v})
            (`Actor.SetActorHiddenInGame` {v} {'false' if visible else 'true'})
            (else (`KismetSystemLibrary.PrintString` "S01_PANEL_MISSING_{key}" false true)))''')
    return '\n'.join(code)
start_state=dict(Live=True,Stop=False,Lock=False,Tag=False)
switch_changes=[dict(Live=False,Stop=True),dict(Lock=True),dict(Tag=True)]
if crew:
    start_state.update(Service=True,Signed=False)
    switch_changes[2].update(Service=False,Signed=True)
operator=controls and assets.does_asset_exist(folder+'/ABP_Operator')
sync_panel=operator and panel
for var in ['Progress','Mistakes','Notice']+(['PanelShown','PanelWait'] if sync_panel else []):
    if var not in [str(v) for v in editor.list_member_variable_names(hud)]:
        assert editor.add_member_variable(hud,var,editor.get_basic_type_by_name('float' if var=='PanelWait' else 'int'))
editor.compile_blueprint(hud)
def color(r,g,b,a=1.):
    return f'(struct :`R` {r} :`G` {g} :`B` {b} :`A` {a})'
mint=color(.22,.98,.66)
white=color(.95,.98,1.)
def draw(text,y,col=white,size=1.22):
    return f'(`self.DrawText` "{text}" {col} 38.0 {y}.0 :`Scale` {size})'
source=f"""
(event `self.ReceiveBeginPlay`
    (`self.EnableInput` (`GameplayStatics.GetPlayerController` 0))
    {show_parts('Start',start_state)}
    (`KismetSystemLibrary.PrintString` "S01_READY" false true))
(event `self.ReceiveDrawHUD`
    (params (SizeX) (SizeY))
    (`self.DrawRect` {color(.006,.023,.026,.91)} 20.0 20.0 476.0 107.0)
    (`self.DrawRect` {mint} 20.0 20.0 4.0 107.0)
    {draw('01    /    프레스 작업장       ·       정비 전 점검',31,mint)}
    (if (== (`self.Progress`) 3)
        {draw('점검 완료    ·    3 / 3',61)}
        (if (== (`self.Mistakes`) 0)
            {draw('첫 시도 성공     |     R   다시 시작',90,mint)}
            (else {draw('순서 오류 후 완료     |     R   다시 시작',90)}))
        (else
            {draw('1   전원 차단       2   잠금       3   표지 부착       R   초기화',61)}
            (if (== (`self.Notice`) 1)
                {draw('정비 중인 프레스 가까이 이동하세요.',90)}
                (elif (== (`self.Notice`) 2) {draw('순서를 확인하고 다시 선택하세요.',90,color(1.,.56,.16))}
                (elif (== (`self.Progress`) 1) {draw('1 / 3     전원 차단 확인',90,mint)}
                (elif (== (`self.Progress`) 2) {draw('2 / 3     잠금 확인',90,mint)}
                (else {draw('0 / 3     정비 중인 프레스를 찾아 조치를 선택하세요.',90)}))))))))
(event `Key|R` (params (Key)) (:`Pressed`
    {show_parts('Reset',start_state)}
    (set `self.Progress` 0) (set `self.Mistakes` 0) (set `self.Notice` 0)))
"""
x,y,z=spec['hazard']['pos']
for i,key in enumerate(['One','Two','Three']):
    source+=f"""
(event `Key|{key}` (params (Key)) (:`Pressed`
    (if (< (`self.Progress`) 3)
        (if (> (`KismetMathLibrary.Vector_Distance` (`Actor.K2_GetActorLocation` (`GameplayStatics.GetPlayerPawn` 0)) ({x*100} {z*100} 140.0)) 370.0)
            (set `self.Notice` 1)
            (elif (== (`self.Progress`) {i})
                (set `self.Progress` {i+1}) (set `self.Notice` 0)
                {'' if sync_panel else show_parts(key,switch_changes[i])}
                (`KismetSystemLibrary.PrintString` "S01_STEP_{i+1}" false true)
            (else (set `self.Mistakes` (+ (`self.Mistakes`) 1)) (set `self.Notice` 2)))))))
"""
if controls:source=line['enhance'](source,color,draw)
if operator:
    gestures=runpy.run_path(str(root/'Tools/player_graph.py'))
    tracks=json.loads((root/'SourceArt/Press/Crew/operator.json').read_text('utf8'))['tracks']
    steps=[show_parts(key,change) for key,change in zip(['One','Two','Three'],switch_changes)] if sync_panel else []
    source=gestures['enhance_hud'](source,tracks,color,steps)
if campus:
    source=overlay['extend'](source,color,park)
stem='line-probe' if probe else 'lesson'
(root/'Saved'/(stem+'.dsl')).write_text(source,encoding='utf8')
result=call('Write',path,source,'')
(root/'Saved'/(stem+'-graph.txt')).write_text(str(result),encoding='utf8')
editor.compile_blueprint(hud)
if panel:
    built=str(call('Read',path,''))
    (root/'Saved'/(stem+'-readback.txt')).write_text(built,'utf8')
    count=18 if crew else 12
    assert 'S01_READY' in built and 'S01_STEP_3' in built and built.count('SetActorHiddenInGame')==count,str(result)[:1024]
    if controls:
        for token in ['S01_HOLD5','S01_HOLD6','S01_REQUEST5','S01_REQUEST6','S01_CANCEL5','S01_CANCEL6','Key|E','Key|H']:
            assert token in built,(token,str(result)[:2048])
        assert built.count('SetPlayRate')==6
        counters=line['COUNTERS']
        assert built.count('GetAllActorsWithTag')==7+len(counters)
        assert built.count('SetScalarParameterValueOnMaterials')==10+len(counters)
        for tag in ('Station_ReadQC','Station_ReadBand','Shift_Trace',*('Station_Read'+k for k in counters)):
            assert built.count(tag)==1,tag
        assert 'S01_AUDIO_TEST_END' in built
        if campus:
            for token in ['DrawMaterialSimple','SiteRadar','SF_RADAR_READY','SetVectorParameterValue','DrawTexture','SF_MAP_OPEN','SF_MAP_CLOSED','Key|M','Key|G','SF_CAMPUS_GATE','SF_CAMPUS_SHOP',park['assets']['Plan']]:
                assert token in built,(token,str(result)[:1280])
assert assets.save_loaded_asset(hud,False)
def activate():
    mode=get_bp('BP_PressMode',u.GameModeBase)
    game_source='''(event `self.InitializeHUDForPlayer`
        (params (NewPlayer))
        (`PlayerController.ClientSetHUD` NewPlayer "/Game/SafeFactory/Press/Training/BP_PressHUD.BP_PressHUD_C"))'''
    call('Write',mode.get_path_name(),game_source,'')
    editor.compile_blueprint(mode)
    cdo=u.get_default_object(mode.generated_class())
    cdo.modify()
    cdo.set_editor_property('hud_class',hud.generated_class())
    assets.save_loaded_asset(mode,False)
    world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
    assert world.get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
    settings=world.get_world_settings()
    settings.modify()
    settings.set_editor_property('default_game_mode',mode.generated_class())
    assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
if not probe and not globals().get('refresh_operator_hud',False):activate()
