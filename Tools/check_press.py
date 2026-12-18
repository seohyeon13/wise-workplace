"""Read back UE actor bounds, surface slots and training tags after opening the map."""
from pathlib import Path
import json,math,itertools
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
data=root/'SourceArt/Press'
ref=json.loads((data/'reference.json').read_text(encoding='utf8'))
scene=json.loads((data/'scene.json').read_text(encoding='utf8'))
allactors=u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors()
actors={a.get_actor_label():a for a in allactors}
flow='Flow_Crown' in actors
if flow:
    scene=json.loads((data/'Flow/site.json').read_text('utf8'))
    flow_models=json.loads((data/'Flow/models.json').read_text('utf8'))
    chosen=data/'Flow/revisions.json'
    revisions=json.loads(chosen.read_text('utf8')) if chosen.is_file() else {}
report={'objects':{},'lights':{},'missing':[]}
stock={}
if flow and actors['Prop_023_SM_press_raw_15'].get_component_by_class(u.StaticMeshComponent).static_mesh.get_name().startswith('SM_UB'):
    batch=json.loads((data/'Stock/sets.json').read_text('utf8'))
    stock=batch['sets']
    report['stock']=dict(version=batch['version'],profile=batch['profile'])
models=json.loads((data/'Catalog/models.json').read_text()) if (data/'Catalog/models.json').exists() else {}
if 'Printed_Plates' in actors:
    models.update(json.loads((data/'Patina/models.json').read_text()))
    plates=actors['Printed_Plates'].get_component_by_class(u.StaticMeshComponent)
    report['printing']=dict(mesh=plates.static_mesh.get_name(),materials=[m.get_name() for m in plates.get_materials()])
bays=json.loads((data/'Stores/bays.json').read_text()) if (data/'Stores/bays.json').exists() else {}
mesh_tools=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
def xyz(v): return [round(x,3) for x in [v.x,v.y,v.z]]
# UE unions the bounds of every render LOD. Read the actual LOD0 vertices
# for dimensions, retain the union for culling QA and measure distant drift
# separately. Do not change the .5 cm limit against the source layout.
_surface_cache={}
def render_boxes(c,obj):
    ctr,ext=obj.get_actor_bounds(False)
    union=[xyz(ctr-ext),xyz(ctr+ext)]
    mesh=c.static_mesh
    # BoundsScale pads culling for the strip's moving loop. Inspect the
    # undeformed vertices for placement, and retain both boxes in the report.
    if mesh_tools.get_lod_count(mesh)<=1 and abs(c.get_editor_property('bounds_scale')-1.)<.0001:
        return union,union
    path=mesh.get_path_name()
    if path not in _surface_cache:
        boxes=[]
        for lod in range(mesh_tools.get_lod_count(mesh)):
            low=[float('inf')]*3;hi=[-float('inf')]*3
            count=0
            for j in range(mesh.get_num_sections(lod)):
                p,ix,*_=u.ProceduralMeshLibrary.get_section_from_static_mesh(mesh,lod,j)
                count+=len(ix)//3
                if not p:continue
                for k,key in enumerate(('x','y','z')):
                    vals=[getattr(q,key) for q in p]
                    low[k]=min(low[k],min(vals));hi[k]=max(hi[k],max(vals))
            assert count==mesh.get_num_triangles(lod)>0,(path,lod,count)
            boxes.append((low,hi))
        _surface_cache[path]=boxes
        radius=math.dist(*boxes[0])*.5
        sizes=mesh_tools.get_lod_screen_sizes(mesh)
        records=[]
        for idx,box in enumerate(boxes):
            drift=max(abs(v-t) for a,b in zip(boxes[0],box) for v,t in zip(a,b))
            records.append(dict(local_cm=[[round(z,4) for z in row] for row in box],max_axis_deviation_cm=round(drift,4),
                screen_fraction=round(sizes[idx],3),screen_px_1080=round(drift*1080*sizes[idx]/(2.*radius),3),
                triangles=mesh.get_num_triangles(idx)))
        report.setdefault('render_lods',{})[mesh.get_name()]=records
    tr=obj.get_actor_transform()
    world=[xyz(tr.transform_location(u.Vector(*v))) for v in itertools.product(*zip(*_surface_cache[path][0]))]
    exact=[[fn(cols) for cols in zip(*world)] for fn in (min,max)]
    assert all(a-.025<=b<=c+.025 for a,b,c in zip(union[0],exact[0],union[1]))
    assert all(a-.025<=b<=c+.025 for a,b,c in zip(union[0],exact[1],union[1]))
    return exact,union

for row in scene['actors']:
    name=row['key']+'_'+row['asset']
    if name not in actors:
        report['missing'].append(name)
        continue
    obj=actors[name]
    c=obj.get_component_by_class(u.StaticMeshComponent)
    bounds,culling=render_boxes(c,obj)
    expected=[list(side) for side in ref[name]['bounds']]
    if flow and name=='Markings_Lines':expected=json.loads((data/'Flow/marks.json').read_text())['bounds']
    if c.static_mesh.get_name().startswith(('SM_Photo_','SM_Cast0','SM_Bay','SM_UB')):
        exported=stock[name] if name in stock else bays[name] if c.static_mesh.get_name().startswith('SM_Bay') else models[row['asset']]
        if name in bays and c.static_mesh.get_name().startswith('SM_Bay'):
            assert c.static_mesh.get_num_uv_channels()>=2 if hasattr(c.static_mesh,'get_num_uv_channels') else True
        assert exported['name']==c.static_mesh.get_name()
        t=math.radians(row['yaw'])
        cx,cy,cz=row['xyz']
        sx,sy,sz=row.get('scale',(1.,1.,1.))
        points=[(cx+sx*x*math.cos(t)-sy*y*math.sin(t),cy+sx*x*math.sin(t)+sy*y*math.cos(t),cz+sz*z)
                for x,y,z in itertools.product(*zip(*exported['bounds']))]
        expected=[[f(values) for values in zip(*points)] for f in (min,max)]
    # Cooling fins in detail_press.py have a 180.6 mm radius on the 2.62 m axle.
    if c.static_mesh.get_name() in ('SM_ForgedLine','SM_ForgedTraining'):
        expected[1][2]=262.+18.06
    err=max(abs(a-b) for side,r in zip(bounds,expected) for a,b in zip(side,r))
    slots=[str(s) for s in c.get_material_slot_names()]
    report['objects'][name]=dict(mesh=c.static_mesh.get_name(),bounds=bounds,culling_bounds=culling,error_cm=round(err,3),slots=slots,
        materials=[m.get_name() if m else None for m in c.get_materials()],
        scale=xyz(obj.get_actor_scale3d()),profile=str(c.get_collision_profile_name()),tags=list(map(str,obj.get_editor_property('tags'))),position=xyz(obj.get_actor_location()),yaw=obj.get_actor_rotation().yaw,
        simple_shapes=mesh_tools.get_simple_collision_count(c.static_mesh),
        collision=str(c.static_mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')))
for a in allactors:
    if isinstance(a,u.PointLight):
        light=a.get_component_by_class(u.PointLightComponent)
        report['lights'][a.get_actor_label()]=dict(xyz=xyz(a.get_actor_location()),radius=light.get_editor_property('attenuation_radius'),intensity=light.get_editor_property('intensity'))
report['starts']=sum(isinstance(a,u.PlayerStart) for a in allactors)
if 'LoadingShutter' in actors:
    door=actors['LoadingShutter'].get_component_by_class(u.StaticMeshComponent)
    report['door']=dict(mesh=door.static_mesh.get_name(),materials=[m.get_name() if m else None for m in door.get_materials()])
if 'Factory_Overhead' in actors:
    services=actors['Factory_Overhead'].get_component_by_class(u.StaticMeshComponent)
    report['services']=dict(mesh=services.static_mesh.get_name(),materials=[m.get_name() if m else None for m in services.get_materials()])
report['cameras']=sum(isinstance(a,u.CameraActor) for a in allactors)
if flow:
    report['process']={}
    for k,model in flow_models.items():
        obj=actors['Flow_'+k]
        c=obj.get_component_by_class(u.StaticMeshComponent)
        mesh=c.static_mesh
        bounds,culling=render_boxes(c,obj)
        err=max(abs(a-b) for side,r in zip(bounds,model['bounds']) for a,b in zip(side,r))
        report['process'][k]=dict(mesh=mesh.get_name(),bounds=bounds,culling_bounds=culling,error_cm=round(err,3),
            profile=str(c.get_collision_profile_name()),position=xyz(obj.get_actor_location()),
            tags=list(map(str,obj.get_editor_property('tags'))),
            simple_shapes=mesh_tools.get_simple_collision_count(mesh),
            collision=str(mesh.get_editor_property('body_setup').get_editor_property('collision_trace_flag')),
            slots=list(map(str,c.get_material_slot_names())),materials=[m.get_name() if m else None for m in c.get_materials()])
    player,=[a for a in allactors if isinstance(a,u.PlayerStart)]
    report['entry']=xyz(player.get_actor_location())
    walk=data/'Flow/walk.json'
    if walk.exists():
        standing=json.loads(walk.read_text('utf8'))
        mode=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_world_settings().get_editor_property('default_game_mode')
        default=u.get_default_object(mode).get_editor_property('default_pawn_class')
        report['pawn']=default.get_name()
        assert report['pawn']==standing['operator'],report['pawn']
        report['spawn']=report['entry']
        assert max(abs(a-b) for a,b in zip(standing['spawn'],report['spawn']))<.1
        report['entry']=report['spawn'][:2]+[round(report['spawn'][2]+standing['eye'],2)]
    report['look_angles']=[player.get_actor_rotation().pitch,player.get_actor_rotation().yaw]
    report['flow_label_count']=sum(1 for a in allactors if a.get_actor_label().startswith('Flow_'))
if 'Lesson_Cabinet' in actors:
    parts=json.loads((data/'Lesson/panel.json').read_text('utf8'))
    report['lesson']={}
    for key,t in actors.items():
        if not key.startswith('Lesson_'):continue
        name=key.split('_')[1]
        part=parts['meshes'][name]
        component=t.get_component_by_class(u.StaticMeshComponent)
        model=component.static_mesh.get_name()
        bounds,culling=render_boxes(component,t)
        assert model==part['mesh'],(model,part)
        hidden=bool(t.get_editor_property('hidden'))
        assert hidden==(name in ('Stop','Lock','Tag')),(key,hidden)
        if hidden:t.set_is_temporarily_hidden_in_editor(True)
        mats=[m.get_name() for m in component.get_materials()]
        assert len(mats)==len(part['slots'])
        report['lesson'][key]=dict(mesh=model,materials=mats,hidden=hidden,actor=t.get_class().get_name(),bounds=bounds,culling_bounds=culling)
    assert len(report['lesson'])==15,sorted(report['lesson'])
if 'Shift_Press' in actors:
    spec=json.loads((data/'Crew/shift.json').read_text('utf8'))
    shift=report['shift']=dict(version=spec['version'],period_s=spec['period_s'],roles={},fixtures={})
    for name,row in spec['roles'].items():
        actor=actors['Shift_'+name]
        c=actor.get_component_by_class(u.SkeletalMeshComponent)
        mesh=c.get_skeletal_mesh_asset()
        rec=c.get_editor_property('animation_data')
        clip=rec.get_editor_property('anim_to_play')
        assert mesh.get_name()==row['mesh'] and abs(clip.get_play_length()-spec['period_s'])<.06
        assert rec.get_editor_property('saved_looping') and rec.get_editor_property('saved_playing')
        assert abs(rec.get_editor_property('saved_position'))<.001
        profile=str(c.get_collision_profile_name())
        fitted=mesh.get_editor_property('physics_asset')
        override=c.get_editor_property('physics_asset_override')
        post=mesh.get_editor_property('post_process_anim_blueprint')
        if fitted and fitted.get_name().startswith('PH_Shift') and name!='Signed':
            assert 'style' in row and c.get_collision_enabled()==u.CollisionEnabled.QUERY_ONLY,(name,profile)
            response=str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_PAWN))
            assert 'BLOCK' in response,(name,profile,response)
            assert 'IGNORE' in str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_VISIBILITY))
            assert 'IGNORE' in str(c.get_collision_response_to_channel(u.CollisionChannel.ECC_CAMERA)),name
            assert c.get_editor_property('can_character_step_up_on')==u.CanBeCharacterBase.ECB_NO
            if name in ('Runner','Dispatch'):
                assert override and override.get_name()=='PH_Aisle'+row['mesh'][len('SK_Shift'):],name
        else:assert profile=='NoCollision',(name,profile)
        hidden=actor.get_editor_property('hidden')
        assert hidden==(name=='Signed')
        if hidden:actor.set_is_temporarily_hidden_in_editor(True)
        shift['roles'][name]=dict(mesh=mesh.get_name(),animation=clip.get_name(),
            skeleton=mesh.get_editor_property('skeleton').get_name(),duration=clip.get_play_length(),
            origin=xyz(actor.get_actor_location()),actor=actor.get_class().get_name(),hidden=hidden,
            profile=profile,physics=fitted.get_name() if fitted else None,
            blockingBody=override.get_name() if override else None,
            postProcess=post.get_name() if post else None,
            bones=[str(c.get_bone_name(i)) for i in range(c.get_num_bones())],
            materials=[m.get_name() for m in c.get_materials()])
    for name,row in spec['fixtures'].items():
        actor=actors['Station_'+name]
        c=actor.get_component_by_class(u.StaticMeshComponent)
        limits,culling=render_boxes(c,actor)
        error=max(abs(x-y) for a,b in zip(limits,row['bounds']) for x,y in zip(a,b))
        assert error<.28,(name,error)
        shift['fixtures'][name]=dict(mesh=c.static_mesh.get_name(),bounds=limits,culling_bounds=culling,error_cm=error,
            profile=str(c.get_collision_profile_name()),physics=row['collision'],
            materials=[m.get_name() for m in c.get_materials()])
if 'shift' in report and 'collector' in spec:
    box=shift['fixtures']['Collector']
    motor=shift['roles']['Hydro']
    info=spec['collector']
    assert box['profile']=='BlockAll' and box['mesh']==spec['fixtures']['Collector']['mesh']
    assert box['bounds'][0][0]>-148. and box['bounds'][1][1]<720.
    for obj in [box,motor]:
        assert 'M_SFTrace'+info['revision'] in obj['materials']
    assert all('part06_%02d'%i in motor['bones'] for i in range(1,16))
    assert all('tray06_%d'%i in motor['bones'] for i in range(1,4))
    shift['collector']=info
if 'shift' in report and 'inspection' in spec:
    # Read back each installed enamel slot including CP-02's distinct UV mask.
    # P-05/06 store pigment per vertex. Read UVs from the imported meshes.
    import runpy
    rule=runpy.run_path(str(root/'Tools/press_finish.py'))
    def read_coating(mesh,baked):
        """Check the imported LOD0 in the editor. The iron shader uses UV 1-3.
        Read the entire painted surface, including the small cabinet covers."""
        FINISH,METAL,ROUGH=rule["FINISH"],rule["METAL"],rule["ROUGH"]
        query=u.GeometryScript_MeshQueries
        # Python bindings across versions differ at the plural acronym boundary.
        def method(key):
            return next(getattr(query,n) for n in dir(query) if n.replace('_','')==key)
        uv=method('gettriangleuvs')
        dyn=u.DynamicMesh()
        _,outcome=u.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(
            mesh,dyn,u.GeometryScriptCopyMeshFromAssetOptions(),u.GeometryScriptMeshReadLOD())
        assert outcome==u.GeometryScriptOutcomePins.SUCCESS,(mesh,outcome)
        count=method('getnumtriangleids')(dyn)
        assert count and not method('gethastriangleidgaps')(dyn)
        assert method('getnumuvsets')(dyn)>=5
        measured={k:dict(triangles=0) for k in FINISH}
        totals={k:[0.]*5 for k in FINISH}
        # Reject the four obsolete body and cabinet pigments even on small covers.
        find=lambda v:tuple(round(x,3) for x in v)
        colors={find(rgb):k for k,(rgb,_) in FINISH.items()}
        for idx in range(count):
            rg=uv(dyn,1,idx)
            bq=uv(dyn,2,idx)
            assert rg[3] and bq[3]
            pigment=find((rg[0].x,rg[0].y,bq[0].x))
            assert pigment not in ((.025,.217,.18),(.49,.594,.611),(.605,.571,.482),(.026,.142,.226)),(mesh,idx,pigment)
            key=colors.get(pigment)
            if not key:continue
            mr=uv(dyn,3,idx)
            assert mr[3]
            target=(*FINISH[key][0],METAL,ROUGH)
            for j in range(3):
                sample=(rg[j].x,rg[j].y,bq[j].x,mr[j].x,mr[j].y)
                assert max(abs(x-y) for x,y in zip(sample,target))<.0006,(mesh,idx,sample,target)
                for i,x in enumerate(sample):totals[key][i]+=x
            measured[key]['triangles']+=1
        for k,row in measured.items():
            n=row['triangles']
            # Model vertices may split or merge at seams during import.
            assert n>baked[k]*.45,(mesh,k,n,baked[k])
            r,g,b,m,t=[round(v/(3*n),6) for v in totals[k]]
            row.update(linearRGB=[r,g,b],metal=m,rough=t)
        return measured
    meters=runpy.run_path(str(root/'Tools/press_counts.py'))
    # The lesson press keeps its unchanged counter and ID print.
    for key in meters['METERS']:
        label=meters['cabinet'](key)
        station=actors[label]
        assert 'Station_Read'+key in map(str,station.get_editor_property('tags'))
        assert report['lesson'][label]['materials']==['M_'+key+spec['castRevision'],'M_CabinetPrintC']
    assert report['lesson']['Lesson_Badge2']['materials']==['MI_Process_Coat','M_CabinetPrintC']
    color=report['pressFinish']={}
    for i,label in enumerate(rule['MANUAL'],1):
        c=actors[label].get_component_by_class(u.StaticMeshComponent)
        ident='CP-%02d'%i
        surface=color[ident]={}
        for slot,m in zip(c.get_material_slot_names(),c.get_materials()):
            kind=rule['cabinet_part'](str(slot))
            if not kind:continue
            nm='MI_Process_'+kind+('02' if i==2 else '')
            assert m.get_name()==nm,(ident,slot,m)
            rgb=u.MaterialEditingLibrary.get_material_instance_vector_parameter_value(m,'Tint')
            got=[round(v,6) for v in (rgb.r,rgb.g,rgb.b)]
            expected=rule['FINISH'][kind][0]
            assert max(abs(a-b) for a,b in zip(got,expected))<1.e-4,(ident,slot,got,expected)
            params={}
            for param,value in [('Metal',rule['METAL']),('Rough',rule['ROUGH']),('Wear',rule['FINISH'][kind][1])]:
                scalar=u.MaterialEditingLibrary.get_material_instance_scalar_parameter_value(m,param)
                assert abs(value-scalar)<1.e-4,(ident,slot,param,scalar,value)
                params[param.lower()]=round(scalar,6)
            surface[str(slot)]=dict(material=nm,linearRGB=got,**params)
        assert len(surface)==4
    baked=json.loads((data/'Crew/workcells.json').read_text('utf8'))['meshes']
    for ident,key in (('P-05','Crown'),('P-06','Fixture')):
        row=baked[key]
        assert row['mesh']==report['process'][key]['mesh']
        assert all(row['paint'][name]>0 for name in rule['FINISH'])
        mesh=actors['Flow_'+key].get_component_by_class(u.StaticMeshComponent).static_mesh
        color[ident]=dict(mesh=row['mesh'],bakedVertices=row['paint'],
                           coating=read_coating(mesh,row['paint']))
if 'Dock_FL01' in actors:
    import runpy
    validation=runpy.run_path(str(root/'Tools/dock_validate.py'))
    report['dock']=validation['read'](actors,report)
if 'Campus_Sun' in actors:
    import runpy
    review=runpy.run_path(str(root/'Tools/campus_validate.py'))
    report['campus']=review['read'](actors,report)
(root/'Review/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),encoding='utf8')
assert len(report['objects'])==54 and len(report['lights'])==18+len(report.get('dock',{}).get('lights',[]))+len(report.get('campus',{}).get('lights',[])) and report['starts']==1
assert max(a['error_cm'] for a in report['objects'].values())<0.5, 'Bounds mismatch. Check verification.json.'

if flow:
    assert report['entry']==scene['entry'] and len(report['process'])==len(flow_models)
    assert max(a['error_cm'] for a in report['process'].values())<.5
