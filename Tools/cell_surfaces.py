"""Machine time drives the strip profile and shop-floor displays, including pause."""
import unreal as u

# dist.x records distance from the end of the leveller in metres.
# F represents a 342.434 mm pitch. The inlet is continuous, the outlet indexes.
phase="""
float pc=fmod(max(0.,Clock),4.)*.25;
float outfeed=smoothstep(.189,1.498,pc*4.);
float pitch=34.24336;
float slack=25.+pitch*(pc-outfeed);
"""
def strip_offset(mill):
    # The inverse of arc length was fitted on the actual 23 cross sections.
    expr='0.'
    for val in mill['heightSquared']:expr='('+expr+'*slack+'+format(val,'.12f')+')'
    return phase+"""
if(Span.x<.5 || Span.x>1.5) return float3(0.,0.,0.);
float u=clamp(Dist.x/.94,0.,1.);
float depth=sqrt(max(0.,"""+expr+"""));
float wave=sin(3.14159265*u);
return float3(0.,0.,20.*Dist.y-depth*wave*wave);
"""

finish=phase+"""
float x=Span.y;
float feed=Span.x>1.5?outfeed:pc;
float arc=Dist.x*100.;
if(Span.x>.5 && Span.x<1.5)arc+=slack*(Curve.x+Curve.y*.01*slack);
float material=arc-pitch*feed;
float y=frac(material/pitch+.33)*pitch;
float f=max(.04,.58*fwidth(material));
float rampA=1.-smoothstep(.31,.37+f,abs(y-5.));
float rampB=1.-smoothstep(.12,.21+f,abs(y-6.32));
float rim=smoothstep(.69,.72,abs(x));
float edge=smoothstep(.91,.97,abs(x));
float ripple=(.66*sin(material*2.14+.3*x)+.31*sin(.91*material+x*3.))*
            saturate(1.-f*.47);
float brush=(.51*sin(x*178.)+.22*sin(x*345.+2.2))*saturate(1.-fwidth(x)*24.);
float falloff=smoothstep(1.67,2.76,abs(y-5.6));
float band=.74+.22*falloff+.056*ripple+.039*brush;
float3 metal=lerp(float3(.295,.337,.363),float3(.537,.609,.651),edge)*band;
metal*=1.-(.46*rampA+.23*rampB);
float tick=1.-smoothstep(.48,.61+f,abs(y-9.3-.9*x));
float dark=rim*max(max(rampA,rampB),tick);
float3 ink=lerp(float3(.019,.049,.072),float3(.76,.287,.024),tick);
return lerp(metal,ink,dark);
"""

def install(root,folder,db,spec,fetch):
    registry=u.EditorAssetLibrary
    helpers=u.AssetToolsHelpers.get_asset_tools()
    mel=u.MaterialEditingLibrary
    import runpy
    meters=runpy.run_path(str(root/'Tools/press_counts.py'))
    version=spec['revision']
    def create(kind):
        name='M_'+kind+version
        full=folder+'/'+name
        if registry.does_asset_exist(full):
            m=registry.load_asset(full)
            mel.delete_all_material_expressions(m)
        else:
            m=helpers.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        m.set_editor_property('two_sided',True)
        def expr(cls,x,y,**params):
            node=mel.create_material_expression(m,cls,x,y)
            for k,v in params.items():node.set_editor_property(k,v)
            return node
        def coord(j):
            return expr(u.MaterialExpressionTextureCoordinate,-1710,j*168-450,coordinate_index=j)
        def custom(x,y,dim,src,**args):
            inputs=[]
            for k in args:
                a=u.CustomInput();a.set_editor_property('input_name',k);inputs.append(a)
            n=expr(u.MaterialExpressionCustom,x,y,description=kind,inputs=inputs,code=src,
                    output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(dim)))
            for k,v in args.items():assert mel.connect_material_expressions(v,'',n,k),k
            return n
        def pin(node,k):
            assert mel.connect_material_property(node,'',getattr(u.MaterialProperty,'MP_'+k))
        def constant(k,v,y):pin(expr(u.MaterialExpressionConstant,-230,y,r=v),k)
        clock=expr(u.MaterialExpressionScalarParameter,-1700,-621,parameter_name='Clock',default_value=0.)
        if kind in meters['METERS']:
            rgb=custom(-650,-250,3,meters['shader'](kind),Clock=clock,RG=coord(1),BQ=coord(2),
                P=expr(u.MaterialExpressionWorldPosition,-1450,261),
                Pivot=expr(u.MaterialExpressionActorPositionWS,-1450,441))
            pin(rgb,'BASE_COLOR')
            pin(custom(-333,31,3,'return Light.y>.4?Light*.36:float3(0.,0.,0.);',Light=rgb),'EMISSIVE_COLOR')
            mr=coord(3)
            pin(custom(-472,223,1,'return Finish.x;',Finish=mr),'METALLIC')
            pin(custom(-472,381,1,'return Finish.y;',Finish=mr),'ROUGHNESS')
        elif kind=='MillBand':
            span,dist,curve=coord(1),coord(2),coord(3)
            pin(custom(-636,270,3,strip_offset(spec['meshes']['Strip']['strip']),Clock=clock,Span=span,Dist=dist),'WORLD_POSITION_OFFSET')
            pin(custom(-641,-340,3,finish,Clock=clock,Span=span,Dist=dist,Curve=curve),'BASE_COLOR')
            constant('METALLIC',.49,-115)
            constant('ROUGHNESS',.407,94)
        else:
            ui=db['inspection']
            src=fetch(root/'SourceArt/Press/Crew'/(ui['atlas']+'.png'),folder)
            for k,v in [('srgb',True),('compression_settings',u.TextureCompressionSettings.TC_DEFAULT)]:
                if src.get_editor_property(k)!=v:src.set_editor_property(k,v)
            registry.save_loaded_asset(src)
            # Measure pixel derivatives on the display surface, not across
            # unrelated atlas cells. Fractional digit boundaries otherwise
            # blend low mip levels of neighbouring pages into the reading.
            chart=coord(1)
            sheet=expr(u.MaterialExpressionTextureObject,-908,-141,texture=src,
                       sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
            lookup=custom(-1254,-231,2,ui['uv'],Clock=clock,Chart=chart)
            sample=custom(-804,-329,3,"""
float2 span=Chart.x>3.5?float2(572.,752.):(Chart.x>1.5?float2(506.,346.):float2(512.,320.));
float2 footprint=span*float2(1.,-1.)/2048.;
return Atlas.SampleGrad(AtlasSampler,Address,ddx(Chart)*footprint,ddy(Chart)*footprint).rgb;
""",Atlas=sheet,Chart=chart,Address=lookup)
            ink=custom(-540,-344,3,ui['ink'],Clock=clock,Chart=chart,Sheet=sample)
            pin(ink,'BASE_COLOR')
            glow=custom(-250,121,3,'return Chart.x<3.5?Ink*.49:float3(0.,0.,0.);',Ink=ink,Chart=chart)
            pin(glow,'EMISSIVE_COLOR')
            constant('ROUGHNESS',.51,16)
        mel.recompile_material(m)
        assert registry.save_loaded_asset(m,False),name
        return m
    return {k:create(k) for k in ('MillBand','QCRead',*meters['METERS'])}
