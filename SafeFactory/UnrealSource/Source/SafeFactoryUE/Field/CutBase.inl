// Playback is local to a single pending incident. Character poses come from
// the same reference skeleton as the shift on the floor. No outside player.
namespace SF
{
struct TakeBuffer
{
    TArray<float> Values;
    int Frames=0;
    bool Load(const JO& script)
    {
        TArray<uint8> raw;
        const int scene=Num(script,TEXT("id"));
        if(scene<1||scene>24)return false;
        const FString base=Data(FString::Printf(TEXT("Cues/S%02d.pose"),scene));
        if(!FFileHelper::LoadFileToArray(raw,*base)||raw.Num()<64||raw.Num()%4||raw.Num()>16000000)return false;
        Values.SetNumUninitialized(raw.Num()/4);
        FMemory::Memcpy(Values.GetData(),raw.GetData(),raw.Num());
        Frames=Num(script,TEXT("frames"));
        return Frames>=31 && Frames<1801 && Values.Num()==Num(script,TEXT("samples"));
    }
    bool Legal(int index,int dims)const{return index>=0 && dims>0 && int64(index)+int64(Frames)*dims<=Values.Num();}
    FTransform Sample(int index,double frame,int stride=7,bool size=false)const
    {
        const double t=FMath::Clamp(frame,0.,double(Frames-1));
        const int j=FMath::Min(Frames-2,FMath::FloorToInt(t));
        const double w=t-j;
        const float* p=Values.GetData()+index+stride*j;
        const float* q=p+stride;
        auto rotation=[](const float* a){return FQuat(double(a[3]),double(a[4]),double(a[5]),double(a[6])).GetNormalized();};
        auto vector=[](const float* a){return V(double(a[0]),double(a[1]),double(a[2]));};
        return FTransform(FQuat::Slerp(rotation(p),rotation(q),w).GetNormalized(),FMath::Lerp(vector(p),vector(q),w),
                          size?FMath::Lerp(vector(p+7),vector(q+7),w):V::OneVector);
    }
};
struct FilmActor
{
    UPoseableMeshComponent* Body=nullptr;
    TArray<int32> Slots,Parents;
    TArray<FTransform> Reference,Current;
    int First=0,Stride=0,Reply=-1,Head=-1,Foot=-1;
    bool Duty=false;
    V StageAt=V::ZeroVector;
    float Start=0.f,End=0.f;
    void Spawn(Site& site,Site& lot,const JO& row,const TakeBuffer& data,const USkeletalMeshComponent* floorPlayer=nullptr)
    {
        const FString role=Str(row,TEXT("role"));
        const auto& keys=List(row,TEXT("bones"));
        First=Num(row,TEXT("data"),-1);Stride=7*keys.Num();
        Start=float(Real(row,TEXT("begin")));End=float(Real(row,TEXT("end"),999.));
        if(!data.Legal(First,Stride))return;
        Reply=Num(row,TEXT("reply"),-1);
        if(!data.Legal(Reply,Stride))Reply=-1;
        const AActor* origin=site.Find(role.StartsWith(TEXT("Dock_"))?role:TEXT("Shift_")+role);
        const auto* model=floorPlayer?floorPlayer:origin?origin->FindComponentByClass<USkeletalMeshComponent>():nullptr;
        USkeletalMesh* skin=model?model->GetSkeletalMeshAsset():nullptr;
        if(!skin){UE_LOG(LogTemp,Warning,TEXT("SF_CAST_FAILED %s"),*role);return;}
        StageAt=Pos(row);
        Body=NewPart<UPoseableMeshComponent>(lot.Root,StageAt);
        Body->SetSkinnedAssetAndUpdate(skin,true);
        Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Body->SetGenerateOverlapEvents(false);
        Body->SetCastShadow(true);
        Body->SetBoundsScale(3.1f);
        Body->SetForcedLOD(1);
        for(int j=0;j<model->GetNumMaterials();++j)Body->SetMaterial(j,model->GetMaterial(j));
        Body->RegisterComponent();
        const FReferenceSkeleton& ref=skin->GetRefSkeleton();
        Reference=ref.GetRefBonePose();
        for(int k=0;k<Reference.Num();k++){
            const int par=ref.GetParentIndex(k);
            Parents.Add(par);
            if(par>=0)Reference[k]=Reference[k]*Reference[par];
        }
        Current=Reference;
        int missing=0;
        for(auto& a:keys){
            const FString name=a->AsString();
            if(name==TEXT("head"))Head=Slots.Num();
            if(name==TEXT("ground"))Foot=Slots.Num();
            int b=Body->GetBoneIndex(FName(*name));
            Slots.Add(b);
            if(!Reference.IsValidIndex(b))++missing;
        }
        UE_LOG(LogTemp,Display,TEXT("SF_CAST %s channels=%d bind=%d missing=%d"),*role,Slots.Num(),Reference.Num(),missing);
    }
    V Mark(int track)const
    {
        if(IsValid(Body)&&Slots.IsValidIndex(track)&&Current.IsValidIndex(Slots[track]))
            return Body->GetRelativeLocation()+Current[Slots[track]].GetTranslation();
        return StageAt;
    }
    void Play(const TakeBuffer& data,double t,double frame,double retreat=0.,double rest=0.,bool responding=false)
    {
        if(!Body||!IsValid(Body))return;
        const bool live=Start<=t&&t<=End;
        if(Body->IsVisible()!=live)Body->SetVisibility(live);
        if(!live)return;
        // PoseableMesh uses the rest bounds in the absence of a physics asset.
        // Carry the component on the hips/axle so that elevated work and long
        // walks are culled against the subject itself, not the scene origin.
        auto keyed=[&](int index){
            FTransform value=data.Sample(index,frame,Stride);
            if(retreat>0.&&(!responding||Reply>=0))
                value.BlendWith(data.Sample(responding?Reply+(index-First):index,rest,Stride),retreat);
            return value;
        };
        V shift=V::ZeroVector;
        if(!Slots.IsEmpty()&&Reference.IsValidIndex(Slots[0])){
            shift=keyed(First).GetTranslation()-Reference[Slots[0]].GetTranslation();
            Body->SetRelativeLocation(StageAt+shift);
        }
        for(int j=0;j<Slots.Num();++j){
            int k=Slots[j];
            if(!Reference.IsValidIndex(k))continue;
            FTransform q=keyed(First+j*7);
            q.AddToTranslation(-shift);
            q.SetRotation((q.GetRotation()*Reference[k].GetRotation()).GetNormalized());
            q.SetScale3D(Reference[k].GetScale3D());
            Current[k]=q;
        }
        if(Body->BoneSpaceTransforms.Num()!=Current.Num())return;
        for(int k=0;k<Current.Num();k++){
            FTransform r=Parents[k]>=0?Current[k].GetRelativeTransform(Current[Parents[k]]):Current[k];
            r.NormalizeRotation();
            Body->BoneSpaceTransforms[k]=r;
        }
        Body->RefreshBoneTransforms();
    }
};
// A flexible item has one continuous mesh. Cross sections follow a short
// train of local frames so that the leading edge can move independently
// of the glove, without spawning a second version of the item.
struct FlexTrack
{
    struct Vertex
    {
        V Across,Normal,Tangent;
        double Weight;
        int Index;
        bool Flip;
    };
    struct Piece
    {
        TArray<Vertex> Rest;
        TArray<V> Points,Normals;
        TArray<FProcMeshTangent> Tangents;
    };
    TArray<Piece> Parts;
    TArray<FTransform> Joints;
    int Index=0;
    double Last=-1.;
    bool Init(const JO& desc,UProceduralMeshComponent* mesh,const TakeBuffer& data)
    {
        const int count=Num(desc,TEXT("links"));
        const double lo=Real(desc,TEXT("firstZ")),hi=Real(desc,TEXT("lastZ"));
        Index=Num(desc,TEXT("curve"),-1);
        if(!mesh || count<2 || count>96 || !(hi>lo) || !data.Legal(Index,count*10))return false;
        Joints.SetNum(count);
        for(int i=0;i<mesh->GetNumSections();++i){
            const FProcMeshSection* section=mesh->GetProcMeshSection(i);
            if(!section)return false;
            auto& piece=Parts.AddDefaulted_GetRef();
            const int n=section->ProcVertexBuffer.Num();
            piece.Rest.Reserve(n);
            piece.Points.SetNumUninitialized(n);
            piece.Normals.SetNumUninitialized(n);
            piece.Tangents.SetNum(n);
            for(const auto& v:section->ProcVertexBuffer){
                const double a=FMath::Clamp((v.Position.Z-lo)/(hi-lo),0.,1.)*(count-1);
                const int j=FMath::Min(FMath::FloorToInt(a),count-2);
                piece.Rest.Add(Vertex{V(v.Position.X,v.Position.Y,0.),v.Normal,
                    v.Tangent.TangentX,a-j,j,v.Tangent.bFlipTangentY});
            }
        }
        return true;
    }
    void Sample(UProceduralMeshComponent* mesh,const TakeBuffer& data,double frame)
    {
        if(!mesh || FMath::Abs(Last-frame)<1.e-5)return;
        Last=frame;
        for(int j=0;j<Joints.Num();++j)
            Joints[j]=data.Sample(Index+10*j,frame,10*Joints.Num(),true);
        for(int k=0;k<Parts.Num();++k){
            auto& piece=Parts[k];
            for(int i=0;i<piece.Rest.Num();++i){
                const Vertex& v=piece.Rest[i];
                const auto& a=Joints[v.Index];
                const auto& b=Joints[v.Index+1];
                piece.Points[i]=FMath::Lerp(a.TransformPosition(v.Across),b.TransformPosition(v.Across),v.Weight);
                const FQuat r=FQuat::FastLerp(a.GetRotation(),b.GetRotation(),v.Weight).GetNormalized();
                const V scale=FMath::Lerp(a.GetScale3D(),b.GetScale3D(),v.Weight);
                piece.Normals[i]=r.RotateVector((v.Normal/scale.GetAbs().ComponentMax(V(.001))).GetSafeNormal());
                piece.Tangents[i]=FProcMeshTangent(r.RotateVector((v.Tangent*scale).GetSafeNormal()),v.Flip);
            }
            mesh->UpdateMeshSection(k,piece.Points,piece.Normals,TArray<V2>(),TArray<FColor>(),piece.Tangents);
        }
    }
};
struct FilmProp
{
    TSharedPtr<FlexTrack> Flex;
    USceneComponent* Mesh=nullptr;
    UPointLightComponent* Lamp=nullptr;
    UMaterialInstanceDynamic* Plume=nullptr;
    double Type=0.,Seed=0.;
    V Delta=V::ZeroVector;
    FTransform Original;
    bool Existing=false,Before=false;
    double Start=0.,End=0.,Power=0.;
    int Sample=-1,Reply=-1,Person=-1,Safe=-1;
    bool Remain=false,Duty=false;
    FString Key;
    void Drive(const TakeBuffer& data,double t,double frame,double blend=0.,double other=0.,bool responding=false,const V* viewer=nullptr)
    {
        if(!IsValid(Mesh))return;
        const bool shown=Start<=t && t<End;
        if(shown!=Mesh->IsVisible())Mesh->SetVisibility(shown);
        if(!shown||Sample<0)return;
        if(Plume)Plume->SetVectorParameterValue(TEXT("Stage"),Color(float(t-Start),float(Type),float(Seed),1.f));
        if(Flex)Flex->Sample(Cast<UProceduralMeshComponent>(Mesh),data,frame);
        auto q=data.Sample(Sample,frame,10,true);
        if(blend>0. && (!responding||Reply>=0))
            q.BlendWith(data.Sample(responding?Reply:Sample,other,10,true),blend);
        // The base stays in world space, including when the camera cuts.
        // Keep the flame vertical. Smoke can also tip towards a high camera.
        if(viewer && Plume){
            const Rot view=(*viewer-q.GetLocation()).Rotation();
            const bool fire=Type<.5 || FMath::Abs(Type-7.)<.5;
            q.SetRotation(Rot(0.,view.Yaw-90.,fire?0.:-view.Pitch).Quaternion());
        }
        const auto sc=q.GetScale3D();
        q.AddToTranslation(q.GetRotation().RotateVector(sc*Delta));
        if(Lamp){
            Lamp->SetIntensity(float(Power*sc.X));
            q.SetScale3D(V::OneVector);
        }
        Mesh->SetRelativeTransform(q);
    }
    void Restore()
    {
        if(Existing && IsValid(Mesh)){
            Mesh->SetRelativeTransform(Original);
            Mesh->SetVisibility(Before);
        }
    }
};
struct Shoot
{
    JO All,Script;
    Site Lot;
    TakeBuffer DataFile;
    TArray<FilmActor> CastList;
    TArray<FilmProp> Props;
    TArray<TPair<TWeakObjectPtr<AActor>,bool>> Hidden;
    TWeakObjectPtr<ACameraActor> Camera;
    TWeakObjectPtr<UAudioComponent> Audio;
    TStrongObjectPtr<USoundWaveProcedural> Wave;
    double Clock=0.,Total=0.,SlowEnd=0.,SlowStart=0.;
    double ActionTime()const
    {
        // Briefly dilate a burst (milliseconds in real time), then resume
        // ordinary speed for the worker's reaction. Captions remain on
        // programme time. This is separate from the final freeze.
        const auto& stretch=List(Script,TEXT("stretch"));
        if(stretch.Num()==3){
            const double span=FMath::Clamp(N(stretch,1),0.,2.);
            const double rate=FMath::Clamp(N(stretch,2),.2,1.);
            return Clock-(1.-rate)*FMath::Clamp(Clock-N(stretch,0),0.,span);
        }
        if(SlowEnd<=0.||Clock<=SlowStart)return Clock;
        const double a=FMath::Clamp((Clock-SlowStart)/(Total-.91-SlowStart),0.,1.);
        return FMath::Lerp(SlowStart,SlowEnd,1.-FMath::Pow(1.-a,3.));
    }
    int Id=0,LastCut=-1,Ticked=0;
    bool Paused=false,On=false,Shown=false,Recap=false;
    V Eye=V::ZeroVector,LookAt=V::ZeroVector;
    void Mute(AActor* a)
    {
        if(!a||a->IsHidden())return;
        Hidden.Emplace(a,false);
        a->SetActorHiddenInGame(true);
    }
    void StopAudio()
    {
        if(Audio.IsValid()){Audio->Stop();Audio->DestroyComponent();}
        Audio.Reset();Wave.Reset();
    }
    void Sound(UWorld* W,double offset=0.)
    {
        StopAudio();
        if(Arg(TEXT("NoSound"))||!W)return;
        TArray<uint8> raw;
        if(!FFileHelper::LoadFileToArray(raw,*Data(FString::Printf(TEXT("Cues/S%02d.pcm"),Id)))||raw.Num()<3000)return;
        const int skip=FMath::FloorToInt(offset*24000.)*2;
        if(skip<0||skip>=raw.Num())return;
        Wave.Reset(NewObject<USoundWaveProcedural>());
        Wave->SetSampleRate(24000);
        Wave->NumChannels=1;Wave->bLooping=false;
        Wave->Duration=float(raw.Num()-skip)/48000.f;
        Wave->SoundGroup=SOUNDGROUP_Effects;
        Wave->QueueAudio(raw.GetData()+skip,raw.Num()-skip);
        Audio=UGameplayStatics::SpawnSound2D(W,Wave.Get(),.80f,1.f,0.f,nullptr,false,false);
    }
    void End(Site& site,APlayerController* pc,APawn* p)
    {
        StopAudio();
        if(Camera.IsValid()){
            if(IsValid(pc)&&IsValid(p)){pc->SetViewTarget(p);pc->PlayerCameraManager->SetGameCameraCutThisFrame();}
            Camera->Destroy();Camera.Reset();
        }
        for(auto& it:Hidden)if(it.Key.IsValid())it.Key->SetActorHiddenInGame(it.Value);
        Hidden.Reset();
        for(auto& a:Props)a.Restore();
        site.Playback=false;
        site.LastFlags=-13;
        for(auto& a:site.Crowd)if(a.Rig)a.Rig->SetVisibility(true,true);
        Props.Reset();CastList.Reset();DataFile.Values.Empty();
        Lot.Clear();
        On=false;Paused=false;Shown=false;
    }
    bool Begin(Site& site,APlayerController* pc,APawn* p,int n,bool replay,bool workplace=false)
    {
        if(On)End(site,pc,p);
        if(!All)All=Json(Data(TEXT("Shots.json")));
        const FString key=FString::Printf(TEXT("S%02d"),n);
        Script=Child(Child(All,TEXT("sequences")),*key);
        if(!Script || !DataFile.Load(Script))return false;
        Total=Real(Script,TEXT("duration"));
        const int track=Num(Script,TEXT("camera"),-1);
        if(Total<3. || !DataFile.Legal(track,7))return false;
        Clock=0.;Id=n;LastCut=-1;Ticked=0;
        SlowEnd=Real(Script,TEXT("hold"));
        SlowStart=FMath::Min(SlowEnd-.39,Real(Script,TEXT("impact"))-.213);
        Lot.Reader.Reset(IFileManager::Get().CreateFileReader(*Data(TEXT("Shots.sfmesh"))));
        if(!Lot.Reader)return false;
        Recap=replay;Paused=false;On=true;Shown=false;
        Lot.Origin=site.Origin;
        Lot.World=site.World;
        Lot.Root=Node(site.World.Get(),site.Origin);
        Lot.Palette=site.Palette;
        Lot.Palette[11]=Lot.Res.Material(FString(FieldPath)+TEXT("M_FieldInk"),TEXT("Boards"),Lot.Res.Picture(TEXT("ShotsInk.png")));
        if(workplace&&n==1){
            Mute(site.Find(TEXT("Shift_Service")));
            Mute(site.Find(TEXT("Shift_Signed")));
        }
        if(!workplace){
            site.Playback=true;
            site.Update(Pos(Script,TEXT("focus")),n,0,0.,0.,0,true);
            Mute(p);
            for(auto& t:List(Script,TEXT("hideActors")))Mute(site.Find(t->AsString()));
            Camera=site.World->SpawnActor<ACameraActor>();
            if(!Camera.IsValid()){End(site,pc,p);return false;}
            Camera->GetCameraComponent()->bConstrainAspectRatio=false;
            pc->SetViewTarget(Camera.Get());
        }
        for(auto& el:List(Script,TEXT("players"))){
            auto& a=CastList.AddDefaulted_GetRef();
            a.Spawn(site,Lot,el->AsObject(),DataFile);
            int duty=Num(el->AsObject(),TEXT("duty"),-1);
            if(workplace&&DataFile.Legal(duty,a.Stride)){a.First=duty;a.Duty=true;}
        }
        for(auto& el:List(Script,TEXT("items"))){
            const JO desc=el->AsObject();
            if(Yes(desc,workplace?TEXT("incidentOnly"):TEXT("preparation")))continue;
            FilmProp r;
            const int meshId=Num(desc,TEXT("mesh"),-1);
            const FString k=Str(desc,TEXT("key"));
            if(workplace&&Real(desc,TEXT("begin"))>Real(Child(Script,TEXT("before")),TEXT("last")))continue;
            r.Key=k;
            r.Person=Num(desc,TEXT("person"),-1);
            r.Remain=Yes(desc,TEXT("remain"));
            r.Safe=Num(desc,TEXT("retire"),-1);
            if(!DataFile.Legal(r.Safe,10))r.Safe=-1;
            r.Reply=Num(desc,TEXT("reply"),-1);
            if(!DataFile.Legal(r.Reply,10))r.Reply=-1;
            if(meshId>=0) {
                JO shape=Item(All,TEXT("meshes"),meshId);
                if(!shape)continue;
                Surface part;part.Read(shape);
                if(part.CrewLabel)continue;
                if(!Lot.Build(part)){UE_LOG(LogTemp,Warning,TEXT("SF_SHOT_PART %s"),*k);continue;}
                r.Mesh=part.Mesh;
                if(Num(desc,TEXT("links"))>0){
                    auto strip=MakeShared<FlexTrack>();
                    if(strip->Init(desc,part.Mesh,DataFile))r.Flex=strip;
                    else UE_LOG(LogTemp,Warning,TEXT("SF_CURVE_MISSING %s"),*k);
                }
                if(Num(desc,TEXT("vfx"),-1)>=0){
                    auto* flame=Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldPlume"));
                    r.Type=Real(desc,TEXT("vfx"));
                    r.Seed=Real(desc,TEXT("seed"));
                    if(flame){
                        r.Plume=Lot.Res.Keep(UMaterialInstanceDynamic::Create(flame,Lot.Root));
                        part.Mesh->SetMaterial(0,r.Plume);
                    }else UE_LOG(LogTemp,Warning,TEXT("SF_SHOT_FX_FAILED"));
                }
            }else if(Real(desc,TEXT("power"))>0.){
                auto* lamp=NewPart<UPointLightComponent>(Lot.Root,Pos(desc));
                lamp->SetCastShadows(false);
                lamp->SetLightColor(Color(float(N(List(desc,TEXT("color")),0)),float(N(List(desc,TEXT("color")),1)),float(N(List(desc,TEXT("color")),2))));
                lamp->SetAttenuationRadius(float(Real(desc,TEXT("radius"),291.)));
                lamp->SetIntensity(0.f);
                lamp->RegisterComponent();
                r.Mesh=lamp;r.Lamp=lamp;r.Power=Real(desc,TEXT("power"));
            }else {
                for(auto& s:site.Model)if(s.Key==k){
                    if(!s.Mesh)site.Build(s);
                    r.Mesh=s.Mesh;break;
                }
                r.Existing=true;
            }
            if(!r.Mesh){UE_LOG(LogTemp,Warning,TEXT("SF_SHOT_MISSING %s"),*k);continue;}
            r.Before=r.Mesh->IsVisible();
            r.Original=r.Mesh->GetRelativeTransform();
            r.Sample=Num(desc,TEXT("data"),-1);
            int duty=Num(desc,TEXT("duty"),-1);
            if(workplace&&DataFile.Legal(duty,10)){r.Sample=duty;r.Duty=true;}
            if(!DataFile.Legal(r.Sample,10))r.Sample=-1;
            r.Delta=r.Original.GetLocation()-Pos(desc,TEXT("pivot"));
            r.Start=Real(desc,TEXT("begin"));r.End=Real(desc,TEXT("end"),Total+2.);
            Props.Add(r);
        }
        if(workplace){UE_LOG(LogTemp,Display,TEXT("SF_PREVENT_BEGIN id=%d props=%d actors=%d"),n,Props.Num(),CastList.Num());}
        else {UE_LOG(LogTemp,Display,TEXT("SF_REPLAY_BEGIN id=%d dur=%.2f props=%d actors=%d"),n,Total,Props.Num(),CastList.Num());}
        return true;
    }
    void Render(Site& site,APlayerController* pc)
    {
        if(!On||!Camera.IsValid())return;
        const double frame=Clock*Real(Script,TEXT("fps"),30.);
        int track=Num(Script,TEXT("camera"));
        int j=FMath::Clamp(FMath::FloorToInt(frame),0,DataFile.Frames-1);
        int cut=0;
        const auto& breaks=List(Script,TEXT("cuts"));
        while(cut<breaks.Num() && Clock>=N(breaks,cut))++cut;
        int next=FMath::Min(DataFile.Frames-1,j+1);
        if(cut<breaks.Num() && FMath::RoundToInt(N(breaks,cut)*30.)==next)next=j;
        double values[7];
        for(int i=0;i<7;++i)values[i]=FMath::Lerp(double(DataFile.Values[track+j*7+i]),double(DataFile.Values[track+next*7+i]),FMath::Clamp(frame-j,0.,1.));
        Eye=V(values[0],values[1],values[2]);LookAt=V(values[3],values[4],values[5]);
        Camera->SetActorLocationAndRotation(site.Origin+Eye,(LookAt-Eye).Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
        Camera->GetCameraComponent()->SetFieldOfView(float(values[6]));
        if(pc->GetViewTarget()!=Camera.Get())pc->SetViewTarget(Camera.Get());
        if(cut!=LastCut){pc->PlayerCameraManager->SetGameCameraCutThisFrame();LastCut=cut;}
        const double action=ActionTime();
        const double step=action*Real(Script,TEXT("fps"),30.);
        for(auto& actor:CastList)actor.Play(DataFile,action,step);
        for(auto& item:Props)item.Drive(DataFile,action,step,0.,0.,false,&Eye);
    }
};
}
