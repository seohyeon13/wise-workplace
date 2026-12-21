// Dynamic field divisions. Contacts load independently of render LOD so a floor
// never disappears under a character or during the gate transfer.
namespace SF
{
struct PackedVertex
{
    float p[3];
    int8 n[4];
    float uv[2];
    uint16 a[6];
};
static_assert(sizeof(PackedVertex)==36);
struct Surface
{
    FString Key;
    UMaterialInstanceDynamic* Wake=nullptr;
    V Stern=V::ZeroVector;
    V At=V::ZeroVector,Center=V::ZeroVector,Half=V::ZeroVector,Vector=V::ZeroVector;
    int64 Offset=0,Bytes=0;
    int Far=0,Motion=0,Axis=0;
    double Period=0.,Phase=0.;
    // Belts, rollers and fans keep a local shaft clock. Switching the
    // supply changes angular velocity, never the pose at which they stop.
    int Motor=0,Brake=0,Enable=0;
    double Ramp=1.,Shaft=0.,Velocity=-1.,LastSample=-1.;
    double DropAt=-1.,ExitSpeed=0.;
    Condition If;
    bool Shadow=true,Controlled=false,Inventory=false,CrewLabel=false;
    UProceduralMeshComponent* Mesh=nullptr;
    double DistanceTo(const V& p) const {return ((p-Center).GetAbs()-Half).ComponentMax(V::ZeroVector).Size();}
    void Read(const JO& row)
    {
        Key=Str(row,TEXT("key"));
        // Older scene packs carry separate vest lettering. Keep their mesh indices
        // for animation tracks, but never instantiate these decorative surfaces.
        CrewLabel=Key.Contains(TEXT(" · vest "))||Key.Contains(TEXT(" · 명찰 "))||
            Key.Contains(TEXT(" : team patch "))||Key.Contains(TEXT(" / 소속 표찰 "));
        if(CrewLabel)Controlled=true;
        At=Pos(row);
        Center=Pos(row,TEXT("center"));
        Half=Pos(row,TEXT("extent"));
        Offset=Num(row,TEXT("offset"));
        Bytes=Num(row,TEXT("bytes"));
        Far=Num(row,TEXT("far"));
        If.Read(List(row,TEXT("state")));
        Shadow=Yes(row,TEXT("shadow"));
        const JA& m=List(row,TEXT("motion"));
        if(m.Num()>=7){
            Motion=int(N(m,0));Axis=int(N(m,1));Period=N(m,2);Phase=N(m,3);
            Vector=Vec(m,4);
            if(m.Num()>=11){Motor=int(N(m,7));Brake=int(N(m,8));Enable=int(N(m,9));Ramp=FMath::Max(.04,N(m,10));}
        }
    }
    void Animate(double T,int selected,int flags)
    {
        if(Controlled||!Motion)return;
        if(Motor){
            const bool use=Motor==selected;
            const bool enabled=(!use||!(flags&Brake))&&(!Enable||!use||(flags&Enable)==Enable);
            const double speed=(enabled&&(Motion!=7||use))?1.:0.;
            if(Velocity<0.){
                Velocity=speed;
                Shaft=T*speed;
                LastSample=T;
            }
            const double dt=FMath::Clamp(T-LastSample,0.,.22);
            const double next=FMath::FInterpConstantTo(Velocity,speed,dt,1./Ramp);
            if(Motion!=7)Shaft+=(next+Velocity)*.5*dt;
            Velocity=next;
            LastSample=T;
            T=Shaft;
        }
        // Visibility from the district is independent of the short gap
        // between two emissions. An idle stream still has to sample its clock.
        if(!Mesh||!((Motion==11||Motion==12)?Mesh->GetVisibleFlag():Mesh->IsVisible()))return;
        if(Motion==7||Motion==8){
            const V dir=Vector.GetSafeNormal();
            // The gauge returns to its own mechanical rest. The small wave
            // is driven by shaft time and dies out with the matching motor.
            const double run=Motion==8?Period+3.7*FMath::Sin(Shaft*1.71+Phase)+
                1.23*FMath::Sin(Shaft*5.13+Phase*.3):Period;
            if(!dir.IsNearlyZero())Mesh->SetRelativeRotation(FQuat(dir,FMath::DegreesToRadians(run*Velocity)));
        }else if(Motion==1){
            const double deg=FMath::Fmod(Period*T+Phase,360.);
            const V dir=Axis==0?V::ForwardVector:Axis==1?V::RightVector:V::UpVector;
            Mesh->SetRelativeRotation(FQuat(dir,FMath::DegreesToRadians(deg)));
        } else {
            const double f=T/FMath::Max(.001,Period)+Phase;
            const double x=f-FMath::FloorToDouble(f);
            if(Motion==11){
                // S12. The nip controls release times only. Once a chip is
                // free its spin and fall use wall time, even as the motor
                // winds down. Each cluster ends just under the scrap bed.
                const double age=x*Period;
                const double flight=FMath::Sqrt(FMath::Max(.001,-Vector.Z)/490.5);
                if(Velocity>=.9999)DropAt=LastSample-age;
                else if(Velocity>0.){
                    // A new phase can start under residual rotation. An old
                    // release must never resume just because the belt stops.
                    const double release=LastSample-age/Velocity;
                    if(release>DropAt+Period*.61)DropAt=release;
                }
                const double dt=Velocity>=.9999?age:(DropAt>=0.?LastSample-DropAt:Period);
                const bool inAir=dt>=0. && dt<flight;
                if(Mesh->bHiddenInGame==inAir)Mesh->SetHiddenInGame(!inAir);
                if(inAir){
                    const V offset(Vector.X*dt,Vector.Y*dt,-490.5*dt*dt);
                    const FQuat tumble(V::ForwardVector,FMath::DegreesToRadians(double(Axis)*dt));
                    Mesh->SetRelativeLocationAndRotation(At+offset,tumble);
                }
                return;
            }
            if(Motion==12){
                // S12 flotation line. Each raft has one continuous pass
                // from under the infeed hood up to the perforated weir.
                // After the current has carried the chips over the crest,
                // draining and falling use elapsed time even after a stop.
                const double age=x*Period;
                const double rate=Vector.Y/(Period-.35);
                const double over=(Vector.Y-Axis)/rate;
                const double chute=double(Axis)/rate;
                const double spin=Phase*UE_DOUBLE_TWO_PI;
                if(age<over)DropAt=-1.;
                else if(DropAt<0.||Velocity>=.9999)DropAt=LastSample-(age-over);
                // At level start a raft can already be over the lip. Its
                // crest time can legitimately predate the first clock sample.
                const double drained=age<over?0.:(Velocity>=.9999?age-over:FMath::Max(0.,LastSample-DropAt));
                const double t=FMath::Max(0.,drained-chute);
                const double ramp=FMath::Min(1.,drained/chute);
                const double run=FMath::Min(over,age);
                const double y=rate*(run+drained);
                const double eddy=Ease((over-run)/1.11);
                const double dx=Vector.X*eddy*(.57*FMath::Sin(2.18*run+spin)+.43*FMath::Sin(.71*run-spin));
                const double swell=.176*eddy*FMath::Sin(6.93*run+spin);
                const double z=swell+Vector.Z*(ramp+t/chute)-490.5*t*t;
                const bool overBed=z<-38.;
                if(Mesh->bHiddenInGame!=overBed)Mesh->SetHiddenInGame(overBed);
                if(!overBed){
                    const double slope=FMath::Atan2(Vector.Z,double(Axis));
                    const FQuat tilt(V::ForwardVector,slope*Ease(ramp*4.)-.79*t);
                    const FQuat turn(V::UpVector,.16*eddy*FMath::Sin(1.34*run-spin));
                    Mesh->SetRelativeLocationAndRotation(At+V(dx,y,z),tilt*turn);
                }
                return;
            }
            if(Motion==13){
                // Short wavelets trail each paddle. As the shaft slows they
                // flatten into the continuous water surface.
                const double t=UE_DOUBLE_TWO_PI*x;
                const double crest=.5-.5*FMath::Cos(t);
                const V wave(Vector.X*FMath::Sin(t),Vector.Y*crest,
                             Vector.Z*crest-1.83*(1.-Velocity));
                Mesh->SetRelativeLocation(At+wave);
                return;
            }
            if(Motion==9||Motion==10){
                // One clock drives the bead still hanging from its lip
                // and the free droplet. Gravity is in the world's cm/s².
                const double t=x*Period;
                if(Motion==9){
                    const double fall=FMath::Sqrt(FMath::Max(.001,-Vector.Z)/490.5);
                    const double a=FMath::Min(fall,t);
                    const double k=Ease((fall-t)/.016)*Ease(t/.014);
                    Mesh->SetRelativeLocation(At+V(Vector.X*a,Vector.Y*a,-490.5*a*a));
                    const double stretch=1.+.47*(1.-Ease(t/.091))+.078*FMath::Sin(63.*t);
                    Mesh->SetRelativeScale3D(V(k,k,k*stretch).ComponentMax(V(.0001)));
                }else{
                    const double a=Ease(x/.94);
                    const double width=.29+.71*a;
                    Mesh->SetRelativeScale3D(V(width,width,.24+.88*a+.17*Ease((x-.78)/.22)));
                }
                return;
            }
            if(Motion==6){
                // Pieces leave the head pulley with belt velocity and drop
                // under gravity inside the bin. The return is under the infeed.
                double travel=Vector.X*x;
                if(travel<=Vector.Y)DropAt=-1.;
                else if(DropAt<0.){
                    ExitSpeed=FMath::Max(61.,Velocity*Vector.X/Period);
                    DropAt=FMath::Max(0.,LastSample-(travel-Vector.Y)/ExitSpeed);
                }
                const double flight=DropAt<0.?0.:FMath::Max(0.,LastSample-DropAt);
                if(DropAt>=0.)travel=Vector.Y+ExitSpeed*FMath::Min(.49,flight)+23.*FMath::Min(1.,flight*2.);

                const double fall=FMath::Min(Vector.Z,490.*flight*flight);
                Mesh->SetRelativeLocationAndRotation(At+V(travel,0.,-fall),Rot(-FMath::Min(128.,flight*218.),0.,0.));
                return;
            }
            const double alpha=Motion==2?.5-.5*FMath::Cos(x*UE_DOUBLE_TWO_PI):Motion==3?x:Motion==4?Ease(x*2.)*(1.-Ease((x-.65)/.33)):Ease(FMath::Clamp((x-.12)/.30,0.,1.))-Ease(FMath::Clamp((x-.58)/.32,0.,1.));
            Mesh->SetRelativeLocation(At+Vector*alpha);
            if(Wake){
                // Drive foam and waves from exactly the tug's local transform.
                const V mark=Stern+Vector*alpha;
                const double ramp=Ease(FMath::Min(x,1.-x)*17.);
                Wake->SetVectorParameterValue(TEXT("Voyage"),Color(float(mark.X),float(mark.Y),float(ramp),1.f));
            }
        }
    }
};
struct Collider
{
    UBoxComponent* Box=nullptr;
    Condition If;
    bool Live=false;
    void Switch(bool active)
    {
        if(active==Live || !Box)return;
        Live=active;
        Box->SetCollisionEnabled(active?ECollisionEnabled::QueryOnly:ECollisionEnabled::NoCollision);
    }
};
struct Person
{
    // Wrist scanners, inspection tablets and their fingertips share one take.
    // At is always the centre between the boots, even for an off-centre segment.
    V At=V::ZeroVector,Footprint=V::ZeroVector;
    FString Key,Task;
    double Yaw=0.,Phase=0.,Size=1.,Time=0.,Angle=0.,Base=0.;
    int Story=0,Alt=0,Uniform=0,Patch=-1;
    UBoxComponent* Body=nullptr;
    bool Port=false,Chief=false,Patrol=false;
    USkeletalMeshComponent* Rig=nullptr;
    void Read(const JO& row,int idx)
    {
        At=Pos(row);Yaw=Real(row,TEXT("yaw"));Key=Str(row,TEXT("name"));
        Task=Str(row,TEXT("job"));Story=Num(row,TEXT("story"));Alt=Num(row,TEXT("alt"));
        Phase=FMath::Fmod((idx+1)*1.73069,6.84);
        Port=Str(row,TEXT("team"))==TEXT("Dock");
        Size=Real(row,TEXT("scale"),1.);
        Chief=Task==TEXT("Lead");
        Patrol=Task==TEXT("Patrol");
        Patch=Num(row,TEXT("patch"),-1);
        if(Chief||Task==TEXT("Tablet"))Uniform=3;
        else if(Patrol||Task==TEXT("Check"))Uniform=2;
        else if(Task==TEXT("Scan"))Uniform=1;
        else if(Task==TEXT("Clerk")&&Alt==1)Uniform=1;
        if(Uniform==3)Base=197.;
        if(Uniform==2&&!Patrol){Base=4.;Footprint=V(92.,-93.,0.);}
        if(Uniform==1){Base=209.;Footprint=V(-89.,-176.,0.);}
        Angle=Yaw;
    }
    bool Show(int selected) const {return !Story||selected==Story;}
    V Pivot() const {return At-Rot(0,Angle-Base,0).RotateVector(Size*Footprint);}
    void Pose(double T,double Dt,V player,int selected,int flags,int talk)
    {
        if(!Rig)return;
        const bool nearby=Range(player,At,468.,173.);
        const bool engaging=Story==selected && Story && nearby;
        const bool greet=engaging && talk==(Chief?2:1);
        const bool work=Story && !Chief && !engaging && !(flags&STOP);
        const bool look=(engaging && (greet || (Chief?Range(player,At,266.,138.):!(flags&STOP))))|| (nearby && Task==TEXT("Clerk"));
        double dir=Yaw;
        if(work&&!look)dir+=Chief?0.:-122.;
        if(look)dir=(player-At).Rotation().Yaw;
        // Ease into a conversation without sliding a baked wrist motion in space.
        const double turn=FMath::UnwindDegrees(dir-Angle);
        const double rate=FMath::Clamp(FMath::Abs(turn)*5.,14.,110.);
        if(FMath::Abs(turn)>.115){
            Angle+=FMath::Clamp(turn,-Dt*rate,Dt*rate);
            Rig->SetRelativeLocationAndRotation(Pivot(),Rot(0,Angle-Base,0));
        }
        double t=T*(1.+.023*FMath::Sin(Phase))+Phase+Alt*1.23;
        double action=FMath::Fmod(t,6.98);
        if(Uniform==3){
            // The original 120 second recording includes nine different checks.
            action=FMath::Fmod(t+Phase*13.,120.);
        }else if(Patrol){
            action=FMath::Fmod(t+Phase*17.,120.);
        }else if(Uniform){
            // Only use the stationary part between the final plant and departure.
            const double start=Uniform==1?6.145:6.12;
            const double finish=Uniform==1?11.58:12.51;
            double l=finish-start;
            const double t0=FMath::Fmod(t,l+.66);
            // A quick reader tap is followed by a slower scan. Match the
            // stationary ends over a few frames before the following read.
            action=t0<=l?start+t0:finish;
        }else{
            const double f=FMath::Fmod(t,12.6);
            if(!look && !Story){
                if(Task==TEXT("Direct") && f<1.49)action=34.5+f;
                if((Task==TEXT("Clerk")||Task==TEXT("Signal")) && f<1.796)action=32.66667+f;
                if(Task==TEXT("Panel") && f<1.095)action=36.03333+f;
            }
            if(greet && Time<1.49)action=34.5+Time;
        }
        Time=greet?Time+Dt:0.;
        Rig->SetPosition(float(action),false);
    }
};
struct Point
{
    V At=V::ZeroVector;
    double Yaw=0.;
    FString Caption;
    Point()=default;
    explicit Point(const JO& o):At(Pos(o)),Yaw(Real(o,TEXT("yaw"))),Caption(Str(o,TEXT("text"))){}
    Point(V V0,double Y,FString C):At(V0),Yaw(Y),Caption(MoveTemp(C)){}
};
struct Site
{
    TWeakObjectPtr<UWorld> World;
    V Origin=V::ZeroVector;
    FString Label;
    JO Graph;
    AActor* Root=nullptr;
    TArray<TWeakObjectPtr<AActor>> Extra;
    TArray<Surface> Model;
    TArray<Collider> Bodies;
    TArray<Person> Crowd;
    TArray<UMaterialInterface*> Palette;
    TMap<FString,Point> Spots;
    TMap<int,JO> Jobs;
    TMap<int,FString> Doors;
    TMap<FString,TWeakObjectPtr<AActor>> Actors;
    TMap<FString,UStaticMesh*> Shapes;
    TUniquePtr<FArchive> Reader;
    KeepAssets Res;
    UTexture2D* Chart=nullptr;
    UMaterialInstanceDynamic* Sea=nullptr;
    USkeletalMesh* WorkSuit[4]={};
    UAnimSequence* Take[4]={};
    int LastCase=-2,LastFlags=-2,Index=0,Quads=0;
    int64 UploadedVertices=0;
    bool Yard=false,Playback=false;
    int Zone=-1;
    JO Layout;
    TArray<int32> CellIds;
    V2 Middle=V2::ZeroVector;
    double Span=40000.,LastTick=-1.;
    uint64 Ticks=0;
    V PreviousEye=V::ZeroVector;
    void Clear()
    {
        if(IsValid(Root))Root->Destroy();
        for(auto& p:Extra)if(p.IsValid())p->Destroy();
        PressDetails.Reset();Exterior.Reset();DistantLevel.Reset();
        Extra.Reset();Model.Reset();Bodies.Reset();Crowd.Reset();Root=nullptr;Reader.Reset();
        Actors.Reset();Shapes.Reset();Res.Items.Reset();Spots.Reset();Doors.Reset();Jobs.Reset();
        Palette.Reset();Graph.Reset();Chart=nullptr;Sea=nullptr;
        for(int j=0;j<4;++j){WorkSuit[j]=nullptr;Take[j]=nullptr;}
        Quads=0;UploadedVertices=0;LastCase=-2;LastFlags=-2;Index=0;LastTick=-1.;Ticks=0;
    }
    // These sets belong to a single loaded district. Mask rendering for
    // this view only. Never change physics, skeletal pose or quest visibility.
    TSet<FPrimitiveComponentId> PressDetails,Exterior,DistantLevel;
    void Classify(AActor* actor)
    {
        if(!actor || (!actor->IsA<AStaticMeshActor>() && !actor->IsA<ASkeletalMeshActor>()))return;
        auto* mesh=actor->FindComponentByClass<UMeshComponent>();
        if(!mesh||!mesh->IsRegistered())return;
        const auto id=mesh->GetPrimitiveSceneId();
        if(Yard){
            if(FMath::Abs(actor->GetActorLocation().X)<150000.)DistantLevel.Add(id);
            return;
        }
        if(actor->ActorHasTag(TEXT("Campus"))){
            // Door leaves, small lights and entrance stairs may still be
            // visible from the aisle. Keep those in the view at all times.
            const V q=actor->GetActorLocation();
            if(FMath::Abs(q.X)>1580.||FMath::Abs(q.Y)>2280.)Exterior.Add(id);
            return;
        }
        const auto& box=mesh->Bounds;
        if(FMath::Abs(box.Origin.X)<1190. && FMath::Abs(box.Origin.Y)<1990. &&
           box.Origin.Z<520. && box.BoxExtent.X<1100. && box.BoxExtent.Y<1700.)
            PressDetails.Add(id);
    }
    void CullView(FSceneView& view)const
    {
        const V eye=view.ViewMatrices.GetViewOrigin()-Origin;
        if(Yard){
            view.HiddenPrimitives.Append(DistantLevel);
            return;
        }
        // The original press floor is enclosed by opaque walls. Avoid
        // submitting its equipment and workers from the other end of campus.
        const double x=FMath::Abs(eye.X),y=FMath::Abs(eye.Y);
        if((x>3600.||y>4530.)&&eye.Z<610.){
            view.HiddenPrimitives.Append(PressDetails);
            return;
        }
        if(x>1070.||y>1800.||eye.Z>515.||eye.Z<12.)return;
        // A visible portal always keeps the outdoor view, even while opening.
        for(double side:{-1.,1.}){
            if(view.ViewFrustum.IntersectBox(Origin+V(side*1177.,1100.,128.),V(67.,104.,142.)))return;
        }
        view.HiddenPrimitives.Append(Exterior);
        for(const auto& s:Model){
            if(!s.Mesh||s.Controlled||s.Inventory||s.If.Case)continue;
            if(FMath::Abs(s.Center.X)>1620.||FMath::Abs(s.Center.Y)>2360.||
               s.Half.X>4000.||s.Half.Y>4500.)
                view.HiddenPrimitives.Add(s.Mesh->GetPrimitiveSceneId());
        }
    }
    void CacheActors()
    {
        for(TActorIterator<AActor> It(World.Get());It;++It){
            Classify(*It);
            for(const FName Tag:It->Tags)Actors.Add(Tag.ToString(),*It);
        }
    }
    AActor* Find(const FString& tag) const
    {
        if(auto p=Actors.Find(tag))return p->Get();
        return nullptr;
    }
    Point Spot(const FString& k) const {return Spots.FindRef(k);}
    void Brushes()
    {
        for(const TCHAR* n:{TEXT("Paint"),TEXT("Glass"),TEXT("Lamp"),TEXT("Paving"),TEXT("Print"),TEXT("Sky"),
                             TEXT("Leaf"),TEXT("Range"),TEXT("Net"),TEXT("Plan"),TEXT("Pane")}){
            Palette.Add(Res.Keep(Asset<UMaterialInterface>(FString(YardPath)+TEXT("M_Yard")+n+TEXT("Y01"))));
        }
        Palette.Add(Res.Material(FString(FieldPath)+TEXT("M_FieldInk"),TEXT("Boards"),Res.Picture(Label+TEXT("Ink.png"))));
        UMaterialInterface* water=Res.Keep(Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldWater")));
        if(water && Yard && Child(Graph,TEXT("wake")).IsValid()){
            Sea=Res.Keep(UMaterialInstanceDynamic::Create(water,Root));
            if(Sea)water=Sea;
        }
        Palette.Add(water);
        Palette.Add(Res.Keep(Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldDeck"))));
        if(Num(Graph,TEXT("finish"))==1&&!Arg(TEXT("FieldPlain"))){
            auto* enamel=Res.Keep(Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldEnamel")));
            auto* deck=Res.Material(FString(FieldPath)+TEXT("M_FieldSlab"),TEXT("Contact"),Res.Ground(Label+TEXT(".ground")));
            if(enamel)Palette[0]=enamel;
            if(deck)Palette[13]=deck;
            if(Num(Graph,TEXT("relief"))>0){
                if(auto* relief=Res.Keep(Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldRelief")))){
                    Palette[7]=relief;
                    UE_LOG(LogTemp,Display,TEXT("SF_CONTOUR %s"),*Label);
                }
            }
            UE_LOG(LogTemp,Display,TEXT("SF_SURFACE %s enamel=%d ground=%d"),*Label,enamel!=nullptr,deck!=nullptr);
        }
        if(!List(Graph,TEXT("cells")).IsEmpty()||Yes(Graph,TEXT("forms")))
            Palette.Add(Res.Material(FString(FieldPath)+TEXT("M_FieldInk"),TEXT("Boards"),Res.Picture(Label+TEXT("Panels.png"))));
        if(Num(Graph,TEXT("prints"))>0){
            // Encoded slot indices are shared by districts. The two small
            // overlays use one texture and a separate, clear watch glass.
            if(Palette.Num()==14)Palette.Add(static_cast<UMaterialInterface*>(Palette[11]));
            Palette.Add(Res.Material(FString(FieldPath)+TEXT("M_FieldInlay"),TEXT("Boards"),Res.Picture(Label+TEXT("Prints.png"))));
            Palette.Add(Res.Keep(Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldLens"))));
        }
        if(Num(Graph,TEXT("shell"))>0){
            while(Palette.Num()<17)Palette.Add(static_cast<UMaterialInterface*>(Palette[0]));
            Palette.Add(Res.Keep(Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldShell"))));
        }
        if(Num(Graph,TEXT("fluid"))>0){
            while(Palette.Num()<18)Palette.Add(static_cast<UMaterialInterface*>(Palette[0]));
            UMaterialInterface* liquid=Num(Graph,TEXT("fluid"))>=2?Res.Keep(Asset<UMaterialInterface>(
                FString(FieldPath)+TEXT("M_FieldLiquid"))):Palette[16];
            Palette.Add(liquid);
        }
        if(Zone==-1){
            Palette.Add(Res.Material(FString(FieldPath)+TEXT("M_FieldInk"),TEXT("Boards"),Res.Picture(TEXT("PortInk.png"))));
        }else Chart=Res.Picture(Label+TEXT("Plan.png"));
        for(int k=0;k<Palette.Num();++k)if(!Palette[k])UE_LOG(LogTemp,Warning,TEXT("SF_MISSING_BRUSH %d"),k);
    }
    void CloneModel(UStaticMeshComponent* Dst,const FString& Key)
    {
        const AActor* Src=Find(TEXT("Campus_")+Key);
        const UStaticMeshComponent* orig=Src?Src->FindComponentByClass<UStaticMeshComponent>():nullptr;
        if(!orig||!orig->GetStaticMesh()){
            UE_LOG(LogTemp,Warning,TEXT("SF_MISSING_INSTANCE %s"),*Key);
            return;
        }
        Dst->SetStaticMesh(orig->GetStaticMesh());
        for(int j=0;j<orig->GetNumMaterials();j++)Dst->SetMaterial(j,orig->GetMaterial(j));
    }
    // The render LODs and wind move independently from the body colliders
    // in the site file. A shadow-casting near bed and a distant hillside
    // never occupy the same HISM hierarchy or share a cull distance.
    void Plantings()
    {
        int32 total=0;
        for(auto& record:List(Graph,TEXT("grove"))){
            JO cluster=record->AsObject();
            if(!cluster)continue;
            const FString variant=Str(cluster,TEXT("type"));
            const FString path=FString(FieldPath)+TEXT("Grove/SM_Park_Grove")+variant+TEXT("_L0");
            auto* asset=Asset<UStaticMesh>(path);
            if(!asset || asset->GetNumLODs()!=4){
                UE_LOG(LogTemp,Warning,TEXT("SF_TREE_MISSING %s"),*variant);
                continue;
            }
            TArray<FTransform> transforms;
            for(auto& item:List(cluster,TEXT("plants"))){
                const JA& values=item->AsArray();
                if(values.Num()<7)continue;
                transforms.Emplace(Rot(N(values,7),N(values,3),N(values,8)),Vec(values),Vec(values,4));
            }
            if(transforms.IsEmpty())continue;
            auto* mesh=NewPart<UHierarchicalInstancedStaticMeshComponent>(Root,V::ZeroVector);
            mesh->SetStaticMesh(asset);
            mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            mesh->SetGenerateOverlapEvents(false);
            mesh->SetCastShadow(Yes(cluster,TEXT("shadow")));
            const int end=Num(cluster,TEXT("cull"));
            if(end>0)mesh->SetCullDistances(end*4/5,end);
            mesh->SetBoundsScale(1.037f);
            mesh->bAutoRebuildTreeOnInstanceChanges=false;
            mesh->AddInstances(transforms,false,false,false);
            mesh->bAutoRebuildTreeOnInstanceChanges=true;
            mesh->BuildTreeIfOutdated(false,true);
            mesh->RegisterComponent();
            Exterior.Add(mesh->GetPrimitiveSceneId());
            total+=transforms.Num();
        }
        if(total)UE_LOG(LogTemp,Display,TEXT("SF_GROVE count=%d sets=%d"),total,List(Graph,TEXT("grove")).Num());
    }
    UStaticMeshComponent* Instance(const JA& values)
    {
        auto* c=NewPart<UStaticMeshComponent>(Root,Vec(values,1),Rot(0,N(values,4),0));
        CloneModel(c,values[0]->AsString());
        c->SetRelativeScale3D(Vec(values,5));
        c->SetGenerateOverlapEvents(false);
        c->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        c->SetCastShadow(N(values,9)>0.);
        if(N(values,8)>0.)c->SetCullDistance(float(N(values,8)));
        c->RegisterComponent();
        Exterior.Add(c->GetPrimitiveSceneId());
        return c;
    }
    void InstallRollerCells()
    {
        // The original park stores each conveyor as a static mesh, and its
        // arms and workpieces as one separate, looping skeletal actor.
        // Keep the cooked animation (including the phase of each line) and
        // use the conveyor's actual transform as its only placement.
        for(const auto& entry:List(Graph,TEXT("rollerCells"))){
            const JO cell=entry->AsObject();
            const FString tag=Str(cell,TEXT("motion"));
            AActor* arm=Find(tag);
            auto* bed=Instance(List(cell,TEXT("bed")));
            if(!arm||!arm->GetRootComponent()||!bed->GetStaticMesh()){
                UE_LOG(LogTemp,Warning,TEXT("SF_ROLLER_MISSING %s"),*tag);
                continue;
            }
            arm->GetRootComponent()->SetMobility(EComponentMobility::Movable);
            arm->SetActorTransform(bed->GetComponentTransform(),false,nullptr,ETeleportType::TeleportPhysics);
            if(!arm->GetActorTransform().Equals(bed->GetComponentTransform(),.01)){
                UE_LOG(LogTemp,Warning,TEXT("SF_ROLLER_MISALIGNED %s"),*tag);
                continue;
            }
            arm->SetActorTickEnabled(true);
            arm->SetActorHiddenInGame(false);
            UE_LOG(LogTemp,Display,TEXT("SF_ROLLER_READY %s at=%s"),*tag,*arm->GetActorLocation().ToString());
        }
    }
    AStaticMeshActor* SlidingPart(const V& Location,const Rot& R,const FString& Key,bool bMoving)
    {
        AStaticMeshActor* node=World->SpawnActor<AStaticMeshActor>(Location,R);
        Extra.Add(node);
        UStaticMeshComponent* mesh=node->GetStaticMeshComponent();
        mesh->SetMobility(EComponentMobility::Movable);
        CloneModel(mesh,Key);
        mesh->SetGenerateOverlapEvents(false);
        if(bMoving){
            mesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
            mesh->CanCharacterStepUpOn=ECB_No;
        } else mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        return node;
    }
    void Access(const JO& item,AHUD* hud)
    {
        const V base=Pos(item)+Origin;
        const Rot R(0,Real(item,TEXT("yaw")),0);
        const int id=Num(item,TEXT("index"));
        const FString text=Str(item,TEXT("caption"));
        AActor* templateActor=Find(TEXT("Access_East"));
        if(!templateActor){UE_LOG(LogTemp,Warning,TEXT("SF_DOOR_TEMPLATE_MISSING"));return;}
        AActor* d=World->SpawnActor<AActor>(templateActor->GetClass(),base,R);
        if(!d)return;
        Extra.Add(d);
        Doors.Add(id,text);
        Actors.Add(FString::Printf(TEXT("FieldDoor%d"),id),d);
        WriteNumber(d,TEXT("DoorNumber"),id);
        WriteNumber(d,TEXT("Seconds"),1.04);
        WriteNumber(d,TEXT("Radius"),257.);
        WriteNumber(d,TEXT("Travel"),86.5);
        WriteNumber(d,TEXT("BackSwitch"),106.25);
        WriteNumber(d,TEXT("Pulse"),ReadNumber(hud,TEXT("DoorPulse")));
        WriteActor(d,TEXT("LeftPanel"),SlidingPart(base,R,TEXT("SliderEastLeft"),true));
        WriteActor(d,TEXT("RightPanel"),SlidingPart(base,R,TEXT("SliderEastRight"),true));
        SlidingPart(base,R,TEXT("SliderEastRail"),false);
    }
    void Collision(const JA& values,int Selected,int Flags)
    {
        if(values.Num()<13)return;
        Collider& C=Bodies.AddDefaulted_GetRef();
        C.If.Read(values,9);
        C.Box=NewPart<UBoxComponent>(Root,Vec(values),Rot(N(values,7),N(values,6),N(values,8)));
        C.Box->InitBoxExtent(Vec(values,3)*.5);
        C.Box->SetGenerateOverlapEvents(false);
        C.Box->SetCollisionObjectType(ECC_WorldStatic);
        C.Box->SetCollisionResponseToAllChannels(ECR_Block);
        // Thin guardrails stop a person without shortening the camera arm.
        const int trace=int(N(values,12));
        if(trace&1)C.Box->SetCollisionResponseToChannel(ECC_Camera,ECR_Ignore);
        if(trace&4)C.Box->SetCollisionResponseToChannel(ECC_Pawn,ECR_Ignore);
        C.Box->CanCharacterStepUpOn=(trace&2)?ECB_No:ECB_Yes;
        C.Live=C.If.Visible(Selected,Flags);
        C.Box->SetCollisionEnabled(C.Live?ECollisionEnabled::QueryOnly:ECollisionEnabled::NoCollision);
        C.Box->SetHiddenInGame(true);
        C.Box->RegisterComponent();
    }
    void NearPerson(Person& P)
    {
        static const TCHAR* names[]={TEXT("SK_Operator07"),TEXT("SK_ShiftRunnerU03"),TEXT("SK_ShiftDispatchU03"),TEXT("SK_ShiftServiceU03")};
        static const TCHAR* tags[]={TEXT(""),TEXT("Shift_Runner"),TEXT("Shift_Dispatch"),TEXT("Shift_Service")};
        const int slot=P.Uniform;
        const FString path=FString(CrewPath)+names[slot];
        if(!WorkSuit[slot])WorkSuit[slot]=Res.Keep(Asset<USkeletalMesh>(path));
        if(!Take[slot])Take[slot]=Res.Keep(Asset<UAnimSequence>(path+TEXT("_Anim")));
        if(!WorkSuit[slot] || !Take[slot]){
            UE_LOG(LogTemp,Warning,TEXT("SF_MISSING_CREW %d %s"),slot,*P.Key);
            return;
        }
        P.Angle=P.Yaw;
        auto* c=NewPart<USkeletalMeshComponent>(Root,P.Pivot(),Rot(0,P.Angle-P.Base,0));
        c->SetSkeletalMesh(WorkSuit[slot]);
        if(slot){
            if(const AActor* orig=Find(tags[slot])){
                if(const auto* skin=orig->FindComponentByClass<USkeletalMeshComponent>()){
                    for(int i=0;i<skin->GetNumMaterials();++i)c->SetMaterial(i,skin->GetMaterial(i));
                }
            }
        }
        c->SetRelativeScale3D(V(P.Size));
        c->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        c->SetGenerateOverlapEvents(false);
        c->SetCastShadow(true);
        c->SetAnimationMode(EAnimationMode::AnimationSingleNode);
        // Pre-roll the first pose off screen. A cut from a close-up must never
        // expose the bind pose of an employee who was outside the frustum.
        c->SetVisibility(false);
        c->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
        c->RegisterComponent();
        c->PlayAnimation(Take[slot],false);
        c->SetPlayRate(0.f);
        c->SetPosition(float(slot==1?7.1:slot==2?8.62:P.Phase),false);
        c->TickAnimation(0.f,false);
        c->RefreshBoneTransforms();
        c->SetVisibility(!Playback);
        c->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;
        if(P.Chief)c->SetScalarParameterValueOnMaterials(TEXT("LeadHelmet"),1.f);
        if(!slot)c->SetScalarParameterValueOnMaterials(TEXT("Workwear"),0.f);
        if(P.Patrol&&c->GetBoneIndex(TEXT("belt"))!=INDEX_NONE){
            // Patrols move relative to their start point. Their collision
            // follows the belt and never leaves a blocked spot at that point.
            c->VisibilityBasedAnimTickOption=EVisibilityBasedAnimTickOption::AlwaysTickPoseAndRefreshBones;
            P.Body=NewPart<UBoxComponent>(Root,P.At);
            P.Body->InitBoxExtent(V(19.,19.,76.));
            P.Body->SetGenerateOverlapEvents(false);
            P.Body->SetCollisionObjectType(ECC_WorldDynamic);
            P.Body->SetCollisionResponseToAllChannels(ECR_Ignore);
            P.Body->SetCollisionResponseToChannel(ECC_Pawn,ECR_Block);
            P.Body->CanCharacterStepUpOn=ECB_No;
            P.Body->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
            P.Body->SetHiddenInGame(true);
            P.Body->RegisterComponent();
            P.Body->AttachToComponent(c,FAttachmentTransformRules::SnapToTargetNotIncludingScale,TEXT("belt"));
            P.Body->SetWorldRotation(FQuat::Identity);
            P.Body->SetUsingAbsoluteRotation(true);
        }
        P.Rig=c;
    }
    // The SFM4 interchange stream is face-based. Before copying to the
    // procedural mesh, reuse the *identical* packed vertices on adjoining
    // faces. Hard edges, seams, blended normals, edge masks and the UVs of
    // every print remain distinct. This is most effective on distant relief,
    // smooth sheet stock and round housings. No collision data is changed.
    static void WeldSection(TArray<PackedVertex>& vertices,const int32 slot,
                            FProcMeshSection& part)
    {
        const int32 count=vertices.Num();
        TArray<FColor> colors;
        if(slot==0){
            colors.SetNumUninitialized(count);
            for(int b=0;b<count;b+=4){
                const uint8 flags=uint8(vertices[b].n[3]);
                const uint8 spanU=uint8(vertices[b+1].n[3]),spanV=uint8(vertices[b+2].n[3]);
                const uint8 left=(flags&8)?0:127,right=(flags&2)?255:127;
                const uint8 bottom=(flags&1)?0:127,top=(flags&4)?255:127;
                colors[b]=FColor(left,bottom,spanU,spanV);
                colors[b+1]=FColor(right,bottom,spanU,spanV);
                colors[b+2]=FColor(right,top,spanU,spanV);
                colors[b+3]=FColor(left,top,spanU,spanV);
                for(int j=b;j<b+4;++j)vertices[j].n[3]=0;
            }
        }
        // Compact the original buffer in place. The write index cannot
        // advance beyond the read head, even if no corners are shared.
        TArray<int32> table;
        const bool index=count>=64;
        const uint32 size=FMath::RoundUpToPowerOfTwo(uint32(count+count/2));
        if(index)table.Init(INDEX_NONE,size);
        int32 used=0;
        part.ProcIndexBuffer.Reserve(count/4*6);
        for(int32 b=0;b<count;b+=4){
            int32 corner[4];
            for(int32 j=b;j<b+4;++j){
                const PackedVertex& v=vertices[j];
                int32 found=INDEX_NONE;
                if(index){
                    const uint32 seed=slot==0?FCrc::MemCrc32(&colors[j],sizeof(FColor)):0u;
                    uint32 at=FCrc::MemCrc32(&v,sizeof(PackedVertex),seed)&(size-1);
                    while(table[at]!=INDEX_NONE){
                        const int32 prev=table[at];
                        if(!FMemory::Memcmp(&vertices[prev],&v,sizeof(PackedVertex))&&
                           (slot!=0||colors[prev]==colors[j])){
                            found=prev;
                            break;
                        }
                        at=(at+1)&(size-1);
                    }
                    if(found==INDEX_NONE)table[at]=used;
                }
                if(found==INDEX_NONE){
                    found=used++;
                    if(found!=j){
                        vertices[found]=v;
                        if(slot==0)colors[found]=colors[j];
                    }
                }
                corner[j-b]=found;
            }
            // A triangle at a cap or a tree crown is encoded as a quad
            // whose last two corners are equal.
            auto emit=[&](int a,int c,int d){
                if(a==c||c==d||a==d)return;
                part.ProcIndexBuffer.Add(uint32(a));
                part.ProcIndexBuffer.Add(uint32(c));
                part.ProcIndexBuffer.Add(uint32(d));
            };
            emit(corner[0],corner[2],corner[1]);
            emit(corner[0],corner[3],corner[2]);
        }
        part.ProcVertexBuffer.SetNum(used);
        for(int i=0;i<used;++i){
            auto& out=part.ProcVertexBuffer[i];
            const auto& v=vertices[i];
            out.Position=V(v.p[0],v.p[1],v.p[2]);
            part.SectionLocalBox+=out.Position;
            out.Normal=V(v.n[0]/127.,v.n[1]/127.,v.n[2]/127.).GetSafeNormal(UE_DOUBLE_SMALL_NUMBER,V::UpVector);
            const int axis=out.Normal.GetAbsMax()==FMath::Abs(out.Normal.X)?0:out.Normal.GetAbsMax()==FMath::Abs(out.Normal.Y)?1:2;
            const V tx=axis==0?V::RightVector:axis==1?V::UpVector:V::ForwardVector;
            out.Tangent=FProcMeshTangent((tx-out.Normal*V::DotProduct(out.Normal,tx)).GetSafeNormal(),out.Normal[axis]>0.);
            out.UV0=V2(v.uv[0],v.uv[1]);
            out.UV1=V2(FPlatformMath::LoadHalf(&v.a[0]),FPlatformMath::LoadHalf(&v.a[1]));
            out.UV2=V2(FPlatformMath::LoadHalf(&v.a[2]),FPlatformMath::LoadHalf(&v.a[3]));
            out.UV3=V2(FPlatformMath::LoadHalf(&v.a[4]),FPlatformMath::LoadHalf(&v.a[5]));
            out.Color=slot==0?colors[i]:FColor::White;
        }
    }
    // A single decoder is used for initial uploads and device/visibility
    // changes. Each recreated proxy reads its own span without borrowing
    // the game thread's shared archive cursor.
    static bool ReadSection(FArchive& file,int64 end,int slotCount,TArray<PackedVertex>& raw,
                            int32& slot,FProcMeshSection& part)
    {
        if(file.Tell()+8>end)return false;
        int32 verts=0;
        file<<slot<<verts;
        const int64 bytes=int64(verts)*int64(sizeof(PackedVertex));
        if(file.IsError() || verts<4 || (verts%4)!=0 || verts>2000000 ||
           slot<0 || slot>=slotCount || file.Tell()+bytes>end)return false;
        raw.SetNumUninitialized(verts);
        file.Serialize(raw.GetData(),bytes);
        if(file.IsError())return false;
        part.bEnableCollision=false;
        WeldSection(raw,slot,part);
        return true;
    }
    bool Build(Surface& S)
    {
        if(!Reader || !IsValid(Root) || S.Mesh || S.CrewLabel)return false;
        if(S.Offset<4 || S.Bytes<12 || S.Bytes>75000000 || S.Offset+S.Bytes>Reader->TotalSize())return false;
        Reader->Seek(S.Offset);
        int32 count=0;
        *Reader<<count;
        if(count<1 || count>Palette.Num())return false;
        static const bool keepSource=Arg(TEXT("FieldKeepSections"));
        // Far is a draw distance, not a sign of mutable geometry. A streamed
        // backdrop can recreate its render proxy from the same archive range
        // as a permanent one. Keep interactive parts and all film rigs intact.
        const bool scenery=!keepSource && !S.Controlled && !S.Inventory && !S.If.Case &&
            !S.Motion && S.Bytes>=32000 && (Label==TEXT("Main")||Label==TEXT("Port"));
        UFieldBackdropMesh* backdrop=scenery?NewPart<UFieldBackdropMesh>(Root,S.At):nullptr;
        UProceduralMeshComponent* mesh=backdrop?backdrop:NewPart<UProceduralMeshComponent>(Root,S.At);
        if(backdrop){
            backdrop->ArchivePath=Data(Label+TEXT(".sfmesh"));
            backdrop->StartByte=S.Offset;
            backdrop->ByteCount=S.Bytes;
            backdrop->SlotCount=Palette.Num();
        }
        mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        mesh->bUseComplexAsSimpleCollision=false;
        mesh->SetGenerateOverlapEvents(false);
        mesh->SetCastShadow(S.Shadow);
        TArray<PackedVertex> raw;
        for(int index=0;index<count;++index){
            int32 slot=0;
            FProcMeshSection part;
            if(!ReadSection(*Reader,S.Offset+S.Bytes,Palette.Num(),raw,slot,part))return false;
            UploadedVertices+=part.ProcVertexBuffer.Num();
            mesh->SetProcMeshSection(index,part);
            mesh->SetMaterial(index,Palette[slot]);
            Quads+=raw.Num()/4;
        }
        mesh->RegisterComponent();
        S.Mesh=mesh;
        return true;
    }
    // The campus owns collision, doors and the connecting courtyards. The
    // station tiles reuse the original local frames for hand IK and film.
    bool Load(UWorld* W,AHUD* HUD,const JO& next,const JO& tile,int selected,int flags,const Site* share=nullptr)
    {
        const auto start=FPlatformTime::Seconds();
        const FString prefix=Str(next,TEXT("name"));
        TUniquePtr<FArchive> file(IFileManager::Get().CreateFileReader(*Data(prefix+TEXT(".sfmesh"))));
        if(!file||file->TotalSize()<12||Num(next,TEXT("version"))!=4)return false;
        ANSICHAR magic[4];
        file->Serialize(magic,4);
        if(FMemory::Memcmp(magic,"SFM4",4))return false;
        if(List(next,TEXT("meshes")).IsEmpty() || !Child(next,TEXT("anchors")))return false;
        Clear();
        World=W;
        Label=prefix;
        Graph=next;
        Reader=MoveTemp(file);
        Yard=prefix==TEXT("Port");
        Zone=tile?Num(tile,TEXT("id")):-1;
        Layout=tile;
        Origin=tile?Pos(tile):V::ZeroVector;
        CellIds.Reset();
        if(tile)for(auto& v:List(tile,TEXT("cells")))CellIds.Add(int32(v->AsNumber()));
        Root=Node(W,Origin);
        CacheActors();
        if(share){Palette=share->Palette;Chart=share->Chart;}
        else Brushes();
        const JA& area=List(Graph,TEXT("extent"));
        if(area.Num()>=4){
            Middle=V2((N(area,0)+N(area,2))*.5,(N(area,1)+N(area,3))*.5);
            Span=Real(Graph,TEXT("span"),FMath::Max(N(area,2)-N(area,0),N(area,3)-N(area,1))*1.14);
        }
        for(auto& pair:Child(Graph,TEXT("anchors"))->Values)Spots.Add(FString(FStringView(pair.Key)),Point(pair.Value->AsObject()));
        TSet<int32> parts;
        if(tile){
            for(auto& v:List(tile,TEXT("meshes")))parts.Add(int32(v->AsNumber()));
            for(auto& v:List(tile,TEXT("cases"))){
                const int id=int(v->AsNumber());
                for(auto& entry:List(Graph,TEXT("stations"))){
                    if(Num(entry->AsObject(),TEXT("number"))==id)Jobs.Add(id,entry->AsObject());
                }
            }
        }else{
            for(auto& elt:List(Graph,TEXT("boxes")))Collision(elt->AsArray(),selected,flags);
            Plantings();
            for(auto& elt:List(Graph,TEXT("instances")))Instance(elt->AsArray());
            for(auto& elt:List(Graph,TEXT("doors")))Access(elt->AsObject(),HUD);
            for(auto& elt:List(Graph,TEXT("entryNames")))Doors.Add(Num(elt->AsObject(),TEXT("index")),Str(elt->AsObject(),TEXT("caption")));
        }
        const JO wake=Child(Graph,TEXT("wake"));
        // Keep stable mesh indices: motion files address the original surfaces.
        Model.SetNum(List(Graph,TEXT("meshes")).Num());
        for(int i=0;i<Model.Num();++i){
            Surface& s=Model[i];
            if(tile&&!parts.Contains(i)){s.Controlled=true;continue;}
            s.Read(Item(Graph,TEXT("meshes"),i));
            if(i==Num(Graph,TEXT("pod"),-1))s.Controlled=true;
            if(Sea && wake && s.Key==Str(wake,TEXT("key"))){
                s.Wake=Sea;
                s.Stern=Pos(wake);
            }
        }
        // Shelf props move between a world location, a hand and inventory.
        // Their case filter alone cannot express any of those states.
        for(const auto& job:Jobs){
            for(const auto& ref:List(job.Value,TEXT("objects"))){
                const auto item=ref->AsObject();
                const int id=Num(item,TEXT("mesh"),-1);
                if(Yes(item,TEXT("take"))&&Model.IsValidIndex(id))Model[id].Inventory=true;
            }
        }
        if(tile)for(auto& v:List(tile,TEXT("crew"))){
            const int id=int(v->AsNumber());
            Person& p=Crowd.AddDefaulted_GetRef();
            p.Read(Item(Graph,TEXT("crew"),id),id+1);
            if(Model.IsValidIndex(p.Patch))Model[p.Patch].Controlled=true;
        }
        // A replacement visual shell can reuse collision from the cooked
        // building. Sliding doors remain separate, fully interactive actors.
        if(!tile)for(const auto& elt:List(Graph,TEXT("replaceSkin"))){
            if(AActor* A=Find(elt->AsString()))A->SetActorHiddenInGame(true);
        }
        if(!tile)for(auto& elt:List(Graph,TEXT("disable"))){
            if(AActor* A=Find(elt->AsString())){
                A->SetActorHiddenInGame(true);
                A->SetActorEnableCollision(false);
                A->SetActorTickEnabled(false);
            }
        }
        if(!tile)InstallRollerCells();
        for(auto& S:Model){
            if(!S.Controlled && !S.Far && S.If.Visible(selected,flags))if(!Build(S))UE_LOG(LogTemp,Warning,TEXT("SF_MODEL_FAILED %s"),*S.Key);
        }
        int64 released=0;
        for(const auto& s:Model)if(auto* mesh=Cast<UFieldBackdropMesh>(s.Mesh))released+=mesh->ReleasedBytes;
        UE_LOG(LogTemp,Display,TEXT("SF_SCENERY %s freed=%.1fMiB"),*Label,double(released)/1048576.);
        UE_LOG(LogTemp,Display,TEXT("SF_DISTRICT %s jobs=%d bodies=%d parts=%d crew=%d doors=%d quads=%d vertices=%lld seconds=%.3f"),
            *Label,Jobs.Num(),Bodies.Num(),Model.Num(),Crowd.Num(),Doors.Num(),Quads,static_cast<long long>(UploadedVertices),FPlatformTime::Seconds()-start);
        return true;
    }
    void Update(const V& p,int selected,int flags,double T,double dt,int talk,bool prime=false)
    {
        if(!Root)return;
        ++Ticks;
        const bool moved=prime||V::DistSquared(PreviousEye,p)>FMath::Square(127.f);
        const bool fresh=selected!=LastCase||flags!=LastFlags;
        if(fresh){
            for(auto& b:Bodies)if(b.If.Case)b.Switch(b.If.Visible(selected,flags));
            LastCase=selected;LastFlags=flags;
        }
        if(moved||fresh||T-LastTick>.25||Index>0){
            PreviousEye=p;LastTick=T;
            int loaded=0;
            Index=0;
            for(auto& S:Model){
                if(S.Controlled)continue;
                const double d=S.Far?S.DistanceTo(p):0.;
                const bool on=S.If.Visible(selected,flags);
                if(S.Mesh && S.Far && d>S.Far+2600){
                    S.Mesh->DestroyComponent();
                    S.Mesh=nullptr;
                }
                if(!S.Mesh && on && (!S.Far||d<S.Far+400)){
                    if(loaded<4||prime||fresh){
                        if(Build(S))loaded++;
                        else UE_LOG(LogTemp,Warning,TEXT("SF_MODEL_FAILED %s"),*S.Key);
                    } else Index++;
                }
                // Rebuilding the surroundings must never re-show the loose
                // open lock, spare sign, etc. while its case is active. A
                // pickup for a different case still hides on transition.
                if(S.Mesh&&(!S.Inventory||!on)){
                    const bool visible=on&&(!S.Far||d<S.Far+700);
                    if(visible!=S.Mesh->GetVisibleFlag())S.Mesh->SetVisibility(visible);
                }
            }
            for(auto& a:Crowd){
                const double d=V::DistSquared2D(a.At,p);
                if(a.Show(selected) && d<FMath::Square(a.Patrol?7400.:4900.) && !a.Rig)NearPerson(a);
                if((!a.Show(selected)||d>FMath::Square(a.Patrol?8900.:6400.)) && a.Rig){
                    if(a.Body){a.Body->DestroyComponent();a.Body=nullptr;}
                    a.Rig->DestroyComponent();a.Rig=nullptr;
                }
            }
        }
        for(auto& s:Model)if(s.Motion)s.Animate(T,selected,flags);
        for(auto& a:Crowd)if(a.Rig){
            if(a.Rig->IsVisible()==Playback)a.Rig->SetVisibility(!Playback,true);
            if(!Playback)a.Pose(T,dt,p,selected,flags,talk);
        }
    }
};
}
