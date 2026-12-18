"""Surface masters for the campus. Guide art uses the same UV convention as the interior workshop."""
import unreal as u
def install(env):
    root,source,asset,folder,fetch,db,note=[env[k] for k in ('root','source','asset','folder','fetch','db','note')]
    assets=u.EditorAssetLibrary
    mel=u.MaterialEditingLibrary
    lib=u.AssetToolsHelpers.get_asset_tools()
    tex={}
    for key,name in db['assets'].items():
        note('texture',key,name)
        t=fetch(source/(name+'.png'),folder)
        ismask=key in ('Grain','Ground')
        for k,v in [('compression_settings',u.TextureCompressionSettings.TC_MASKS if ismask else u.TextureCompressionSettings.TC_DEFAULT),('srgb',not ismask)]:
            if t.get_editor_property(k)!=v:t.set_editor_property(k,v)
        if key in ('Sky','Plan','Guide','Leaf','Ground'):
            t.set_editor_property('never_stream',True)
        assets.save_loaded_asset(t)
        tex[key]=t
    tex['Concrete']=asset('/Game/SafeFactory/Press/Detail/concrete_nor')
    tex['Patina']=asset('/Game/SafeFactory/Press/Patina/T_Fretting')
    assert all(tex.values())
    def master(kind):
        name='M_'+kind+db['revision']
        note('material',name)
        m=asset(folder+'/'+name)
        refresh=(root/'Saved/campus-recoat.txt')
        if m and not (refresh.exists() and (kind in refresh.read_text('utf8').split() or 'all' in refresh.read_text('utf8').split())):return m
        if m:mel.delete_all_material_expressions(m)
        else:m=lib.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        assert m
        def expr(T,x,y,**props):
            e=mel.create_material_expression(m,T,x,y)
            for k,v in props.items():e.set_editor_property(k,v)
            return e
        def connect(src,to,pin,output=''):assert mel.connect_material_expressions(src,output,to,pin),(name,pin)
        def wire(a,p,out=''):assert mel.connect_material_property(a,out,getattr(u.MaterialProperty,'MP_'+p)),(name,p)
        def custom(n,y,code,x=-433,**kw):
            args=[]
            for k in kw:
                arg=u.CustomInput();arg.set_editor_property('input_name',k);args.append(arg)
            e=expr(u.MaterialExpressionCustom,x,y,inputs=args,description=kind+' '+str(y),
                   output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)),code=code)
            for k,v in kw.items():connect(v,e,k)
            return e
        def sample(key,uv,y):
            ty='COLOR'
            if key in ('Grain','Ground','Patina'):ty='MASKS'
            if key=='Concrete':ty='NORMAL'
            e=expr(u.MaterialExpressionTextureSample,-1023,y,texture=tex[key],sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+ty))
            connect(uv,e,'Coordinates')
            return e
        def const(v,h):return expr(u.MaterialExpressionConstant,-422,h,r=float(v))
        def coord(i):return expr(u.MaterialExpressionTextureCoordinate,-1840,-432+214*i,coordinate_index=i)
        def pos():return expr(u.MaterialExpressionWorldPosition,-2098,186)
        def view():return expr(u.MaterialExpressionCameraVectorWS,-1982,-332)
        if kind in ('YardPaint','YardGlass','YardPrint','YardLamp'):
            m.set_editor_property('used_with_skeletal_mesh',True)
        if kind in ('YardSky','YardRange','YardLamp','YardPane'):
            m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        if kind in ('YardLeaf','YardSky','YardRange','YardNet','YardPrint','YardPlan','YardPane'):
            m.set_editor_property('two_sided',True)
        if kind in ('YardLeaf','YardNet'):
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
            m.set_editor_property('opacity_mask_clip_value',.293 if kind=='YardLeaf' else .49)
        if kind=='YardPaint':
            uv,rg,bq,mr=map(coord,range(4))
            grain=sample('Grain',uv,-754)
            dirt=sample('Patina',custom(2,-230,'return UV*float2(.35,.19);',-1477,UV=uv),-327)
            wire(custom(3,-639,"""
float3 color=max(.001,float3(RG,BQ.x));
float dull=smoothstep(.35,.85,MR.y);
float fade=clamp(1.+(.16+.14*dull)*(Gr.g-.51)+.092*(Gr.b-.51),.68,1.28);
float soil=saturate(.083*(P.r+.74*P.g-.42)+.065*dull*(P.r+P.b));
float broad=smoothstep(.23,.75,RG.y)*step(.06,MR.x);
float rib=sin(UV.x*74.8)*saturate(1.-fwidth(UV.x)*47.);
color*=fade*(1.+.026*broad*rib);
color=lerp(color,color*float3(.7,.61,.55),soil);
return color*(.17+.83*BQ.y);
""",RG=rg,BQ=bq,MR=mr,Gr=grain,P=dirt,UV=uv),'BASE_COLOR')
            wire(custom(1,-250,'return clamp(MR.y+.115*(Gr.g-.48)+.129*(1.-BQ.y),.145,.94);',MR=mr,Gr=grain,BQ=bq),'ROUGHNESS')
            wire(custom(1,31,'return saturate(MR.x);',MR=mr),'METALLIC')
            wire(custom(1,213,'return .31+.69*BQ.y;',BQ=bq),'AMBIENT_OCCLUSION')
            wire(custom(3,407,"""
float2 n=(Gr.rg-.5)*(.057+.096*smoothstep(.5,.75,MR.y));
n.x+=.054*cos(UV.x*74.8)*saturate(1.-fwidth(UV.x)*47.)*step(.063,MR.x);
return normalize(float3(n,1.));
""",UV=uv,MR=mr,Gr=grain),'NORMAL')
        elif kind=='YardGlass':
            uv,rg,bq,mr=map(coord,range(4))
            rf=expr(u.MaterialExpressionReflectionVectorWS,-1977,524)
            e=custom(2,581,"""float3 d=normalize(RefDir);
return float2(.5+atan2(d.y,d.x)*.15915494,clamp(1.-(asin(clamp(d.z,-1.,1.))+.174533)/1.74533,.003,.996));""",-1480,RefDir=rf)
            envSky=sample('Sky',e,630)
            wire(custom(3,-172,"""
float3 glass=float3(RG,BQ.x);
float zen=smoothstep(-.22,.52,RefDir.z);
float blinds=.96+.04*sin(UV.x*112.)*saturate(1.-58.*fwidth(UV.x));
return glass*(.72+.58*zen)*blinds*(.6+.4*BQ.y);
""",RG=rg,BQ=bq,RefDir=rf,UV=uv),'BASE_COLOR')
            wire(custom(3,89,"""
float amount=lerp(.026,.177,smoothstep(-.125,.31,RefDir.z));
float3 tint=lerp(float3(.32,.48,.54),float3(.66,.83,1.),saturate(RG.y*6.));
return SKY*tint*amount;
""",RG=rg,SKY=envSky,RefDir=rf),'EMISSIVE_COLOR')
            wire(custom(1,297,'return .68*MR.y;',MR=mr),'ROUGHNESS')
            wire(const(.37,481),'METALLIC')
        elif kind=='YardPaving':
            rg,bq,mr=coord(1),coord(2),coord(3)
            p=pos()
            lut=custom(2,392,'return saturate((P.xy+float2(10240.,9216.))/20480.);',-1463,P=p)
            occ=sample('Ground',lut,588)
            fine=sample('Grain',custom(2,-461,'return P.xy*.00313;',-1463,P=p),-830)
            dust=sample('Grain',custom(2,-174,'return (P.x*.00216+P.y*.00071)*float2(.38,-.15)+P.yx*float2(.00063,.00077);',-1463,P=p),-475)
            normal=sample('Concrete',custom(2,114,'return P.xy*.0023;',-1463,P=p),-60)
            wire(custom(3,-489,"""
float type=MR.x;
float road=1.-step(.145,type);
float concrete=step(.14,type)*(1.-step(.32,type));
float tile=step(.32,type)*(1.-step(.49,type));
float grass=step(.5,type)*(1.-step(.72,type));
float lane=step(.72,type);
float2 cell=lerp(float2(392.,381.),float2(52.,26.),tile);
float2 pt=P.xy/cell;
pt.x+=tile*.5*floor(fmod(abs(floor(pt.y)),2.));
float2 dd=min(frac(pt),1.-frac(pt))*cell;
float seam=1.-smoothstep(.22,1.6+dot(fwidth(P.xy),.14),min(dd.x,dd.y));
float farSmooth=saturate(1.-.046*length(fwidth(P.xy)));
float grain=1.+(.77+.46*road)*(S.r-.5)+.36*(S.g-.50)+.41*(Dust.b-.5)+.38*(Dust.g-.5);
float3 rgb=float3(RG,BQ.x);
rgb*=lerp(1.,.73+.59*Dust.b,grass);
rgb*=lerp(1.,.86+.31*frac(sin(dot(floor(pt),float2(37.,217.)))*431.06),tile*.69);
rgb*=1.-farSmooth*(.31*tile+.248*concrete)*seam;
rgb*=1.-Mask.b*(.24*road+.21*concrete);
rgb*=1.-.365*(1.-Mask.g);
rgb*=clamp(grain,.52,1.71);
return rgb*(.40+.60*Mask.r);
""",RG=rg,BQ=bq,MR=mr,S=fine,Dust=dust,Mask=occ,P=p),'BASE_COLOR')
            wire(custom(1,32,'return clamp(MR.y+.32*(S.r-.5)+.18*(G.b-.5)-.19*Mask.b,.36,.96);',MR=mr,S=fine,G=dust,Mask=occ),'ROUGHNESS')
            wire(custom(3,335,'return normalize(float3(C.xy*.69+(S.rg-.5)*.26,1.));',C=normal,S=fine),'NORMAL')
            wire(custom(1,631,'return .29+.71*Mask.r;',Mask=occ),'AMBIENT_OCCLUSION')
            wire(const(.32,897),'SPECULAR')
        elif kind in ('YardPrint','YardPlan'):
            plan=kind=='YardPlan'
            label=sample('Plan' if plan else 'Guide',coord(0),-215)
            wire(custom(3,-186,'return ink*.93;',ink=label),'BASE_COLOR')
            wire(custom(3,93,'return ink*.133;' if plan else 'return ink*.085;',ink=label),'EMISSIVE_COLOR')
            wire(const(.63 if plan else .54,257),'ROUGHNESS')
            wire(const(.16,456),'SPECULAR')
        elif kind=='YardLamp':
            wire(custom(3,24,'return float3(RG.xy,BQ.x)*2.76;',RG=coord(1),BQ=coord(2)),'EMISSIVE_COLOR')
        elif kind=='YardLeaf':
            leaf=sample('Leaf',coord(0),-289)
            wire(leaf,'OPACITY_MASK','A')
            wire(custom(3,-187,'return Leaf*(.62+.83*MR.x);',Leaf=leaf,MR=coord(3)),'BASE_COLOR')
            wire(custom(3,125,'return Leaf*.175;',Leaf=leaf),'EMISSIVE_COLOR')
            wire(const(.83,323),'ROUGHNESS')
            wire(const(.188,487),'SPECULAR')
        elif kind=='YardNet':
            uv=coord(0)
            wire(custom(1,-218,"""
float2 tile=UV*float2(18.,14.);
float2 dist=abs(frac(tile)-.5);
float2 fw=max(fwidth(tile)*.51,.001);
float2 mesh=1.-smoothstep(.04-fw,.04+fw,dist);
return max(mesh.x,mesh.y)*saturate(1.46-max(fw.x,fw.y));
""",UV=uv),'OPACITY_MASK')
            wire(custom(3,47,'return float3(.035,.062,.067);'),'BASE_COLOR')
            wire(const(.46,209),'ROUGHNESS')
            wire(const(.39,388),'METALLIC')
        elif kind=='YardPane':
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
            v=view()
            nd=expr(u.MaterialExpressionPixelNormalWS,-1492,235)
            wire(custom(3,-94,"""
float edge=pow(1.-saturate(abs(dot(V,N))),3.);
return float3(.056,.156,.197)+edge*float3(.19,.27,.31);
""",V=v,N=nd),'EMISSIVE_COLOR')
            wire(custom(1,198,'return .26+.39*pow(1.-saturate(abs(dot(V,N))),3.);',V=v,N=nd),'OPACITY')
        elif kind=='YardSky':
            v=view()
            uv=custom(2,-244,"""
float3 d=-normalize(V);
return float2(.5+atan2(d.y,d.x)*.15915494,clamp(1.-(asin(clamp(d.z,-1.,1.))+.174533)/1.74533,.004,.995));
""",-1474,V=v)
            sky=sample('Sky',uv,-217)
            if hasattr(m,'is_sky'):m.set_editor_property('is_sky',True)
            wire(custom(3,21,"""
float dir=dot(-normalize(V),normalize(float3(.54,.406,.7379)));
float sun=smoothstep(.99982,.99997,dir);
return float3(3.75,4.21,4.91)*Sky+sun*float3(9.,8.26,7.2);
""",Sky=sky,V=v),'EMISSIVE_COLOR')
        elif kind=='YardRange':
            wire(custom(3,-21,"""
float mist=saturate(.72-.000124*P.z);
return lerp(float3(RG,BQ.x),float3(.426,.562,.631),.19*mist);
""",RG=coord(1),BQ=coord(2),P=pos()),'EMISSIVE_COLOR')
        else:raise KeyError(kind)
        mel.layout_material_expressions(m)
        mel.recompile_material(m)
        assert assets.save_loaded_asset(m,False),name
        return m
    return {k:master(k) for k in ('YardPaint','YardGlass','YardLamp','YardPaving','YardPrint','YardPlan','YardSky','YardRange','YardLeaf','YardNet','YardPane')}
