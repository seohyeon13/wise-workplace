"""Single-pass surfaces shared across the shift. UV attributes remain in object space while skinning."""
import unreal as u
def make(env):
    source,folder,assets,fetch,db,asset=[env[k] for k in ('source','folder','assets','fetch','db','asset')]
    mel=u.MaterialEditingLibrary
    lib=u.AssetToolsHelpers.get_asset_tools()
    t=fetch(source/(db['atlas']+'.png'),folder)
    assert t
    ver=db['version']
    def master(kind):
        name='M_'+kind+ver
        m=asset(folder+'/'+name)
        if m and kind not in env.get('refresh',()) and not (env['root']/'Saved'/'rebuild-shift-surface.txt').exists():return m
        if not m:m=lib.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        else:mel.delete_all_material_expressions(m)
        def expr(cls,x,y,**kw):
            e=mel.create_material_expression(m,cls,x,y)
            for k,v in kw.items():e.set_editor_property(k,v)
            return e
        def pin(e,p):assert mel.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+p)),p
        def connect(a,b,k):assert mel.connect_material_expressions(a,'',b,k),k
        def custom(y,n,code,**kw):
            args=[]
            for k in kw:
                entry=u.CustomInput();entry.set_editor_property('input_name',k)
                args.append(entry)
            e=expr(u.MaterialExpressionCustom,-433,y,inputs=args,description=kind+' '+str(y),
                output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)),code=code)
            for k,value in kw.items():connect(value,e,k)
            return e
        def const(value,y):return expr(u.MaterialExpressionConstant,-363,y,r=float(value))
        def coord(i):return expr(u.MaterialExpressionTextureCoordinate,-1487,-352+182*i,coordinate_index=i)
        m.set_editor_property('used_with_skeletal_mesh',True)
        uv=coord(0)
        if kind=='SFCloth':
            rg,bq,mr=coord(1),coord(2),coord(3)
            grain=asset('/Game/SafeFactory/Press/Patina/T_Fretting')
            sm=expr(u.MaterialExpressionTextureSample,-901,-384,texture=grain,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_MASKS)
            connect(uv,sm,'Coordinates')
            pin(custom(-371,3,"""
float3 rgb=max(float3(RG.xy,BQ.x),.002);
float occ=pow(saturate(BQ.y),1.124);
float matte=smoothstep(.55,.74,MR.y);
float u=dot(UV,float2(1.,.63))*490.;
float thread=sin(u*6.283185)*saturate(1.1-2.0*fwidth(u));
float shade=1.+(.088+.159*matte)*(S.x-.47)+.023*matte*thread;
return rgb*(.124+.876*occ)*shade;
""",RG=rg,BQ=bq,MR=mr,S=sm,UV=uv),'BASE_COLOR')
            pin(custom(-19,1,'return saturate(MR.x);',MR=mr),'METALLIC')
            pin(custom(221,1,'return clamp(MR.y+.121*(P.g-.48)+.072*(1.-BQ.y),.117,.938);',MR=mr,P=sm,BQ=bq),'ROUGHNESS')
            pin(custom(498,1,'return .38+.62*BQ.y;',BQ=bq),'AMBIENT_OCCLUSION')
            pin(custom(764,3,"""
float2 stepUV=UV*528.;
float2 fine=sin(stepUV*6.283185)*saturate(1.-1.51*fwidth(stepUV));
return normalize(float3(.041*smoothstep(.58,.77,MR.y)*fine+.073*(S.rg-.49),1.));
""",UV=uv,MR=mr,S=sm),'NORMAL')
        elif kind=='DockGlow':
            m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            pin(custom(44,3,'return 2.17*float3(RG.xy,BQ.x);',RG=coord(1),BQ=coord(2)),'EMISSIVE_COLOR')
        elif kind=='SFRead':
            m.set_editor_property('two_sided',True)
            asset_t=fetch(source/(db['display']+'.png'),folder)
            assert asset_t
            params={}
            for i,key in enumerate(['Clock','Mode']):
                params[key]=expr(u.MaterialExpressionScalarParameter,-1432,288+137*i,parameter_name=key,default_value=0.)
            params['Map']=coord(1)
            lookup=custom(-204,2,"""
float part=floor(Map.x*.5+.001);
float2 xy=float2(Map.x-2.*part,1.-Map.y);
float idx=min(part,1.);
float span=4.+4.*idx;
float count=floor((max(0.,Clock)+span-lerp(2.201,3.51,idx))/span);
float2 q=xy*float2(1024.,640.);
float2 uv=clamp(q,float2(8.,8.),float2(1015.,631.))+float2(idx*1024.,640.*clamp(floor(Mode+.5),0.,2.));
float2 t=(q-float2(52.,204.))/float2(164.,222.);
if(part<1.5 && all(t>=0.) && t.x<2. && t.y<1.){
    float digit=(t.x<1.)?floor(count/10.):fmod(count,10.);
    uv=float2(digit*112.+4.+frac(t.x)*103.,1923.+t.y*121.);
}
return uv/2048.;
""",**params)
            sm=expr(u.MaterialExpressionTextureSample,-512,-83,texture=asset_t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
            connect(lookup,sm,'Coordinates')
            shade=custom(88,3,"""
float part=floor(Map.x*.5+.001);
float2 xy=float2(Map.x-2.*part,1.-Map.y);
float2 q=xy*float2(1024.,640.);
float gate=saturate(floor(Mode+.5));
float3 tone=lerp(float3(.076,.922,.48),float3(.983,.498,.064),gate);
if(part<1.5) {
    float t=frac(Clock/(4.+4.*part));
    float w=(q.x-178.)/804.;
    float barArea=(w>=0. && w<=1. && q.y>=477. && q.y<=514.)?1.:0.;
    float phase=part<.5?(t<.405?0.:(t<.616?1.:(t<.821?2.:3.))):(t<.261?0.:(t<.512?1.:(t<.729?2.:3.)));
    float tab=floor((q.x-24.)/237.);
    float pulse=(tab==phase && q.y>609. && q.y<619. && q.x>24. && q.x<973.)?1.:0.;
    float3 face=lerp(Screen.rgb,tone*.793,barArea*step(w,t));
    return lerp(face,tone,pulse)*.79;
}
float level=(part>4.5 || part<2.5)?1.-gate:(part<3.5?gate:0.);
float3 glass=(part>4.5 || part<2.5)?float3(.018,.887,.281):(part<3.5?float3(1.,.426,.032):float3(.793,.018,.006));
float ridges=1.-.183*pow(.5+.5*cos(90.*xy.y),3.);
float fres=1.-.272*pow(abs(2.*xy.y-1.),4.);
float flash=(Mode>.5 && Mode<1.5)?(.64+.36*sin(Clock*8.3)):1.;
return glass*(.062+level*flash*1.37)*ridges*fres;
""",Screen=sm,**params)
            pin(custom(-266,3,'return Shade*.23;',Shade=shade),'BASE_COLOR')
            pin(shade,'EMISSIVE_COLOR')
            pin(const(.219,462),'ROUGHNESS')
        elif kind=='SFTrace':
            m.set_editor_property('two_sided',True)
            if db['atlas']=='T_WorkwearU03':
                # The U03 rig has a second, sewn-in back panel underneath its
                # scene badge. Mask only the atlas cells used by shift_body.patches.
                # Sleeves, tablets and equipment have their own cells or atlases.
                m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
                pin(custom(-370,1,"""
float2 cell=floor(UV*float2(4.,10.));
float tile=cell.y*4.+cell.x;
return ((tile>=8. && tile<=15.) || tile==37.) ? 0. : 1.;
""",UV=uv),'OPACITY_MASK')
            sm=expr(u.MaterialExpressionTextureSample,-904,-130,texture=t,sampler_type=u.MaterialSamplerType.SAMPLERTYPE_COLOR)
            page=expr(u.MaterialExpressionScalarParameter,-1440,20,parameter_name='Checklist',default_value=0.)
            address=custom(-112,2,"""
float2 cell=floor(UV*float2(4.,10.));
float which=floor(Checklist+.5);
float2 target=UV;
if(cell.x==1. && cell.y==4. && which>.5){
   target+=(which<1.5)?float2(.25,.4):((which<2.5)?float2(.5,.4):float2(.25,0.));
}
return target;
""",UV=uv,Checklist=page)
            connect(address,sm,'Coordinates')
            pin(sm,'BASE_COLOR')
            if kind=='SFTrace' and db['atlas'].startswith('T_Dock'):
                pin(const(.12,204),'SPECULAR')
                pin(const(.776,299),'ROUGHNESS')
            else:pin(const(.542,299),'ROUGHNESS')
        else:
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
            m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
            if kind=='SFShadow':
                m.set_editor_property('two_sided',True)
                pin(custom(-12,1,"""
float2 d=(UV-.5)*2.;
float v=saturate(1.-dot(d,d));
return v*v*(.22+.35*v*v);
""",UV=uv),'OPACITY')
                pin(custom(282,3,'return float3(.0012,.0021,.0023)+UV.x*0.;',UV=uv),'EMISSIVE_COLOR')
            else:
                m.set_editor_property('two_sided',True)
                ray=expr(u.MaterialExpressionFresnel,-983,-42,exponent=3.85,base_reflect_fraction=.037)
                pin(custom(-1,1,'return .137+.39*Edge;',Edge=ray),'OPACITY')
                pin(custom(234,3,'return lerp(float3(.041,.095,.106),float3(.359,.487,.58),Edge);',Edge=ray),'EMISSIVE_COLOR')
        mel.layout_material_expressions(m)
        mel.recompile_material(m)
        assets.save_loaded_asset(m,False)
        return m
    kinds=['SFCloth','SFTrace','SFShadow','SFLens']
    if 'display' in db:kinds.append('SFRead')
    return {k:master(k) for k in env.get('kinds',kinds)}

