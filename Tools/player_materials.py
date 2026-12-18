"""Shared SF01 clothing finish. Only the player can opt into the two alternate vest colours."""
from pathlib import Path
import runpy
import unreal as u

# The original atlas supplies seams, wrinkles, hardware and tonal variation.
# Reserve UV1 for section numbers, UV2 and UV3 for undeformed weave coordinates.
fabric="""
float id=floor(Part.x+.5);
float l=max(.0001,dot(C.rgb,float3(.24,.69,.07)));
if(id==0.) {
    if (OnShift>.5) return C.rgb*.94*float3(1.013,1.012,1.);
    return C.rgb*float3(1.025,1.015,.99);
}
if(id==1.) return C.rgb*float3(.78,.8,.94);
if(id==2.) {
    float3 shell=C.rgb*float3(1.14,1.16,1.21);
    // Keep the moulded ribs, dirt, seams and recesses from the original
    // atlas. Only the shell section of the shift lead uses yellow resin.
    float3 yellow=float3(1.,.621,.012)*clamp(.082+1.38*l,.09,1.08);
    return lerp(shell,yellow,saturate(LeadHelmet)*smoothstep(.023,.135,l));
}
float3 p=float3(Rest.xy,Details.x);
float w=(p.y+p.x*.74)*2800.;
float v=(p.z+p.x*.35)*2890.;
float weave=1.+.047*cos(w)*cos(v)*saturate(1.-.21*(fwidth(w)+fwidth(v)));
if(id==3.) {
    float tape=smoothstep(.34,.63,C.g/max(.008,C.r));
    float3 base=Workwear<.5?float3(.91,.135,.029):(Workwear<1.5?float3(.62,.84,.044):float3(.025,.095,.147));
    float3 trim=Workwear<1.5?float3(.62,.683,.656):float3(.98,.495,.041);
    float3 textile=lerp(base,trim,tape)*weave*(.22+.85*sqrt(max(.0,C.r)));
    float3 dyed=lerp(C.rgb*.67,textile,smoothstep(.064,.225,C.r));
    if(OnShift<.5 && p.x<-.063) {
        // Sewn SF 01 tab in the same lettering as the workshop nameplates.
        float2 q=100.*float2(p.y,1.362-p.z);
        float edge=clamp(.53*max(fwidth(q.x),fwidth(q.y)),.06,.83);
        float2 rect=abs(q)-float2(6.97,2.89);
        float emblemMask=1.-smoothstep(-edge,edge,max(rect.x,rect.y));
        float2 a=abs(q+float2(4.52,0.));
        float bars=max(a.x-1.32,min(a.y,abs(a.y-1.685))-.365);
        float corners=max(abs(q.x+4.52-.96*sign(q.y))-.36,abs(a.y-.84)-.85);
        float d=min(bars,corners);
        float stem=max(abs(q.x+2.31)-.36,abs(q.y)-2.04);
        float crossbar=max(abs(q.x+1.39)-1.2,abs(abs(q.y+.82)-.85)-.36);
        d=min(d,min(stem,crossbar));
        float2 b=abs(q-float2(2.43,0.));
        float zero=abs(max(b.x-1.02,b.y-1.59))-.258;
        float one=max(abs(q.x-5.25)-.265,abs(q.y)-1.86);
        float cap=max(abs(q.x-4.96)-.44,abs(q.y+1.44+.63*(q.x-5.0))-.24);
        float ink=1.-smoothstep(-edge,edge,min(d,min(zero,min(one,cap))));
        float rule=1.-smoothstep(-edge,edge,max(abs(q.x-.48)-.14,abs(q.y)-1.91));
        float3 label=lerp(float3(.009,.027,.046),float3(.72,.81,.82),ink);
        label=lerp(label,float3(.97,.4,.03),rule);
        dyed=lerp(dyed,label*weave,emblemMask);
    }
    return dyed;
}
if(id==4.) {
    float3 cloth=Workwear<1.5?float3(.031,.053,.081):float3(.127,.178,.211);
    return cloth*weave*clamp(.29+3.5*sqrt(l),.41,1.9);
}
if(id==5.) return float3(.038,.05,.066)*weave*clamp(.202+3.61*sqrt(l),.34,1.78);
float2 g=float2((p.x+.022)*100.,(abs(p.y)-.745)*100.);
float rubber=max(smoothstep(.18,.71,Details.y),smoothstep(3.75,4.,g.y));
float3 knit=lerp(float3(.087,.139,.18),float3(.018,.026,.034),rubber);
float2 panelEdge=abs(g)-float2(1.83,1.11);
float stamp=(1.-smoothstep(-.12,.12,max(panelEdge.x,panelEdge.y)))*(1.-smoothstep(.14,.59,Details.y));
float orange=1.-smoothstep(.04,.2,abs(g.y+.16*g.x)-.17);
knit=lerp(knit,lerp(float3(.013,.025,.034),float3(.91,.21,.03),orange),stamp);
return knit*weave*clamp(.68+2.81*l,.61,1.18);
"""
roughness="""
float id=floor(Part.x+.5);
float r=Surf.g;
if(id==0.)return clamp(r,.44,.82);
if(id==1.)return .34+.4*r;
if(id==2.)return .22+.28*r;
if(id==3.)return .39+.34*r-.21*smoothstep(.34,.63,C.g/max(.008,C.r))*smoothstep(.064,.225,C.r);
return .53+.32*r;
"""
# Both variants use the exact same shirt, boots, trousers, hardhat and tape.
# The crew has a physical station patch in place of the operator's woven SF 01.
operator_fabric="const float OnShift=0.; const float LeadHelmet=0.;\n"+fabric
shift_fabric="const float OnShift=1.; const float Workwear=0.;\n"+fabric
head="""
float id=floor(Part.x+.5);
float role=floor(Part.y+.5);
if(id>6.5)return C.rgb*.69;
return C.rgb*(role==3.?1.72:(role==1.?1.05:(role==5.?1.38:(role==7.?1.27:1.46))));
"""

def make(root,folder,shift=False,only=None):
    art=Path(root)/'SourceArt/Press/Crew/Operator'
    fetch=runpy.run_path(str(root/'Tools/press_fbx.py'))['import_model']
    library=u.AssetToolsHelpers.get_asset_tools()
    assets=u.EditorAssetLibrary
    mel=u.MaterialEditingLibrary
    tex={}
    sources=[('Color','jpg','DEFAULT'),('Normal','jpg','NORMALMAP'),('ORM','jpg','MASKS'),('Hair','png','DEFAULT')]
    if only==("ShiftFabric",):sources=sources[:3]
    elif shift:sources+=[('Alt'+key,ext,mode) for key,ext,mode in sources[:3]]
    for key,ext,mode in sources:
        prefix='Shift' if key.startswith('Alt') else 'Operator'
        t=fetch(art/f'T_{prefix}{key}.{ext}',folder)
        for k,v in [('compression_settings',getattr(u.TextureCompressionSettings,'TC_'+mode)),
                    ('srgb',mode=='DEFAULT'),('flip_green_channel',mode=='NORMALMAP')]:
            if t.get_editor_property(k)!=v:t.set_editor_property(k,v)
        assets.save_loaded_asset(t)
        tex[key]=t
    def create(kind):
        name='M_'+kind
        path=folder+'/'+name
        if assets.does_asset_exist(path):
            m=assets.load_asset(path)
            # An input graph edit should not recompile all clothing shaders.
            saved=root/'Content'/(path.removeprefix('/Game/')+'.uasset')
            if saved.exists() and saved.stat().st_mtime>=Path(__file__).stat().st_mtime:
                return m
            mel.delete_all_material_expressions(m)
        else:m=library.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        m.set_editor_property('two_sided',True)
        m.set_editor_property('used_with_skeletal_mesh',True)
        def expr(cls,x,y,**kw):
            e=mel.create_material_expression(m,cls,x,y)
            for k,v in kw.items():e.set_editor_property(k,v)
            return e
        def sample(k,position,mode='COLOR'):
            return expr(u.MaterialExpressionTextureSample,-1024,position,texture=tex[k],
                        sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+mode))
        def pin(e,dest,out=''):
            assert mel.connect_material_property(e,out,getattr(u.MaterialProperty,'MP_'+dest)),dest
        def shader(dest,y,n,code,**kw):
            args=[]
            for k in kw:
                a=u.CustomInput()
                a.set_editor_property('input_name',k)
                args.append(a)
            e=expr(u.MaterialExpressionCustom,-392,y,description='Worker '+dest,inputs=args,code=code,
                   output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)))
            for k,val in kw.items():assert mel.connect_material_expressions(val,'',e,k),k
            pin(e,dest)
        def coord(i):
            return expr(u.MaterialExpressionTextureCoordinate,-1440,-560+208*i,coordinate_index=i)
        if kind=='OperatorHair':
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
            m.set_editor_property('opacity_mask_clip_value',.32)
            hair=sample('Hair',-250)
            shader('BASE_COLOR',-210,3,'return C.rgb*.86;',C=hair)
            pin(hair,'OPACITY_MASK','A')
            pin(expr(u.MaterialExpressionConstant,-320,200,r=.66),'ROUGHNESS')
        else:
            part=coord(1)
            atlas='Alt' if kind=='ShiftHead' else ''
            c=sample(atlas+'Color',-300)
            surface=sample(atlas+'ORM',66,'MASKS')
            n=sample(atlas+'Normal',440,'NORMAL')
            if kind=='OperatorFabric':
                work=expr(u.MaterialExpressionScalarParameter,-976,-540,parameter_name='Workwear',default_value=0.)
                shader('BASE_COLOR',-470,3,operator_fabric,C=c,Part=part,Rest=coord(2),Details=coord(3),Workwear=work)
            else:
                if atlas:shader('BASE_COLOR',-470,3,head,C=c,Part=part)
                else:
                    lead=expr(u.MaterialExpressionScalarParameter,-976,-540,parameter_name='LeadHelmet',default_value=0.)
                    shader('BASE_COLOR',-470,3,shift_fabric,C=c,Part=part,Rest=coord(2),Details=coord(3),LeadHelmet=lead)
            shader('ROUGHNESS',-80,1,roughness,C=c,Surf=surface,Part=part)
            shader('NORMAL',280,3,'return normalize(float3(N.xy*(Part.x>5.5?.28:.89),max(.02,N.z)));',N=n,Part=part)
            shader('AMBIENT_OCCLUSION',480,1,'return .42+.58*Surf.r;',Surf=surface)
        mel.recompile_material(m)
        assert assets.save_loaded_asset(m,False),name
        return m
    kinds=('ShiftFabric','ShiftHead','OperatorHair') if shift else ('OperatorFabric','OperatorHair')
    return {kind:create(kind) for kind in kinds if only is None or kind in only}
