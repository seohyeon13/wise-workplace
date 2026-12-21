// Production clips use the same skinned crew, scene coordinates and contact
// points as incident playback. A single clock drives the people, parts and HMI.
namespace SF {
struct ProcessProp
{
    int Mesh=-1,Sample=-1;
    double Begin=0.,End=1.e7;
    bool FollowsHands=false;
};
struct DisplayCycle
{
    TArray<int> Normal,Stopped;
    int Screen=-1;
};
struct ProcessCell
{
    JO Script;
    V At=V::ZeroVector;
    int Case=0,Far=0,Stage=0,Done=0,Filter=0;
    double Period=13.,Frame=0.,Offset=0.,LastEval=-2.;
    double Retreat=0.,Rest=0.,LastSample=0.,HoldSince=0.;
    FString Code,Role;
    bool Live=false,Requested=false,Holding=false,Broken=false;
    TakeBuffer Samples;
    TArray<FilmActor> People;
    TArray<ProcessProp> Props;
    TArray<DisplayCycle> Displays;
    TArray<double> Times;
    TArray<FString> States;
    // In the original press hall the baked actors already animate, including
    // detours by carriers. Bound views read their clocks and actual sockets.
    TWeakObjectPtr<USkeletalMeshComponent> Machine;
    Name Hitch=NAME_None;
    bool Mounted=false;
    TArray<int32> CutFrame,CutView;
    void Mount(USkeletalMeshComponent* rig)
    {
        Machine=rig;
        Mounted=true;
        Samples.Frames=FMath::RoundToInt(Period*30.)+1;
        const FString target=Str(Script,TEXT("follow"));
        if(!target.IsEmpty())Hitch=FName(*target);
        for(auto& cut:List(Script,TEXT("cuts"))){
            auto& row=cut->AsArray();
            CutFrame.Add(int(N(row,0)));
            CutView.Add(int(N(row,1)));
        }
    }
    double SourceFrame()const
    {
        return Machine.IsValid()?FMath::Fmod(double(Machine->GetPosition()),Period)*30.:0.;
    }
    int Director(double frame) const
    {
        for(int i=CutFrame.Num()-1;i>=0;--i)if(frame>=CutFrame[i])return CutView[i];
        return 0;
    }
    void Follow()
    {
        Live=Machine.IsValid()&&Machine->GetOwner()&&!Machine->GetOwner()->IsHidden();
        Requested=Live;
        if(!Live)return;
        if(!Hitch.IsNone()){
            const V point=Machine->GetSocketLocation(Hitch);
            At=V(point.X,point.Y,0.);
        }
        Frame=SourceFrame();
        Stage=0;
        while(Times.IsValidIndex(Stage+1)&&Frame>=Times[Stage+1])++Stage;
    }
    void Read(Site& site,const JO& row,const TMap<FString,int>& meshes)
    {
        Script=row;
        At=Pos(row);Case=Num(row,TEXT("number"));Filter=Num(row,TEXT("mask"));
        Far=Num(row,TEXT("far"),4380);
        Period=FMath::Max(1.,Real(row,TEXT("period"),13.));
        Offset=Real(row,TEXT("phase"));
        Code=Str(row,TEXT("code"));
        Role=Str(row,TEXT("job"));
        for(auto& item:List(row,TEXT("marks"))){
            auto& values=item->AsArray();
            Times.Add(N(values,0));
            States.Add(values.Num()>1?values[1]->AsString():FString());
        }
        auto bind=[&](const FString& key)->int{
            if(auto* id=meshes.Find(key)){
                site.Model[*id].Controlled=true;
                return *id;
            }
            UE_LOG(LogTemp,Warning,TEXT("SF_WORK_MISSING %s"),*key);
            return -1;
        };
        for(auto& item:List(row,TEXT("props"))){
            const JO prop=item->AsObject();
            const int index=bind(Str(prop,TEXT("key")));
            if(site.Model.IsValidIndex(index)&&site.Model[index].CrewLabel)continue;
            auto& r=Props.AddDefaulted_GetRef();
            r.Mesh=index;
            r.Sample=Num(prop,TEXT("data"),-1);
            r.FollowsHands=Yes(prop,TEXT("follow"));
            r.Begin=Real(prop,TEXT("begin"));r.End=Real(prop,TEXT("end"));
        }
        for(auto& item:List(row,TEXT("monitor"))){
            auto& d=Displays.AddDefaulted_GetRef();
            for(auto& k:List(item->AsObject(),TEXT("stages")))d.Normal.Add(bind(k->AsString()));
            for(auto& k:List(item->AsObject(),TEXT("hold")))d.Stopped.Add(bind(k->AsString()));
        }
    }
    FString Task()const
    {
        if(Holding)return Done==0?TEXT("작업 중지 및 대기"):TEXT("조치 결과 확인");
        return States.IsValidIndex(Stage)?States[Stage]:FString();
    }
    bool Begin(Site& site,FArchive* file)
    {
        const int index=Num(Script,TEXT("offset"));
        const int samples=Num(Script,TEXT("samples"));
        Samples.Frames=Num(Script,TEXT("frames"));
        if(!file||index<4||samples<=0||samples>6700000||int64(index)+int64(samples)*4>file->TotalSize()
              ||Samples.Frames<2||Samples.Frames>3000)return false;
        file->Seek(index);
        Samples.Values.SetNumUninitialized(samples);
        file->Serialize(Samples.Values.GetData(),samples*4);
        if(file->IsError())return false;
        for(auto& a:List(Script,TEXT("players")))People.AddDefaulted_GetRef().Spawn(site,site,a->AsObject(),Samples);
        for(auto& p:Props)if(!Samples.Legal(p.Sample,10))return false;
        LastEval=-3.;
        Live=true;
        return true;
    }
    void Hide(Site& site,int index)
    {
        if(!site.Model.IsValidIndex(index))return;
        auto& s=site.Model[index];
        if(s.Mesh&&s.Mesh->IsVisible())s.Mesh->SetVisibility(false);
    }
    void Drop(Site& site,int index)
    {
        if(!site.Model.IsValidIndex(index))return;
        auto& s=site.Model[index];
        if(s.Mesh){s.Mesh->DestroyComponent();s.Mesh=nullptr;}
    }
    UProceduralMeshComponent* Show(Site& site,int index)
    {
        if(!site.Model.IsValidIndex(index))return nullptr;
        auto& s=site.Model[index];
        if(!s.Mesh&&!site.Build(s))return nullptr;
        if(!s.Mesh->IsVisible())s.Mesh->SetVisibility(true);
        return s.Mesh;
    }
    void Release(Site& site)
    {
        for(auto& a:People)if(IsValid(a.Body))a.Body->DestroyComponent();
        for(auto& p:Props)Drop(site,p.Mesh);
        for(auto& d:Displays){
            for(int k:d.Normal)Drop(site,k);
            for(int k:d.Stopped)Drop(site,k);
            d.Screen=-1;
        }
        People.Reset();Samples.Values.Empty();
        Live=false;
    }
    void Drive(Site& site,const V& eye,FArchive* file,int active,int flags,double time,double rate,double fixed)
    {
        if(Mounted){Follow();return;}
        if(Broken)return;
        const bool onSite=Case&&Case==active;
        const bool halt=onSite&&(flags&STOP)&&(!Filter||(flags&Filter));
        const int completed=onSite?FPlatformMath::CountBits(uint32(flags&79)):0;
        const bool change=halt!=Holding||completed!=Done;
        if(halt&&!Holding){HoldSince=time;LastSample=Frame;}
        Holding=halt;
        Done=completed;
        const double d2=V::DistSquared(eye,At);
        const bool visible=d2<=FMath::Square(double(Far));
        if(!visible){
            if(Live){
                if(d2>FMath::Square(double(Far)+1094.))Release(site);
                else if(Requested){
                    for(auto& a:People)if(a.Body)a.Body->SetVisibility(false);
                    for(auto& p:Props)Hide(site,p.Mesh);
                    for(auto& d:Displays)Hide(site,d.Screen);
                }
            }
            Requested=false;return;
        }
        if(!Live&&!Begin(site,file)){
            UE_LOG(LogTemp,Warning,TEXT("SF_WORK_BAD %s"),*Code);
            Release(site);Broken=true;return;
        }
        const double hz=d2>FMath::Square(2750.)?8.:d2>FMath::Square(1650.)?15.:60.;
        if(!change&&Requested&&time>=LastEval&&time-LastEval<.97/hz&&fixed<0.)return;
        Requested=true;LastEval=time;
        const double step=(Samples.Frames-1)/Period;
        double f=FMath::Fmod(time*rate+Offset,Period)*step;
        if(fixed>=0.)f=fixed*30.;
        if(Holding){
            // Production holds its exact load. Hands retract over a short
            // physical pause. Do not advance the mechanism through a stop.
            Frame=LastSample;
            Retreat=Ease((time-HoldSince-.08)/.72);
            Rest=(.5-.5*FMath::Cos((time-HoldSince)*1.79))*6.;
        }else {Frame=f;Retreat=0.;Rest=0.;}
        Stage=0;
        while(Times.IsValidIndex(Stage+1)&&Frame>=Times[Stage+1])++Stage;
        for(auto& a:People)a.Play(Samples,Frame/30.,Frame,Retreat,Rest);
        for(auto& p:Props){
            if(Frame<p.Begin||Frame>=p.End){Hide(site,p.Mesh);continue;}
            if(auto* mesh=Show(site,p.Mesh)){
                FTransform x=Samples.Sample(p.Sample,Frame,10,true);
                if(p.FollowsHands&&Retreat>0.)x.BlendWith(Samples.Sample(p.Sample,Rest,10,true),Retreat);
                mesh->SetRelativeTransform(x);
            }
        }
        for(auto& d:Displays){
            auto& keys=Holding?d.Stopped:d.Normal;
            if(keys.IsEmpty())continue;
            const int next=keys[FMath::Clamp(Holding?Done:Stage,0,keys.Num()-1)];
            if(d.Screen!=next){Hide(site,d.Screen);d.Screen=next;}
            Show(site,d.Screen);
        }
    }
};
struct WorkFloor
{
    TArray<ProcessCell> Cells;
    TUniquePtr<FArchive> Stream;
    double Clock=0.,Scrub=-1.;
    void ReadPress(Site& site,const TMap<FString,int>& indices)
    {
        if(site.Zone!=0)return;
        const auto press=Json(Data(TEXT("PressWatch.json")));
        if(!press){UE_LOG(LogTemp,Warning,TEXT("SF_PRESS_NO_VIEWS"));return;}
        TMap<FString,USkeletalMeshComponent*> rigs;
        for(TActorIterator<AActor> it(site.World.Get());it;++it){
            auto* mesh=it->FindComponentByClass<USkeletalMeshComponent>();
            if(!mesh||!mesh->GetSkeletalMeshAsset()||mesh->GetAnimationMode()!=EAnimationMode::AnimationSingleNode)continue;
            const FString key=mesh->GetSkeletalMeshAsset()->GetName();
            if(key.StartsWith(TEXT("SK_Shift"))||key.StartsWith(TEXT("SK_Dock")))rigs.Add(key,mesh);
        }
        for(auto& v:List(press,TEXT("press"))){
            const JO row=v->AsObject();
            auto* rig=rigs.FindRef(Str(row,TEXT("clip")));
            if(!rig){
                UE_LOG(LogTemp,Warning,TEXT("SF_PRESS_NO_CLIP %s"),*Str(row,TEXT("clip")));
                continue;
            }
            auto& c=Cells.AddDefaulted_GetRef();
            c.Read(site,row,indices);
            c.Mount(rig);
            c.Follow();
            UE_LOG(LogTemp,Display,TEXT("SF_PRESS_MONITOR %s rig=%s t=%.2f visible=%d"),*c.Code,*Str(row,TEXT("clip")),c.Frame/30.,c.Live);
        }
    }
    void Open(Site& site)
    {
        Stream.Reset();Cells.Empty();Clock=0.;Scrub=-1.;
        const auto& rows=List(site.Graph,TEXT("cells"));
        if(site.CellIds.IsEmpty()&&site.Zone!=0)return;
        Stream.Reset(IFileManager::Get().CreateFileReader(*Data(site.Label+TEXT(".shift"))));
        ANSICHAR header[4]={};
        if(Stream&&Stream->TotalSize()>=4)Stream->Serialize(header,4);
        if(FMemory::Memcmp(header,"SFW1",4)){UE_LOG(LogTemp,Error,TEXT("SF_WORK_FILE %s"),*site.Label);return;}
        TMap<FString,int> indices;
        for(int i=0;i<site.Model.Num();++i)indices.Add(site.Model[i].Key,i);
        for(int i:site.CellIds)if(rows.IsValidIndex(i))Cells.AddDefaulted_GetRef().Read(site,rows[i]->AsObject(),indices);
        ReadPress(site,indices);
        UE_LOG(LogTemp,Display,TEXT("SF_WORK_READY %s cells=%d"),*site.Label,Cells.Num());
    }
    void Tick(Site& site,const V& eye,int active,int flags,double delta)
    {
        Clock+=FMath::Min(delta,.12);
        for(auto& c:Cells)c.Drive(site,eye,Stream.Get(),active,flags,Clock,1.,Scrub);
    }
};
}
