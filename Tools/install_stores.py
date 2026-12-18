"""Install the five bays, shop wall, translucent glass look and aisle wear in L_Press."""
from pathlib import Path
import unreal as u,runpy,json,functools
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
art=root/'SourceArt/Press/Stores'
base='/Game/SafeFactory/Press/'
folder=base+'Stores'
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
tex={}
for path in sorted(art.glob('T_*')):
    n=path.stem;t=fetch(path,folder)
    norm=n.endswith(('nor_gl','NormalGL'))
    color=n.startswith('T_Lot_') or n.endswith(('Color','Diffuse','SupplyID'))
    mode=u.TextureCompressionSettings.TC_NORMALMAP if norm else (u.TextureCompressionSettings.TC_DEFAULT if color else u.TextureCompressionSettings.TC_MASKS)
    for key,val in [('compression_settings',mode),('srgb',color),('flip_green_channel',norm)]:
        if t.get_editor_property(key)!=val:t.set_editor_property(key,val)
    assets.save_loaded_asset(t)
    tex[n]=t
for n in ['floor_diff','floor_nor','floor_rough','wall_diff','wall_nor']:
    tex[n]=asset(base+'Detail/'+n)
tex['T_Fretting']=asset(base+'Patina/T_Fretting')
reload=(root/'Saved/recoat.stores').exists()
def material(kind):
    name='M_Workshop_'+kind
    m=asset(folder+'/'+name)
    if m and not (reload and kind in ('StockPaper','Floor')):return m
    if m:mel.delete_all_material_expressions(m)
    else:m=library.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    if kind=='StockFilm':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('two_sided',True)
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
        st='COLOR' if n.endswith(('diff','Color','Diffuse','SupplyID')) else ('NORMAL' if n.endswith(('_nor','nor_gl','NormalGL')) else 'MASKS')
        t=expr(u.MaterialExpressionTextureSample,-914,y,texture=tex[n],sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+st))
        connect(uv,t,'Coordinates')
        return t
    def val(v,p):pin(expr(u.MaterialExpressionConstant,-212,470,r=v),p)
    pos=expr(u.MaterialExpressionWorldPosition,-1740,-90)
    uv=expr(u.MaterialExpressionTextureCoordinate,-1480,120)
    q=expr(u.MaterialExpressionTextureCoordinate,-1430,-405,coordinate_index=1)
    if kind=='StockMetal':
        wear=sample('T_Fretting',uv,216)
        pin(custom(-366,-33,3,"""
float t=floor(Q.y*16.);
float3 a=float3(.028,.072,.14);
if(t==1) a=float3(.73,.136,.017);
if(t==2) a=float3(.237,.229,.221);
if(t==3) a=float3(.012,.015,.016);
if(t==4) a=float3(.53,.506,.419);
if(t==5) a=float3(.401,.029,.012);
if(t==6) a=float3(.026,.135,.104);
if(t==7) a=float3(.173,.195,.198);
if(t==8) a=float3(.416,.267,.136);
float pits=smoothstep(.795,.89,W.r+W.b*.37);
return lerp(a,float3(.093,.062,.031),pits*.75)*(.145+.855*Q.x)*(.9+W.r*.21);
""",Q=q,W=wear),'BASE_COLOR')
        pin(custom(-322,247,1,'return (floor(Q.y*16.)<3.)?.39:.035;',Q=q),'METALLIC')
        pin(custom(-336,476,1,'return saturate((floor(Q.y*16.)==8. ? .26:.48)+(W.g-.5)*.3);',W=wear,Q=q),'ROUGHNESS')
        pin(custom(-330,762,1,'return Q.x;',Q=q),'AMBIENT_OCCLUSION')
    elif kind=='StockPaper':
        wood=sample('T_Board_Diffuse',uv,-340)
        card=sample('T_Kraft_Color',uv,12)
        wn=sample('T_Board_nor_gl',uv,334)
        cn=sample('T_Kraft_NormalGL',uv,644)
        rough=sample('T_Kraft_Roughness',uv,978)
        pin(custom(-355,-142,3,"""
float t=Q.y*16.;float dye=frac(t);
float3 grain=pow(max(.001,W.rgb),.79)*float3(2.29,2.36,2.17)*(.8+.8*dye);
float3 kraft=lerp(float3(.234,.125,.053),float3(.473,.315,.169),dye);
float thin=dot(C.rgb,float3(.21,.67,.12));
float3 box=kraft*(.82+thin*.58);
return (t<10.?grain:box)*(.115+.885*pow(saturate(Q.x),1.09));
""",W=wood,C=card,Q=q),'BASE_COLOR')
        pin(custom(-353,161,3,'return normalize(float3(Q.y*16. < 10. ? A.xy*.56:B.xy*.095,1.));',Q=q,A=wn,B=cn),'NORMAL')
        pin(custom(-332,396,1,'return .56+R.r*.28;',R=rough),'ROUGHNESS')
        pin(custom(-312,712,1,'return .12+.88*Q.x;',Q=q),'AMBIENT_OCCLUSION')
    elif kind=='StockPrint':
        img=sample('T_SupplyID',uv,0)
        pin(custom(-326,0,3,'return T.rgb*(.25+.75*Q.x);',T=img,Q=q),'BASE_COLOR')
        val(.61,'ROUGHNESS')
    elif kind=='StockFilm':
        mask=sample('T_Fretting',uv,-32)
        pin(custom(-327,-82,3,'return float3(.55,.59,.61)*(1.+.25*R.g);',R=mask),'BASE_COLOR')
        pin(custom(-320,266,1,"""
float f=saturate(1.-abs(dot(Parameters.TangentToWorld[2].xyz,Parameters.CameraVector.xyz)));
float fold=sin(P.z*3.6+R.g*2.+sin(P.y*.13)*.6);
return saturate(.055+.27*f*f+.09*pow(saturate(fold),5.)+.06*R.g);""",R=mask,P=pos),'OPACITY')
    elif kind=='Window':
        w=custom(-1430,-122,2,'return float2(P.y/126.,-P.z/147.);',P=pos)
        field=sample('T_Fretting',w,-56)
        pin(custom(-280,64,3,"""
float v=saturate((P.z-120.)/140.);
float frost=.27+.31*v+.14*W.r;
return float3(.57,.69,.78)*frost;""",P=pos,W=field),'BASE_COLOR')
        pin(custom(-280,361,3,"""
float v=saturate((P.z-119.)/141.);
float haze=.14+.24*W.g+.58*v;
float G=1.-.29*pow(abs(sin(P.y*.94)),16.);
return float3(.57,.73,.89)*haze*G*2.4;""",P=pos,W=field),'EMISSIVE_COLOR')
        val(.31,'ROUGHNESS')
    elif kind=='Liner':
        w=custom(-1420,-138,2,'return float2(abs(P.x)>1170.?P.y:P.x,-P.z)/261.;',P=pos)
        wall=sample('wall_diff',w,-138)
        normal=sample('wall_nor',w,169)
        dist=sample('T_Fretting',w,512)
        pin(custom(-271,-10,3,"""
float g=dot(W.rgb,float3(.24,.59,.17));
float h=P.z;float x=abs(P.x)>1170.?P.y:P.x;
float seam=1.-.59*exp(-abs(frac((x+57.)/115.)-.5)*164.);
float streak=saturate(.4+F.g*.93);
float foot=saturate(h/108.);
float3 A=lerp(float3(.045,.083,.09),float3(.342,.344,.303),smoothstep(93.5,94.,h));
float stripe=step(95.,h)*step(h,99.);
A=lerp(A,float3(.136,.182,.178),stripe);
float halo=exp(-abs(h-340.)/45.)*.13+exp(-abs(h-589.)/34.)*.37;
float joint=abs(frac(x/600.+.5)-.5)*600.;
return A*clamp(.17+g*7.6,.39,1.31)*seam*(.45+.55*foot)*(.62+.45*streak)*(1.-halo)*(1.-.51*exp(-joint/49.));""",W=wall,P=pos,F=dist),'BASE_COLOR')
        pin(custom(-270,334,3,'return normalize(float3(N.xy*.94,N.z));',N=normal),'NORMAL')
        val(.57,'ROUGHNESS')
    elif kind=='Floor':
        road=expr(u.MaterialExpressionScalarParameter,-740,-670,parameter_name='Stripe',default_value=0.)
        local=custom(-1500,-225,2,'return P.xy/float2(2400.,4000.)+.5;',P=pos)
        micro=custom(-1410,62,2,'return float2(P.x*.891-P.y*.454,P.y*.891+P.x*.454)/362.;',P=pos)
        uni=custom(-1440,753,2,'return P.xy/147.;',P=pos)
        slab=sample('T_Depot',local,-406)
        signs=sample('T_Traffic',local,-66)
        f=sample('floor_diff',micro,251)
        n=sample('floor_nor',micro,638)
        r=sample('floor_rough',micro,999)
        pits=sample('T_Fretting',uni,1364)
        pin(custom(-372,-140,3,"""
float g=dot(F.rgb,float3(.27,.57,.16));
float wear=saturate(S.g);
float chips=smoothstep(.286,.385,g+(wear-.34)*.23+T.b*.176);
float3 epoxy=float3(.018,.102,.078)*(.87+.29*S.b);
float3 paint=lerp(epoxy,float3(.178,.151,.113),chips);
float scar=smoothstep(.675,.8,W.r*.67+W.b*.38+wear*.39+T.r*.62+g*.54);
float3 yellow=lerp(float3(.58,.362,.042),paint,scar);
float3 c=lerp(paint,yellow,Line);
float scuff=(1.-.66*T.r)*(1.-.79*T.g);
float x=abs(P.x);
float panes=abs(frac((P.y+300.)/600.+.5)-.5)*600.;
float wash=exp(-pow(abs(x-1018.)/350.,2.))*exp(-max(0.,panes-73.)/95.);
float3 bounce=1.+float3(.37,.48,.52)*wash;
return c*scuff*clamp(.72+g*1.89+.21*(S.b-.5),.66,1.48)*(1.-.37*wear)*pow(max(.05,S.r),1.14)*bounce;""",P=pos,S=slab,F=f,W=pits,T=signs,Line=road),'BASE_COLOR')
        pin(custom(-346,317,1,"""
float rough=.344+(R.r-.68)*.435+(S.b-.5)*.38+(S.g-.31)*.24+(1.-S.r)*.3;
return clamp(rough+T.r*.26-T.g*.31+T.b*.23+Line*.082,.135,.84);""",S=slab,R=r,T=signs,Line=road),'ROUGHNESS')
        pin(custom(-328,628,3,'return normalize(float3(N.xy*(.25+T.b*.43),N.z));',N=n,T=signs),'NORMAL')
        pin(custom(-342,888,1,'return S.r;',S=slab),'AMBIENT_OCCLUSION')
    mel.recompile_material(m)
    assert assets.save_loaded_asset(m,False)
    return m
@functools.lru_cache(None)
def mi(kind,stripe=False):
    n='MI_Depot_'+kind+('_Line' if stripe else '')
    obj=asset(ss+'/'+n)
    if obj and not reload:return obj
    obj=obj or library.create_asset(n,ss,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(obj,masters[kind])
    if kind=='Floor':mel.set_material_instance_scalar_parameter_value(obj,'Stripe',1. if stripe else 0.)
    mel.update_material_instance(obj)
    assert assets.save_loaded_asset(obj,False)
    return obj
names=['StockPaper','StockMetal','StockPrint','StockFilm','Window','Liner','Floor']
masters={key:material(key) for key in names}
for k in names:mi(k)
mi('Floor',True)
def load(n,collide=False):
    mesh=fetch(art/(n+'.fbx'),folder)
    if collide and mesh_api.get_simple_collision_count(mesh)==0:
        assert mesh_api.add_simple_collisions(mesh,u.ScriptingCollisionShapeType.BOX)>=0
        assets.save_loaded_asset(mesh,False)
    mats=[]
    for item in mesh.get_editor_property('static_materials'):
        s=str(item.get_editor_property('material_slot_name'))
        if s.startswith('Trim'):m=asset(ss+'/MI_Shop_'+s[4:])
        elif s=='Print':m=asset(ss+'/MI_Mill_Print_Type')
        else:m=mi(s)
        assert m,s
        mats.append(m)
    return mesh,mats
bays=json.loads((art/'bays.json').read_text())
jobs={label:load(r['name'],True) for label,r in bays.items()}
jobs['Factory_Overhead']=load('SM_Utilities')
jobs['Printed_Plates']=load('SM_PressTags')
for label,(mesh,mats) in jobs.items():
    a=actors[label];a.modify()
    c=a.get_component_by_class(u.StaticMeshComponent);c.modify()
    c.set_editor_property('override_materials',[])
    c.set_static_mesh(mesh)
    for i,m in enumerate(mats):c.set_material(i,m)
    assert len(mats)==len(c.get_materials())
for label in ('Factory_Hall','Markings_Lines'):
    a=actors[label];a.modify()
    c=a.get_component_by_class(u.StaticMeshComponent);c.modify()
    for i,k in enumerate(c.get_material_slot_names()):
        s=str(k)
        if s.endswith('epoxy_green'):c.set_material(i,mi('Floor'))
        if s.startswith('Line_'):c.set_material(i,mi('Floor',True))
        if s.endswith('window_glass'):c.set_material(i,mi('Window'))
        if s.endswith('wall_panel'):c.set_material(i,mi('Liner'))
for label,ticket in json.loads((art/'tickets.json').read_text()).items():
    a=actors[label];a.modify()
    c=a.get_component_by_class(u.StaticMeshComponent);c.modify()
    idx,=[i for i,k in enumerate(c.get_material_slot_names()) if '_tag_' in str(k)]
    name='MI_'+ticket[2:]
    card=asset(ss+'/'+name) or library.create_asset(name,ss,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
    mel.set_material_instance_parent(card,asset(ss+'/M_Print'))
    assert mel.set_material_instance_texture_parameter_value(card,'Artwork',tex[ticket])
    mel.set_material_instance_scalar_parameter_value(card,'Rough',.44)
    mel.update_material_instance(card)
    assets.save_loaded_asset(card,False)
    c.set_material(idx,card)
sky=actors['InteriorFill'].get_component_by_class(u.SkyLightComponent)
sky.modify();sky.set_intensity(4.45)
vol=actors['PressExposure']
vol.modify()
cfg=vol.get_editor_property('settings')
for k,value in [('auto_exposure_bias',-.072),('bloom_intensity',.29),('vignette_intensity',.24),('film_slope',.863),('film_toe',.505),('motion_blur_amount',.066)]:
    cfg.set_editor_property('override_'+k,True)
    cfg.set_editor_property(k,value)
vol.set_editor_property('settings',cfg)
assert u.get_editor_subsystem(u.LevelEditorSubsystem).save_current_level()
