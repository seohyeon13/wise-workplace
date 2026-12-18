"""Install the offline visibility field, press finishes, printed atlas and interior lighting."""
from pathlib import Path
import json, runpy, unreal as u
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'SourceArt/Press/Patina'
base='/Game/SafeFactory/Press/'
folder=base+'Patina'
ss=base+'Surfaces'
ea=u.get_editor_subsystem(u.EditorActorSubsystem)
ed=u.get_editor_subsystem(u.UnrealEditorSubsystem)
assert ed.get_editor_world().get_path_name()==base+'L_Press.L_Press'
actors={a.get_actor_label():a for a in ea.get_all_level_actors()}
mesh_api=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
assets=u.EditorAssetLibrary
library=u.AssetToolsHelpers.get_asset_tools()
mel=u.MaterialEditingLibrary
fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
def asset(p):
    return assets.load_asset(p) if assets.does_asset_exist(p) else None
def meshed(n):
    return fetch(art/(n+'.fbx'),folder)
textures={}
for n in ['T_Cast01_AO','T_Cast02_AO','T_Imprint','T_Fretting','T_Foundry']:
    t=fetch(art/(n+'.png'),folder)
    if n!='T_Imprint':
        t.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_MASKS)
        t.set_editor_property('srgb',False)
    else:
        t.set_editor_property('srgb',True)
    assets.save_loaded_asset(t)
    textures[n]=t
for n in ['concrete_nor','floor_diff','floor_nor','floor_rough']:
    textures[n]=asset(base+'Detail/'+n)
    assert textures[n]
def material(kind):
    name='M_SF_'+kind
    m=asset(folder+'/'+name)
    if m and not (root/'Saved/refresh_cast.flag').exists():return m
    if m:mel.delete_all_material_expressions(m)
    else:m=library.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    def expr(cls,x,y,**kw):
        e=mel.create_material_expression(m,cls,x,y)
        for k,v in kw.items():e.set_editor_property(k,v)
        return e
    def pin(e,p):
        assert mel.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+p)),p
    def connect(a,b,k):assert mel.connect_material_expressions(a,'',b,k),k
    def custom(x,y,n,s,**kw):
        args=[]
        for k in kw:
            a=u.CustomInput()
            a.set_editor_property('input_name',k);args.append(a)
        e=expr(u.MaterialExpressionCustom,x,y,inputs=args,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)),description=kind+' '+str(y),code=s)
        for k,val in kw.items():connect(val,e,k)
        return e
    def sample(n,uv,y):
        st='COLOR' if n.endswith('diff') or n=='T_Imprint' else ('NORMAL' if n.endswith('_nor') else 'MASKS')
        t=expr(u.MaterialExpressionTextureSample,-920,y,texture=textures[n],sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+st))
        connect(uv,t,'Coordinates')
        return t
    tex=expr(u.MaterialExpressionTextureCoordinate,-1340,-360)
    if kind=='Print':
        img=sample('T_Imprint',tex,-380)
        pin(img,'BASE_COLOR')
        pin(expr(u.MaterialExpressionConstant,-260,40,r=.46),'ROUGHNESS')
    else:
        pos=expr(u.MaterialExpressionWorldPosition,-1710,144)
        tint=expr(u.MaterialExpressionVectorParameter,-800,-660,parameter_name='Tint',default_value=u.LinearColor(.4,.42,.44,1))
        if kind.startswith('Cast'):
            metal=expr(u.MaterialExpressionScalarParameter,-505,-620,parameter_name='Metal',default_value=.15)
            rough=expr(u.MaterialExpressionScalarParameter,-480,702,parameter_name='Rough',default_value=.45)
            level=expr(u.MaterialExpressionScalarParameter,-510,-817,parameter_name='Wear',default_value=.75)
            uv=custom(-1360,140,2,"""float3 n=abs(Parameters.TangentToWorld[2].xyz);
float2 p=(n.z>.71)?P.xy:float2(n.x>n.y?P.y:P.x,-P.z);
return p/86.+float2(.037,.073);""",P=pos)
            occ=sample('T_'+kind+'_AO',tex,-370)
            wear=sample('T_Fretting',uv,-9)
            normal=sample('concrete_nor',uv,335)
            layers=custom(-590,-130,3,"""
float foot=saturate(1.-P.z/80.);
float fleck=A.g*.31+A.b*.68+W.r*.95+W.b*.38+foot*.085;
float dark=smoothstep(.839,.91,fleck)*L;
float bare=smoothstep(.91,1.02,fleck)*L;
float oil=saturate((W.g-.38)*1.37+A.b*.5)*(.36+foot*.67);
return float3(dark,bare,oil);""",A=occ,W=wear,P=pos,L=level)
            pin(custom(-268,-379,3,"""
float soft=saturate(A.r);
float ambient=lerp(.126,1.02,pow(soft,1.26));
float3 scab=lerp(float3(.105,.031,.008),float3(.027,.014,.011),smoothstep(.32,.84,W.r));
float3 paint=T.rgb*(.89+.29*W.r)*(1.-.63*V.b);
float3 blend=lerp(paint,scab,V.r);
float3 steel=lerp(scab,float3(.175,.147,.118),saturate(.22+W.b*1.8+A.g*.77-W.g*.4));
return lerp(blend,steel,V.g)*ambient;""",A=occ,T=tint,W=wear,V=layers),'BASE_COLOR')
            pin(custom(-250,48,1,'return lerp(M,.57,V.g);',M=metal,V=layers),'METALLIC')
            pin(custom(-260,288,1,'return clamp(R+.26*(W.r-.49)+.21*V.r-.32*V.g-.2*V.b+.17*(1.-A.r),.19,.86);',R=rough,W=wear,A=occ,V=layers),'ROUGHNESS')
            pin(custom(-250,520,1,'return lerp(.21,1.,A.r);',A=occ),'AMBIENT_OCCLUSION')
            pin(custom(-236,840,3,'return normalize(float3(N.xy*(.88+V.r*2.3),N.z));',N=normal,V=layers),'NORMAL')
        else:
            uv=custom(-1340,30,2,'return float2(P.x*.89-P.y*.45,P.x*.45+P.y*.89)/411.;',P=pos)
            world=custom(-1330,670,2,'return P.xy/float2(2400.,4000.)+.5;',P=pos)
            slab=sample('T_Foundry',world,880)
            f=sample('floor_diff',uv,-130);r=sample('floor_rough',uv,171);n=sample('floor_nor',uv,460)
            pin(custom(-305,-327,3,"""
float g=dot(F.rgb,float3(.3,.57,.13));
float zone=saturate(S.g);
float scrape=smoothstep(.228,.45,g+(zone-.33)*.16);
float3 paint=lerp(T.rgb,float3(.14,.12,.093),scrape);
float3 finish=paint*(.76+g*1.96+.18*(S.b-.5))*(1.-.5*zone);
return finish*pow(max(.055,S.r),1.13);""",F=f,T=tint,S=slab),'BASE_COLOR')
            pin(custom(-268,104,1,'return clamp(.32+.52*(R.r-.67)+.38*(S.b-.5)+.26*(S.g-.26)+(1.-S.r)*.24,.16,.74);',R=r,S=slab),'ROUGHNESS')
            pin(custom(-238,318,3,'return normalize(float3(N.xy*.24,N.z));',N=n),'NORMAL')
            pin(custom(-270,610,1,'return S.r;',S=slab),'AMBIENT_OCCLUSION')
    mel.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    return m
masters={k:material(k) for k in ['Cast01','Cast02','Print','Epoxy']}
from functools import lru_cache
@lru_cache(maxsize=None)
def finish(parent,key,rgb=None,metal=.1,rough=.44,wear=.75):
    n='MI_Mill_'+parent+'_'+key
    mi=asset(ss+'/'+n)
    if mi and not any((root/'Saved'/f).exists() for f in ['refresh_cast.flag','retint.flag']):return mi
    mi=mi or library.create_asset(n,ss,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(mi,masters[parent])
    if rgb:
        mel.set_material_instance_vector_parameter_value(mi,'Tint',u.LinearColor(*rgb,1.))
    if parent.startswith('Cast'):
        for k,v in [('Metal',metal),('Rough',rough),('Wear',wear)]:
            mel.set_material_instance_scalar_parameter_value(mi,k,v)
    mel.update_material_instance(mi)
    assert assets.save_loaded_asset(mi,False)
    return mi
faces={
'Enamel':((.594,.55,.43),.11,.39,.79),
'Deep':((.018,.134,.071),.28,.345,.78),
'Steel':((.235,.23,.222),.74,.333,.41),
'Nickel':((.443,.451,.462),.83,.283,.27),
'Signal':((.52,.027,.009),.11,.4,.83),
'Joint':((.068,.07,.072),.36,.48,.34),
'Ochre':((.82,.44,.021),.19,.39,.8),
'Frame':((.057,.063,.069),.42,.423,.46),
'Strap':((.019,.018,.017),.02,.6,.08),
'Paper':((.65,.601,.49),.02,.57,.09),
'Blue':((.017,.073,.111),.26,.37,.21),
'Box':((.38,.387,.353),.1,.44,.62)}
old=json.loads((art/'prior.json').read_text('utf8'))['objects']
variants=json.loads((art/'models.json').read_text())
def override(c,mesh,mats):
    c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(mesh)
    for i,m in enumerate(mats):
        assert m
        c.set_material(i,m)
    assert len(mats)==len(c.get_materials())
for label,row in old.items():
    k='SM_'+label.partition('_SM_')[2]
    if k not in variants:continue
    name=variants[k]['name']
    mesh=meshed(name)
    if not mesh_api.get_simple_collision_count(mesh):
        assert mesh_api.add_simple_collisions(mesh,u.ScriptingCollisionShapeType.BOX)>=0
        assets.save_loaded_asset(mesh,False)
    mats=[]
    known=dict(zip(row['slots'],row['materials']))
    for slot in mesh.get_editor_property('static_materials'):
        s=str(slot.get_editor_property('material_slot_name'))
        key={'Pipe':'Signal'}.get(s[4:],s[4:]) if s.startswith('Trim') else None
        if not key:
            for suf,dst in [('press_green_dark','Deep'),('press_green','Enamel'),('press_yellow','Ochre'),('steel_dark','Joint'),('switch_grey','Box'),('box_orange','Frame')]:
                if s.endswith('_'+suf):key=dst
        if key:
            mats.append(finish(name[3:],key,*faces[key]))
        else:mats.append(asset(ss+'/'+known[s]))
    a=actors[label];a.modify()
    override(a.get_component_by_class(u.StaticMeshComponent),mesh,mats)
plate=actors.get('Printed_Plates') or ea.spawn_actor_from_class(u.StaticMeshActor,u.Vector(0,0,0))
plate.modify()
plate.set_actor_label('Printed_Plates')
plate.set_actor_location(u.Vector(.235,0.,0.),False,True)
plate.set_folder_path('Press/Factory')
c=plate.get_component_by_class(u.StaticMeshComponent)
override(c,meshed('SM_PlateSet'),[finish('Print','Type')])
c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
for label in ('Factory_Hall','Markings_Lines'):
    a=actors[label];a.modify()
    c=a.get_component_by_class(u.StaticMeshComponent)
    c.modify()
    for i,s in enumerate(c.get_material_slot_names()):
        if str(s).endswith('epoxy_green'):
            c.set_material(i,finish('Epoxy','Jade',(.026,.115,.087)))
        if str(s).startswith('Line_'):
            c.set_material(i,finish('Epoxy','Lines',(.55,.362,.068)))
for i in range(18):
    light=actors['Ceiling_%02d'%i].get_component_by_class(u.PointLightComponent)
    light.modify()
    light.set_intensity([1680,2110,2160,1920,1370,1470,1310,1740,1820,1480,1700,1790,1430,2110,1830,2020,1710,1590][i])
    light.set_light_color(u.LinearColor(*[(.8,.893,1.),(1.,.929,.814),(.826,.944,1.)][i%3],1.))
    light.set_editor_property('source_radius',31.)
    light.set_cast_shadows(False)
sky=actors['InteriorFill'].get_component_by_class(u.SkyLightComponent)
sky.modify();sky.set_intensity(5.26)
volume=actors['PressExposure']
volume.modify()
cfg=volume.get_editor_property('settings')
for k,v in [('auto_exposure_bias',.075),('ambient_occlusion_intensity',.81),('ambient_occlusion_radius',43.),('bloom_intensity',.32),('vignette_intensity',.23),('motion_blur_amount',.12),('film_slope',.84),('film_toe',.48)]:
    cfg.set_editor_property('override_'+k,True)
    cfg.set_editor_property(k,v)
volume.set_editor_property('settings',cfg)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()

