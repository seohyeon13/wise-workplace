// Reads only staged content and the user's own local training checkpoint.
namespace SF
{
using JO = TSharedPtr<FJsonObject>;
using JV = TSharedPtr<FJsonValue>;
using JA = TArray<JV>;
using V = FVector;
using V2 = FVector2D;
using Rot = FRotator;
using Color = FLinearColor;
using Name = FName;
static constexpr int32 STOP = 128;
static constexpr int32 INCIDENT = 256;
static constexpr int32 ALT = 32;
static constexpr int32 HELPER = 64;
static const TCHAR* YardPath = TEXT("/Game/SafeFactory/Press/Campus/");
static const TCHAR* CrewPath = TEXT("/Game/SafeFactory/Press/Crew/");
static const TCHAR* SoundPath = TEXT("/Game/SafeFactory/Press/Audio/");
static const TCHAR* FieldPath = TEXT("/Game/SafeFactory/Field/");

static bool Arg(const TCHAR* k){return FParse::Param(FCommandLine::Get(),k);}
static FString Option(const TCHAR* key)
{
    FString Value;
    FParse::Value(FCommandLine::Get(),key,Value);
    return Value;
}
static FString Data(const FString& k) { return FPaths::ProjectContentDir()/TEXT("FieldData")/k; }
static JO Json(const FString& path)
{
    FString S;
    JO Ret;
    if (!FFileHelper::LoadFileToString(S,*path) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(S),Ret)) return nullptr;
    return Ret;
}
static FString Str(const JO& obj,const TCHAR* k,const FString& def=FString())
{
    FString out;
    return obj && obj->TryGetStringField(k,out)?out:def;
}
static int Num(const JO& obj,const TCHAR* k,int def=0)
{
    int32 i;
    return obj && obj->TryGetNumberField(k,i)?i:def;
}
static double Real(const JO& obj,const TCHAR* k,double def=0.)
{
    double i;
    return obj && obj->TryGetNumberField(k,i)?i:def;
}
static bool Yes(const JO& obj,const TCHAR* k,bool def=false)
{
    bool value;
    return obj && obj->TryGetBoolField(k,value)?value:def;
}
static JO Child(const JO& obj,const TCHAR* k)
{
    const JO* sub=nullptr;
    return obj && obj->TryGetObjectField(k,sub)?*sub:JO();
}
static const JA& List(const JO& obj,const TCHAR* k)
{
    static const JA Empty;
    const JA* a=nullptr;
    return obj && obj->TryGetArrayField(k,a)?*a:Empty;
}
static double N(const JA& a,int i){return a.IsValidIndex(i)?a[i]->AsNumber():0.;}
static V Vec(const JA& a,int i=0) {return V(N(a,i),N(a,i+1),N(a,i+2));}
static V Pos(const JO& a,const TCHAR* key=TEXT("at")){return Vec(List(a,key));}
static V2 XY(const V& a){return {a.X,a.Y};}
static JO Item(const JO& a,const TCHAR* k,int i)
{
    const JA& b=List(a,k);
    return b.IsValidIndex(i)?b[i]->AsObject():JO();
}
static FString S2(int Nbr){return FString::Printf(TEXT("%02d"),Nbr);}
static FString Ito(int Value){return FString::FromInt(Value);}
static FString Distance(double D){return Ito(FMath::Max(0,FMath::RoundToInt(D*.01)))+TEXT(" m");}
static double Ease(double t)
{
    t=FMath::Clamp(t,0.,1.);
    return t*t*(3.-2.*t);
}
static V Facing(double yaw)
{
    return Rot(0,yaw,0).Vector();
}
// Reflected access is limited to the original training Blueprint's typed properties.
// This preserves all pre-existing asset paths and door animation inputs.
static double ReadNumber(const UObject* O,FName key,double def=0.)
{
    if (!O)return def;
    if (const auto* a=FindFProperty<FNumericProperty>(O->GetClass(),key)) {
        const void* ptr=a->ContainerPtrToValuePtr<void>(O);
        return a->IsInteger()?double(a->GetSignedIntPropertyValue(ptr)):a->GetFloatingPointPropertyValue(ptr);
    }
    return def;
}
static void WriteNumber(UObject* O,FName key,double value)
{
    if(!O)return;
    if(auto* a=FindFProperty<FNumericProperty>(O->GetClass(),key)){
        void* ptr=a->ContainerPtrToValuePtr<void>(O);
        if (a->IsInteger()) a->SetIntPropertyValue(ptr,int64(value));
        else a->SetFloatingPointPropertyValue(ptr,value);
    }
}
static bool Flag(const UObject* O,FName key){
    if(O)if(auto* a=FindFProperty<FBoolProperty>(O->GetClass(),key))return a->GetPropertyValue_InContainer(O);
    return false;
}
static void WriteFlag(UObject* O,FName key,bool value)
{
    if(O)if(auto* a=FindFProperty<FBoolProperty>(O->GetClass(),key))a->SetPropertyValue_InContainer(O,value);
}
static void WriteVector(UObject* O,FName key,const V& value)
{
    if(O)if(auto* a=FindFProperty<FStructProperty>(O->GetClass(),key)){
        if(a->Struct==TBaseStructure<FVector>::Get())*a->ContainerPtrToValuePtr<V>(O)=value;
    }
}
static void WriteActor(UObject* O,FName key,AActor* target)
{
    if(O)if(auto* a=FindFProperty<FObjectProperty>(O->GetClass(),key)){
        if(target && target->IsA(a->PropertyClass))a->SetObjectPropertyValue_InContainer(O,target);
    }
}

template<class T> static T* Asset(const FString& path)
{
    FString full=path;
    if(!full.Contains(TEXT(".")))full+=TEXT(".")+FPaths::GetCleanFilename(path);
    return LoadObject<T>(nullptr,*full);
}
struct KeepAssets
{
    TArray<TStrongObjectPtr<UObject>> Items;
    template<class T> T* Keep(T* a)
    {
        if(a)Items.Emplace(a);
        return a;
    }
    // These single-mip surfaces are immutable for the lifetime of a district.
    // CreateTransient(data) would upload immediately with the default sampler
    // and UpdateResource() would then upload the entire atlas a second time.
    // Fill the mip in place before configuring and uploading it exactly once.
    UTexture2D* Surface(int32 w,int32 h,EPixelFormat format,TFunctionRef<bool(void*)> fill)
    {
        UTexture2D* texture=UTexture2D::CreateTransient(w,h,format);
        if(!texture)return nullptr;
        auto& bulk=texture->GetPlatformData()->Mips[0].BulkData;
        const int64 bytes=int64(w)*h; // G8 and BC7 both occupy one byte per pixel.
        if(bulk.GetBulkDataSize()!=bytes)return nullptr;
        void* pixels=bulk.Lock(LOCK_READ_WRITE);
        const bool valid=pixels && fill(pixels);
        bulk.Unlock();
        if(!valid)return nullptr;
        texture->NeverStream=true;
        texture->SRGB=format==PF_BC7;
        if(format==PF_G8){
            texture->Filter=TF_Bilinear;
            texture->AddressX=TA_Clamp;
            texture->AddressY=TA_Clamp;
        }
        // Only the cooked compact player uses single-use bulk data. The
        // editor and devices that may rebuild resources retain their copy.
        static const bool single=FPlatformProperties::RequiresCookedData() && Arg(TEXT("FieldScenery"));
        if(single)bulk.SetBulkDataFlags(BULKDATA_SingleUse);
        texture->UpdateResource();
        static const bool report=Arg(TEXT("FieldPerf"));
        if(report)UE_LOG(LogTemp,Display,TEXT("SF_MIP_UPLOAD bytes=%lld released=%d"),
            static_cast<long long>(bytes),int(!bulk.IsBulkDataLoaded()));
        return Keep(texture);
    }
    // Device-ready RGB atlas cache. Its source checksum prevents a previous
    // build's signs appearing after a rebake. PNG remains the portable path.
    // A distant approach sign may use only a short horizontal strip of
    // another site's atlas. Copy original BC7 rows, without scaling them.
    struct FAtlasBand
    {
        float Min=1.f,Max=0.f,Offset=0.f,Scale=1.f;
        float Map(float v)const{return (v-Offset)*Scale;}
    };
    UTexture2D* Atlas(const FString& file,FAtlasBand* band=nullptr)
    {
        if(!GPixelFormats[PF_BC7].Supported)return nullptr;
        const FString cache=FPaths::ChangeExtension(Data(file),TEXT("sfbc"));
        const int64 bytes=IFileManager::Get().FileSize(*cache);
        if(bytes<=16 || bytes>67174400)return nullptr;
        TArray<uint8> packed,source;
        if(!FFileHelper::LoadFileToArray(packed,*cache)||packed.Num()<=16 ||
            FMemory::Memcmp(packed.GetData(),"SFB7",4)!=0)return nullptr;
        int32 w=0,h=0;
        uint32 check=0;
        FMemory::Memcpy(&w,packed.GetData()+4,4);
        FMemory::Memcpy(&h,packed.GetData()+8,4);
        FMemory::Memcpy(&check,packed.GetData()+12,4);
        if(w<=0||h<=0||w>8192||h>8192||w%4||h%4 ||
            !FFileHelper::LoadFileToArray(source,*Data(file)) ||
            FCrc::MemCrc32(source.GetData(),source.Num())!=check)return nullptr;
        source.Empty();
        int32 first=0,rows=h;
        if(band&&band->Min>=0.f&&band->Max<=1.f&&band->Min<=band->Max){
            // Leave a sampling gutter. BC7 stores 16 bytes for every 4x4
            // texels, so one block row starts at (y / 4) * (w / 4) * 16.
            first=FMath::Max(0,(FMath::FloorToInt(band->Min*h)-8)&~15);
            const int32 end=FMath::Min(h,FMath::CeilToInt(band->Max*h)+8);
            rows=FMath::Min(h,int32(FMath::RoundUpToPowerOfTwo(uint32(end-first))));
            first=FMath::Min(first,h-rows);
            if(rows<4||first%4||rows%4){first=0;rows=h;}
        }
        UTexture2D* T=Surface(w,rows,PF_BC7,[&](void* target){
            TArray<uint8> full;
            if(rows!=h)full.SetNumUninitialized(w*h);
            void* dest=rows==h?target:static_cast<void*>(full.GetData());
            if(!FCompression::UncompressMemory(NAME_Zlib,dest,w*h,
                packed.GetData()+16,packed.Num()-16))return false;
            if(rows!=h)FMemory::Memcpy(target,full.GetData()+first*w,rows*w);
            return true;
        });
        if(!T)return nullptr;
        if(band){
            band->Offset=float(first)/h;
            band->Scale=float(h)/rows;
        }
        UE_LOG(LogTemp,Display,TEXT("SF_BC7 %s %dx%d"),*file,w,rows);
        return T;
    }
    UTexture2D* Picture(const FString& file,FAtlasBand* band=nullptr)
    {
        if(UTexture2D* compressed=Atlas(file,band))return compressed;
        UTexture2D* T=Keep(FImageUtils::ImportFileAsTexture2D(Data(file)));
        if(!T) UE_LOG(LogTemp,Warning,TEXT("SF_FIELD_IMAGE %s"), *file);
        return T;
    }
    UTexture2D* Ground(const FString& file)
    {
        TUniquePtr<FArchive> raster(IFileManager::Get().CreateFileReader(*Data(file)));
        if(!raster||raster->TotalSize()<9)return nullptr;
        int32 w=0,h=0;
        *raster<<w<<h;
        if(raster->IsError()||w<=0||h<=0||w>8192||h>8192||raster->TotalSize()!=8+w*h)return nullptr;
        return Surface(w,h,PF_G8,[&](void* target){
            raster->Serialize(target,w*h);
            return !raster->IsError();
        });
    }
    UMaterialInstanceDynamic* Material(const FString& path,FName key,UTexture2D* image)
    {
        auto* p=Asset<UMaterialInterface>(path);
        if(!p || !image)return nullptr;
        auto* d=Keep(UMaterialInstanceDynamic::Create(p,nullptr));
        d->SetTextureParameterValue(key,image);
        return d;
    }
};

static void TraceWorld(UWorld* W)
{
    for (TActorIterator<AActor> It(W);It;++It)
    {
        AActor* A=*It;
        FString Tags;
        for (FName Tag : A->Tags)Tags+=Tag.ToString()+TEXT(" ");
        FString model;
        if(auto* mesh=A->FindComponentByClass<USkeletalMeshComponent>()){
            auto* skin=mesh->GetSkeletalMeshAsset();
            model=GetNameSafe(skin)+TEXT(" / ")+mesh->GetRelativeLocation().ToString()+TEXT(" / ")+mesh->GetRelativeRotation().ToString();
        }
        UE_LOG(LogTemp,Display,TEXT("SF_ACTOR %s %s %s %s %s"),*A->GetName(),*A->GetClass()->GetName(),*A->GetActorLocation().ToString(),*Tags,*model);
    }
}
static AActor* Node(UWorld* W,const V& At)
{
    AActor* a=W->SpawnActor<AActor>();
    USceneComponent* r=NewObject<USceneComponent>(a);
    r->SetMobility(EComponentMobility::Movable);
    a->SetRootComponent(r);
    r->RegisterComponent();
    a->SetActorLocation(At);
    a->Tags.Add(TEXT("FieldObject"));
    return a;
}
template<class C> static C* NewPart(AActor* root,const V& relative,Rot angle=Rot::ZeroRotator)
{
    C* comp=NewObject<C>(root);
    comp->SetMobility(EComponentMobility::Movable);
    comp->SetupAttachment(root->GetRootComponent());
    comp->SetRelativeLocationAndRotation(relative,angle);
    comp->SetCanEverAffectNavigation(false);
    return comp;
}
static void JumpTo(APlayerController* PC,APawn* Pawn,const V& P,double yaw,double pitch=-8.)
{
    if(!Pawn||!PC)return;
    if(ACharacter* c=Cast<ACharacter>(Pawn)){
        c->UnCrouch();
        c->GetCharacterMovement()->StopMovementImmediately();
        c->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
    }
    WriteNumber(Pawn,TEXT("LastX"),P.X);
    WriteNumber(Pawn,TEXT("LastY"),P.Y);
    WriteNumber(Pawn,TEXT("LastYaw"),yaw);
    Pawn->SetActorLocationAndRotation(P,Rot(0,yaw,0),false,nullptr,ETeleportType::TeleportPhysics);
    PC->SetControlRotation(Rot(pitch,yaw,0));
    if (PC->PlayerCameraManager) PC->PlayerCameraManager->SetGameCameraCutThisFrame();
}
static bool Range(V p,V q,double horizontal=228.,double vertical=162.)
{
    return V::DistSquared2D(p,q)<horizontal*horizontal && FMath::Abs(p.Z-q.Z)<vertical;
}
struct Condition
{
    int Case=0,Require=0,Avoid=0;
    void Read(const JA& values,int i=0){
        Case=int(N(values,i));Require=int(N(values,i+1));Avoid=int(N(values,i+2));
    }
    bool Visible(int Selected,int Flags) const
    {
        if(!Case)return true;
        const int state=Case==Selected?Flags|INCIDENT:15|STOP|HELPER|0x7ff000;
        return (state&Require)==Require && !(state&Avoid);
    }
};
}
