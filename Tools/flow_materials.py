"""UE-only master materials for factory fixtures and swept epoxy.
Runs under install_flow.py. Master graphs and all textures are cooked with the map.
"""
def install(env):
    import unreal as u
    root,art,base,folder,ss,fetch,asset=[env[k] for k in ['root','art','base','folder','ss','fetch','asset']]
    assets=u.EditorAssetLibrary
    lib=u.AssetToolsHelpers.get_asset_tools()
    mel=u.MaterialEditingLibrary
    tex={}
    steel=env.get('steel')
    dock=env.get('dock')
    variant='Dock'+dock if dock else 'UB'+steel['version'] if steel else ''
    for n in ['T_FlowInk','T_FlowGround','T_FlowTrails','T_ServiceWear']:
        disk=n+'C'
        if dock:
            if n not in ('T_FlowGround','T_FlowTrails'):continue
            src=('T_DockSlab' if n=='T_FlowGround' else 'T_DockTracks')+dock+'.png'
            t=fetch(art/src,folder)
        elif steel and n in ('T_FlowGround','T_FlowInk'):
            src=steel['ground' if n=='T_FlowGround' else 'plate']+'.png'
            t=fetch(art.parent/'Stock'/src,base+'Stock')
        else:t=fetch(art/(disk+'.png'),folder)
        col=n=='T_FlowInk'
        for k,v in [('compression_settings',u.TextureCompressionSettings.TC_DEFAULT if col else u.TextureCompressionSettings.TC_MASKS),('srgb',col)]:
            if t.get_editor_property(k)!=v:t.set_editor_property(k,v)
        assets.save_loaded_asset(t)
        tex[n]=t
    for n in ['floor_diff','floor_nor','floor_rough','concrete_nor']:
        tex[n]=asset(base+'Detail/'+n)
        assert tex[n]
    tex['T_Fretting']=asset(base+'Patina/T_Fretting')
    def master(kind):
        name='M_Process_'+kind+variant
        m=asset(folder+'/'+name)
        recoat=root/'Saved/flow-rebuild.txt'
        if m and not (recoat.exists() and kind in recoat.read_text('utf8').split()):return m
        if m:mel.delete_all_material_expressions(m)
        else:m=lib.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
        def expr(cls,x,y,**kw):
            e=mel.create_material_expression(m,cls,x,y)
            for k,v in kw.items():e.set_editor_property(k,v)
            return e
        def pin(e,p):assert mel.connect_material_property(e,'',getattr(u.MaterialProperty,'MP_'+p)),p
        def connect(a,b,k):assert mel.connect_material_expressions(a,'',b,k),k
        def custom(x,y,n,code,**kw):
            args=[]
            for k in kw:
                entry=u.CustomInput()
                entry.set_editor_property('input_name',k)
                args.append(entry)
            e=expr(u.MaterialExpressionCustom,x,y,inputs=args,description=kind+' '+str(y),
                output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)),code=code)
            for k,value in kw.items():connect(value,e,k)
            return e
        def sample(n,uv,y):
            st='COLOR' if n in ('floor_diff','T_FlowInk') else 'NORMAL' if n.endswith('_nor') else 'MASKS'
            e=expr(u.MaterialExpressionTextureSample,-961,y,texture=tex[n],sampler_type=getattr(u.MaterialSamplerType,'SAMPLERTYPE_'+st))
            connect(uv,e,'Coordinates')
            return e
        def coord(i):return expr(u.MaterialExpressionTextureCoordinate,-1560,-515+172*i,coordinate_index=i)
        pos=expr(u.MaterialExpressionWorldPosition,-1944,164)
        if kind=='Coat':
            uv,a,b,d=coord(0),coord(1),coord(2),coord(3)
            pat=sample('T_Fretting',uv,126)
            detail=sample('concrete_nor',uv,517)
            pin(custom(-468,-333,3,"""
float3 enamel=max(float3(RG.xy,BQ.x),.003);
float oc=saturate(BQ.y);
float wet=saturate(MR.x);
float grime=saturate(.60*(1.-oc)+.34*max(0.,1.-P.z/50.)+max(0.,W.g-.42)*.46);
float chips=smoothstep(.78,.95,W.r*.78+W.b*.41+.26*grime);
float3 substrate=lerp(float3(.125,.105,.074),float3(.18,.20,.205),wet);
float3 c=lerp(enamel,substrate,min(.72,chips*.88));
float3 sky=lerp(float3(.89,.836,.74),float3(1.065,1.04,1.0),saturate(P.z/208.));
return c*sky*(.19+.81*pow(oc,.88))*(.93+.18*W.r)*(1.-grime*.289);
""",RG=a,BQ=b,MR=d,W=pat,P=pos),'BASE_COLOR')
            pin(custom(-455,83,1,'return saturate(MR.x*(.91+.119*BQ.y));',MR=d,BQ=b),'METALLIC')
            pin(custom(-455,373,1,'return clamp(MR.y+.135*(W.g-.51)+.16*(1.-BQ.y)+.082*W.r,.163,.893);',MR=d,W=pat,BQ=b),'ROUGHNESS')
            pin(custom(-455,684,3,'return normalize(float3(N.xy*(.081+.087*(1.-MR.x)),max(.15,N.z)));',MR=d,N=detail),'NORMAL')
            pin(custom(-455,970,1,'return .28+.72*BQ.y;',BQ=b),'AMBIENT_OCCLUSION')
        elif kind=='Iron':
            uv,rg,bq,mr,chart=coord(0),coord(1),coord(2),coord(3),coord(4)
            # Authored density is in m on UV0. UV4 is unique across 22 models.
            offset=custom(-1214,-343,2,'return UV*1.136+float2(.128,.041);',UV=uv)
            sc=sample('T_ServiceWear',chart,-696)
            pat=sample('T_Fretting',offset,-287)
            normal=sample('concrete_nor',offset,334)
            masks=custom(-637,-636,3,"""
float take=step(.00027,Chart.x);
float3 fallback=float3(BQ.y,.026,.12*(1.-BQ.y));
float3 contact=lerp(fallback,AO.rgb,take);
contact.x=lerp(contact.x,BQ.y,.097*take);
return saturate(contact);
""",AO=sc,Chart=chart,BQ=bq)
            film=custom(-622,-252,3,"""
float low=saturate(1.-P.z/79.);
float coat=(1.-smoothstep(.31,.68,MR.x))*smoothstep(.013,.094,max(RG.x,RG.y));
float field=A.g*.312+A.b*.589+W.r*.93+W.b*.515+low*.087;
float wear=(.76+.15*low)*coat;
float edge=smoothstep(.849,.947,field)*wear;
float chip=smoothstep(.944,1.061,field)*wear;
float oil=saturate((W.g-.33)*1.3+A.b*.386)*(.34+low*.53+A.b*.22);
return float3(edge,chip,oil);
""",P=pos,A=masks,W=pat,RG=rg,MR=mr)
            pin(custom(-247,-478,3,"""
float3 enamel=max(float3(RG.xy,BQ.x),.003);
float3 rise=lerp(float3(.88,.812,.72),float3(1.024,1.018,1.0),saturate(P.z/226.));
float3 flake=lerp(float3(.108,.046,.021),float3(.035,.021,.013),saturate(.318+.68*W.r));
float scale=.847+.29*W.r+.078*(W.g-.38);
float3 paint=enamel*scale*(1.-V.b*float3(.489,.546,.622));
float3 body=lerp(paint,flake,V.r);
float3 bare=lerp(flake,float3(.184,.167,.132),saturate(.26+.73*A.g+W.b));
float ambient=lerp(.121,1.015,pow(max(.014,A.r),1.19));
return lerp(body,bare,V.g)*ambient*rise;
""",A=masks,RG=rg,BQ=bq,W=pat,P=pos,V=film),'BASE_COLOR')
            pin(custom(-260,-87,1,'return lerp(MR.x,.599,V.g);',MR=mr,V=film),'METALLIC')
            pin(custom(-260,170,1,'return clamp(MR.y+.213*(W.r-.47)+.098*(W.g-.41)+.165*V.r-.28*V.g-.213*V.b+.172*(1.-A.r),.164,.847);',A=masks,W=pat,V=film,MR=mr),'ROUGHNESS')
            pin(custom(-243,510,3,'return normalize(float3(N.xy*(.54-.32*MR.x+V.r*1.57),max(.15,N.z)));',MR=mr,N=normal,V=film),'NORMAL')
            pin(custom(-252,826,1,'return .214+.786*A.r;',A=masks),'AMBIENT_OCCLUSION')
        elif kind=='Glass':
            # Opaque diffusing glass with glazing grooves. No exterior texture, sky or scene.
            w=custom(-1486,-328,2,'return float2(P.y,-P.z)/167.;',P=pos)
            grain=sample('T_Fretting',w,-217)
            pin(custom(-341,53,3,"""
float v=saturate((P.z-116.)/149.);
float base=.201+.31*v+.136*F.r;
return float3(.57,.683,.732)*base;
""",P=pos,F=grain),'BASE_COLOR')
            pin(custom(-335,321,3,"""
float v=saturate((P.z-111.)/144.);
float localY=abs(frac(P.y/600.)-.5)*600.;
float trim=1.-.48*exp(-abs(localY-98.)/7.1)-.16*exp(-abs(P.z-219.)/9.);
float grooves=1.-.16*pow(abs(sin(P.y*1.131)),11.);
float scatter=saturate(.39+v*.66+F.g*.171);
float outputLight=(P.x<0.?5.68:4.71)*scatter*trim*grooves;
return float3(.698,.85,.987)*outputLight;
""",P=pos,F=grain),'EMISSIVE_COLOR')
            pin(expr(u.MaterialExpressionConstant,-354,565,r=.397),'ROUGHNESS')
        elif kind=='Ink':
            img=sample('T_FlowInk',coord(0),-224)
            b=coord(2)
            pin(custom(-455,-205,3,'return C.rgb*(.39+.61*BQ.y);',C=img,BQ=b),'BASE_COLOR')
            pin(expr(u.MaterialExpressionConstant,-450,150,r=.49),'ROUGHNESS')
        elif kind=='Slab':
            road=expr(u.MaterialExpressionScalarParameter,-764,-674,parameter_name='Stripe',default_value=0.)
            tile='return saturate((P.xy+float2(1200.,3500.))/float2(2400.,1500.));' if dock else 'return P.xy/float2(2400.,4000.)+.5;'
            local=custom(-1520,-190,2,tile,P=pos)
            fine=custom(-1411,87,2,'return float2(P.x*.891-P.y*.454,P.y*.891+P.x*.454)/342.;',P=pos)
            xy=custom(-1412,703,2,'return P.xy/124.;',P=pos)
            slab=sample('T_FlowGround',local,-508)
            trails=sample('T_FlowTrails',local,-156)
            f=sample('floor_diff',fine,188)
            n=sample('floor_nor',fine,529)
            r=sample('floor_rough',fine,872)
            pat=sample('T_Fretting',xy,1240)
            pin(custom(-443,-195,3,"""
float g=dot(F.rgb,float3(.27,.57,.16));
float wear=saturate(S.g);
float chips=smoothstep(.236,.398,g+(wear-.312)*.272+T.b*.347);
float3 epoxy=float3(.022,.082,.061)*(.68+.55*S.b);
float3 paint=lerp(epoxy,float3(.168,.157,.133),chips);
float scar=smoothstep(.694,.825,W.r*.734+W.b*.416+wear*.45+T.r*.56+g*.62);
float3 pigment=Line>1.5?float3(.475,.468,.397):float3(.549,.333,.036);
float3 c=lerp(paint,lerp(pigment,paint,scar),saturate(Line));
float scuff=(1.-.77*T.r)*(1.-.595*T.g);
float x=abs(P.x);
float panes=abs(frac((P.y+300.)/600.+.5)-.5)*600.;
float wash=exp(-pow(abs(x-1018.)/310.,2.))*exp(-max(0.,panes-74.)/97.);
float3 bounce=1.+float3(.65,.84,1.012)*wash;
return c*scuff*clamp(.75+g*1.91+.26*(S.b-.5),.64,1.39)*(1.-.397*wear)*pow(max(.056,S.r),1.22)*bounce;
""",P=pos,S=slab,F=f,W=pat,T=trails,Line=road),'BASE_COLOR')
            pin(custom(-436,304,1,"""
float rough=.322+(R.r-.68)*.409+(S.b-.5)*.322+(S.g-.31)*.278+(1.-S.r)*.26;
return clamp(rough+T.r*.21-T.g*.204+T.b*.22+saturate(Line)*.068,.17,.84);
""",S=slab,R=r,T=trails,Line=road),'ROUGHNESS')
            pin(custom(-440,630,3,'return normalize(float3(N.xy*(.33+T.b*.48),max(.14,N.z)));',N=n,T=trails),'NORMAL')
            pin(custom(-440,907,1,'return S.r;',S=slab),'AMBIENT_OCCLUSION')
        mel.recompile_material(m)
        assert assets.save_loaded_asset(m,False)
        return m
    masters={k:master(k) for k in (('Slab',) if dock else ('Ink','Slab') if steel else ('Ink','Coat','Slab','Iron','Glass'))}
    def finish(name,parent,**params):
        n='MI_Process_'+name+variant
        mi=asset(ss+'/'+n) or lib.create_asset(n,ss,u.MaterialInstanceConstant,u.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi,parent)
        for key,v in params.items():
            if isinstance(v,tuple):mel.set_material_instance_vector_parameter_value(mi,key,u.LinearColor(*v,1.))
            else:mel.set_material_instance_scalar_parameter_value(mi,key,float(v))
        mel.update_material_instance(mi)
        assets.save_loaded_asset(mi,False)
        return mi
    mats={s:finish(s,masters[s]) for s in masters}
    for i,c in enumerate(('Amber','White')):mats[c]=finish(c,masters['Slab'],Stripe=i+1)
    if steel or dock:return mats
    cast=asset(base+'Patina/M_SF_Cast01')
    assert cast
    import runpy
    enamel=runpy.run_path(str(root/'Tools/press_finish.py'))
    for k,(rgb,wear) in enamel['FINISH'].items():
        mats[k]=finish(k,cast,Tint=rgb,Metal=enamel['METAL'],Rough=enamel['ROUGH'],Wear=wear)
    return mats

