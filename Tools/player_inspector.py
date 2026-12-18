"""Player-only field inspector uniform for the existing OperatorFabric section.

Run with Unreal's PythonScript commandlet. Generate the lettering first with
python Tools/inspector_patch.py, in the ordinary asset production environment.
"""
from pathlib import Path
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
field='/Game/SafeFactory/Field'
crew='/Game/SafeFactory/Press/Crew'
lib=u.EditorAssetLibrary
manager=u.AssetToolsHelpers.get_asset_tools()
edit=u.MaterialEditingLibrary
name='M_FieldInspector'
patch=root/'SourceArt/Press/Crew/Operator/T_InspectorPatch.png'
assert patch.is_file(),patch

# Use the body bind coordinates carried by the mesh, so the fabric, tapes and
# embroidery deform with the spine, shoulders and sleeves in every animation.
color=r"""
float id=floor(Part.x+.5);
float3 p=float3(Rest.xy,Details.x)*100.;
float2 side=abs(p.xy);
float edge=clamp(.47*max(fwidth(p.y),fwidth(p.z)),.08,1.12);
float lum=max(.001,dot(C.rgb,float3(.23,.68,.09)));
float weave=1.+.043*cos(p.y*29.+p.x*20.)*cos(p.z*31.-p.y*8.)*saturate(1.-2.*fwidth(p.x));
float3 navy=Workwear<.5 ? float3(.010,.034,.078) : (Workwear<1.5 ? float3(.012,.093,.125) : float3(.069,.079,.098));
float3 hi=Workwear<1.5 ? float3(.585,.885,.038) : float3(.987,.348,.016);
float3 tape=float3(.67,.75,.73);
float3 dusk=float3(.006,.011,.019);
if(id==0.)return C.rgb*float3(1.025,1.015,.99);
if(id==1.){
    float rim=1.-smoothstep(.18,.52,abs(p.z-3.82));
    return lerp(C.rgb*float3(.57,.63,.68),hi*.38,rim*.5);
}
if(id==2.){
    float shell=smoothstep(.043,.19,lum);
    float3 resin=C.rgb*float3(1.13,1.15,1.21);
    float belt=1.-smoothstep(.81,1.46,abs(p.z-168.87));
    float accent=(1.-smoothstep(.21,.54,abs(p.z-169.4)))*.93;
    float trimBand=1.-smoothstep(.31,.62,abs(side.y-4.21));
    float paint=clamp(.11+lum*1.42,.1,1.1);
    resin=lerp(resin,navy*paint,shell*max(belt,trimBand*smoothstep(169.,172.,p.z)));
    resin=lerp(resin,hi*paint,shell*accent);
    return resin;
}
if(id==3.){
    float l=clamp(.20+.846*sqrt(C.r),.31,1.15);
    float shadow=smoothstep(.021,.188,C.r);
    // A shoulder yoke, twin metallic bands and a broken edge along the zipper.
    float dy=abs(p.z-112.);
    float yoke=smoothstep(140.3-edge,140.3+edge,p.z+.12*side.y);
    float strap=1.-smoothstep(1.86-edge,1.86+edge,abs(side.y-12.34));
    strap*=smoothstep(115.,120.,p.z);
    float trimBand=1.-smoothstep(3.16-edge,3.16+edge,dy);
    float line2=1.-smoothstep(.73-edge,.73+edge,abs(p.z-121.1));
    float metal=1.-smoothstep(1.47-edge,1.47+edge,dy);
    float3 fabric=lerp(navy,navy*1.9,smoothstep(119.,139.,p.z));
    // Preserve the original padded seams and vary the weave on tool pockets.
    float oldTape=smoothstep(.42,.69,C.g/max(.01,C.r));
    fabric*=1.-.24*oldTape;
    float3 result=lerp(fabric,hi,max(max(trimBand,line2),max(strap,yoke)));
    float silver=max(metal,strap*(1.-smoothstep(.91,.92+edge,abs(side.y-12.34))));
    result=lerp(result,tape,silver);
    float zip=1.-smoothstep(.55,.55+edge,side.y);
    result=lerp(result,dusk,zip*step(3.,p.x));
    float2 q=abs(float2(p.y,p.z-134.5));
    float nameplate=1.-smoothstep(-edge,edge,max(q.x-11.45,q.y-4.16));
    // Badge is sampled outside the dynamic branches for valid derivatives.
    result=lerp(result,Badge.rgb,nameplate*step(p.x,-6.2));
    float2 tag=abs(float2(p.y+6.,p.z-132.));
    float card=1.-smoothstep(-edge,edge,max(tag.x-2.36,tag.y-3.34));
    float3 idCard=lerp(float3(.63,.72,.74),float3(.017,.135,.213),step(133.,p.z));
    idCard=lerp(idCard,dusk,(1.-smoothstep(.51,.94,tag.x))*step(131.,p.z));
    result=lerp(result,idCard,card*step(4.,p.x));
    return lerp(C.rgb*.32,result*weave*l,shadow);
}
if(id==4.){
    float dy=abs(side.y-32.);
    float cuff=1.-smoothstep(3.1,3.8,dy);
    float silver=1.-smoothstep(1.2,1.9,dy);
    float3 cloth=lerp(lerp(navy*.81,hi,cuff),tape,silver);
    return cloth*weave*clamp(.32+3.35*sqrt(lum),.44,1.68);
}
if(id==5.){
    float ankle=abs(p.z-24.);
    float knee=1.-smoothstep(8.3,10.,abs(p.z-52.));
    float3 cloth=lerp(navy*.84,dusk,knee*.46*step(.5,p.x));
    cloth=lerp(cloth,tape*.75,1.-smoothstep(1.27,1.73,ankle));
    return cloth*weave*clamp(.25+3.32*sqrt(lum),.41,1.8);
}
float2 g=float2(p.x+2.2,side.y-74.5);
float rubber=max(smoothstep(.18,.71,Details.y),smoothstep(3.75,4.,g.y));
float3 knit=lerp(float3(.076,.106,.159),float3(.014,.021,.029),rubber);
float2 panel=abs(g)-float2(1.88,1.04);
float stitch=(1.-smoothstep(-.12,.12,max(panel.x,panel.y)))*(1.-smoothstep(.14,.59,Details.y));
return lerp(knit,hi*.65,stitch)*clamp(.68+2.81*lum,.61,1.18);
"""
rough=r"""
float id=floor(Part.x+.5);
float r=Surf.g;
if(id==0.)return clamp(r,.44,.82);
if(id==1.)return .34+.4*r;
if(id==2.)return .22+.28*r;
if(id==3.)return .44+.31*r-.30*(1.-smoothstep(1.48,1.94,abs(Details.x*100.-112.)));
return .53+.32*r;
"""
def make():
    target=field+'/T_InspectorPatch'
    baked=root/'Content/SafeFactory/Field/T_InspectorPatch.uasset'
    if not baked.exists() or baked.stat().st_mtime_ns<patch.stat().st_mtime_ns:
        task=u.AssetImportTask()
        for k,v in dict(filename=str(patch),destination_path=field,destination_name=patch.stem,
                        automated=True,save=True,replace_existing=True).items():task.set_editor_property(k,v)
        manager.import_asset_tasks([task])
    badge=lib.load_asset(target)
    assert badge,target
    badge.set_editor_property('srgb',True)
    badge.set_editor_property('compression_settings',u.TextureCompressionSettings.TC_BC7)
    badge.set_editor_property('never_stream',True)
    badge.set_editor_property('address_x',u.TextureAddress.TA_CLAMP)
    badge.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
    assert lib.save_loaded_asset(badge,False)
    path=field+'/'+name
    if lib.does_asset_exist(path):
        m=lib.load_asset(path)
        edit.delete_all_material_expressions(m)
    else:m=manager.create_asset(name,field,u.Material,u.MaterialFactoryNew())
    m.set_editor_property('two_sided',True)
    m.set_editor_property('used_with_skeletal_mesh',True)
    def expr(cls,x,y,**props):
        e=edit.create_material_expression(m,cls,x,y)
        for k,v in props.items():e.set_editor_property(k,v)
        return e
    def plug(a,b,pin):assert edit.connect_material_expressions(a,'',b,pin),pin
    def shader(label,y,n,code,**kw):
        args=[]
        for k in kw:
            item=u.CustomInput();item.set_editor_property('input_name',k);args.append(item)
        e=expr(u.MaterialExpressionCustom,-330,y,description='Inspector '+label,inputs=args,code=code,
               output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)))
        for k,v in kw.items():plug(v,e,k)
        if hasattr(u.MaterialProperty,'MP_'+label):
            assert edit.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+label))
        return e
    def sample(key,mode,y):
        src=badge if key=='Badge' else lib.load_asset(crew+'/T_Operator'+key)
        assert src,key
        return expr(u.MaterialExpressionTextureSample,-953,y,texture=src,
                    sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
    part,rest,details=[expr(u.MaterialExpressionTextureCoordinate,-1620,-600+i*253,coordinate_index=i)for i in [1,2,3]]
    work=expr(u.MaterialExpressionScalarParameter,-1280,-871,parameter_name='Workwear',default_value=0.)
    uv=shader('Label UV',-701,2,'return saturate(float2(.5+Rest.y/.229,.5+(1.345-Details.x)/.0832));',Rest=rest,Details=details)
    ink=sample('Badge','COLOR',-510)
    plug(uv,ink,'Coordinates')
    col=sample('Color','COLOR',-232)
    orm=sample('ORM','MASKS',128)
    norm=sample('Normal','NORMAL',413)
    shader('BASE_COLOR',-388,3,color,C=col,Part=part,Rest=rest,Details=details,Badge=ink,Workwear=work)
    shader('ROUGHNESS',-81,1,rough,Surf=orm,Part=part,Details=details)
    shader('NORMAL',227,3,'return normalize(float3(N.xy*(Part.x>5.5?.28:.89),max(.02,N.z)));',N=norm,Part=part)
    shader('AMBIENT_OCCLUSION',448,1,'return .42+.58*Surf.r;',Surf=orm)
    edit.layout_material_expressions(m)
    if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():edit.recompile_material(m)
    assert lib.save_loaded_asset(m,False)
    u.log('SF_INSPECTOR_AUTHORED '+path)
make()
