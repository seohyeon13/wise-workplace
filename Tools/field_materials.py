"""Author the field materials in the Unreal content tree (editor only)."""
from pathlib import Path
import unreal as u
import traceback
root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
log=root/'Saved/Field-Materials.txt'
log.write_text('begin\n','utf8')
def note(*v):
    with log.open('a',encoding='utf8') as h:print(*v,file=h)
assets=u.EditorAssetLibrary
mel=u.MaterialEditingLibrary
mgr=u.AssetToolsHelpers.get_asset_tools()
folder='/Game/SafeFactory/Field'
campus='/Game/SafeFactory/Press/Campus'
if not assets.does_directory_exist(folder):assets.make_directory(folder)
samples=folder+'/Surfaces'
def imports(thermal=False,ocean=False,coast=False):
    if not assets.does_directory_exist(samples):assets.make_directory(samples)
    path=root/'SourceArt/Field/Surfaces'
    entries=sorted(path.glob('*.hdr'))+sorted(path.glob('*.jpg'))
    atlas=path/'T_FieldThermal.png'
    waves=path/'T_FieldWaves.png'
    shore=root/'SourceArt/Field/Terrain/Headlands/textures'
    coast_set=[shore/(s+'_diff_2k.jpg') for s in
            ('coast_sand_rocks_02','seaside_rock','rock_face_01','coastal_cliff_01','coast_rocks_02')]
    coast_set.append(shore/'seaside_rock_nor_dx_2k.jpg')
    if coast:entries=coast_set
    elif thermal:entries=[atlas]
    elif ocean:entries=[path/'haejin_depth_1k.jpg',path/'river_small_rocks_diff_2k.jpg',path/'river_small_rocks_nor_dx_2k.jpg',waves]
    else:
        entries.extend(p for p in (atlas,waves) if p.is_file())
        entries.extend(coast_set)
    tasks=[]
    for p in entries:
        if not coast and not thermal and not ocean and assets.does_asset_exist(samples+'/'+p.stem):continue
        imp=u.AssetImportTask()
        for k,v in dict(filename=str(p),destination_path=samples,destination_name=p.stem,
                automated=True,save=True,replace_existing=thermal or ocean or coast).items():imp.set_editor_property(k,v)
        tasks.append(imp)
    if tasks:mgr.import_asset_tasks(tasks)
    for p in entries:
        item=assets.load_asset(samples+'/'+p.stem)
        assert item,p
        if p.suffix in ('.jpg','.png'):
            normal='_nor_dx_' in p.stem
            color='_diff_' in p.stem
            mode=u.TextureCompressionSettings.TC_NORMALMAP if normal else (u.TextureCompressionSettings.TC_DEFAULT if color else u.TextureCompressionSettings.TC_MASKS)
            for k,v in [('compression_settings',mode),('srgb',color),('flip_green_channel',False)]:
                if item.get_editor_property(k)!=v:item.set_editor_property(k,v)
            assets.save_loaded_asset(item)
        note(p.name,item.get_class().get_name(),item.get_editor_property('srgb'))
def street_textures():
    # A road-specific reimport avoids touching existing surface, sea and character assets.
    source=root/'SourceArt/Field/Boulevard'
    if not assets.does_directory_exist(samples):assets.make_directory(samples)
    for filename,compression,srgb in [
        ('T_Approach_diff_4k.png',u.TextureCompressionSettings.TC_BC7,True),
        ('worn_asphalt_diff_1k.jpg',u.TextureCompressionSettings.TC_DEFAULT,True),
        ('worn_asphalt_arm_1k.jpg',u.TextureCompressionSettings.TC_MASKS,False),
        ('worn_asphalt_nor_dx_1k.jpg',u.TextureCompressionSettings.TC_NORMALMAP,False)]:
        p=source/filename
        assert p.is_file(),p
        dst=samples+'/'+p.stem
        atlas=filename.startswith('T_Approach')
        baked=root/'Content'/(dst.removeprefix('/Game/')+'.uasset')
        if not assets.does_asset_exist(dst) or not baked.exists() or baked.stat().st_mtime_ns<p.stat().st_mtime_ns:
            task=u.AssetImportTask()
            for k,v in dict(filename=str(p),destination_path=samples,destination_name=p.stem,
                            automated=True,save=False,replace_existing=True).items():task.set_editor_property(k,v)
            mgr.import_asset_tasks([task])
        tex=assets.load_asset(dst)
        assert tex,dst
        tex.set_editor_property('compression_settings',compression)
        tex.set_editor_property('srgb',srgb)
        tex.set_editor_property('flip_green_channel',False)
        if atlas:
            # Include all mip levels and keep the close markings independent
            # of the texture streaming bias used on shared-memory GPUs.
            tex.set_editor_property('never_stream',True)
            tex.set_editor_property('mip_gen_settings',u.TextureMipGenSettings.TMGS_SIMPLE_AVERAGE)
            tex.set_editor_property('address_x',u.TextureAddress.TA_CLAMP)
            tex.set_editor_property('address_y',u.TextureAddress.TA_CLAMP)
        assert assets.save_loaded_asset(tex,False),dst
        note('street texture',dst,tex.get_editor_property('srgb'))

def master(name):
    path=folder+'/'+name
    old=assets.load_asset(path) if assets.does_asset_exist(path) else None
    m=old or mgr.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    assert m,name
    if old:mel.delete_all_material_expressions(m)
    def expr(t,x,y,**props):
        out=mel.create_material_expression(m,t,x,y)
        for k,v in props.items():out.set_editor_property(k,v)
        return out
    def plug(a,b,pin,out=''):assert mel.connect_material_expressions(a,out,b,pin),(name,pin)
    def wire(e,slot,p=''):assert mel.connect_material_property(e,p,getattr(u.MaterialProperty,'MP_'+slot))
    def shader(n,y,body,**args):
        params=[]
        for k in args:
            a=u.CustomInput();a.set_editor_property('input_name',k);params.append(a)
        e=expr(u.MaterialExpressionCustom,-530,y,inputs=params,description=name+' '+str(y),code=body,output_type=getattr(u.CustomMaterialOutputType,'CMOT_FLOAT'+str(n)))
        for k,v in args.items():plug(v,e,k)
        return e
    def c(v,y):return expr(u.MaterialExpressionConstant,-460,y,r=float(v))
    def uv(n,y):return expr(u.MaterialExpressionTextureCoordinate,-1820,y,coordinate_index=n)
    def sample(t,coord,y,param='',mask=False,normal=False):
        tex=assets.load_asset(t)
        assert tex,t
        kwargs={'texture':tex,'sampler_type':u.MaterialSamplerType.SAMPLERTYPE_NORMAL if normal else u.MaterialSamplerType.SAMPLERTYPE_MASKS if mask else u.MaterialSamplerType.SAMPLERTYPE_COLOR}
        if param:kwargs['parameter_name']=param
        e=expr(u.MaterialExpressionTextureSampleParameter2D if param else u.MaterialExpressionTextureSample,-1150,y,**kwargs)
        plug(coord,e,'Coordinates')
        return e
    def vector(k,y,x0,y0,z0):
        return expr(u.MaterialExpressionVectorParameter,-1790,y,parameter_name=k,default_value=u.LinearColor(x0,y0,z0,1.))
    def wp():return expr(u.MaterialExpressionWorldPosition,-2380,170)
    if name=='M_FieldInk':
        m.set_editor_property('two_sided',True)
        board=sample(campus+'/T_YardGuideY01',uv(0,-117),-274,'Boards')
        wire(shader(3,-214,"return q*.88;",q=board),'BASE_COLOR')
        wire(shader(3,-22,"return q*.14;",q=board),'EMISSIVE_COLOR')
        wire(c(.58,224),'ROUGHNESS')
        wire(c(.173,351),'SPECULAR')
    elif name=='M_FieldStreet':
        # One surface for the whole approach. Derivatives choose the correct
        # footprint for baked lane paint. The separate fine aggregate is in
        # world centimetres, so a sidewalk and a road need no extra draws.
        layout=sample(samples+'/T_Approach_diff_4k',uv(0,-976),-1001)
        rg=uv(1,-803)
        ba=uv(2,-668)
        mat=uv(3,-522)
        detail=shader(2,-326,'return PW.xy/248.;',PW=wp())
        coat=sample(samples+'/worn_asphalt_diff_1k',detail,-302)
        orm=sample(samples+'/worn_asphalt_arm_1k',detail,-81,mask=True)
        bump=sample(samples+'/worn_asphalt_nor_dx_1k',detail,116,normal=True)
        wire(shader(3,-762,r"""
float3 tint=float3(RG,BA.x);
float grit=saturate(M.x);
float chip=dot(C,float3(.30,.58,.12));
float micro=clamp(.68+chip*7.7,.60,1.77);
float ao=lerp(.84,1.03,ARM.x);
return max(0.,MapColor*tint*BA.y*lerp(1.,micro*ao,grit));
""",MapColor=layout,RG=rg,BA=ba,M=mat,C=coat,ARM=orm),'BASE_COLOR')
        wire(shader(3,-279,r"""
float w=.27*saturate(M.x);
return normalize(float3(Fine.xy*w,1.0));
""",Fine=bump,M=mat),'NORMAL')
        wire(shader(1,30,'return clamp(M.y+saturate(M.x)*.32*(Packed.g-.73),.20,.98);',Packed=orm,M=mat),'ROUGHNESS')
        wire(shader(1,222,'return saturate(-M.x);',M=mat),'METALLIC')
        wire(shader(1,416,'return lerp(.33,.24,saturate(M.x));',M=mat),'SPECULAR')
    elif name=='M_FieldInlay':
        m.set_editor_property('two_sided',True)
        st=uv(0,-219)
        board=sample(campus+'/T_YardGuideY01',st,-276,'Boards')
        mr=uv(3,174)
        wire(shader(3,-111,'return .91*Ink;',Ink=board),'BASE_COLOR')
        wire(shader(3,147,'return .094*Ink;',Ink=board),'EMISSIVE_COLOR')
        wire(shader(1,234,'return max(.19,MR.y);',MR=mr),'ROUGHNESS')
        wire(shader(1,305,'return saturate(MR.x);',MR=mr),'METALLIC')
        wire(c(.343,471),'SPECULAR')
    elif name=='M_FieldLens':
        # A thin curved cover sits in front of, and never intersects,
        # the moving pointer. Rounded Fresnel and softbox reflections.
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        eye=expr(u.MaterialExpressionCameraVectorWS,-1813,27)
        # VertexNormalWS is vertex-only in some feature levels. Use a
        # geometric normal derived from neighbouring screen positions instead.
        light=shader(4,-106,r"""
float2 p=UV*2.-1.;
float r=dot(p,p);
float3 n=normalize(cross(ddy(Pos),ddx(Pos)));
n=n*sign(dot(n,Look));
float3 direction=reflect(-Look,n);
float h=direction.z+.12*p.y-.04*p.x;
float sky=smoothstep(-.026,.68,h);
float slot=1.-smoothstep(.026,.071,abs(h+.09*direction.x-.398));
float shine=1.-smoothstep(.008,.024,abs(h+.09*direction.x-.513));
float grazing=pow(1.-saturate(dot(n,Look)),3.2);
float3 tint=lerp(float3(.033,.044,.049),float3(.329,.476,.562),sky)+
  float3(.81,.89,.943)*(.74*slot+.85*shine);
float alpha=.036+.033*sky+.114*slot+.105*shine+.29*grazing+.073*smoothstep(.84,.99,r);
return float4(tint,alpha);
""",UV=uv(0,-316),Look=eye,Pos=wp())
        wire(shader(3,3,'return Coat.rgb;',Coat=light),'EMISSIVE_COLOR')
        wire(shader(1,312,'return Coat.w;',Coat=light),'OPACITY')
    elif name=='M_FieldEnamel':
        st=uv(0,-1236)
        rg=uv(1,-980)
        bq=uv(2,-712)
        mr=uv(3,-415)
        color=expr(u.MaterialExpressionVertexColor,-1990,121)
        packed=expr(u.MaterialExpressionAppendVector,-1750,121)
        plug(color,packed,'A')
        plug(color,packed,'B','A')
        # Edge fades are in cm, independent of tessellation or object size.
        # Rotating shafts and gripped objects keep their own surface coordinates.
        geom=shader(4,-1037,r"""
float2 code=round(VC.ba*255.);
float2 hi=floor(code/32.);
float2 span=exp2((code-hi*32.)*.408163-2.);
float2 bound=min(VC.rg,1.-VC.rg);
float2 dist=lerp(bound*span,1000.,step(.421,bound));
float foot=clamp(length(fwidth(UV))*70.,.025,3.);
float edge=(1.-smoothstep(.042,.614+.67*foot,min(dist.x,dist.y)))*saturate(1.21-foot*.39);
return float4(edge,hi.x,fmod(hi.y,4.),step(3.5,hi.y));
""",UV=st,VC=packed)
        base=shader(2,-792,r"""
float2 q=G.z==1. ? UV.yx*float2(-1.,-1.):UV;
return q*float2(.912,.795)+float2(.183,.251);
""",UV=st,G=geom)
        pat=sample('/Game/SafeFactory/Press/Patina/T_Fretting',base,-893,mask=True)
        grain=sample(campus+'/T_YardGrainY01',shader(2,-575,r"""
float metal=(G.y==2.)?1.:0.;
return lerp(P*float2(1.31,1.15),P*float2(.93,5.45),metal);
""",P=base,G=geom),-588,mask=True)
        timber=sample('/Game/SafeFactory/Press/Stores/T_Board_Diffuse',
             shader(2,-398,'return lerp(UV,UV.yx,G.w)*float2(.57,1.92)+float2(.414,.179);',UV=st,G=geom),-338)
        kraft=sample('/Game/SafeFactory/Press/Stores/T_Kraft_Color',
             shader(2,-103,'return UV*1.64+float2(.198,.371);',UV=st),-86)
        ply=sample(samples+'/plywood_diff_1k',shader(2,-233,"return lerp(UV.yx,UV,G.w)*.91;",UV=st,G=geom),-203)
        faceUV=shader(2,391,'return P*float2(.342,.266);',P=base)
        side=sample(samples+'/factory_wall_diff_1k',faceUV,231)
        seams=sample(samples+'/box_profile_metal_sheet_diff_1k',faceUV,426)
        # A measured metal surface. Keep the photographed detail on the iron,
        # with a quieter relief on powder-coated steel and brushed stainless.
        sampleUV=shader(2,612,'return P*float2(.873,.904)+float2(.332,.164);',P=base)
        plate=sample(samples+'/metal_plate_02_diff_1k',sampleUV,627)
        abr=sample(samples+'/metal_plate_02_arm_1k',sampleUV,843,mask=True)
        bumps=sample(samples+'/metal_plate_02_nor_dx_1k',sampleUV,1074,normal=True)
        film=shader(4,-318,r"""
float paint=G.y==1. ? 1.:0.;
float steel=G.y==2. ? 1. : 0.;
float mark=G.y==7. ? 1.:0.;
float dark=saturate(1.-BQ.y);
float pit=P.r+.107*(Gr.r-.5)+.149*dark;
float scratch=P.b;
float score=.962*pit+.43*G.x+.517*scratch+.153*(1.-A.b);
float chip=paint*smoothstep(.843,.949,score);
float expose=paint*smoothstep(.923,1.076,score);
float soil=saturate((P.g-.394)*1.35+.516*dark+.135*G.x);
float rinse=(.52*paint+.117*steel+.211*(G.y==6. ? 1.:0.))*soil;
float flakes=mark*smoothstep(.706,.872,pit+.34*G.x+.63*scratch);
return float4(chip,expose,rinse,flakes);
""",G=geom,BQ=bq,Gr=grain,P=pat,A=abr)
        rib=shader(2,106,r"""
float active=(G.y==6. && G.z<1.5)?1.:0.;
float x=P.x*11.2;
float w=abs(frac(x)-.5);
float aa=clamp(fwidth(x)*.66,.007,.43);
float fade=active*saturate(1.22-aa*3.21);
float valley=1.-smoothstep(.044,.099+aa,w);
float slope=(1.-smoothstep(.014,.053+aa,abs(w-.068)))*sign(frac(x)-.5);
return float2(valley,slope)*fade;
""",G=geom,P=base)
        wire(shader(3,-762,r"""
float3 paint=max(.002,float3(RG.xy,BQ.x));
float metal=G.y==2. ? 1. : 0.;
float panel=G.y==6. ? 1.:0.;
float stone=G.y==5. ? 1.:0.;
float book=G.y==4. ? 1.:0.;
float wood=G.y==3. ? 1.:0.;
float rough=1.+(.204+.31*stone)*(P.r-.48)+(.137+.27*metal+.12*stone)*(Gr.g-.51)+.092*(Gr.b-.49);
float3 color=paint*max(.56,rough)*(1.-.243*R.x);
color*=1.-W.z*float3(.68,.743,.843);
float3 primer=lerp(float3(.116,.057,.027),float3(.046,.026,.017),saturate(P.r+.5*P.b));
color=lerp(color,primer,W.x*.91);
float3 iron=float3(.228,.198,.171)*(.412+.67*P.g+.377*P.b);
float grit=dot(Surface,float3(.27,.65,.08));
float3 oxide=clamp(Surface*float3(2.63,2.91,3.26),.026,.59);
iron=lerp(iron,oxide,.588);
color=lerp(color,iron,W.y);
float brushed=metal*saturate(1.83-3.1*MR.y);
float matte=.71*metal-.49*brushed+.105*panel+.19*(G.y==1. ? 1.:0.);
color*=1.+matte*clamp((grit-.074)*2.43-.63*(1.-A.r),-.53,.57);
color=lerp(color,oxide,min(.42,matte*(1.-A.b)*.44));
color=lerp(color,float3(.066,.12,.096)*rough,W.w*.689);
color*=1.+metal*(.191*G.x-.127*P.b+.181*(P.g-.42));
float grainTone=dot(Plies,float3(.25,.61,.14));
float sheet=dot(Siding,float3(.14,.73,.13));
float streaks=clamp((sheet-.161)*1.68+(Profile.r-.145)*1.92,-.347,.411);
color*=1.+panel*streaks;
float longFibre=dot(Board,float3(.26,.64,.1));
longFibre*=clamp(.53+3.28*grainTone,.43,1.63);
float pulp=dot(Paper,float3(.26,.64,.1));
float3 timber=paint*clamp(.486+2.283*longFibre,.38,1.81)*(.946+.11*Gr.r);
color=lerp(color,timber,wood);
float emboss=clamp(.74+pulp*.67+.119*(Gr.g-.48),.67,1.36);
color=lerp(color,paint*emboss*(1.+.168*G.x),book);
float visibility=lerp(.128,1.008,pow(saturate(BQ.y),1.14));
return color*visibility;
""",RG=rg,BQ=bq,G=geom,Gr=grain,P=pat,W=film,R=rib,Board=timber,Paper=kraft,Surface=plate,A=abr,MR=mr,Plies=ply,Siding=side,Profile=seams),'BASE_COLOR')
        gloss=shader(1,-297,r"""
float stock=G.y==2. ? 1. : 0.;
float rough=MR.y+.145*(Gr.g-.5)+(.122+.085*stock)*(P.r-.47)+.151*(1.-BQ.y);
rough+=.163*W.x-.242*W.y-.31*W.z-.122*P.b-.109*stock*G.x;
rough+=(.29*stock+.278*W.x+.072*(G.y==1. ? 1.:0.))*(A.g-.656);
return clamp(rough,.153,.921);
""",MR=mr,Gr=grain,G=geom,P=pat,BQ=bq,W=film,A=abr)
        wire(gloss,'ROUGHNESS')
        wire(shader(1,-48,'return lerp(saturate(MR.x),.637,W.y);',MR=mr,W=film),'METALLIC')
        wire(shader(1,181,'return .258+.742*BQ.y;',BQ=bq),'AMBIENT_OCCLUSION')
        wire(shader(3,358,r"""
float2 z=Gr.rg-.5;
float amp=.049+.154*smoothstep(.491,.779,MR.y);
z*=amp+W.x*.278;
float2 f=G.z==1. ? float2(0.,-1.):float2(1.,0.);
z+=.331*f*R.y;
float strength=(G.y==2. ? clamp(.36+1.18*MR.y,.39,1.06) : (G.y==1. ? .29:.076))+.67*W.x;
z+=Bump.xy*strength;
return normalize(float3(z,1.));
""",Gr=grain,G=geom,W=film,R=rib,MR=mr,Bump=bumps),'NORMAL')
        # On the low-memory D3D11 path, supplement direct light with a workshop
        # reflection captured in an HDR panorama. Mip selection is in surface
        # roughness space so it stays stable in close inspection shots.
        ref=expr(u.MaterialExpressionReflectionVectorWS,-1797,1465)
        level=shader(1,1340,'return clamp(7.15*R-1.048,.31,5.6);',R=gloss)
        cube=assets.load_asset(samples+'/machine_shop_01_1k')
        assert cube.get_class().get_name()=='TextureCube'
        env=expr(u.MaterialExpressionTextureSample,-1034,1500,texture=cube,
             sampler_type=u.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR,
             mip_value_mode=u.TextureMipValueMode.TMVM_MIP_LEVEL)
        plug(ref,env,'Coordinates')
        plug(level,env,'MipLevel')
        eye=expr(u.MaterialExpressionCameraVectorWS,-1823,1776)
        wire(shader(3,653,r"""
float3 baseColor=float3(RG.xy,BQ.x);
float steel=G.y==2. ? 1.:0.;
float paint=(G.y==1. || G.y==6.) ? 1.:0.;
float grazing=pow(1.-sqrt(saturate(.5+.5*dot(Dir,V))),4.);
float area=clamp(.27+1.1*MR.x,.25,.91)*steel+.188*paint;
float3 f0=lerp(.073,clamp(baseColor*1.22,.237,.763),MR.x);
float3 fresnel=lerp(f0,float3(.9,.95,1.),grazing);
float3 I=max(0.,E*.82-.052);
float3 lobe=I/(1.+.18*I);
return area*fresnel*lobe*pow(saturate(1.03-R),1.23)*(.078+.78*BQ.y*BQ.y);
""",G=geom,MR=mr,BQ=bq,RG=rg,R=gloss,E=env,Dir=ref,V=eye),'EMISSIVE_COLOR')
    elif name=='M_FieldSlab':
        p=wp()
        rg=uv(1,-347)
        bq=uv(2,-96)
        mr=uv(3,228)
        coord=shader(2,-1135,'return float2(P.x*.891-P.y*.454,P.y*.891+P.x*.454)/342.;',P=p)
        fine=sample('/Game/SafeFactory/Press/Detail/floor_diff',coord,-1305)
        nor=sample('/Game/SafeFactory/Press/Detail/floor_nor',coord,-938,normal=True)
        rough=sample('/Game/SafeFactory/Press/Detail/floor_rough',coord,-619,mask=True)
        pat=sample('/Game/SafeFactory/Press/Patina/T_Fretting',shader(2,-432,'return P.xy*.0061;',P=p),-348,mask=True)
        big=sample(campus+'/T_YardGrainY01',shader(2,19,'return float2(P.x-P.y*.24,P.y+P.x*.24)*.00054;',P=p),12,mask=True)
        occ=sample(campus+'/T_YardGrainY01',uv(0,484),394,'Contact',True)
        wearUV=shader(2,1007,r"""
float2 q=P.xy/757.;
return q+float2(.211,.385)+.083*sin(q.yx*1.75+q*1.409)+.127*sin(q*1.89-q.yx*.741)+.083*(Macro.gb-.5);
""",P=p,Macro=big)
        grit=sample(samples+'/concrete_floor_painted_diff_1k',wearUV,929)
        Garm=sample(samples+'/concrete_floor_painted_arm_1k',wearUV,1134,mask=True)
        Gn=sample(samples+'/concrete_floor_painted_nor_dx_1k',wearUV,1329,normal=True)
        mottling=sample(samples+'/garage_floor_diff_1k',shader(2,1461,'return P.xy/487.;',P=p),1537)
        state=shader(4,-303,r"""
float mat=MR.x;
float epoxy=(mat<.1 && RG.y>1.55*RG.x)?1.:0.;
float tar=(1.-epoxy)*(1.-step(.14,mat));
float planted=step(.51,mat)*(1.-step(.73,mat));
float poured=step(.18,mat)*(1.-step(.32,mat));
float plate=step(.14,mat)*(1.-step(.18,mat))+step(.74,mat);
float blocks=step(.32,mat)*(1.-step(.51,mat));
float2 grid=lerp(float2(419.,392.),float2(48.,24.),blocks);
grid=lerp(grid,float2(617.,185.),plate);
float2 pt=P.xy/grid;
pt.x+=.5*blocks*fmod(abs(floor(pt.y)),2.);
float2 seam=min(frac(pt),1.-frac(pt))*grid;
float fw=length(fwidth(P.xy));
float edge=1.-smoothstep(.05,1.4+fw*.1,min(seam.x,seam.y));
float joint=saturate(1.-fw*.067)*edge*(.33*poured+.23*blocks+.29*plate+.19*epoxy);
float t=.73+.54*frac(sin(dot(floor(pt),float2(37.,176.)))*431.06);
float w=lerp(1.,t,blocks*.59+plate*.23+poured*.17);
w*=1.-joint;
float floorMask=1.-smoothstep(2.5,7.5,abs(P.z));
float vis=lerp(1.,Occ.r,floorMask)*(.31+.69*BQ.y);
return float4(epoxy,w,vis,planted);
""",P=p,RG=rg,BQ=bq,MR=mr,Occ=occ)
        wire(shader(3,-729,r"""
float g=dot(F.rgb,float3(.27,.57,.16));
float3 albedo=float3(RG.xy,BQ.x);
float3 slab=albedo*clamp(.745+g*1.091+.315*(W.r-.48)+.412*(Dust.b-.49)+.264*(Dust.g-.5),.46,1.51);
float wear=saturate(.23+.48*(Dust.b-.43)+.28*(W.r-.45)+.18*(1.-S.z));
float chips=smoothstep(.294,.546,g+(wear-.312)*.234+W.b*.225);
float3 epoxy=float3(.029,.103,.079)*(.69+.569*Dust.b);
float3 paint=lerp(epoxy,float3(.179,.167,.149),chips);
paint*=clamp(.726+g*1.91+.239*(Dust.b-.5),.61,1.39)*(1.-.42*wear);
float pock=dot(Agg,float3(.21,.68,.11));
float mark=dot(Grit,float3(.22,.62,.16));
float pull=saturate((mark-.108)*4.623);
float fineDust=clamp((pock-.16)*1.13+(mark-.074)*1.32,-.162,.281);
float3 concrete=float3(.199,.202,.189)*clamp(.7+2.36*pock,.62,1.56);
float chip=saturate(.228*chips+.388*pull+.382*wear-.097);
paint=lerp(paint*float3(.95,1.12,1.09),concrete,chip);
paint*=1.+fineDust;
slab*=1.+fineDust*(.672+.57*wear)*(1.-S.w);
float3 result=lerp(slab,paint,S.x);
return result*(1.+S.w*(.97*Dust.b-.47))*S.y*pow(max(.095,S.z),1.123);
""",F=fine,W=pat,Dust=big,RG=rg,BQ=bq,S=state,Agg=mottling,Grit=grit),'BASE_COLOR')
        wire(shader(1,-49,r"""
float r=lerp(MR.y,.345,S.x)+.237*(R.r-.65)+.165*(Dust.b-.51)+.14*(1.-S.z);
r+=.32*(Arm.g-.578)+.257*(1.-Arm.r);
return clamp(r,.225,.901);
""",MR=mr,R=rough,Dust=big,S=state,Arm=Garm),'ROUGHNESS')
        wire(shader(3,168,'return normalize(float3(TexN.xy*lerp(.469,.328,S.x)+Worn.xy*.47,max(.191,TexN.z)));',TexN=nor,S=state,Worn=Gn),'NORMAL')
        wire(shader(1,368,'return .16+.84*S.z;',S=state),'AMBIENT_OCCLUSION')
        wire(c(.315,569),'SPECULAR')
    elif name=='M_FieldDeck':
        p=wp()
        small=sample(campus+'/T_YardGrainY01',shader(2,-470,'return P.xy*.0035;',P=p),-626,mask=True)
        big=sample(campus+'/T_YardGrainY01',shader(2,12,'return float2(P.x-P.y*.24,P.y+P.x*.24)*.00054;',P=p),63,mask=True)
        rg=uv(1,-359);bq=uv(2,-146);mr=uv(3,228)
        wire(shader(3,-403,r"""
float2 s=P.xy;
float3 albedo=float3(RG.xy,BQ.x);
float mat=MR.x;
float tar=1.-step(.14,mat), paved=step(.32,mat)*(1.-step(.51,mat));
float turf=step(.51,mat)*(1.-step(.73,mat));
float metal=step(.14,mat)*(1.-step(.18,mat));
float slab=step(.18,mat)*(1.-step(.32,mat));
float2 grid=lerp(float2(419.,392.),float2(48.,24.),paved);
grid=lerp(grid,float2(617.,185.),metal);
float2 pt=s/grid;
pt.x+=.5*paved*floor(fmod(abs(floor(pt.y)),2.));
float2 seam=min(frac(pt),1.-frac(pt))*grid;
float fw=length(fwidth(s));
float edge=1.-smoothstep(.05,1.4+fw*.1,min(seam.x,seam.y));
float wear=saturate(1.-fw*.067)*edge*(.26*slab+.23*paved+.29*metal);
float grain=1.+(.76+tar*.5)*(Small.r-.5)+.41*(Small.g-.5)+.62*(Dust.b-.5)+.36*(Dust.g-.5);
float t=.75+.5*frac(sin(dot(floor(pt),float2(37.,176.)))*431.06);
float w=lerp(1.,t,paved*.59+metal*.23+slab*.17);
w*=1.-wear;
w*=1.+turf*(.98*Dust.b-.47);
return albedo*w*clamp(grain,.46,1.7)*(.28+.72*BQ.y);
""",P=p,RG=rg,BQ=bq,MR=mr,Small=small,Dust=big),'BASE_COLOR')
        wire(shader(1,-108,'return clamp(MR.y+.18*(grain.b-.5),.24,.89);',MR=mr,grain=small),'ROUGHNESS')
        wire(shader(3,194,'return normalize(float3((grain.rg-.5)*.31,1.));',grain=small),'NORMAL')
        wire(shader(1,397,'return .4+.6*BQ.y;',BQ=bq),'AMBIENT_OCCLUSION')
        wire(c(.284,591),'SPECULAR')
    elif name=='M_FieldRelief':
        # Height, slope and cross-light are continuous across mesh strips.
        # Real ground samples supply the tiny, irregular change in colour
        # that a few thousand separate crown silhouettes cannot provide.
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('two_sided',True)
        p=wp()
        attr=uv(1,-1055)
        rock=uv(2,-836)
        kind=uv(3,405)
        distance=expr(u.MaterialExpressionPixelDepth,-1712,838)
        V=expr(u.MaterialExpressionCameraVectorWS,-1813,975)
        uv0=shader(2,-514,'return P.xy/15721.+float2(.17,.584);',P=p)
        grd=sample(samples+'/aerial_grass_rock_diff_1k',uv0,-643)
        ao=sample(samples+'/aerial_grass_rock_arm_1k',uv0,-408,mask=True)
        knoll=sample(samples+'/aerial_grass_rock_nor_dx_1k',uv0,-204,normal=True)
        leaves=sample(samples+'/forest_floor_diff_1k',shader(2,115,r"""
float2 q=float2(P.x-.73*P.y,P.y+.73*P.x);
return (q+float2(.23,.45)*P.z)/6831.;
""",P=p),137)
        wind=sample(campus+'/T_YardGrainY01',shader(2,310,'return .000116*P.xy;',P=p),319,mask=True)
        # The scan islands carry original UVs. Blend real stratification
        # into the adjacent terrain with two projections and a normal map.
        seam=shader(2,488,'return (P.xy+float2(.37,-.319)*P.z)*.00179;',P=p)
        face=shader(2,599,'return (float2(P.y*.91+P.x*.411,-P.z)+float2(.0,.307)*P.x)*.00219;',P=p)
        sand=sample(samples+'/coast_sand_rocks_02_diff_2k',seam,513)
        slope=sample(samples+'/seaside_rock_diff_2k',face,716)
        slopeN=sample(samples+'/seaside_rock_nor_dx_2k',face,831,normal=True)
        scanA=sample(samples+'/rock_face_01_diff_2k',attr,958)
        scanB=sample(samples+'/coastal_cliff_01_diff_2k',attr,1094)
        scanC=sample(samples+'/coast_rocks_02_diff_2k',attr,1230)
        wire(shader(3,-114,r"""
float edge=step(.26,Kind.x);
float a=dot(Gr,float3(.29,.61,.1));
float b=dot(Detail,float3(.261,.63,.109));
float broad=clamp(.69+a*2.7,.56,1.65);
float bark=saturate(.173+R.x*.64+(a-.15)*.76-.406*G.r);
float shade=clamp(.283+.91*RG.x+.305*(A.r-.76)+NormalTex.g*.271,.157,1.53);
float wetLine=1.-smoothstep(-212.,63.,P.z);
float mixed=saturate(RG.y+G.g*.23+A.g*.13-.115+1.21*(a-.121));
float3 forest=lerp(float3(.019,.049,.037),float3(.109,.172,.058),mixed);
float3 lightRock=lerp(float3(.063,.079,.064),float3(.163,.154,.129),saturate(a*2.5));
float3 woods=lerp(forest,lightRock,saturate(bark+wetLine*(1.-edge)*.72));
woods*=1.-wetLine*.303;
woods*=broad*clamp(.792+.936*b,.67,1.52)*shade;
float var=clamp(.553+abs(G.g)*.487+abs(G.b)*.372,.48,1.44);
woods*=2.965*var*(1.+edge*(.013+RG.x*.194));
// True UVs for each of the three coastal scans. R.x stores the
// combined relief, occlusion and contact lighting for the source UVs.
float tidal=1.-smoothstep(-244.,-172.,P.z+24.*G.b+9.*ReliefN.g);
float surfline=1.-smoothstep(-91.,111.,P.z+43.*G.g+86.*(ReliefN.r+.14));
float shelf=saturate((R.x-.33)*1.49+.15*ReliefN.y+.192*G.g);
float2 bankLocal=P.xy-float2(420000.,0.);
float isBay=smoothstep(16522.,17427.,abs(bankLocal.x))*smoothstep(8086.,9502.,-bankLocal.y);
isBay*=1.-smoothstep(17310.,19660.,-bankLocal.y);
float shadeBank=clamp(.178+1.942*RG.x+.367*ReliefN.x+.25*ReliefN.y,.09,2.13);
float3 darkRock=lerp(Sand*float3(.93,1.293,1.251),Clast*float3(1.27,1.484,1.753),saturate(.303+.37*shelf+ReliefN.g));
float3 litBed=darkRock*shadeBank*lerp(1.,.481,tidal);
float3 shadedGrass=woods*lerp(.326,1.09,smoothstep(.09,.56,RG.x));
woods=lerp(woods,lerp(shadedGrass,litBed,saturate(.52*shelf+.631*surfline)),(1.-edge)*isBay);
float granite=step(.38,Kind.x);
float scanned=step(.575,Kind.x);
float3 grayStone=(Clast*.73+Sand*.41)*float3(1.04,1.33,1.46);
float3 chips=grayStone*clamp(.24+1.753*RG.x+.23*ReliefN.r+.31*ReliefN.g,.24,2.01);
float3 slab=lerp(ScanA*float3(1.12,1.36,1.69),ScanB*float3(2.03,2.612,3.43),step(.697,Kind.x));
slab=lerp(slab,ScanC*float3(1.03,1.413,1.697),step(.833,Kind.x));
float strata=clamp(.81+1.48*Clast.r+.151*ReliefN.g+.214*G.b,.53,1.57);
float3 stone=lerp(chips,slab*strata*clamp(R.x+.035,.153,1.97),scanned);
float lichen=smoothstep(.41,.689,G.g*.46+Gr.g*.56+Sand.g+ReliefN.b*.19);
stone*=lerp(float3(1.,1.,1.),float3(.673,.847,.547),lichen*smoothstep(-226.,-51.,P.z));
stone*=lerp(float3(1.,1.,1.),float3(.373,.458,.506),tidal);
stone+=float3(.009,.011,.014)*tidal;
woods=lerp(woods,stone,granite);
float high=exp(-max(P.z+467.,0.)/11380.);
float d=Depth/max(.54,dot(float3(.0,.0,1.),V)*.06+.905);
float mist=1.-exp(-max(0.,d-10530.)*(.00000405+.00000199*high));
float3 haze=lerp(float3(.356,.596,.75),float3(1.045,1.313,1.492),saturate(d*.0000067));
return max(.005,lerp(woods,haze,saturate(mist*.96)));
""",P=p,V=V,RG=attr,R=rock,Kind=kind,Depth=distance,Gr=grd,A=ao,NormalTex=knoll,Detail=leaves,G=wind,
           Sand=sand,Clast=slope,ReliefN=slopeN,ScanA=scanA,ScanB=scanB,ScanC=scanC),'EMISSIVE_COLOR')
    elif name=='M_FieldShell':
        # UV follows the developed length of the sheer strake and height,
        # including the curved run into the transom. The hull is stationary.
        st=uv(0,-376)
        ao=uv(2,355)
        p=wp()
        t=expr(u.MaterialExpressionTime,-2119,509)
        skin=sample(samples+'/horizon_diff_4k',st,-668)
        yard=shader(2,-452,r"""
float side=step(.5,UV.y);
float len=lerp(UV.x,1.-UV.x,side)*184.71282-.31;
return float2(len,-P.z*.01);
""",UV=st,P=p)
        joints=shader(2,-232,'return UV*float2(.348,.457);',UV=yard)
        plate=sample(samples+'/metal_plate_02_diff_1k',joints,52)
        bump=sample(samples+'/metal_plate_02_nor_dx_1k',joints,351,normal=True)
        pit=sample('/Game/SafeFactory/Press/Patina/T_Fretting',
            shader(2,-78,'return UV*float2(.819,.913);',UV=yard),-332,mask=True)
        streak=sample(campus+'/T_YardGrainY01',shader(2,168,'return UV*float2(.26,.038);',UV=yard),189,mask=True)
        joint=shader(3,391,r"""
float2 q=float2(UV.x-4.18*floor((.83-UV.y)/1.93),UV.y-.83);
float2 g=abs(frac(q/float2(10.53,1.93)+.5)-.5)*float2(10.53,1.93);
float2 der=fwidth(q);
float2 active=saturate(.92-der*6.4);
float2 lines=(1.-smoothstep(.002,.017+der*.47,g))*active;
float weld=max(lines.x,lines.y);
float2 wave=sin(UV*float2(7.48,13.8)+.32*(S.rb-.5))*.01043;
float2 slope=sign(frac(q/float2(10.53,1.93)+.5)-.5);
return float3(wave+lines*slope*.11,weld);
""",UV=yard,S=streak)
        wire(shader(3,-660,r"""
float3 base=Paint;
float age=1.+.248*(P.r-.443)+.118*(S.g-.39)+.17*(S.r-.57);
float trace=clamp(.57*(Surface.r-.092)+.12*J.z,-.22,.39);
float3 outp=base*(age+trace);
float score=.81*P.r+.59*P.b+.38*J.z+.25*(S.g-.4);
float pits=smoothstep(.873,1.13,score);
outp=lerp(outp,float3(.137,.053,.017)*(.427+P.r),.84*pits);
float wet=1.-smoothstep(-248.,-108.,Loc.z+12.*S.b);
float glow=.5+.27*sin(Yard.x*4.3-Yard.y*1.85+T*.8+2.47*S.g)+.21*sin(Yard.x*1.613+Yard.y*3.37-T*.972+S.b);
outp=outp*lerp(1.,.858,wet)+float3(.04,.069,.077)*glow*glow*wet;
return outp*clamp(.439+BQ.y*.651,.52,1.046);
""",Paint=skin,P=pit,S=streak,J=joint,Surface=plate,Loc=p,Yard=yard,T=t,BQ=ao),'BASE_COLOR')
        wire(shader(3,-11,'return normalize(float3(J.xy+N.xy*.287,1.));',J=joint,N=bump),'NORMAL')
        wire(shader(1,156,'return clamp(.381+.135*S.r+.128*Pit.r-.235*saturate((-95.-Pos.z)/143.),.16,.84);',Pos=p,S=streak,Pit=pit),'ROUGHNESS')
        wire(c(.149,411),'METALLIC')
        wire(c(.437,636),'SPECULAR')
    elif name=='M_FieldWater':
        # Keep one transform shared by the tug, its wake, the horizon and
        # all of the strips bordering the dry dock. P is in world cm.
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        p=wp()
        t=expr(u.MaterialExpressionTime,-2062,414)
        v=expr(u.MaterialExpressionCameraVectorWS,-2230,-360)
        voyage=vector('Voyage',-1733,-22311.,-19550.,0.)
        depth=expr(u.MaterialExpressionPixelDepth,-2411,731)
        # The same phase and amplitude define both the position and
        # derivative. Clear the hull and the pier by less than 7 cm.
        path=r"""
float2 loc=P.xy-float2(420000.,0.);
float2 r=loc-Voyage.xy;
float behind=-dot(r,float2(.99967,.02568));
float crossTrack=dot(r,float2(-.02568,.99967));
float aft=max(behind,0.);
float side=abs(crossTrack)-(.355*aft+411.);
float wakeMask=(1.-smoothstep(1840.,7730.,behind))*smoothstep(-1090.,129.,behind)*Voyage.z;
float wakeSurf=wakeMask*(1.-smoothstep(71.,361.+.055*aft,abs(side)));
float3 kx=float3(.00384,.00352,-.01033);
float3 ky=float3(.00286,-.00658,.00504);
float3 ampl=float3(2.64,1.622,1.014);
float3 phase=loc.x*kx+loc.y*ky-T*float3(2.173,2.701,3.36);
float disperse=1.-smoothstep(23150.,37080.,max(abs(loc.x),abs(loc.y)));
"""
        wire(shader(3,-1711,path+r"""
float heave=dot(ampl,sin(phase))+1.671*wakeSurf*cos(.031*side);
return float3(0.,0.,heave*disperse);
""",P=p,T=t,Voyage=voyage),'WORLD_POSITION_OFFSET')
        a=sample(samples+'/T_FieldWaves',shader(2,-1251,r"""
float2 q=P.xy-float2(420000.,0.);
return q/2212.+float2(-.042,-.027)*T;
""",P=p,T=t),-1181,mask=True)
        b=sample(samples+'/T_FieldWaves',shader(2,-879,r"""
float2 d=P.xy-float2(420000.,0.);
float2 q=float2(.766*d.x-.6428*d.y,.6428*d.x+.766*d.y);
return q/1033.+float2(.048,.017)*T+.0097*(A.rg-.5);
""",P=p,T=t,A=a),-815,mask=True)
        cwave=sample(samples+'/T_FieldWaves',shader(2,-543,r"""
float2 q=float2(.128*P.x+.992*P.y,.992*P.x-.128*P.y);
return q/412.+float2(-.091,-.047)*T+.025*(B.rg-.5);
""",P=p,T=t,B=b),-593,mask=True)
        nz=shader(3,13,path+r"""
float3 dp=cos(phase)*ampl;
float2 n=-float2(dot(dp,kx),dot(dp,ky));
float2 wave=B.rg-.5;
float2 shortRipples=float2(.766*wave.x+.6428*wave.y,.766*wave.y-.6428*wave.x);
float2 fine=C.rg-.5;
float broad=.833+.103*sin(.00079*loc.y+.00136*loc.x-T*.581)+.088*sin(.00332*loc.y-.00204*loc.x-T*.662);
float2 w=(.243*(A.rg-.5)+.183*shortRipples+.126*float2(.128*fine.x+.992*fine.y,.992*fine.x-.128*fine.y));
float2 chop=float2(.026,.029)*sin(float2(.042*loc.x+.016*loc.y+.35*A.g,.052*loc.y-.024*loc.x+.53*B.g)-T*float2(6.6,7.31));
float f=1.-smoothstep(6100.,16900.,Depth);
float2 crossChop=float2(.011,.013)*sin(float2(-.107*loc.x+.061*loc.y+1.179*A.r,.091*loc.y+.046*loc.x+.676*B.g)-T*float2(7.23,8.652));
float nearFace=1.-smoothstep(1500.,3800.,Depth);
n+=broad*(w+chop*f+crossChop*nearFace);
n+=float2(.355,sign(crossTrack))*.054*wakeSurf*sin(.031*side);
n+=(C.gr-.5)*.18*wakeSurf;
return normalize(float3(n,1.));
""",P=p,T=t,Voyage=voyage,A=a,B=b,C=cwave,Depth=depth)
        sky=sample(campus+'/T_YardSkyY01',shader(2,698,r"""
float3 d=reflect(-V,N);
return float2(.5+atan2(d.y,d.x)*.15915494,clamp(1.-(asin(clamp(abs(d.z),0.,1.))+.174533)/1.74533,.004,.994));
""",V=v,N=nz),706)
        def coast(amount,y):
            projected=shader(2,y-68,"""
float2 rel=P.xy-float2(420000.,0.);
float3 ray=reflect(-V,N);
float2 d=rel+"""+str(amount)+"""*ray.xy;
return clamp(d/232000.+.5,.002,.998);
""",P=p,V=v,N=nz)
            return sample(samples+'/haejin_depth_1k',projected,y,mask=True)
        bank=coast(0.,-1081)
        inlet=coast(1260.,-1013)
        spit=coast(3470.,-961)
        head=coast(7440.,-907)
        near=coast(13040.,-841)
        far=coast(32700.,-766)
        ridge=coast(57000.,-639)
        seaFloor=shader(2,1259,r"""
// Refraction shifts the apparent bottom less close to the waterline.
float2 loc=P.xy-float2(420000.,0.);
float3 d=refract(-V,N,.752);
float z=62.+261.*DepthMap.r;
float2 p=loc+d.xy*(z/max(.271,abs(d.z)));
return (p+21.*(A.gb-.5)+6.*(B.gb-.5))/628.;
""",P=p,V=v,N=nz,A=a,B=b,DepthMap=bank)
        bed=sample(samples+'/river_small_rocks_diff_2k',seaFloor,1415)
        bottom=sample(samples+'/river_small_rocks_nor_dx_2k',seaFloor,1581,normal=True)
        wire(shader(3,-10,path+r"""
float3 R=reflect(-V,N);
float facing=saturate(dot(N,V));
float grazing=pow(1.-facing,4.57);
float fres=.048+.922*grazing;
float edge=1.-smoothstep(109700.,116000.,max(abs(loc.x),abs(loc.y)));
float ledge=smoothstep(15590.,18860.,abs(loc.x))*(1.-smoothstep(-10051.,-8301.,loc.y));
float shoal=edge*(1.-DepthMap.r)*ledge;
float3 sunDir=normalize(float3(.54,.406,.7379));
float2 drift=(A.rg+B.gr-1.);
float pattern=.39+1.47*N.y+.91*N.x+.39*drift.x+.127*sin(dot(loc,float2(.0016,-.0023))+.54*T);
float3 deep=lerp(float3(.008,.043,.047),float3(.037,.14,.139),saturate(pattern));
float3 aqua=float3(.069,.277,.189)*(.771+.65*pattern);
float3 light=normalize(float3(.68,.31,.67));
float relief=saturate(dot(RockN,light));
float gleam=pow(saturate(.278+A.g*.29+B.g*.49+Chop.b*.25),7.);
float lattice=abs(sin(19.*A.r+9.*B.g+6.*Chop.r)-.183*cos(17.*A.g+3.*Chop.g));
float caustic=(1.-smoothstep(.01,.281,lattice))*(1.-smoothstep(1661.,3851.,Depth));
float3 gravel=Rock*float3(1.28,2.13,1.55)*(.454+1.14*relief)*(1.+.69*gleam+.547*caustic);
float depthRatio=DepthMap.r/max(.37,facing);
float litShelf=shoal*exp(-depthRatio*1.047)*smoothstep(.03,.414,facing);
float3 color=lerp(deep,aqua,shoal*.932);
color=lerp(color,gravel+.151*aqua,litShelf*.953);
float3 day=ENV*float3(1.154,1.417,1.459);
float refl=max(Hill1.b*12000.-13040.*R.z,max(Hill2.b*12000.-32700.*R.z,Hill3.b*12000.-57000.*R.z));
float shore=max(Inlet.b*12000.-1260.*R.z,max(Spit.b*12000.-3470.*R.z,Head.b*12000.-7440.*R.z));
float land=smoothstep(-216.,432.,refl)*smoothstep(-.126,.026,R.z);
float close=smoothstep(-128.,156.,shore+73.*drift.y);
float3 green=lerp(float3(.008,.028,.023),float3(.088,.166,.069),saturate(.5+.39*drift.y+1.83*N.x+1.74*N.y));
float wooded=smoothstep(16914.,18521.,abs(loc.x+R.x*2631.));
float glint=pow(saturate(.69+.27*drift.x+.226*N.y),4.);
green=lerp(green*.89,float3(.286,.379,.141),glint*.57);
float3 headland=lerp(float3(.042,.061,.073)*(.76+.387*A.b),green,wooded);
float3 glass=lerp(day,float3(.104,.174,.173)*(.749+.43*Chop.b),land*edge);
glass=lerp(glass,headland,close*edge);
glass=lerp(green*.48,glass,smoothstep(-.147,.061,R.z));
fres=lerp(fres,min(1.,fres+.187),close);
float3 water=lerp(color,glass,fres);
float align=saturate(dot(R,sunDir));
float hot=pow(align,1384.)*.954+pow(align,276.)*.094+pow(align,61.)*.0091;
float glow=hot*(1.21+3.43*Chop.b)*(.754+A.b*.65)*max(.141,fres)*(1.-close*.989);
water+=float3(18.3,16.61,12.8)*glow;
float white=Chop.b*.47+A.b*.319+B.b*.427+N.x*.449;
float froth=smoothstep(.638,.984,white);
float wavelet=.566+.387*sin(loc.x*.006+loc.y*.027-3.83*T+2.15*N.x);
float foam=saturate(edge*DepthMap.g*froth*wavelet);
water=lerp(water,float3(.491,.709,.613),foam*.66);
// Reflection of the fitted hull at the real mooring. Rounded ends let
// the horizon through instead of leaving a rectangular silhouette.
float2 origin=loc-float2(8187.,-10850.);
float2 keel=abs(origin);
float beam=1480.-1180.*pow(saturate((keel.x-4880.)/3600.),2.6);
float beside=keel.y-beam;
float dist=beside/max(.0001,-sign(origin.y)*R.y);
float xx=origin.x+R.x*dist;
float edgeHull=(1.-smoothstep(7340.,8500.,abs(xx)))*(1.-smoothstep(1350.,5800.,dist))*step(0.,dist);
float zray=dist*R.z;
float height=873.+96.*sin(xx*.00049)+(.51-B.r)*127.;
float mirror=edgeHull*(1.-smoothstep(height-50.,height+115.,zray));
float3 tint=lerp(float3(.215,.064,.041),float3(.023,.054,.073),smoothstep(197.,391.,zray+Chop.g*107.));
float over=1.-smoothstep(149.+.71*beam,1242.+.71*beam,keel.y);
float lee=(1.-smoothstep(7680.,8820.,keel.x))*over;
water=lerp(water,tint*(.47+.91*Chop.r),.81*mirror);
water*=1.-.417*lee;
float edgeBubble=(1.-smoothstep(0.,285.,abs(beside)))*(1.-smoothstep(7580.,8450.,keel.x));
water=lerp(water,float3(.636,.767,.71),.355*edgeBubble*froth);
// True track of the running tug with a blown-out bow, propeller
// turbulence, and divergent wavelets held in world space.
// Elliptic intersection in the tug's local basis. Keep reflections
// registered with all three hulls, including the travelling boat.
float3 centersX=float3(Voyage.x,10285.,-2397.);
float3 centersY=float3(Voyage.y,-14800.,-15595.);
float3 dxTug=loc.x-centersX;
float3 dyTug=loc.y-centersY;
float3 cs=float3(.99966,-.98769,.96126);
float3 sn=float3(.02618,.15643,.27564);
float3 scales=float3(1.16,.93,.87);
float3 tx=(dxTug*cs+dyTug*sn)/(1134.*scales);
float3 ty=(-dxTug*sn+dyTug*cs)/(556.*scales);
float3 vx=(R.x*cs+R.y*sn)/1134.;
float3 vy=(-R.x*sn+R.y*cs)/556.;
float3 ray2=max(.00000001,vx*vx+vy*vy);
float3 toTug=max(0.,-(tx*vx+ty*vy)/ray2);
float3 nearX=tx+toTug*vx;
float3 nearY=ty+toTug*vy;
float3 gap=nearX*nearX+nearY*nearY;
float3 along=max(0.,toTug-sqrt(max(0.,1.-gap)/ray2));
float3 zTug=along*max(.0,R.z);
float3 reflection=(1.-smoothstep(.88,1.15,gap))*(1.-smoothstep(265.,413.,zTug))*(1.-smoothstep(1800.,3950.,along));
float3 sizeTug=tx*tx+ty*ty;
float3 activeHull=float3(Voyage.z,1.,1.);
float darkLine=saturate(dot(activeHull,1.-smoothstep(.901,1.844,sizeTug)));
float redBand=saturate(dot(activeHull,reflection*(1.-smoothstep(44.,69.,zTug))));
float mirrorTug=saturate(dot(activeHull,reflection));
float3 reflectedKeel=lerp(float3(.022,.028,.041),float3(.24,.071,.043),redBand);
water=lerp(water,reflectedKeel*(.711+.576*Chop.b),mirrorTug*.812);
water*=1.-darkLine*.53;
float swell=side+(B.r-.5)*353.+77.*sin(.0064*behind-2.14*T)+121.*(Chop.b-.5);
float bow=(abs(crossTrack)-190.-(behind+1212.)*.45)+93.*drift.x;
float bowMask=(1.-smoothstep(18.,211.,abs(bow)))*smoothstep(-1363.,-1168.,behind)*(1.-smoothstep(-411.,227.,behind))*Voyage.z;
float trail=(1.-smoothstep(414.,754.+.172*aft,abs(crossTrack)+198.*drift.y))*smoothstep(721.,1450.,behind);
float prop=trail*exp(-.00037*max(0.,aft-1360.));
float outer=1.-smoothstep(25.,246.+.062*aft,abs(swell));
float Vwave=.53+.44*cos(1.69+.039*swell+.003*aft+3.4*A.g);
float streak=wakeMask*(outer*Vwave+prop*1.71)+bowMask;
float propLine=abs(abs(crossTrack)-246.)-3.5*drift.x;
float jets=(1.-smoothstep(21.,92.+.092*aft,propLine))*smoothstep(1016.,1410.,behind);
streak+=.48*jets*exp(-.00058*max(0.,aft-1190.))*Voyage.z;
float hullFoam=(1.-smoothstep(.04,.43,abs(sizeTug.x-1.)))*Voyage.z;
streak+=hullFoam*.743;
float shine=smoothstep(.449,.918,white+streak*.07+.13*drift.y);
float bubbles=saturate(streak*(.047+.772*shine));
water=lerp(water,float3(.846,1.063,1.045)*(.71+.52*B.b),bubbles);
float haze=smoothstep(21100.,172400.,Depth);
return lerp(max(.003,water),float3(.917,1.214,1.448),.881*haze);
""",P=p,T=t,Voyage=voyage,V=v,N=nz,ENV=sky,Depth=depth,DepthMap=bank,
          Inlet=inlet,Spit=spit,Head=head,Hill1=near,Hill2=far,Hill3=ridge,
          A=a,B=b,Chop=cwave,Rock=bed,RockN=bottom),'EMISSIVE_COLOR')
    elif name=='M_FieldRadar':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        st=uv(0,-418)
        base=vector('Origin',-183,0.,0.,4550.)
        frame=vector('Bounds',43,0.,0.,43200.)
        axis=vector('Facing',292,0.,-1.,212.)
        q=shader(2,-346,r"""
float2 pos=UV.xy*2.-1.;
float2 heading=normalize(Lens.xy+float2(0.,.0000001));
float2 right=float2(-heading.y,heading.x);
float2 cm=Base.xy+(pos.x*right-pos.y*heading)*Base.z;
return clamp((cm-Box.xy)/Box.z+.5,.001,.999);
""",UV=st,Base=base,Lens=axis,Box=frame)
        pic=sample(campus+'/T_SiteRadarY01',q,-655,'Radar')
        wire(shader(3,53,r"""
float2 a=UV*2.-1.;
float r=length(a);
float2 d=a*Lens.z*.5;
float3 rgb=Map;
float edge=smoothstep(.893,.936,r);
float hair=1.-smoothstep(.001,.014,abs(r-.944));
float middle=(1.-smoothstep(.005,.019,abs(r-.498))) * .23;
float fine=(1.-smoothstep(.14,1.5,min(abs(d.x),abs(d.y))))*.21;
rgb=lerp(rgb,float3(.21,.48,.54),middle+fine);
rgb=lerp(rgb,float3(.003,.013,.02),edge);
rgb=lerp(rgb,float3(.32,.47,.46),hair);
return rgb;
""",UV=st,Lens=axis,Map=pic),'EMISSIVE_COLOR')
        wire(shader(1,310,'return (1.-smoothstep(.983,.999,length(UV*2.-1.)))*.964;',UV=st),'OPACITY')
    elif name in ('M_FieldBark','M_FieldLeaves'):
        # One wind field for all levels and both materials. The bottom
        # of a trunk stays put, even when its instance is tilted or scaled.
        leaf=name=='M_FieldLeaves'
        mel.set_material_usage(m,u.MaterialUsage.MATUSAGE_INSTANCED_STATIC_MESHES)
        m.set_editor_property('two_sided',True)
        m.set_editor_property('dithered_lod_transition',True)
        if leaf:
            m.set_editor_property('blend_mode',u.BlendMode.BLEND_MASKED)
            m.set_editor_property('opacity_mask_clip_value',.286)
            m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE)
        st=uv(0,-701)
        w=uv(1,-391)
        shade=uv(2,-103)
        index=uv(3,253)
        clock=expr(u.MaterialExpressionTime,-2281,-578)
        p=wp()
        path=folder+'/Grove/T_'
        base=sample(path+('Branch_Sprays' if leaf else 'Bark_Sapwood'),st,-686)
        tint=sample(path+('Branch_Normal' if leaf else 'Bark_Normal'),st,-108,normal=True)
        wind=shader(3,727,r"""
float W=Weight.x;
float flutter=Weight.y;
float vz=dot(P.xy,float2(.00195,.0028));
float gust=sin(T*.893-vz)+.48*sin(1.723*T+.0059*P.y-.0011*P.x);
float crest=saturate(.46+gust*.33);
float stem=sin(T*1.98-P.x*.00631+P.z*.0032);
float2 flow=float2(.88,.39)*(1.7*gust+1.114*stem+1.3);
flow+=float2(-.39,.88)*sin(T*1.176+.0051*P.y)*.83;
float leaf=sin(6.811*T+5.84*J.y+.033*P.y)+.49*cos(T*12.13+J.y*3.321+P.x*.037);
return float3(flow*W+.42*float2(.97,.24)*flutter*leaf,flutter*leaf*(.244+.731*crest));
""",P=p,T=clock,J=shade,Weight=w)
        wire(wind,'WORLD_POSITION_OFFSET')
        if leaf:
            wire(base,'OPACITY_MASK','A')
            col=shader(3,-284,r"""
float k=Tint.y*7.;
float sun=saturate((S.x-.29)*1.11);
float3 tint=lerp(float3(.58,.84,.946),float3(1.09,1.03,.797),sun);
tint*=lerp(float3(.67,.769,.844),float3(1.28,1.144,.795),Tint.x);
if(k>2.6 && k<3.35)tint*=float3(.66,.82,.91);
if(k>3.61 && k<4.52)tint*=float3(.82,.924,.81);
if(k>4.61)tint*=float3(.991,1.08,.79);
float3 c=max(Data.rgb,float3(.007,.014,.003))*tint;
float dist=length(P-Camera)*.0001;
float3 fog=lerp(float3(.118,.191,.205),float3(.287,.371,.413),saturate(dist*.117));
return lerp(c*(.36+.79*sun),fog,.69*smoothstep(.823,7.41,dist));
""",Data=base,S=shade,Tint=index,P=p,Camera=expr(u.MaterialExpressionCameraPositionWS,-2366,397))
            side=expr(u.MaterialExpressionTwoSidedSign,-2031,381)
            wire(col,'BASE_COLOR')
            wire(shader(3,139,'return normalize(float3(N.xy*.47,N.z*.977))*Face;',N=tint,Face=side),'NORMAL')
            wire(shader(3,-478,'return min(Leaf*float3(1.13,1.07,.77),float3(.46,.61,.37));',Leaf=col),'SUBSURFACE_COLOR')
            wire(shader(1,352,'return saturate(.864-.238*J.x);',J=shade),'ROUGHNESS')
            wire(c(.157,194),'SPECULAR')
            wire(shader(3,565,'return Leaf*(.043+.139*J.x);',Leaf=col,J=shade),'EMISSIVE_COLOR')
        else:
            wire(shader(3,-202,r"""
float moss=(1.-smoothstep(.0,.059,W.x))*saturate(.644-3.2*(Grain.r-Grain.g));
float3 bark=lerp(Grain.rgb,Grain.rgb*float3(.72,1.067,.64),moss);
return bark*lerp(.66,1.24,saturate(J.x));
""",Grain=base,J=shade,W=w),'BASE_COLOR')
            wire(tint,'NORMAL')
            wire(c(.847,157),'ROUGHNESS')
            wire(c(.146,344),'SPECULAR')
            wire(shader(3,503,'return Bark.rgb*.059;',Bark=base),'EMISSIVE_COLOR')
    elif name=='M_FieldLiquid':
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('two_sided',False)
        m.set_editor_property('refraction_method',u.RefractionMode.RM_INDEX_OF_REFRACTION)
        tex=uv(0,-263)
        eye=expr(u.MaterialExpressionCameraVectorWS,-1750,54)
        normal=expr(u.MaterialExpressionPixelNormalWS,-1760,224)
        wet=shader(4,118,r"""
float3 n=normalize(N.xyz);
float3 l=normalize(Eye.xyz);
float3 r=reflect(-l,n);
float f=pow(saturate(1.-abs(dot(l,n))),3.65);
float3 base=lerp(float3(.017,.036,.044),float3(.496,.641,.721),smoothstep(-.18,.69,r.z));
float u=r.z+.193*r.x+.106*r.y;
float dd=clamp(fwidth(u)*.35,.004,.068);
float a=1.-smoothstep(.043-dd,.058+dd,abs(u-.604));
float b=1.-smoothstep(.009,.021+dd,abs(u-.467));
float c=smoothstep(.435,.553,r.z)*smoothstep(.87,.98,abs(r.y))*.7;
float sun=pow(saturate(dot(r,normalize(float3(-.45,.13,.94)))),138.);
float H=saturate(a*.844+b*.733+c+sun);
// A second, inverted rim reflects light from below the meniscus.
float meniscus=smoothstep(.64,.97,-r.z);
float border=1.-smoothstep(.083,.241+dd,abs(r.y-.519));
float key=saturate(H+.71*meniscus+.41*border);
float3 emit=base*(.52+.48*f)+float3(1.585,1.719,1.823)*key;
float puddle=1.-smoothstep(.28,.68,M.x);
float opacity=lerp(.286,.241,puddle)+.397*f+.569*key;
float packet=1.-smoothstep(76.,304.,Dist);
opacity+=.165*packet*(1.-puddle);
float clearDrop=smoothstep(.63,.82,M.x);
float stripe=1.-smoothstep(.08,.196+dd,abs(u-.224));
float edgeLine=smoothstep(.214,.98,f);
emit+=clearDrop*(float3(1.153,1.311,1.45)*(.498*stripe+.83*edgeLine));
opacity+=clearDrop*(.24*stripe+.081);
// Reflect the high-bay panels in the thin irregular floor film. Use
// projected world points so the reflection stays put while the lens moves.
float areaPuddle=1.-smoothstep(.285,.365,M.x);
float2 ripple=P.xy;
float swp=.37*sin(dot(ripple,float2(.353,.014)))+.405*sin(dot(ripple,float2(.217,.184)));
float wave2=.31*cos(dot(ripple,float2(-.18,.347)))+.353*cos(dot(ripple,float2(.063,.186)));
float2 q=P.xy+(360./max(abs(r.z),.13))*(r.xy+float2(swp,wave2)*.004);
float2 panels=abs(frac((q+float2(103.,163.))/float2(260.,168.))-.5);
float2 sharp=clamp(fwidth(panels),.006,.084);
float panel=(1.-smoothstep(.223-sharp.x,.244+sharp.x,panels.x))*(1.-smoothstep(.029-sharp.y,.036+sharp.y,panels.y));
float slim=(1.-smoothstep(.312,.34,panels.x))*(1.-smoothstep(.01,.035+sharp.y,abs(panels.y-.105)));
float gloss=pow(saturate(1.-abs(dot(l,n))),3.2);
float graze=saturate(12.2*(1.-n.z));
float skyLight=smoothstep(-.51,.91,.61*r.z+.44*r.y);
float3 film=lerp(float3(.016,.041,.036),float3(.097,.158,.178),skyLight)*(.74+.673*gloss);
float rim=min(1.,graze*.8+.085*edgeLine);
film+=float3(.677,.858,.964)*(.793*panel+.312*slim+.167*rim+.213*pow(H,1.84));
float damp=.41+.42*gloss+.197*panel+.14*rim;
emit=lerp(emit,film,areaPuddle);
opacity=lerp(opacity,damp,areaPuddle);
return float4(emit,saturate(opacity));
""",M=tex,N=normal,Eye=eye,P=wp(),Dist=expr(u.MaterialExpressionPixelDepth,-1832,-162))
        wire(shader(3,52,'return Wet.rgb;',Wet=wet),'EMISSIVE_COLOR')
        wire(shader(1,371,'return Wet.a;',Wet=wet),'OPACITY')
        wire(shader(1,597,'return 1.002+M.x*.027;',M=tex),'REFRACTION')
    elif name=='M_FieldPlume':
        # Linear packed radiance and coverage from the CC0 simulation atlas.
        # Stage.x is simulation age so hold, replay and scrubbing are exact.
        m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
        m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
        m.set_editor_property('two_sided',True)
        st=uv(0,-733)
        info=vector('Stage',-501,1.,0.,.343)
        def coord(k):
            return shader(2,-400+k*424,r"""
float t=max(0.,C.x);
float kind=C.y;
float jitter=frac(C.z*.754877666);
bool flame=(kind<.5||abs(kind-7.)<.5);
bool blast=abs(kind-9.)<.5;
bool flash=abs(kind-8.)<.5;
float2 size=flame?float2(128.,256.):blast?float2(256.,256.):float2(128.,128.);
float2 offset=flame?float2(0.,kind>.5?1024.:0.):blast?float2(2048.,1024.):flash?float2(3072.,0.):float2(2048.,0.);
float frame=flame?t*(20.5+jitter*6.)+frac(C.z*.1951)*64.:blast?t*23.:flash?t*53.:t*19.+jitter*17.;
float tick=floor(frame)+"""+str(k)+r""".0;
float col=flame?16.:8.;
tick=flame?fmod(tick,64.):clamp(tick,0.,blast?24.:63.);
float2 cell=float2(fmod(tick,col),floor(tick/col));
float2 u=saturate(UV);
if(frac(C.z*.31623)>.5)u.x=1.-u.x;
return (offset+cell*size+4.5+u*(size-9.))/float2(4096.,2048.);
""",C=info,UV=st)
        frames=[sample(samples+'/T_FieldThermal',coord(i),-616+455*i,mask=True)for i in (0,1)]
        out=shader(4,285,r"""
float t=max(0.,C.x);
float kind=C.y;
float jitter=frac(C.z*.754877666);
bool flame=(kind<.5||abs(kind-7.)<.5);
bool blast=abs(kind-9.)<.5;
bool flash=abs(kind-8.)<.5;
float frame=flame?t*(20.5+jitter*6.)+frac(C.z*.1951)*64.:blast?t*23.:flash?t*53.:t*19.+jitter*17.;
float3 q=lerp(One.rgb,Two.rgb,frac(frame));
float3 emit=0.;
float coverage=q.b;
float2 p=UV*2.-1.;
if(flame){
    float2 f=q.rg*q.rg*float2(2.,1.42);
    float v=saturate(f.y/(f.x+.0003));
    float edge=smoothstep(.028,.64,f.x);
    float blue=f.y*(.031+.356*smoothstep(.39,.791,v));
    float3 heat=float3(1.63*f.x,1.42*f.y,blue);
    emit=heat*(.88+.54*edge)+float3(.44,.031,.003)*edge;
    coverage*=saturate(.67+1.43*f.x)*smoothstep(0.,.054,1.-UV.y);
}else if(flash){
    float2 f=q.rg*q.rg*float2(13.,5.19);
    float3 hot=float3(f.x,f.y*.824,f.y*.092);
    emit=hot/(1.+hot*.119);
    coverage*=smoothstep(.0,.093,t)*(1.-smoothstep(.206,.536,t))*.832;
}else if(blast){
    float2 f=(exp2(q.rg*7.55)-1.)/1.55;
    float ign=smoothstep(.52,1.47,f.x);
    float3 soot=(.078+f.y*.325)*float3(.83,.79,.73);
    float3 fire=float3(f.x*1.19,f.y*.889,f.y*.23);
    emit=lerp(soot,fire/(1.+fire*.061),ign);
    coverage*=smoothstep(.0,.057,t)*(1.-smoothstep(.73,1.23,t))*(.734+.261*ign);
}else if(abs(kind-2.)<.5){
    float d=saturate(1.-length(p));
    emit=float3(.87,1.94,4.12)*(3.3+19.*pow(d,11.));
    coverage=pow(d,4.)*.69;
}else if(abs(kind-6.)<.5){
    emit=float3(6.5,1.15,.179);
    coverage=pow(saturate(1.-length(p)),3.)*.78;
}else{
    float density=q.r*q.r;
    float grey=saturate((density-.04)*1.55);
    if(kind<1.5){
        emit=lerp(float3(.017,.016,.015),float3(.173,.157,.138),grey);
        coverage*=.611;
    }else if(kind<3.5){
        emit=float3(.786,.837,.89)*(.39+.73*grey);
        coverage*=.49;
    }else if(kind<4.5){
        emit=float3(.58,.491,.346)*(.38+.67*grey);
        coverage*=.69;
    }else{
        emit=float3(.64,.733,.791)*(.56+.51*grey);
        coverage*=.295;
    }
}
coverage*=1.-smoothstep(.924,1.,max(abs(p.x),abs(p.y)));
return float4(emit,saturate(coverage));
""",UV=st,C=info,One=frames[0],Two=frames[1])
        wire(shader(3,-10,'return F.rgb;',F=out),'EMISSIVE_COLOR')
        wire(shader(1,481,'return F.a;',F=out),'OPACITY')
    else:raise ValueError(name)
    mel.layout_material_expressions(m)
    if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():
        mel.recompile_material(m)
    assert assets.save_loaded_asset(m,False),name
    note('wrote',name)
try:
    options=u.SystemLibrary.get_command_line()
    if '-ImportFieldSurfaces' in options:imports()
    elif '-ImportFieldThermal' in options:imports(True)
    elif '-ImportFieldOcean' in options:imports(ocean=True)
    elif '-ImportFieldCoast' in options:imports(coast=True)
    materials=['Ink','Deck','Water','Radar','Plume','Enamel','Slab','Inlay','Lens','Relief','Shell','Liquid']
    if '-OnlyFieldGrove' in options:materials=['Bark','Leaves']
    if '-OnlyFieldMarine' in options:materials=['Water','Liquid','Plume','Relief']
    if '-OnlyFieldVFX' in options:materials=['Liquid','Plume']
    if '-OnlyFieldEnamel' in options:materials=['Enamel','Slab']
    if '-OnlyFieldPaint' in options:materials=['Enamel']
    if '-OnlyFieldDials' in options:materials=['Inlay','Lens']
    if '-OnlyFieldHorizon' in options:materials=['Relief','Water']
    if '-OnlyFieldWorks' in options:materials=['Relief','Water','Enamel','Slab']
    if '-OnlyFieldBerth' in options:materials=['Water','Shell']
    if '-OnlyFieldStreet' in options:
        street_textures()
        materials=['Street']
    elif not any('-OnlyField' in a for a in options.split()) and assets.does_asset_exist(samples+'/T_Approach_diff_4k'):
        materials.append('Street')
    for k in materials:master('M_Field'+k)
    note('COMPLETE')
except Exception:
    note(traceback.format_exc())
    raise
