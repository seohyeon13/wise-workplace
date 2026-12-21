    // Two real taps on the same forward key. Watch both raw events and the
    // pawn's held state for remapped or controller-injected key events.
    struct FForwardTap
    {
        double Pressed=-10.,EventTime=-10.;
        bool Held=false,Fast=false;
        void Input(bool down,double seconds,bool physical=false)
        {
            // The raw event and the Blueprint can be separated by a frame.
            // Count one edge only, even during a slow frame or a key repeat.
            if(physical)EventTime=seconds;
            else if(seconds-EventTime<.18)return;
            if(Held==down)return;
            Held=down;
            if(!down){Fast=false;return;}
            Fast=seconds>=Pressed && seconds-Pressed<=.34;
            Pressed=Fast?-10.:seconds;
        }
    };
    FForwardTap GoW,GoUp;
    TWeakObjectPtr<UCharacterMovementComponent> RunBody;
    float Accel=0.f,Braking=0.f;
    bool Running=false,Boosted=false;
    int PaceClock=0;
    double Stride=0.;
    static constexpr double TopRunSpeed=462.,RunCycleCm=308.;
    // Outdoor through routes and level marked aisles. The speed at machines,
    // landings and doorways stays independent of the longer travelling stride.
    struct TravelRect {
        double Left=0.,Top=0.,Right=0.,Bottom=0.;
        explicit TravelRect(const JA& rect) {
            if(rect.Num()==4){Left=N(rect,0);Top=N(rect,1);Right=N(rect,2);Bottom=N(rect,3);}
        }
        bool Contains(const V& p)const{
            return p.X>=Left&&p.X<Right&&p.Y>=Top&&p.Y<Bottom;
        }
    };
    TArray<TravelRect> TravelLanes;
    double ForwardSeconds=0.,OutdoorPace=0.;
    bool OnLane(const V& p)const{
        for(const auto& r:TravelLanes)if(r.Contains(p))return true;
        return false;
    }
    void ResetTaps()
    {
        GoW=FForwardTap();GoUp=FForwardTap();Running=false;
        ForwardSeconds=OutdoorPace=0.;
    }
    void LoseInput()
    {
        // Discard pending input even when no pawn is available.
        PendingObject=-1;Pointer.Reset();
        ClearMovement();Keys.Reset();
        if(State==Page::Manual)Manual.ResetStroke();
    }
    void ClearMovement()
    {
        ResetTaps();
        if(!IsValid(P))return;
        for(auto* k:{TEXT("HeldW"),TEXT("HeldUp"),TEXT("HeldA"),TEXT("HeldLeft"),TEXT("HeldD"),TEXT("HeldRight"),
                    TEXT("HeldS"),TEXT("HeldDown"),TEXT("HeldLeftShift"),TEXT("HeldRightShift"),TEXT("HeldRightMouseButton")})
            WriteFlag(P,k,false);
    }
    bool SpeedInput(const FKey& k,EInputEvent event)
    {
        if(k==EKeys::LeftShift||k==EKeys::RightShift)return true;
        if((k==EKeys::C||k==EKeys::Down||k==EKeys::S)&&event==IE_Pressed)ResetTaps();
        if(k!=EKeys::W&&k!=EKeys::Up)return false;
        if((event==IE_Pressed||event==IE_DoubleClick||event==IE_Released)&&State==Page::Game&&!Performing){
            (k==EKeys::W?GoW:GoUp).Input(event!=IE_Released,Now,true);
            if(event==IE_Released && Running && !GoW.Fast && !GoUp.Fast && RunBody.IsValid()){
                RunBody->MaxWalkSpeed=164.f;
            }
        }
        return false;
    }
    void FoldJump(ACharacter* c,UCharacterMovementComponent* move)
    {
        // The long jump swings the leading boot well beyond the capsule.
        // Anticipate a solid face at shin height and blend towards the
        // tucked jump. Leave the movement vector, height and landing alone.
        if(State!=Page::Game||Performing||!move->IsFalling())return;
        const double drive=ReadNumber(P,TEXT("JumpDriveAlpha"));
        if(drive<=.34)return;
        const V ahead=c->GetActorForwardVector().GetSafeNormal2D();
        const double closing=FMath::Max(0.,V::DotProduct(c->GetVelocity(),ahead));
        const double lead=FMath::Min(191.,closing*(.162+FMath::Min(.068,Delta)));
        const V low=c->GetActorLocation()-V(0.,0.,43.);
        FCollisionQueryParams filter(SCENE_QUERY_STAT(SFJumpRoom),false,c);
        FHitResult block;
        if(!World->SweepSingleByChannel(block,low,low+ahead*(79.+lead),FQuat::Identity,ECC_Pawn,
               FCollisionShape::MakeCapsule(19.f,31.f),filter))return;
        if(move->IsWalkable(block)||V::DotProduct(block.ImpactNormal,ahead)>-.23)return;
        const double space=block.Distance-lead;
        const double weight=.34+.66*Ease((space-42.)/37.);
        if(weight>=drive)return;
        // Only shorten the reach during this flight. The pose graph sets
        // the next jump's drive from the actual speed at takeoff.
        WriteNumber(P,TEXT("JumpDriveAlpha"),FMath::Max(weight,drive-Delta*5.6));
    }
    void Speed()
    {
        ACharacter* c=Cast<ACharacter>(P);
        auto* move=c?c->GetCharacterMovement():nullptr;
        if(!move)return;
        if(RunBody.Get()!=move){
            RunBody=move;Accel=move->MaxAcceleration;Braking=move->BrakingDecelerationWalking;
            Boosted=false;PaceClock=0;
            // The player and some workers share SK_Operator07. Override just
            // this component, leaving crew, incidents and the shared mesh intact.
            if(auto* mesh=c->GetMesh()){
                const int id=mesh->GetMaterialIndex(TEXT("OperatorFabric"));
                if(id>=0){
                    if(auto* coat=Asset<UMaterialInterface>(FString(FieldPath)+TEXT("M_FieldInspector"))){
                        mesh->SetMaterial(id,coat);
                        UE_LOG(LogTemp,Display,TEXT("SF_INSPECTOR slot=%d"),id);
                    }
                }
            }
        }
        FoldJump(c,move);
        const double speed=c->GetVelocity().Size2D();
        // Match the forward pose to the same distance as the step clock.
        // Air, crouch, strafe and gestures keep their own graph branches.
        const double opening=FMath::Clamp((speed-215.)/(TopRunSpeed-215.),0.,1.);
        if(auto* mesh=c->GetMesh()){
            static const FName SprintAlpha(TEXT("SprintAlpha"));
            WriteNumber(mesh->GetAnimInstance(),SprintAlpha,
                        (State==Page::Game && !Performing && !c->bIsCrouched)?opening:0.);
        }
        // The pawn's teleport filter rejects a long step at high speed.
        const double normal=ReadNumber(P,TEXT("StepPhase"));
        if(PaceClock==Frame-1 && move->IsMovingOnGround() && speed>226. && !c->bIsCrouched){
            const double cycle=FMath::Lerp(221.,RunCycleCm,opening);
            Stride=FMath::Fmod(Stride+FMath::Min(.32,Delta*speed/cycle),1.);
            WriteNumber(P,TEXT("StepPhase"),Stride);
        }else Stride=normal;
        PaceClock=Frame;
        if(Performing||State!=Page::Game||c->bIsCrouched||ReadNumber(P,TEXT("DoorMode"))>0
                ||Flag(P,TEXT("HeldS"))||Flag(P,TEXT("HeldDown"))){
            ResetTaps();
        }else{
            GoW.Input(Flag(P,TEXT("HeldW")),Now);
            GoUp.Input(Flag(P,TEXT("HeldUp")),Now);
            Running=GoW.Fast||GoUp.Fast;
        }
        const V feet=c->GetActorLocation();
        const V direction=c->GetVelocity().GetSafeNormal2D();
        const bool forward=(GoW.Held||GoUp.Held)&&speed>118.&&move->IsMovingOnGround()
            &&V::DotProduct(direction,c->GetActorForwardVector())>.93;
        ForwardSeconds=forward?ForwardSeconds+Delta:0.;
        const V ahead=feet+direction*(Running?215.:115.);
        const bool clear=forward&&ForwardSeconds>.24&&feet.Z<145.&&!DoorHere()&&!Close
            &&((OnLane(feet)&&OnLane(ahead)) ||
                (Route.Load(Area.Origin)&&Route.OnPath(feet-Area.Origin)&&Route.OnPath(ahead-Area.Origin)));
        OutdoorPace=FMath::Clamp(OutdoorPace+Delta*(clear?2.25:-4.8),0.,1.);
        if(Running||(forward&&OutdoorPace>0.)){
            // The pawn computes its steering and turn limits each tick, after
            // movement. Retain those limits during a sharp change of heading.
            const double turn=FMath::Clamp(double(move->MaxWalkSpeed)/164.,.18,1.);
            const double cap=Running?FMath::Lerp(TopRunSpeed,750.,OutdoorPace)
                                    :FMath::Lerp(164.,310.,OutdoorPace);
            move->MaxWalkSpeed=float(cap*turn);
            move->MaxAcceleration=Running?1485.f:Accel;
            move->BrakingDecelerationWalking=Running?2675.f:Braking;
            Boosted=true;
        }else if(Boosted){
            if(move->MaxWalkSpeed>164.f)move->MaxWalkSpeed=164.f;
            move->MaxAcceleration=Accel;
            if(speed<=174.){
                move->BrakingDecelerationWalking=Braking;Boosted=false;
            }
        }
    }
