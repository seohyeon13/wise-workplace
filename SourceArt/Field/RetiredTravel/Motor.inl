// The transfer coupe shares the live field's centimetre coordinates and the operator's skeleton.
namespace SF
{
struct DriveAudio
{
    TWeakObjectPtr<UAudioComponent> Voice;
    USoundWaveProcedural* Wave=nullptr;
    double Phase=0.,RPM=0.,Load=0.,Envelope=0.,Time=0.,Body=0.,Previous=0.;
    uint32 Noise=73895033;
    bool Latch=false;
    void Close()
    {
        if(Voice.IsValid()){Voice->Stop();Voice->DestroyComponent();}
        Voice.Reset();
        if(IsValid(Wave))Wave->ResetAudio();
        RPM=Phase=Load=Envelope=Time=Body=Previous=0.;
    }
    void Door(bool shut){Latch=shut;Envelope=1.;}
    void Update(Site& site,double speed,double gas,bool ignition,bool cabin)
    {
        if(Arg(TEXT("NoSound")))return;
        constexpr int Rate=24000;
        if(!Wave){
            Wave=site.Res.Keep(NewObject<USoundWaveProcedural>());
            Wave->SetSampleRate(Rate);Wave->NumChannels=1;
            Wave->bLooping=false;Wave->Duration=INDEFINITELY_LOOPING_DURATION;
            Wave->SoundGroup=SOUNDGROUP_Effects;
        }
        const int count=FMath::Clamp(2920-Wave->GetAvailableAudioByteCount()/2,0,2920);
        if(count<170)return;
        const double desired=ignition?815.+FMath::Abs(speed)*3.85+gas*443.:0.;
        TArray<int16,TInlineAllocator<2920>> samples;
        samples.SetNumUninitialized(count);
        for(int j=0;j<count;++j){
            Noise=Noise*1664525u+1013904223u;
            const double white=double((Noise>>9)&65535)/32768.-1.;
            Body+=(white-Body)*.091;
            RPM+=(desired-RPM)*(desired>RPM?.00037:.000247);
            Load+=(gas-Load)*.00057;
            Time+=1./Rate;
            Phase+=RPM*(2.*PI/60./Rate);
            if(Phase>4.*PI)Phase-=4.*PI;
            const double strength=FMath::Min(1.,RPM*.00121);
            const double p=Phase+.0043*FMath::Sin(8.*Time)+.0012*Body;
            const double cycle=.37*FMath::Sin(4.*p+.11)+.45*FMath::Sin(8.*p+.6)
                         +.19*FMath::Sin(2.*p)+.17*FMath::Sin(12.*p+.7)
                         +.14*FMath::Sin(16.*p+.99)+.084*FMath::Sin(24.*p+.035*white);
            const double exhaust=strength*(cycle*(.122+.17*Load)+Body*(.083+Load*.097));
            const double wind=(white*.014+Body*.114)*FMath::Min(1.,FMath::Abs(speed)/670.);
            const double strike=Envelope*((Latch?.36:.14)*FMath::Sin(Envelope*(Latch?51.:82.))
                                  +white*(Latch?.162:.288));
            Envelope*=Latch?.99906:.99812;
            Previous+=((exhaust+wind+strike)-Previous)*(cabin?.25:.54);
            samples[j]=int16(31500.*FMath::Clamp(Previous,-.95,.95));
        }
        Wave->QueueAudio(reinterpret_cast<const uint8*>(samples.GetData()),samples.Num()*2);
        if(!Voice.IsValid())Voice=UGameplayStatics::SpawnSound2D(site.World.Get(),Wave,.77f,1.f,0.f,nullptr,false,false);
    }
};

struct DriverKeys
{
    UPoseableMeshComponent* Puppet=nullptr;
    TArray<int32> Slots;
    TArray<float> Curves;
    int Start[4]={},Count[4]={};
    int Head=-1;
    bool Spawn(Site& area,USkeletalMeshComponent* src)
    {
        if(Puppet)return true;
        if(!src||!src->GetSkeletalMeshAsset())return false;
        TUniquePtr<FArchive> file(IFileManager::Get().CreateFileReader(*Data(TEXT("Driver.sfride"))));
        if(!file || file->TotalSize()<24 || file->TotalSize()>6000000)return false;
        char magic[4];int bones=0;
        file->Serialize(magic,4);*file<<bones;
        if(FMemory::Memcmp(magic,"SFD2",4)||bones<2||bones>180)return false;
        int total=0;
        for(int j=0;j<4;j++){
            *file<<Count[j];
            if(Count[j]<2||Count[j]>360)return false;
            Start[j]=total;total+=Count[j]*10*bones;
        }
        if(24+24*bones+int64(total)*4!=file->TotalSize())return false;
        Slots.Reset();Head=-1;
        for(int i=0;i<bones;i++){
            ANSICHAR key[25]={};file->Serialize(key,24);
            FName tag(ANSI_TO_TCHAR(key));
            const int b=src->GetBoneIndex(tag);
            if(b<0)return false;
            if(tag==TEXT("head"))Head=b;
            Slots.Add(b);
        }
        Curves.SetNumUninitialized(total);file->Serialize(Curves.GetData(),total*4);
        if(file->IsError())return false;
        Puppet=NewPart<UPoseableMeshComponent>(area.Root,V::ZeroVector);
        Puppet->SetSkinnedAssetAndUpdate(src->GetSkeletalMeshAsset(),true);
        Puppet->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Puppet->SetGenerateOverlapEvents(false);Puppet->SetBoundsScale(3.3f);
        Puppet->SetCastShadow(false);
        for(int i=0;i<src->GetNumMaterials();++i)Puppet->SetMaterial(i,src->GetMaterial(i));
        Puppet->SetVisibility(false);Puppet->RegisterComponent();
        return Puppet->BoneSpaceTransforms.Num()==src->GetNumBones();
    }
    FTransform Pose(int row,int i,double fraction)const
    {
        const double t=FMath::Clamp(fraction,0.,1.)*(Count[row]-1);
        const int j=FMath::Min(FMath::FloorToInt(t),Count[row]-2);
        auto at=[&](int frame){
            const float* p=Curves.GetData()+Start[row]+(frame*Slots.Num()+i)*10;
            return FTransform(FQuat(p[3],p[4],p[5],p[6]).GetNormalized(),
                              V(p[0],p[1],p[2]),V(p[7],p[8],p[9]));
        };
        FTransform out;out.Blend(at(j),at(j+1),float(t-j));
        return out;
    }
    void Set(const FTransform& stage,int row,double time,bool interior=false,int other=-1,double alpha=0.)
    {
        if(!Puppet)return;
        Puppet->SetVisibility(true);
        Puppet->SetWorldTransform(stage,false,nullptr,ETeleportType::TeleportPhysics);
        for(int i=0;i<Slots.Num();++i){
            FTransform a=Pose(row,i,time);
            if(other>=0){
                FTransform b;b.Blend(a,Pose(other,i,0.),float(alpha));a=b;
            }
            // Prevent the operator's own helmet from occluding the dash view.
            if(interior&&Slots[i]==Head)a.SetScale3D(V(.0001));
            if(Puppet->BoneSpaceTransforms.IsValidIndex(Slots[i]))Puppet->BoneSpaceTransforms[Slots[i]]=a;
        }
        Puppet->RefreshBoneTransforms();
    }
};

struct TransferCar
{
    struct Part
    {
        FName Key;
        UProceduralMeshComponent* Mesh=nullptr;
        int Kind=0;
        bool Solid=false;
        V Hinge=V::ZeroVector;
    };
    V At=V::ZeroVector;
    double Heading=-90.,Door=0.,Angle=0.,Odometer=0.,Kick=0.,Lean=0.,Boom=0.,Slide=0.,ShipArm=0.;
    // District coordinates match Tools/veyron/district.py.
    static constexpr double EntryX=-6800.,EntryY=12240.;
    bool Ready=false,GateOn=false,Departed=false,Entered=false;
    struct OriginalGate { TWeakObjectPtr<AActor> Actor; bool Hidden=false,Collision=false; };
    TArray<OriginalGate> Replaced;
    TArray<Part> Parts,GateParts;
    UBoxComponent* Box=nullptr;
    UMaterialInstanceDynamic *Paintwork=nullptr,*Glass=nullptr;
    UMaterialInterface* Shadow=nullptr;
    DriverKeys Driver;
    DriveAudio Audio;
    static double Unit(double value){return FMath::Clamp(value,0.,1.);}
    static double Ease(double value){double t=Unit(value);return t*t*(3.-2.*t);}
    FQuat Rotation()const{return Rot(0.,Heading,0.).Quaternion();}
    FTransform Frame()const{return FTransform(Rotation(),At);}
    FTransform Body(Site& area)const{return FTransform(Rot(Kick,Heading,Lean),area.Origin+At);}
    static FQuat Spin(const V& axis,double degrees){return FQuat(axis,FMath::DegreesToRadians(degrees));}
    struct Stream {float D[15];};
    static bool ReadFinish(FArchive& f,int64 end,FName& tag,int& slot,int& indices,TArray<Stream>& buffer)
    {
        if(f.Tell()>end-28)return false;
        ANSICHAR key[17]={};
        int n=0;
        f.Serialize(key,16);f<<slot<<n<<indices;
        if(f.IsError()||n<3||n>270000||indices<3||indices>1000000||indices%3||
            f.Tell()+n*int64(sizeof(Stream))+indices*4>end)return false;
        tag=FName(ANSI_TO_TCHAR(key));
        buffer.SetNumUninitialized(n);
        f.Serialize(buffer.GetData(),sizeof(Stream)*n);
        return !f.IsError();
    }
    static bool ReadGeometry(FArchive& f,const TArray<Stream>& buffer,int indices,
                             const KeepAssets::FAtlasBand& band,FProcMeshSection& section)
    {
        const int n=buffer.Num();
        section.ProcVertexBuffer.SetNum(n);
        for(int j=0;j<n;++j){
            const float* d=buffer[j].D;
            auto& p=section.ProcVertexBuffer[j];
            p.Position=V(d[0],d[1],d[2]);
            p.Normal=V(d[3],d[4],d[5]).GetSafeNormal(UE_DOUBLE_SMALL_NUMBER,V::UpVector);
            const V tangent=FMath::Abs(p.Normal.Z)>.95?V::ForwardVector:V::UpVector;
            p.Tangent=FProcMeshTangent((tangent-p.Normal*V::DotProduct(tangent,p.Normal)).GetSafeNormal(),false);
            p.UV0=V2(d[6],band.Map(d[7]));p.UV1=V2(d[8],d[9]);p.UV2=V2(d[10],d[11]);p.UV3=V2(d[12],d[13]);
            p.Color=FColor(uint8(255.f*FMath::Clamp(d[14],0.f,1.f)),255,255,255);
            section.SectionLocalBox+=p.Position;
        }
        section.ProcIndexBuffer.SetNumUninitialized(indices);
        f.Serialize(section.ProcIndexBuffer.GetData(),indices*4);
        if(f.IsError())return false;
        for(uint32 index:section.ProcIndexBuffer)if(index>=uint32(n))return false;
        return true;
    }
    // The paint, wheels and non-solid street dressing only move by transform.
    // A render state recreation can reload their exact, contiguous SFC2 spans.
    static bool Reload(FArchive& file,int64 end,TArray<FProcMeshSection>& parts)
    {
        TArray<Stream> buffer;
        for(auto& part:parts){
            FName tag;
            int slot=0,indices=0;
            if(!ReadFinish(file,end,tag,slot,indices,buffer)||slot==211||
                !ReadGeometry(file,buffer,indices,KeepAssets::FAtlasBand(),part))return false;
        }
        return file.Tell()==end;
    }
    bool Read(Site& area,bool entrance)
    {
        const bool parking=entrance&&area.Yard;
        TArray<Part>& destination=entrance?GateParts:Parts;
        if(destination.Num())return true;
        TArray<Part> list;
        const FString path=Data(parking?TEXT("Arrival.sfgate"):entrance?TEXT("Departure.sfgate"):TEXT("Veyron.sfcar"));
        TUniquePtr<FArchive> f(IFileManager::Get().CreateFileReader(*path));
        if(!f||f->TotalSize()>32000000||f->TotalSize()<8)return false;
        ANSICHAR magic[4];int blocks=0;
        f->Serialize(magic,4);*f<<blocks;
        if(FMemory::Memcmp(magic,"SFC2",4)||blocks<=0||blocks>48)return false;
        // One draw section per finish family on each independently movable object.
        TArray<Stream> buffer;
        UMaterialInterface* street=nullptr;
        for(int b=0;b<blocks;b++){
            const int64 start=f->Tell();
            FName tag;
            int slot=0,indices=0;
            if(!ReadFinish(*f,f->TotalSize(),tag,slot,indices,buffer))return false;
            KeepAssets::FAtlasBand band;
            UMaterialInterface* m=nullptr;
            if(entrance){
                if(slot==212){
                    // A single mipmapped sheet carries the road, baked shade and siding.
                    // It is only needed by the exterior sections of this trip.
                    if(!street)street=area.Res.Keep(Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldStreet")));
                    m=street;
                }else if(slot==210||slot==211){
                    const FString name=slot==210?TEXT("DepartureInk.png"):TEXT("PortInk.png");
                    if(slot==211)for(const auto& vertex:buffer){
                        band.Min=FMath::Min(band.Min,vertex.D[7]);
                        band.Max=FMath::Max(band.Max,vertex.D[7]);
                    }
                    auto* ink=area.Res.Picture(name,slot==211?&band:nullptr);
                    m=area.Res.Material(FString(FieldPath)+TEXT("M_FieldInk"),TEXT("Boards"),ink);
                }else{
                    if(!area.Palette.IsValidIndex(slot))return false;
                    m=area.Palette[slot];
                }
            }else m=slot==0?static_cast<UMaterialInterface*>(Paintwork):slot==3?Shadow:static_cast<UMaterialInterface*>(Glass);
            if(!m)return false;
            FProcMeshSection section;
            if(!ReadGeometry(*f,buffer,indices,band,section))return false;
            Part* part=list.FindByPredicate([&](const Part& a){return a.Key==tag;});
            if(!part){
                part=&list.AddDefaulted_GetRef();
                part->Key=tag;
                // Complex-as-simple gives the moving gate its real openings.
                // The car, paint, signage and distant silhouettes never block it.
                part->Solid=entrance&&(tag==TEXT("Security")||tag==TEXT("Barrier")||
                    tag==TEXT("Gate")||tag==TEXT("Fence")||tag==TEXT("Road")||
                    tag==TEXT("Y1")||tag==TEXT("ShipArm")||tag==TEXT("ParkSign")||tag==TEXT("Verge"));
                static const bool compact=Arg(TEXT("FieldScenery")) && !Arg(TEXT("FieldKeepSections"));
                const bool immutable=compact && !part->Solid && slot!=211 && buffer.Num()>=2048;
                UFieldBackdropMesh* skin=immutable?NewPart<UFieldBackdropMesh>(area.Root,V::ZeroVector):nullptr;
                if(skin){
                    skin->ArchivePath=path;
                    skin->StartByte=start;
                    skin->bUseComplexAsSimpleCollision=false;
                }
                UProceduralMeshComponent* node=skin?skin:NewPart<UProceduralMeshComponent>(area.Root,V::ZeroVector);
                node->SetCastShadow(false);node->SetGenerateOverlapEvents(false);
                if(part->Solid){
                    node->bUseComplexAsSimpleCollision=true;
                    node->SetCollisionObjectType(ECC_WorldDynamic);
                    node->SetCollisionResponseToAllChannels(ECR_Block);
                    node->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
                }
                node->SetCollisionEnabled(ECollisionEnabled::NoCollision);
                node->SetVisibility(parking);
                if(!entrance)node->SetCullDistance(6300.f);
                part->Mesh=node;
                if(tag==TEXT("DoorL")){part->Kind=1;part->Hinge=V(78.1,-89.,67.5);}
                if(tag==TEXT("Steering")){part->Kind=2;part->Hinge=V(45.1,-38.6,68.3);}
                if(tag==TEXT("Shadow"))part->Kind=3;
                if(tag==TEXT("Barrier")){part->Kind=4;part->Hinge=V(-366.,5739.,109.);}
                if(tag==TEXT("ShipArm")){part->Kind=9;part->Hinge=V(EntryX+358.,EntryY,91.38);}
                if(tag==TEXT("Gate")){part->Kind=5;part->Hinge=V(-203.,7240.,0.);}
                for(int side:{-1,1}){
                    const bool left=side<0;
                    if(tag==(left?TEXT("FrontL"):TEXT("FrontR"))||tag==(left?TEXT("BrakeFrontL"):TEXT("BrakeFrontR"))){
                        part->Kind=tag==(left?TEXT("FrontL"):TEXT("FrontR"))?6:7;
                        part->Hinge=V(130.2,85.7*side,34.);
                    }
                    if(tag==(left?TEXT("RearL"):TEXT("RearR"))){
                        part->Kind=8;part->Hinge=V(-140.8,80.85*side,35.5);
                    }
                }
            }
            if(auto* skin=Cast<UFieldBackdropMesh>(part->Mesh)){
                // Keep the standard proxy if a new export interleaves parts or
                // uses a cropped sheet requiring an extra UV transform.
                if(slot==211 || skin->StartByte+skin->ByteCount!=start)skin->ArchivePath.Reset();
                skin->ByteCount=f->Tell()-skin->StartByte;
            }
            const int slotIndex=part->Mesh->GetNumSections();
            section.bEnableCollision=part->Solid&&(slot==0||tag==TEXT("Verge"));
            part->Mesh->SetProcMeshSection(slotIndex,section);
            part->Mesh->SetMaterial(slotIndex,m);
        }
        if(f->Tell()!=f->TotalSize())return false;
        for(Part& a:list){
            if(parking&&a.Solid)a.Mesh->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            a.Mesh->RegisterComponent();
        }
        destination=MoveTemp(list);
        return true;
    }
    bool Create(Site& area)
    {
        At=area.Yard?V(62.,10450.,1.):V(-1208.,4594.,1.);
        Heading=-90.; // The visitor bay faces into the shipyard, past Y1.
        auto shader=[&](const TCHAR* file){
            UMaterialInterface* m=Asset<UMaterialInterface>(FString(FieldPath)+TEXT("Transfer/")+file);
            return m?area.Res.Keep(UMaterialInstanceDynamic::Create(m,area.Root)):nullptr;
        };
        Paintwork=shader(TEXT("M_VeyronFinish"));Glass=shader(TEXT("M_VeyronGlass"));
        Shadow=Asset<UMaterialInterface>(FString(FieldPath)+TEXT("Transfer/M_VeyronContact"));
        if(!Paintwork||!Glass||!Shadow||!Read(area,false))return false;
        Paintwork->SetScalarParameterValue(TEXT("Gain"),6.4f);
        Glass->SetScalarParameterValue(TEXT("Gain"),4.7f);
        if(area.Yard){
            if(auto* env=Asset<UTexture2D>(FString(FieldPath)+TEXT("Transfer/T_CoupePort"))){
                Paintwork->SetTextureParameterValue(TEXT("Environment"),env);
                Glass->SetTextureParameterValue(TEXT("Environment"),env);
            }
        }
        if(area.Yard){
            // The shuttle stop is outside the checkpoint. Keep the shuttle,
            // its attendant and their colliders intact. The player parks inside.
            if(!Read(area,true))return false;
            Box=NewPart<UBoxComponent>(area.Root,At+V(0.,0.,60.),Rot(0.,Heading,0.));
            Box->InitBoxExtent(V(220.,98.5,59.9));
            Box->SetGenerateOverlapEvents(false);
            Box->SetCollisionObjectType(ECC_WorldDynamic);
            Box->SetCollisionResponseToAllChannels(ECR_Block);
            Box->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
            Box->CanCharacterStepUpOn=ECB_No;
            Box->SetHiddenInGame(true);
            Box->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            Box->RegisterComponent();
        }else{
            TInlineComponentArray<UStaticMeshComponent*> items;
            area.Root->GetComponents(items);
            for(auto* item:items)if(V::Dist2D(item->GetRelativeLocation(),At)<3.&&
                    GetNameSafe(item->GetStaticMesh()).Contains(TEXT("CarMarine")))item->SetVisibility(false);
            for(auto& collider:area.Bodies)if(V::Dist2D(collider.Box->GetRelativeLocation(),At)<3.){
                if(collider.Box->GetUnscaledBoxExtent().X>208.){Box=collider.Box;break;}
            }
        }
        if(Box)Box->SetBoxExtent(V(220.,98.5,59.9),false);
        Update(area,false,false,false);
        for(auto& a:Parts)a.Mesh->SetVisibility(true);
        Ready=true;
        UE_LOG(LogTemp,Display,TEXT("SF_COUPE %s parts=%d collision=%d"),*area.Label,Parts.Num(),Box!=nullptr);
        return true;
    }
    void Gate(Site& area,bool on)
    {
        if(on==GateOn)return;
        if(on){
            for(auto* tag:{TEXT("Campus_G1Entrance"),TEXT("Campus_FrontGates"),TEXT("Campus_RoadPaint"),TEXT("Campus_Curbs")}){
                if(auto* a=area.Find(tag)){
                    auto& old=Replaced.AddDefaulted_GetRef();
                    old.Actor=a;old.Hidden=a->IsHidden();old.Collision=a->GetActorEnableCollision();
                    a->SetActorHiddenInGame(true);
                    a->SetActorEnableCollision(false);
                }
            }
        }else{
            for(auto& old:Replaced)if(AActor* a=old.Actor.Get()){
                a->SetActorHiddenInGame(old.Hidden);a->SetActorEnableCollision(old.Collision);
            }
            Replaced.Reset();
        }
        for(Part& a:GateParts){
            a.Mesh->SetVisibility(on);
            if(a.Solid)a.Mesh->SetCollisionEnabled(on?ECollisionEnabled::QueryOnly:ECollisionEnabled::NoCollision);
        }
        GateOn=on;
    }
    void Update(Site& area,bool power,bool brake,bool reverse)
    {
        const double roof=area.Yard?0.:FMath::Max(
            Ease((At.Y-4730.)/675.)*Ease((6820.-At.Y)/670.)*Ease((926.-FMath::Abs(At.X))/353.),
            Ease((At.Y-EntryY+1240.)/711.)*Ease((EntryY+1260.-At.Y)/605.)*Ease((1300.-FMath::Abs(At.X-EntryX))/600.));
        Paintwork->SetScalarParameterValue(TEXT("Roof"),roof);
        Glass->SetScalarParameterValue(TEXT("Roof"),roof);
        Paintwork->SetScalarParameterValue(TEXT("Power"),power?1.f:0.f);
        Paintwork->SetScalarParameterValue(TEXT("Brake"),brake?1.f:0.f);
        Paintwork->SetScalarParameterValue(TEXT("Reverse"),reverse?1.f:0.f);
        if(Box)Box->SetRelativeLocationAndRotation(At+V(0.,0.,60.),Rot(0.,Heading,0.),false,nullptr,ETeleportType::TeleportPhysics);
        const FTransform body=Body(area);
        for(Part& a:Parts){
            FQuat q=FQuat::Identity;
            if(a.Kind==1)q=Spin(V::UpVector,Door*61.);
            if(a.Kind==2)q=FQuat(V(-1.,0.,.32).GetSafeNormal(),Angle*1.052);
            if(a.Kind==6||a.Kind==7)q=Spin(V::UpVector,Angle*28.);
            if(a.Kind==6||a.Kind==8)q=q*FQuat(V::RightVector,Odometer/(a.Kind==6?34.:35.5));
            const bool sprung=a.Kind<3;
            const FQuat base=sprung?body.GetRotation():Rotation();
            const V pos=area.Origin+At+base.RotateVector(a.Hinge-q.RotateVector(a.Hinge));
            a.Mesh->SetWorldLocationAndRotation(pos,base*q,false,nullptr,ETeleportType::TeleportPhysics);
        }
        if(GateOn)for(Part& a:GateParts){
            if(a.Kind==9)a.Mesh->SetRelativeLocationAndRotation(a.Hinge,Rot(-ShipArm*87.,0.,0.));
            if(a.Kind==4)a.Mesh->SetRelativeLocationAndRotation(a.Hinge,Rot(Boom*92.,0.,0.));
            if(a.Kind==5)a.Mesh->SetRelativeLocation(a.Hinge+V(-Slide*416.,Ease(Slide*12.)*37.,0.));
        }
    }
};
}
