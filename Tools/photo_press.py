"""Apply the scanned finishes, cast parts and static floor response to L_Press."""
from pathlib import Path
import unreal as u, json, math
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
detail=root/'SourceArt/Press/Detail'
world=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name()=='/Game/SafeFactory/Press/L_Press.L_Press'
actor_api=u.get_editor_subsystem(u.EditorActorSubsystem)
actors={a.get_actor_label():a for a in actor_api.get_all_level_actors()}
assets=u.EditorAssetLibrary
library=u.AssetToolsHelpers.get_asset_tools()
mel=u.MaterialEditingLibrary
levels=u.get_editor_subsystem(u.LevelEditorSubsystem)
folder='/Game/SafeFactory/Press/Detail'
surfaces='/Game/SafeFactory/Press/Surfaces'
def asset(path):
    return assets.load_asset(path) if assets.does_asset_exist(path) else None
def log(msg):
    u.log('S01_DETAIL '+str(msg))
    with (root/'Saved/surface.log').open('a',encoding='utf8') as f:f.write(str(msg)+'\n')
log([k for k in dir(u) if k in ('CustomInput','CustomMaterialOutputType','MaterialExpressionCustom','MaterialExpressionWorldPosition','CustomOutput')])
inputs=[detail/'T_Slab.png',detail/'SM_ForgedLine.fbx',detail/'SM_ForgedTraining.fbx',detail/'SM_Gallery.fbx']
for key in ('floor','wall','concrete'):
    inputs.extend(sorted((root/'SourceArt/textures').glob(key+'_*.jpg')))
import runpy
import_model=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
def import_one(path):return import_model(path,folder)
data={p.stem:import_one(p) for p in inputs}
for key,t in data.items():
    if key.startswith('SM_'):
        log([key,[str(s.get_editor_property('material_slot_name')) for s in t.get_editor_property('static_materials')]])
        continue
    mode=u.TextureCompressionSettings.TC_DEFAULT
    if key.endswith('_nor'): mode=u.TextureCompressionSettings.TC_NORMALMAP
    elif key.endswith('_rough') or key=='T_Slab': mode=u.TextureCompressionSettings.TC_MASKS
    for prop,value in [('compression_settings',mode),('srgb',key.endswith('_diff')),('flip_green_channel',key.endswith('_nor'))]:
        if t.get_editor_property(prop)!=value:t.set_editor_property(prop,value)
    assets.save_loaded_asset(t)
log('Imported detail set')
def master(name,kind):
    address=folder+'/'+name
    m=asset(address)
    if m and not (root/'Saved/rebuild_shaders.flag').exists():return m
    if m: mel.delete_all_material_expressions(m)
    else: m=library.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    log('Building '+name)
    def expr(cls,x,y,**settings):
        e=mel.create_material_expression(m,cls,x,y)
        for k,v in settings.items():e.set_editor_property(k,v)
        return e
    def wire(src,dst,name):
        if not mel.connect_material_expressions(src,'',dst,name): raise RuntimeError((src,dst,name))
    def pin(e,prop):
        assert mel.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+prop)),prop
    def formula(x,y,size,code,**kw):
        args=[]
        for k in kw:
            arg=u.CustomInput()
            arg.set_editor_property('input_name',k)
            args.append(arg)
        e=expr(u.MaterialExpressionCustom,x,y,inputs=args,
               output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(size)),
               code=code,description=kind+' '+str(y))
        for k,val in kw.items():wire(val,e,k)
        return e
    def sample(name,uv,x,y):
        sampler='NORMAL' if name.endswith('_nor') else ('COLOR' if name.endswith('_diff') else 'MASKS')
        e=expr(u.MaterialExpressionTextureSample,x,y,texture=data[name],
               sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+sampler))
        wire(uv,e,'Coordinates')
        return e
    pos=expr(u.MaterialExpressionWorldPosition,-1700,-120)
    tint=expr(u.MaterialExpressionVectorParameter,-770,-400,parameter_name='Tint',default_value=u.LinearColor(.25,.28,.27,1))
    metal=expr(u.MaterialExpressionScalarParameter,-360,190,parameter_name='Metal',default_value=.08)
    rough=expr(u.MaterialExpressionScalarParameter,-675,640,parameter_name='Rough',default_value=.5)
    pin(metal,'METALLIC')
    if kind=='floor':
        uv= formula(-1370,-100,2,'return P.xy/435.0;',P=pos)
        wide=formula(-1370,690,2,'return P.xy/float2(2400.0,4000.0)+0.5;',P=pos)
        slab=sample('T_Slab',wide,-1020,790)
        d=sample('floor_diff',uv,-1020,-210)
        r=sample('floor_rough',uv,-1020,100)
        n=sample('floor_nor',uv,-1020,420)
        pin(formula(-320,-170,3,"""
float g=dot(F.rgb,float3(0.29,0.58,0.13));
float chip=saturate((g-.191)*3.4+(S.g-.54)*.40);
float3 paint=lerp(T.rgb,float3(.143,.129,.111),chip);
float3 albedo=paint*clamp(.71+g*2.32+S.b*.24,.64,1.33);
return albedo*pow(max(S.r,.06),.93)*(1.13-S.g*.27);""",F=d,S=slab,T=tint),'BASE_COLOR')
        pin(formula(-325,380,1,'return clamp(R+(D.r-.74)*.74+(S.b-.5)*.25+(S.g-.5)*.35+(1-S.r)*.22,.22,.90);',R=rough,D=r,S=slab),'ROUGHNESS')
        pin(formula(-320,750,3,'return normalize(float3(N.x*.44,N.y*.44,N.z));',N=n),'NORMAL')
        pin(formula(-300,1040,1,'return S.r;',S=slab),'AMBIENT_OCCLUSION')
    else:
        # Dominant-axis projection avoids the degenerate UVs on many of the web meshes.
        uv=formula(-1350,-100,2,"""
float3 w=abs(Parameters.TangentToWorld[2].xyz);
float2 a=(w.z>.71) ? P.xy : float2(w.x>w.y ? P.y : P.x,-P.z);
return a/"""+('270.;' if kind=='wall' else '95.;'),P=pos)
        scan='wall' if kind=='wall' else 'concrete'
        d=sample(scan+'_diff',uv,-1020,-210)
        r=sample(scan+'_rough',uv,-1020,100)
        n=sample(scan+'_nor',uv,-1020,420)
        if kind=='wall':
            code="""
float g=dot(F.rgb,float3(.28,.60,.12));
float base=saturate(P.z/95);
float seam=saturate(abs(frac((P.x+P.y)/297.)-.5)*350.);
float foot=lerp(.28+.24*saturate(P.z/22),1.,base);
return T.rgb*clamp(.17+g*7.6,.43,1.38)*foot*lerp(.35,1.,seam);"""
        else:
            code="""
float g=dot(F.rgb,float3(.28,.60,.12));
float ground=smoothstep(0.,43.,P.z);
float cavities=lerp(.47,1.,ground);
float3 nn=Parameters.TangentToWorld[2].xyz;
float edges=clamp((g-.093)*10.+.98,.47,1.38);
return T.rgb*edges*cavities*(.94+.06*nn.z);"""
        pin(formula(-310,-260,3,code,F=d,T=tint,P=pos),'BASE_COLOR')
        pin(formula(-300,370,1,'return clamp(R+(D.r-.52)*1.3,.23,.94);',R=rough,D=r),'ROUGHNESS')
        pin(formula(-305,685,3,'return normalize(float3(N.xy*'+('0.86' if kind=='wall' else '2.4')+',N.z));',N=n),'NORMAL')
    mel.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    return m
masters={k:master('M_Shop_'+k,k) for k in ['floor','wall','coating']}
log('Masters ready')


# One shared instance per finish, including the repeated racks and four presses.
recipes={
'Floor':('floor',(.041,.077,.067),.025,.492),
'PaintLine':('floor',(.53,.52,.43),.01,.51),
'Wall':('wall',(.30,.315,.291),.18,.61),
'Roof':('wall',(.22,.231,.246),.21,.60),
'Enamel':('coating',(.127,.216,.173),.24,.405),
'Deep':('coating',(.047,.092,.071),.30,.49),
'Joint':('coating',(.036,.043,.046),.40,.53),
'Nickel':('coating',(.365,.396,.415),.67,.337),
'Ochre':('coating',(.76,.429,.034),.17,.47),
'Pipe':('coating',(.385,.046,.028),.18,.46),
'Strap':('coating',(.018,.032,.034),0.,.62),
'Paper':('coating',(.695,.676,.57),.01,.79),
'Boxes':('coating',(.29,.188,.094),.0,.69),
'Blue':('coating',(.036,.099,.19),.22,.52),
'Orange':('coating',(.63,.18,.029),.19,.5),
'Timber':('coating',(.297,.176,.073),0.,.77),
'Frame':('coating',(.088,.109,.128),.37,.45),
'Steel':('coating',(.21,.222,.23),.51,.425),
}
instances={}
for key,(kind,rgb,metal,rough) in recipes.items():
    name='MI_Shop_'+key
    mi=asset(surfaces+'/'+name)
    if not mi or (root/'Saved/recompile.detail').exists():
        mi=mi or library.create_asset(name,surfaces,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi,masters[kind])
        mel.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(*rgb,1.))
        mel.set_material_instance_scalar_parameter_value(mi,'Metal',metal)
        mel.set_material_instance_scalar_parameter_value(mi,'Rough',rough)
        mel.update_material_instance(mi)
        assert assets.save_loaded_asset(mi,False)
    instances[key]=mi
log(f'{len(instances)} finishes ready')
# The GLB shrink wrap is an opaque white box unless its transparency is restored.
wrap=asset(folder+'/M_PalletFilm')
if not wrap:
    wrap=library.create_asset('M_PalletFilm',folder,u.Material,u.MaterialFactoryNew())
    wrap.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    a=mel.create_material_expression(wrap,u.MaterialExpressionConstant,-240,390)
    a.set_editor_property('r',.048)
    mel.connect_material_property(a,'',u.MaterialProperty.MP_OPACITY)
    c=mel.create_material_expression(wrap,u.MaterialExpressionConstant3Vector,-270,0)
    c.set_editor_property('constant',u.LinearColor(.36,.409,.41,1.))
    mel.connect_material_property(c,'',u.MaterialProperty.MP_BASE_COLOR)
    mel.recompile_material(wrap)
    assets.save_loaded_asset(wrap,False)
instances['Film']=asset(surfaces+'/MI_Shop_Film')
if not instances['Film']:
    film=library.create_asset('MI_Shop_Film',surfaces,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(film,wrap)
    mel.update_material_instance(film)
    assets.save_loaded_asset(film,False)
    instances['Film']=film
def finish(s):
    if s.startswith('Trim'):return s[4:]
    if s.startswith('Line_'):return 'PaintLine'
    for suffix,material in [
        ('floor_epoxy_green','Floor'),('wall_panel','Wall'),('roof_panel','Roof'),
        ('press_green_dark','Deep'),('press_green','Enamel'),('press_yellow','Ochre'),
        ('crane_yellow','Ochre'),('flywheel_cream','Deep'),('lamp_shade','Steel'),
        ('Hall_steel_dark','Frame'),('_steel_dark','Joint'),('_steel','Steel'),('_steel_sheet','Nickel'),
        ('_blue','Blue'),('_wood','Timber'),('bench_top','Timber'),('_orange','Orange'),
        ('stretch_wrap','Film'),('cardboard','Boxes'),('_cardboard_dark','Timber')]:
        if s.endswith(suffix):return material
    return None
ref=json.loads((root/'Review/prototype.json').read_text(encoding='utf8'))
mesh_api=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
cache={}
def attach(comp,table):
    for i,s in enumerate(comp.get_material_slot_names()):
        slot=str(s)
        choice=finish(slot)
        if choice:
            material=instances[choice]
        else:
            if slot not in table:raise KeyError(slot)
            key=table[slot]
            if key not in cache:cache[key]=asset(surfaces+'/'+key)
            material=cache[key]
        assert material
        comp.set_material(i,material)
for label,row in ref['objects'].items():
    obj=actors[label]
    comp=obj.get_component_by_class(u.StaticMeshComponent)
    obj.modify()
    comp.modify()
    if label.endswith(('_SM_press_0','_SM_press_14')):
        press=data['SM_ForgedTraining' if label.startswith('Hazard') else 'SM_ForgedLine']
        if mesh_api.get_simple_collision_count(press)==0:
            assert mesh_api.add_simple_collisions(press,u.ScriptingCollisionShapeType.BOX)>=0
            assets.save_loaded_asset(press,False)
        comp.set_static_mesh(press)
    attach(comp,dict(zip(row['slots'],row['materials'])))
extra=actors.get('Factory_Overhead') or actor_api.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
extra.set_actor_label('Factory_Overhead')
extra.set_folder_path('Press/Factory')
extra.modify()
comp=extra.get_component_by_class(u.StaticMeshComponent)
comp.modify()
comp.set_static_mesh(data['SM_Gallery'])
comp.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
attach(comp,{})
log('Surfaces applied')
# Vary the original lamp circuits. Use a single shadowed fixture and localized
# static contact attenuation rather than 18 shadowed omnidirectional lights.
for i in range(18):
    lamp=actors['Ceiling_%02d'%i]
    bulb=lamp.get_component_by_class(u.PointLightComponent)
    bulb.modify()
    bulb.set_light_color(u.LinearColor(*[(.865,.931,1.),(1.,.905,.784),(.831,.91,1.)][i%3],1.))
    bulb.set_intensity([1360,1110,1440,1140,1410,1200][i%6])
    bulb.set_editor_property('source_radius',26.)
    bulb.set_cast_shadows(i==2)
sky=actors['InteriorFill'].get_component_by_class(u.SkyLightComponent)
sky.modify()
warehouse=import_one(root/'SourceArt/hdri/factory_1k.hdr')
if not isinstance(warehouse,u.TextureCube):raise TypeError(warehouse)
sky.set_cubemap(warehouse)
sky.set_intensity(8.)
volume=actors['PressExposure']
volume.modify()
opts=volume.get_editor_property('settings')
for k,v in [('auto_exposure_bias',-.25),('ambient_occlusion_intensity',.91),('ambient_occlusion_radius',45.),('bloom_intensity',.25),('vignette_intensity',.28)]:
    opts.set_editor_property('override_'+k,True)
    opts.set_editor_property(k,v)
volume.set_editor_property('settings',opts)
assert levels.save_current_level()
log('Saved S01 details')

