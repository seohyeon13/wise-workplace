"""Build the three pass-through animation graphs for aisle crossings."""
import json,unreal as u

def install(root,helpers,actor,write,fields,note):
    editor=u.BlueprintEditorLibrary
    assets=u.EditorAssetLibrary
    tool=u.get_default_object(u.AnimBlueprintDslToolset)
    manager=u.AssetToolsHelpers.get_asset_tools()
    cast=json.loads((root/'SourceArt/Press/Crew/shift.json').read_text('utf8'))['roles']
    for role in helpers['roles']:
        data=cast[role]
        mesh=assets.load_asset('/Game/SafeFactory/Press/Crew/'+data['mesh'])
        skel=mesh.get_editor_property('skeleton')
        name=helpers['asset'](role)
        if assets.does_asset_exist(name):
            blueprint=assets.load_asset(name)
            if blueprint.get_editor_property('target_skeleton')!=skel:
                blueprint.modify()
                blueprint.set_editor_property('target_skeleton',skel)
        else:
            maker=u.AnimBlueprintFactory()
            maker.set_editor_property('target_skeleton',skel)
            folder,short=name.rsplit('/',1)
            blueprint=manager.create_asset(short,folder,u.AnimBlueprint,maker)
        assert blueprint
        variables=dict(vector='PassOffset')
        if role!='Trace':
            variables.update(rotator='FootHeadingL FootHeadingR LookHeading',float='WeightL WeightR')
            variables['vector']+=' SoleL SoleR EffectorL EffectorR BendL BendR'
        fields(blueprint,**variables)
        result=write(tool,blueprint,helpers['pose_graph'](role),'passing-'+role)
        assert 'LinkedInputPose' in result and 'PassOffset' in result and 'ModifyBone' in result
        if role!='Trace':assert result.count('TwoBoneIK')>=2
        cls=blueprint.generated_class()
        assert cls and assets.save_loaded_asset(blueprint,False)
        if mesh.get_editor_property('post_process_anim_blueprint')!=cls:
            mesh.modify()
            mesh.set_editor_property('post_process_anim_blueprint',cls)
            assert assets.save_loaded_asset(mesh,False)
        assert mesh.get_editor_property('post_process_anim_blueprint')==cls
        note('post process ready',role,cls.get_name())
    helpers['install_fields'](editor,u,actor)

