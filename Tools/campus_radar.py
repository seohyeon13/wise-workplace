"""One translucent unlit canvas tile. The north-up plan is sampled in a live camera basis."""
from pathlib import Path
import unreal as u,json,runpy,traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=root/'SourceArt/Press/Campus'
db=json.loads((source/'site.json').read_text('utf8'))
log=root/'Saved/campus-radar.log'
log.write_text('start\n','utf8')
folder='/Game/SafeFactory/Press/Campus'
def note(*args):
    with log.open('a',encoding='utf8') as f:print(*args,file=f)
def paint():
    mel=u.MaterialEditingLibrary
    assets=u.EditorAssetLibrary
    manager=u.AssetToolsHelpers.get_asset_tools()
    assert not u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
    fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
    t=fetch(source/'T_SiteRadarY01.png',folder)
    t.modify()
    for k,v in dict(srgb=True,never_stream=True,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
                    address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP).items():
        t.set_editor_property(k,v)
    assert assets.save_loaded_asset(t,False)
    atlas=fetch(source/'T_SiteCodesY01.png',folder)
    atlas.modify()
    for k,v in dict(srgb=True,never_stream=True,compression_settings=u.TextureCompressionSettings.TC_EDITOR_ICON,
                    address_x=u.TextureAddress.TA_CLAMP,address_y=u.TextureAddress.TA_CLAMP).items():
        atlas.set_editor_property(k,v)
    assert assets.save_loaded_asset(atlas,False)
    note('plan',t.get_name(),atlas.get_name())
    name='M_SiteRadarY01'
    ref=folder+'/'+name
    mat=assets.load_asset(ref) if assets.does_asset_exist(ref) else manager.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert mat
    mat.modify()
    mel.delete_all_material_expressions(mat)
    mat.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    mat.set_editor_property('two_sided',True)
    def node(T,x,y,**props):
        e=mel.create_material_expression(mat,T,x,y)
        for k,v in props.items():e.set_editor_property(k,v)
        return e
    def code(label,n,x,y,body,**args):
        pins=[]
        for k in args:
            p=u.CustomInput()
            p.set_editor_property('input_name',k)
            pins.append(p)
        e=node(u.MaterialExpressionCustom,x,y,inputs=pins,description=label,
               output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)),code=body)
        for k,v in args.items():assert mel.connect_material_expressions(v,'',e,k),(label,k)
        return e
    def color(key,y,x0,y0,z0):
        return node(u.MaterialExpressionVectorParameter,-1630,y,parameter_name=key,default_value=u.LinearColor(x0,y0,z0,1.))
    uv=node(u.MaterialExpressionTextureCoordinate,-1630,-512,coordinate_index=0)
    centre=color('SiteCentre',-320,-328.,998.,2950.)
    sight=color('SiteSight',-71,0.,-1.,208.)
    body=color('SiteBody',184,0.,-1.,0.)
    uv0=code('Camera up',2,-1230,-325,r"""
float2 st=UV*2.-1.;
float2 axis=normalize(Lens.xy+float2(0.,.000001));
float2 side=float2(-axis.y,axis.x);
float2 world=Focus.xy+Focus.z*(side*st.x-axis*st.y);
return clamp(world*(1./20480.)+.5,.001,.999);
""",UV=uv,Focus=centre,Lens=sight)
    texture=node(u.MaterialExpressionTextureSample,-845,-517,texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    assert mel.connect_material_expressions(uv0,'',texture,'Coordinates')
    glyphs=node(u.MaterialExpressionTextureObject,-816,140,texture=atlas,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
    # Keep labels away from the buttons the player needs to see on approach.
    centres={'A1':(0,-231),'D1':(0,-2884),'G1':(-180,5330),'C1':(5522,1306),'B1':(-5537,-485)}
    signs=[]
    for index,key in enumerate(sorted(db['buildings'])):
        a,b,c,d=db['buildings'][key]
        x,y=centres.get(key,((a+c)*.5,(b+d)*.5))
        signs.append(f'''{{
    float2 delta=float2({x:.1f},{y:.1f})-Focus.xy;
    float2 target=float2(dot(delta,side),-dot(delta,axis))/zoom;
    float2 rel=(st-target)/(px*ui);
    float radius=length(target);
    float strength=smoothstep(.232,.301,radius)*(1.-smoothstep(.701,.752,radius));
    strength*=smoothstep(.196,.249,length(target-.875*up));
    if(strength>.001 && all(abs(rel)<float2(14.,10.))) {{
        codeUV=float2(({index:.1f}+.5+rel.x/28.)/16.,.5+rel.y/28.);
        codeInk=strength;
        codeDelta=rel;
    }}
}}''')
    # Mark every actual sliding-door origin. Fade under the player's arrow, and
    # at the edge of the radar. Marker geometry is screen-aligned as the tile turns.
    doors=[]
    for key,r in db['access'].items():
        x,y,_=r['at']
        doors.append(f'''{{
float2 delta=float2({x:.1f},{y:.1f})-Focus.xy;
float2 centreD=float2(dot(delta,side),-dot(delta,axis))/zoom;
float dc=length(centreD);
float active=1.-step(.4,abs(Actor.z-{float(r["index"]):.1f}));
float nearby=1.-smoothstep(.165,.221,dc);
float gate=(1.-smoothstep(.772,.843,dc))*(1.-nearby)*smoothstep(.142,.195,length(centreD-.875*up));
if(nearby>.001) {{
    float2 handDir=centreD/max(.000001,dc);
    float arc=1.-smoothstep(1.0,2.35,abs(dist-.188)/px);
    float facing=smoothstep(.71,.82,dot(st,handDir)/max(dist,.00001));
    col=lerp(col,lerp(green,gold,active),nearby*arc*max(facing,1.-smoothstep(.006,.012,dc)));
}}
if(gate>.004) {{
    float2 d=(st-centreD)/px;
    float3 hue=green;
    float roundBox=length(max(abs(d)-4.25*ui,0.))-2.35*ui;
    col=lerp(col,black,gate*(1.-smoothstep(.4,1.6,roundBox))*.98);
    col=lerp(col,hue,gate*(1.-smoothstep(-1.,.3,roundBox)));
    float2 portal=abs(d/ui-float2(0.,.30));
    float frame=max(portal.x-3.62,portal.y-4.24);
    float negative=max(portal.x-2.,-d.y/ui-2.05);
    float opening=max(frame,-negative);
    col=lerp(col,black,gate*(1.-smoothstep(-.51,.46,opening)));
}}
}}''')
    shader=r"""
float2 st=UV*2.-1.;
float sizePx=max(Lens.z,96.);
float px=2./sizePx;
float ui=clamp(sizePx/200.,.81,1.38);
float zoom=max(Focus.z,1.);
float2 axis=normalize(Lens.xy+float2(0.,.000001));
float2 side=float2(-axis.y,axis.x);
float2 up=float2(-axis.x,axis.y);
float dist=length(st);
float3 black=float3(.003,.009,.016);
float3 white=float3(.92,.974,.968);
float3 green=float3(.116,.964,.63);
float3 gold=float3(1.,.613,.07);
float3 cyan=float3(.025,.727,1.);
// Canvas uses the material output directly. Recover contrast on dark machines.
float3 col=pow(saturate(PlanRGB.rgb),.578)*(1.-.31*smoothstep(.57,.922,dist));
float2 worldPos=Focus.xy+zoom*(side*st.x-axis*st.y);
float outside=max(abs(worldPos.x)-9070.,abs(worldPos.y+500.)-7740.);
if(outside>0.) {
    float2 grid=abs(frac((worldPos+250.)/500.)-.5);
    float stripe=abs(frac((worldPos.x-worldPos.y)/167.)-.5);
    float mask=.022*(1.-smoothstep(.05,.13,stripe))+.033*(1.-smoothstep(.009,.067,min(grid.x,grid.y)));
    col=lerp(col,float3(.045,.087,.121)+mask,smoothstep(0.,100.,outside));
}
float2 codeUV=float2(.02,.5);
float2 codeDelta=0.;
float codeInk=0.;
__LABELS__
if(codeInk>.001) {
    float mask=Texture2DSampleLevel(Codes,CodesSampler,codeUV,clamp(log2(64./(ui*28.)),.0,2.)).r;
    float2 halfBox=abs(codeDelta)-float2(9.1,5.53);
    float box=1.-smoothstep(2.97,4.04,length(max(halfBox,0.)));
    col=lerp(col,black,.846*box*codeInk);
    col=lerp(col,white,codeInk*smoothstep(.035,.79,mask));
}
float wedge=smoothstep(-.012,.012,-st.y*.81-abs(st.x))*(1.-smoothstep(.06,.59,dist));
col=lerp(col,cyan,wedge*.247);
float ring=(1.-smoothstep(px*.21,px*1.21,abs(dist-.495)));
col=lerp(col,white,ring*.10);
__DOORS__
float face=1.-smoothstep(.889-px*.58,.889+px*.58,dist);
col=lerp(black,col,face);
float angle=atan2(dot(st,side)+.000001,dot(st,axis)+.000001);
float ringTick=abs(frac(angle*5.72957795+.5)-.5);
float longTick=abs(frac(angle*1.909859317+.5)-.5);
float tick=(1.-smoothstep(.022,.061,ringTick))*smoothstep(.898,.911,dist)*
            (1.-smoothstep(lerp(.952,.927,smoothstep(.004,.018,longTick)),lerp(.964,.939,smoothstep(.004,.018,longTick)),dist));
col=lerp(col,white,tick*.60);
col=lerp(col,float3(.47,.718,.73),.84*(1.-smoothstep(.36*px,1.37*px,abs(dist-.889))));
col=lerp(col,float3(.33,.50,.55),.74*(1.-smoothstep(.35*px,1.31*px,abs(dist-.958))));
float topPin=1.-smoothstep(-.3,.7,max(abs(st.x)/px+.72*(st.y+.96)/px-4.5*ui,abs(st.y+.934)/px-3.7*ui));
col=lerp(col,cyan,topPin);
// Magnetic north stays readable from every bearing.
float2 n=(st-.875*up)/(px*ui);
float nd=length(n);
col=lerp(col,black,1.-smoothstep(9.65,10.65,nd));
col=lerp(col,white,1.-smoothstep(.23,1.17,abs(nd-8.92)));
float slant=abs(n.x-.714*n.y)*.8;
float letter=max(min(abs(abs(n.x)-2.96),slant)-.89,abs(n.y)-4.39);
col=lerp(col,white,1.-smoothstep(-.44,.53,letter));
// The small arrow turns with the actual character even during a free-look orbit.
float2 ahead=normalize(float2(dot(Actor.xy,side),-dot(Actor.xy,axis))+float2(0.,-.000001));
float2 p=float2(abs(dot(st,float2(-ahead.y,ahead.x))),dot(st,ahead))/(px*ui);
float arrow=max(p.x*.898+p.y*.425-4.63,-p.y-p.x*.467-3.6);
col=lerp(col,black,1.-smoothstep(1.77,2.86,arrow));
col=lerp(col,white,1.-smoothstep(.18,1.34,arrow));
col=lerp(col,lerp(float3(.011,.35,.79),cyan,saturate((p.y+5.)/12.)),1.-smoothstep(-1.72,-.62,arrow));
return col;
""".replace('__DOORS__','\n'.join(doors)).replace('__LABELS__','\n'.join(signs))
    (root/'Saved/campus-radar.hlsl').write_text(shader,'utf8')
    rgb=code('Walkways, entrances and heading',3,-443,-330,shader,UV=uv,Focus=centre,Lens=sight,Actor=body,PlanRGB=texture,Codes=glyphs)
    alpha=code('Circular edge',1,-438,338,r"""
float r=length(UV*2.-1.);
float px=2./max(Lens.z,96.);
float core=(1.-smoothstep(.968-px*.62,.968+px*.62,r));
return max(.29*(1.-smoothstep(.951,1.,r)),core*lerp(.952,.997,smoothstep(.766,.855,r)));
""",UV=uv,Lens=sight)
    assert mel.connect_material_property(rgb,'',u.MaterialProperty.MP_EMISSIVE_COLOR)
    assert mel.connect_material_property(alpha,'',u.MaterialProperty.MP_OPACITY)
    note('recompiling')
    mel.recompile_material(mat)
    assert assets.save_loaded_asset(mat,False)
    note('PASSED',name)
try:paint()
except Exception:note(traceback.format_exc());raise
