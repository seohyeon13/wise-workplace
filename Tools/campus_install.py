"""Install the outdoor layer into the playable production map. Existing shift actors stay intact."""
from pathlib import Path
import json,runpy,time,traceback
import unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'SourceArt/Press/Campus'
db=json.loads((source/'site.json').read_text('utf8'))
folder='/Game/SafeFactory/Press/Campus'
log=root/'Saved/campus-install.log'
log.write_text(db['revision']+'\n','utf8')
start=time.monotonic()
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
def mod(key):return runpy.run_path(str(root/'Tools'/(key+'.py')))
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
lv=u.get_editor_subsystem(u.LevelEditorSubsystem)
assets=u.EditorAssetLibrary
main='/Game/SafeFactory/Press/L_Press'
assert not ed.get_game_world()
if ed.get_editor_world().get_path_name()!=main+'.L_Press':lv.load_level(main)
assert ed.get_editor_world().get_path_name()==main+'.L_Press'
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
def asset(p):return assets.load_asset(p) if assets.does_asset_exist(p) else None
def component(label,T=u.StaticMeshComponent):return actors[label].get_component_by_class(T)
def stage(label,T,p,group,yaw=0.,pitch=0.,size=(1.,1.,1.)):
    loc=u.Vector(*p)
    r=u.Rotator(roll=0.,pitch=pitch,yaw=yaw)
    a=actors.get(label)
    if not a:
        a=ea.spawn_actor_from_class(T,loc,r)
        a.set_actor_label(label)
        assert a.get_actor_label()==label,label
        actors[label]=a
    assert isinstance(a,T),(label,a)
    a.modify()
    a.set_folder_path('Press/Campus/'+group)
    a.set_editor_property('tags',[label,'Campus'])
    a.set_actor_location_and_rotation(loc,r,False,True)
    a.set_actor_scale3d(u.Vector(*size))
    assert (a.get_actor_location()-loc).length()<.1,(label,loc,a.get_actor_location())
    return a
def materials_of(name):
    c=component(name)
    prior=dict(zip(map(str,c.get_material_slot_names()),c.get_materials()))
    assert all(prior.values()),(name,prior)
    return prior
def scene_light():
    a=stage('Campus_Sun',u.DirectionalLight,(0.,0.,5890.),'Sunlight',-143.06,-47.564)
    c=component('Campus_Sun',u.DirectionalLightComponent)
    c.modify()
    c.set_mobility(u.ComponentMobility.MOVABLE)
    c.set_cast_shadows(True)
    c.set_light_color(u.LinearColor(1.,.926,.809,1.))
    c.set_intensity(4.4)
    for k,v in dict(dynamic_shadow_distance_movable_light=7730.,dynamic_shadow_cascades=3,
            cascade_distribution_exponent=2.51,cascade_transition_fraction=.12,
            shadow_distance_fadeout_fraction=.18,light_source_angle=1.17).items():
        try:c.set_editor_property(k,v)
        except Exception as err:note('lighting setting',k,str(err))
    a=stage('Campus_Haze',u.ExponentialHeightFog,(0.,0.,-102.),'Sunlight')
    fog=component('Campus_Haze',u.ExponentialHeightFogComponent)
    fog.modify()
    fog.set_fog_density(.014)
    fog.set_fog_height_falloff(.072)
    fog.set_start_distance(1750.)
    fog.set_fog_max_opacity(.69)
    fog.set_fog_inscattering_color(u.LinearColor(.435,.562,.651,1.))
    fills=[
        ('C1Welcome',(4350.,1030.,329.),1457.,844.),
        ('C1Lounge',(4350.,2027.,337.),1423.,830.),
        ('D2Loading',(3994.,-3588.,324.),1363.,889.),
        ('D2Packing',(3955.,-4673.,318.),1333.,885.),
        ('GateRoom',(858.,5691.,264.),621.,486.),
        ('GateWalk',(-636.,5505.,509.),108.,723.)]
    for x in (-6678.,-5540.,-4390.):
        for y in (-2204.,-1059.,141.,1355.):
            fills.append(('B1_'+str(int(abs(x)))+'_'+str(int(y+3000.)),(x,y,443.),2294.,1102.))
    for k,p,f,radius in fills:
        label='Campus_Fill_'+k
        stage(label,u.PointLight,p,'Sunlight')
        c=component(label,u.PointLightComponent)
        c.modify()
        c.set_mobility(u.ComponentMobility.MOVABLE)
        c.set_cast_shadows(False)
        c.set_light_color(u.LinearColor(.90,.95,1.,1.) if not k.startswith('C') else u.LinearColor(1.,.942,.818,1.))
        c.set_intensity(f)
        c.set_attenuation_radius(radius)
        c.set_editor_property('max_draw_distance',4110. if not k.startswith('Gate') else 2590.)
    note('lighting',len(fills),'fills',c.get_name())
def install():
    if not assets.does_directory_exist(folder):assets.make_directory(folder)
    fetch=mod('press_fbx')['import_model']
    anim=mod('crew_fbx')
    casts=mod('campus_materials')['install'](dict(root=root,source=source,asset=asset,folder=folder,fetch=fetch,db=db,note=note))
    assert all(casts.values())
    note('materials OK',round(time.monotonic()-start,2))
    loaded={}
    def mesh_for(name,physics):
        if name in loaded:return loaded[name]
        path=source/(name+'.fbx')
        assert path.is_file(),path
        m=fetch(path,folder)
        assert m and m.get_name()==name,name
        if physics!='none':
            b=m.get_editor_property('body_setup')
            if b.get_editor_property('collision_trace_flag')!=u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
                m.modify()
                b.modify()
                b.set_editor_property('collision_trace_flag',u.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
                if name.startswith(('SM_Park_WestFence','SM_Park_EastFence','SM_Park_NorthFence','SM_Park_GateFence','SM_Park_B1Safety')):
                    b.set_editor_property('double_sided_geometry',True)
                assert assets.save_loaded_asset(m,False)
        loaded[name]=m
        return m
    def assign(c,slots,lookup):
        names=list(map(str,c.get_material_slot_names()))
        assert set(names)==set(slots),(c.get_name(),names,slots)
        for i,k in enumerate(names):c.set_material(i,lookup[k])
    def static(label,m,phys,casts,s,lookup,distance=0.):
        c=component(label)
        c.modify()
        c.set_editor_property('override_materials',[])
        c.set_static_mesh(m)
        moving=label.startswith('Campus_Slider') and not label.endswith('Rail')
        c.set_mobility(u.ComponentMobility.MOVABLE if moving else u.ComponentMobility.STATIC)
        assign(c,s,lookup)
        c.set_cast_shadow(bool(casts))
        c.set_collision_profile_name('NoCollision' if phys=='none' else 'BlockAll')
        c.set_editor_property('can_character_step_up_on',u.CanBeCharacterBase.ECB_YES if phys=='floor' else u.CanBeCharacterBase.ECB_NO)
        if distance:c.set_cull_distance(float(distance))
        if moving:
            c.set_editor_property('generate_overlap_events',False)
        if label=='Campus_TreeTrunks':c.set_hidden_in_game(True);c.set_visibility(False)
        if label=='Campus_Atmosphere':
            c.set_editor_property('use_as_occluder',False)
    for name,row in db['meshes'].items():
        spec=next(v for v in db['objects'].values() if v['mesh']==name)
        note('import',name,spec['physics'],round(time.monotonic()-start,2))
        mesh_for(name,spec['physics'])
    for key,r in db['objects'].items():
        label='Campus_'+key
        m=loaded[r['mesh']]
        stage(label,u.StaticMeshActor,r['at'],r['group'],r['yaw'],size=r['scale'])
        s=db['meshes'][r['mesh']]['slots']
        # A few centimetres of threshold at each real entrance must be stepable.
        phys='floor' if key in ('G1Entrance','B1Hall','A1East','A1West','D1East','D2Distribution','C1Lobby','R1Shelter') else r['physics']
        static(label,m,phys,r['cast'],s,casts,r['distance'])
    note('static OK',len(db['objects']))
    for name,row in db['motions'].items():
        mesh,clip=anim['take'](name,row['fps'],source,folder)
        assert abs(clip.get_play_length()-row['duration'])<.002,(name,clip.get_play_length())
        slots=list(mesh.get_editor_property('materials'))
        names=[str(s.get_editor_property('material_slot_name')) for s in slots]
        assert set(names)==set(row['slots']),(name,names,row['slots'])
        if any(s.get_editor_property('material_interface')!=casts[k] for s,k in zip(slots,names)):
            mesh.modify()
            for s,k in zip(slots,names):s.set_editor_property('material_interface',casts[k])
            mesh.set_editor_property('materials',slots)
            assets.save_loaded_asset(mesh,False)
        for i,inst in enumerate(row['instances']):
            label='Campus_'+row['label']+'%02d'%i
            stage(label,u.SkeletalMeshActor,inst['at'],row['group'],inst['yaw'])
            c=component(label,u.SkeletalMeshComponent)
            c.modify()
            c.set_editor_property('override_materials',[])
            anim['dress'](c,mesh,clip,inst['start'])
            c.set_editor_property('bounds_scale',row['boundsScale'])
            c.set_editor_property('enable_update_rate_optimizations',False)
            c.set_editor_property('visibility_based_anim_tick_option',u.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
            c.set_cast_shadow(row['label']=='RollerCell')
            assign(c,names,casts)
            assert c.get_num_bones()==len(row['bones']),(label,c.get_num_bones(),len(row['bones']))
            note('motion',label,c.get_num_bones(),clip.get_play_length())
    for k,name in db['portals'].items():
        mats=materials_of(k)
        note('portal',k,name,list(mats))
        actors[k].modify()
        phys={'Factory_Hall':'floor','Factory_Overhead':'none','Dock_Bay':'solid'}[k]
        static(k,mesh_for(name,phys),phys,True,list(mats),mats)
    for k in ('Flow_SideDoorEast','Flow_SideDoorWest'):
        a=actors[k];c=component(k)
        a.modify();c.modify()
        c.set_hidden_in_game(True)
        c.set_visibility(False)
        c.set_collision_profile_name('NoCollision')
        c.set_cast_shadow(False)
    scene_light()
    assert lv.save_current_level()
    note('PASSED',len(loaded),'meshes',len(casts),'masters',round(time.monotonic()-start,2))
if not globals().get('library_only'):
    try:install()
    except Exception:note(traceback.format_exc());raise
