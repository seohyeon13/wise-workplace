"""Create the lightweight reflection, lamp, tyre and contact shaders in UE. Run in editor."""
from pathlib import Path
import unreal as u

ROOT=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
source=ROOT/'SourceArt/Field/Veyron'
folder='/Game/SafeFactory/Field/Transfer'
lib=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
mel=u.MaterialEditingLibrary
report=ROOT/'Saved/CarReview/materials.txt'
report.write_text('G1 clear coat\n',encoding='utf8')
def note(*text):
    with report.open('a',encoding='utf8') as f:print(*text,file=f)

if not lib.does_directory_exist(folder):lib.make_directory(folder)
images={}
for name in ('Main','Port','Awning','Lettering'):
    file='T_Coupe'+name
    path=folder+'/'+file
    if not lib.does_asset_exist(path):
        task=u.AssetImportTask()
        for k,v in dict(filename=str(source/(file+'.png')),destination_path=folder,destination_name=file,
                        automated=True,save=True,replace_existing=False).items():task.set_editor_property(k,v)
        tools.import_asset_tasks([task])
    tex=lib.load_asset(path)
    assert tex,path
    tex.set_editor_property('srgb',True)
    tex.set_editor_property('never_stream',True)
    tex.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_DEFAULT)
    assert lib.save_loaded_asset(tex,False)
    images[name]=tex
    note('texture',name)

# Outdoor and covered probes are pre-rendered; no in-play scene capture or ray tracing.
REFLECT=r"""
float3 r=normalize(2.*N*dot(Eye,N)-Eye);
return float2(atan2(r.y,r.x)*.159154943+.5, .5-asin(clamp(r.z,-.99999,.99999))*.318309886);
"""
LIGHT=r"""
float3 normal=normalize(N);
float ndv=saturate(abs(dot(Eye,normal)));
float3 refl=2.*normal*dot(Eye,normal)-Eye;
float f=pow(1.-ndv,5.);
float3 probe=lerp(Outside.rgb,Under.rgb,saturate(Cover));
float l=dot(probe,float3(.27,.65,.08));
float3 tone=lerp(l.xxx,probe,.225);
float upper=saturate(2.28*refl.z+.32);
float3 env=tone*(.79+upper*(1.08+2.62*pow(max(tone,.0001),.67)))+.053*upper;
env*=lerp(1.,.73,Cover);
"""
PAINT=LIGHT+r"""
float kind=floor(Finish.y+.5);
float rough=saturate(Finish.x);
float3 base=pow(max(.0001,float3(Tint,Metal.x)),2.2);
float metal=saturate(Metal.y);
float ao=saturate(Visibility.r);
float3 sun=normalize(float3(.27,.42,.87));
float key=saturate(dot(sun,normal));
float matte=.48+.34*normal.z+.49*key;
float3 ambient=matte*float3(.96,1.,1.047)*lerp(1.,.67,Cover);
float3 diffuse=base*(1.-metal)*ambient*ao;
float3 fzero=lerp(.045,base,metal);
float gloss=1.-rough;
float2 uv=Pattern.xy;
float footprint=max(length(ddx(uv)),length(ddy(uv)));
if (kind==1.) {
    fzero=float3(.043,.044,.046);
    diffuse*=.32;
    env*=.79;
} else if (kind==2.) {
    fzero*=1.1;
    env+=.16+rough*.27;
    diffuse+=base*.046;
} else if (kind==3.) {
    float2 loom=uv*float2(3.4,3.1);
    float weave=cos(loom.x+loom.y)*cos(loom.x-loom.y);
    diffuse*=1.+.23*weave*saturate(1.-1.7*footprint);
    env*=.58;
} else if (kind==4.) {
    float2 mesh=uv*float2(1.,1.38);
    float2 cell=abs(frac(float2(mesh.x+mesh.y,mesh.x-mesh.y)*.67)-.5);
    float wire=smoothstep(.35,.458,max(cell.x,cell.y));
    float woven=lerp(wire,.32,saturate(1.1*footprint));
    return (.0024+.011*ao+(.071+.061*env)*woven*ao)*float3(.77,.83,.94);
} else if (kind==7.) {
    float grain=sin(uv.x*21.6+3.*cos(uv.y*15.21))*cos(uv.y*26.1);
    diffuse*=1.+.22*grain*saturate(1.-7.*footprint);
    env*=.43;
} else if (kind==8.) {
    float2 drill=frac(float2(uv.x*32.+.166*uv.y,uv.y*.63))-.5;
    float holes=1.-smoothstep(.077,.169,length(drill));
    diffuse*=1.-.77*holes*saturate(1.-.95*footprint);
    env*=.61;
} else if (kind==9.) {
    float groove=abs(frac(uv.y*.225+.5)-.5);
    float lateral=abs(frac(uv.x*74.-abs(uv.y)*.16)-.5);
    float tread=min(groove,lateral+.15*saturate(10.-abs(uv.y)));
    float edge=smoothstep(.041,.094,tread);
    diffuse*=lerp(.36+.75*edge,.87,saturate(footprint));
    env*=.48;
} else if (kind==10.) {
    float v=frac(uv.y/2.);
    float ring=.91+.094*sin(uv.y*13.)*saturate(1.-footprint*1.9);
    float radial=uv.y>28. && uv.y<33. ? 1. : 0.;
    diffuse*=ring+.39*Label.r*radial;
    env*=.52+.16*Label.r*radial;
} else if (kind==11.) {
    env*=.32;diffuse+=float3(.094,.001,.001)*ao;
} else if (kind==12.) {
    return float3(.37+Brake*3.24,.004+.048*Brake,.009+.015*Brake)*(.63+.37*ao)+env*.047;
} else if (kind==13.) {
    diffuse+=float3(.125,.136,.15)+Reverse*1.31;
} else if (kind==14.) {
    return env*.13+float3(1.16,1.21,1.17)*(.72+.62*Power);
} else if (kind==15.) {
    diffuse+=float3(.52,.19,.025);
} else if (kind==16.) {
    diffuse+=float3(.19,.237,.278);
} else if (kind==17.) {
    return lerp(float3(.54,.009,.008),float3(1.47,1.37,1.24),Label.r)+.04*env;
} else if (kind==19.) {
    diffuse+=.28;
}
float3 fresnel=lerp(fzero,.88,f);
float3 reflection=fresnel*env*pow(max(.001,ao),1.15)*pow(gloss,1.62);
float radiance=pow(saturate(dot(sun,refl)),lerp(14.,450.,gloss*gloss));
float3 glint=(.18+metal)*radiance*gloss*gloss*ao*(1.-Cover);
return max(.00025,(diffuse+reflection+glint)*Gain);
"""
GLASS=LIGHT+r"""
float pane=Finish.y<5.5 ? 1. : 0.;
float alpha=lerp(.195+.18*f,.52+.27*f,pane);
float3 spec=env*(lerp(.061,.052,pane)+.382*pow(1.-ndv,3.1));
float3 tint=lerp(float3(.021,.024,.027),float3(.005,.009,.012),pane);
return float4((spec+tint)*Gain/max(.12,alpha),alpha);
"""
CONTACT=r"""
float2 a=abs(UV);
float d=length(pow(a/float2(222.,96.),float2(3.5,3.5)));
float hull=.63*(1.-smoothstep(.33,1.65,d));
float soft=.21*(1.-smoothstep(.27,1.62,length(a/float2(191.,82.))));
float2 nearTyre=float2(UV.x-(UV.x>0.?130.2:-140.8),a.y-(UV.x>0.?85.7:80.85));
float spot=.92*(1.-smoothstep(.01,1.05,length(nearTyre/float2(26.,UV.x>0.?19.:24.))));
return min(.91,spot+soft+hull);
"""

def material(name,clear=False,shadow=False):
    path=folder+'/'+name
    old=lib.load_asset(path) if lib.does_asset_exist(path) else None
    m=old or tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert m
    if old:mel.delete_all_material_expressions(m)
    if clear or shadow:m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
    m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property('two_sided',True)
    def node(t,x=0,y=0,**props):
        n=mel.create_material_expression(m,t,x,y)
        for k,v in props.items():n.set_editor_property(k,v)
        return n
    def target(a,pin):assert mel.connect_material_property(a,'',getattr(u.MaterialProperty,'MP_'+pin))
    def link(a,b,key):assert mel.connect_material_expressions(a,'',b,key),key
    def code(count,body,**args):
        pins=[]
        for k in args:
            p=u.CustomInput()
            p.set_editor_property('input_name',k)
            pins.append(p)
        n=node(u.MaterialExpressionCustom,inputs=pins,description=name,code=body,
               output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(count)))
        for k,v in args.items():link(v,n,k)
        return n
    def scalar(k,v=0.):
        return node(u.MaterialExpressionScalarParameter,parameter_name=k,default_value=v)
    def coord(i):return node(u.MaterialExpressionTextureCoordinate,coordinate_index=i)
    def sample(key,tex,uv,level=None):
        n=node(u.MaterialExpressionTextureSampleParameter2D,parameter_name=key,texture=images[tex],
               sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
        if level:
            n.set_editor_property('mip_value_mode',u.TextureMipValueMode.TMVM_MIP_LEVEL)
            link(level,n,'MipLevel')
        link(uv,n,'Coordinates')
        return n
    if shadow:
        target(code(3,'return float3(.0027,.0036,.005);',UV=coord(0)),'EMISSIVE_COLOR')
        target(code(1,CONTACT,UV=coord(0)),'OPACITY')
    else:
        N=node(u.MaterialExpressionPixelNormalWS)
        view=node(u.MaterialExpressionCameraVectorWS)
        finish=coord(3)
        st=code(2,REFLECT,N=N,Eye=view)
        lod=code(1,'return clamp(Finish.x*9.2-.67,.17,6.7);',Finish=finish)
        values=dict(N=N,Eye=view,Finish=finish,Cover=scalar('Roof'),Gain=scalar('Gain',.97),
                    Outside=sample('Environment','Main',st,lod),Under=sample('Canopy','Awning',st,lod))
        if clear:
            rgba=code(4,GLASS,**values)
            target(code(3,'return RGBA.rgb;',RGBA=rgba),'EMISSIVE_COLOR')
            target(code(1,'return RGBA.a;',RGBA=rgba),'OPACITY')
        else:
            uv=coord(0)
            labels=code(2,r"""
if(Finish.y>16.5) return float2(saturate(P.x),saturate(P.y)*.663);
return float2(frac(3.*P.x),.715+.258*frac(P.y/4.15));""",P=uv,Finish=finish)
            values.update(Tint=coord(1),Metal=coord(2),Pattern=uv,Visibility=node(u.MaterialExpressionVertexColor),
                          Brake=scalar('Brake'),Reverse=scalar('Reverse'),Power=scalar('Power'),
                          Label=sample('Inscription','Lettering',labels))
            target(code(3,PAINT,**values),'EMISSIVE_COLOR')
    mel.layout_material_expressions(m)
    # The headless commandlet persists the graph. The Windows cook compiles D3D11 shaders.
    if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():
        mel.recompile_material(m)
    assert lib.save_loaded_asset(m,False)
    note('material',name)

material('M_VeyronFinish')
material('M_VeyronGlass',clear=True)
material('M_VeyronContact',shadow=True)
note('finished')
