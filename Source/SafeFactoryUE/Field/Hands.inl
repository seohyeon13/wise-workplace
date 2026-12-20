    // The live objects and their attachment points share a token in the
    // current room. A camera cut cannot pick up or install an object.
    int Aim=-1,Chosen=-1,PinGoal=-1,ActiveSlot=-1;
    bool Cursor=false,PointMode=false;
    V2 AimPoint=V2::ZeroVector;
    double LastTap=-1.,SelectAt=0.;
    int LastHit=-1;
    TWeakObjectPtr<UTexture2D> ToolIcons;
    struct TargetHot{
        int Key=-1;
        V2 World=V2::ZeroVector,Title=V2::ZeroVector;
        double Half=0.,R=0.;
        bool InReach=false;
    };
    TArray<TargetHot> Tags;
    V2 SlotOrigin=V2::ZeroVector;
    double UiScale=1.;
    struct PointerEvent {V2 Pt;bool Down=false,Double=false;double When=0.;};
    TArray<PointerEvent> Pointer;
    struct Pocket {int Token=-1;FString Id;int Amount=0;};
    TArray<Pocket> Slots;
    int Drag=-1;
    V2 DragOrigin=V2::ZeroVector;
    bool InField()const{return Test.Active()&&Stopped()&&!Test.Done();}
    JO Object(int i)const{return i>=0?Item(Job(),TEXT("objects"),i):JO();}
    const JA& Parts()const{return List(Job(),TEXT("objects"));}
    int Tile(int i)const{return i>=0&&i<28?1<<i:0;}
    bool Held(int i)const{return i>=0&&Test.Current.Pack.Contains(i);}
    bool DoneAt(int i)const{return (Test.Current.Placed&Tile(i))!=0;}
    bool Pick(const JO& x)const{return Yes(x,TEXT("take"));}
    int IndexOf(const JO& x)const{return Num(x,TEXT("token"),-1);}
    int Source(const JO& x)const{return Num(x,TEXT("source"),-1);}
    bool VisibleObject(const JO& x)const
    {
        if(!x||(Test.Current.Mask&Num(x,TEXT("bit"))))return false;
        int flag=Tile(IndexOf(x));
        return flag && !(flag&(Pick(x)?Test.Current.Taken:Test.Current.Placed));
    }
    bool ReadyFor(const JO& x)const
    {
        if(!InField()||!VisibleObject(x))return false;
        if(Pick(x))return true;
        return (Source(x)<0||Held(Source(x)))&&!Test.Missing(Num(x,TEXT("bit")))&&
               !(Num(x,TEXT("depend"))&~Test.Current.Placed);
    }
    bool CompleteWith(const JO& x)const{
        return !Pick(x)&&!(Num(x,TEXT("group"))&~(Test.Current.Placed|Tile(IndexOf(x))));
    }
    bool ClearApproach(V point,FHitResult* diagnostic=nullptr)const
    {
        ACharacter* player=Cast<ACharacter>(P);
        if(!player||!World.IsValid()||!player->GetCapsuleComponent())return false;
        const auto* capsule=player->GetCapsuleComponent();
        const double r=FMath::Max(16.,capsule->GetScaledCapsuleRadius()-1.);
        const double half=FMath::Max(r,capsule->GetScaledCapsuleHalfHeight()-4.);
        const V a=P->GetActorLocation();
        V b=point+Area.Origin;
        b.Z=a.Z;
        FCollisionQueryParams args(SCENE_QUERY_STAT(SFContact),false,P);
        FHitResult hit;
        bool blocked=World->SweepSingleByChannel(hit,a,b,FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(float(r),float(half)),args);
        if(diagnostic)*diagnostic=hit;
        // An object that is already tangent to the pawn must not block
        // moving away, or the last few cm of settling on the support.
        return !blocked||V::Dist2D(hit.Location,b)<4.6||
            (hit.bStartPenetrating&&V::DotProduct(hit.Normal,b-a)>0.);
    }
    bool CanReach(const JO& x)const
    {
        if(!x||!InField())return false;
        const V p=Pos(x,TEXT("stand"));
        if(FMath::Abs(Here.Z-p.Z-90.)>48.)return false;
        if(Pick(x)){
            // Portable items go straight into inventory, without aligning
            // the character with the installation pose. Reach over a cart,
            // but never through a wall or a closed door.
            const V item=Pos(x);
            if(V::DistSquared2D(Here,item)>FMath::Square(260.)||!World.IsValid())return false;
            const double height=FMath::Max(Here.Z+42.,item.Z+12.);
            const V a=Area.Origin+V(Here.X,Here.Y,height);
            const V b=Area.Origin+V(item.X,item.Y,height);
            return !World->LineTraceTestByChannel(a,b,ECC_Visibility,FCollisionQueryParams(SCENE_QUERY_STAT(SFPickup),false,P));
        }
        const double reach=FMath::Min(Real(x,TEXT("reach"),135),Yes(x,TEXT("bulk"))?78.:96.);
        if(V::DistSquared2D(Here,p)>reach*reach)return false;
        const V dir=Facing(Real(x,TEXT("yaw")));
        if(V::DotProduct(Here-Pos(x),dir)>=-9. || V::DistSquared2D(Here,Pos(x))>=200.*200.)return false;
        return V::DistSquared2D(Here,p)<FMath::Square(11.) || ClearApproach(p);
    }
    void RefreshSlots()
    {
        Slots.Reset();
        for(int k:Test.Current.Pack){
            JO x=Object(k);
            if(!Pick(x))continue;
            const auto kind=Str(x,TEXT("item"));
            auto* stack=Slots.FindByPredicate([&](const Pocket& z){return z.Id==kind;});
            if(stack){++stack->Amount;continue;}
            Slots.Add({k,kind,1});
        }
        if(!Held(ActiveSlot))ActiveSlot=-1;
    }
    void ResetHands()
    {
        Aim=Chosen=PinGoal=ActiveSlot=Drag=LastHit=-1;
        PointMode=false;
        Tags.Reset();Slots.Reset();Pointer.Reset();
        LastTap=-9.;
        SetPointer(false);
    }
    void SetPointer(bool show)
    {
        if(!PC||Cursor==show||Speaking)return;
        PC->bShowMouseCursor=Cursor=show;
        if(show){
            PC->SetInputMode(FInputModeGameAndUI().SetLockMouseToViewportBehavior(EMouseLockMode::LockOnCapture).SetHideCursorDuringCapture(false));
        }else{
            PC->SetInputMode(FInputModeGameOnly());
            Drag=-1;
        }
    }
    void SetTool(int token)
    {
        if(!Held(token))return;
        ActiveSlot=token;PinGoal=-1;
        auto src=Object(token);
        for(auto& v:List(src,TEXT("slots"))){
            auto x=Object(int(v->AsNumber()));
            if(!VisibleObject(x))continue;
            if(PinGoal<0||ReadyFor(x))PinGoal=IndexOf(x);
            if(ReadyFor(x))break;
        }
        LastHit=-1;
    }
    void ObjectObjective(V& floor)
    {
        const auto& items=Parts();
        int nearest=-1,best=-1;
        double d0=1.e12,d1=d0;
        for(int i=0;i<items.Num();++i){
            const JO x=items[i]->AsObject();
            if(!VisibleObject(x))continue;
            V stand=Pos(x,TEXT("stand"));
            double d=Pick(x)?V::Dist2D(Here,Pos(x)):V::Dist(Here,stand+V(0,0,90.));
            bool held=Held(Source(x));
            const bool valid=ReadyFor(x);
            // A preference guides navigation. It never blocks an independent
            // action at a different spot.
            const bool pinned=PinGoal==i;
            const double priority=d-(held?76.:0.)-(pinned?99999.:0.);
            if(valid&&priority<d0){d0=priority;best=i;}
            if(CanReach(x)){
                const double byHand=priority+(valid?0.:1000.);
                if(byHand<d1){d1=byHand;nearest=i;}
            }
        }
        Aim=best;
        if(nearest>=0 && (ReadyFor(Object(nearest))||best<0) &&
           (best!=PinGoal||best<0||(!CanReach(Object(best))&&Pick(Object(nearest)))))Aim=nearest;
        if(Aim<0){floor=Pos(Job(),TEXT("report"));Goal=floor;Task=TEXT("설비와 작업자 확인");Close=false;return;}
        JO x=Object(Aim);
        floor=Pos(x,TEXT("stand"));Goal=Pos(x);Close=CanReach(x);
        Task=Str(x,TEXT("verb"));
        if(Pick(x))Foot=Str(x,TEXT("where"))+TEXT("    ·    더블클릭으로 집기");
        else Foot=Str(x,TEXT("label"))+TEXT("    ·    ")+(Source(x)>=0?Str(x,TEXT("name")):TEXT("직접 조작"));
    }
    void LookAtObject(int token)
    {
        const auto x=Object(token);
        if(!x)return;
        V toward=Pos(x)-Here;
        const double yaw=toward.Rotation().Yaw;
        const double height=toward.Z;
        const bool fp=Flag(P,TEXT("FirstPerson"));
        const double pitch=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(height-(fp?69.:84.),toward.Size2D()+(fp?3.:256.))),-69.,28.);
        // At arm's reach a straight-over-the-back view hides a small
        // switch behind the player's shoulder. Orbit just the camera when
        // the user asks to frame a contact. The stance stays square.
        const double shoulder=FMath::Lerp(49.,12.,Ease((toward.Size2D()-72.)/120.));
        PC->SetControlRotation(Rot(pitch,yaw-(fp?0.:shoulder),0.));
    }
    bool VisitObject()
    {
        if(!InField())return false;
        V ignored;ObjectObjective(ignored);
        const JO x=Object(Aim);
        if(!x)return false;
        const V stand=Pos(x,TEXT("stand"));
        if(!CanReach(x)||V::DistSquared2D(Here,stand)>FMath::Square(49.)){
            Go(Point(stand,Real(x,TEXT("yaw")),Str(x,TEXT("label"))));
        }
        LookAtObject(Aim);
        return true;
    }
    void UseObject()
    {
        if(!InField())return;
        if(!CanReach(Object(Aim)))return;
        // Keep the view steady for keyboard pickups as well as double clicks.
        if(LastHit==Aim&&FPlatformTime::Seconds()-LastTap<.73){
            RequestObject(Aim);LastHit=-1;return;
        }
        LastHit=Aim;LastTap=FPlatformTime::Seconds();
        if(!Pick(Object(Aim)))LookAtObject(Aim);
    }
    bool MouseContext()const
    {
        return Cursor||Speaking||State==Page::Reason||State==Page::Manual||
            (InField()&&State==Page::Game&&!Performing);
    }
    int Hover(V2 p)const
    {
        double near=1.e15;int which=-1;
        for(auto& a:Tags){
            V2 d=a.Title-p;
            const double t=V2::Distance(p,a.World);
            bool label=FMath::Abs(d.X)<=a.Half+4.&&FMath::Abs(d.Y)<=18.;
            if(!label&&t>a.R)continue;
            const double score=label?d.SizeSquared()*.001:t*t+8.;
            if(score<near){which=a.Key;near=score;}
        }
        return which;
    }
    int SlotFor(V2 p)const{
        V2 d=p-SlotOrigin;
        if(!InField()||d.X<0.||d.Y<0.||d.X>=336.||d.Y>=66.)return -1;
        int i=int(d.X/84.);
        return Slots.IsValidIndex(i)?Slots[i].Token:-1;
    }
    // In look mode the reticle and a direct double click must agree.
    // A nearby visible target also remains accessible over the shoulder.
    int PointTarget(V2 pos)const
    {
        const int hit=Hover(pos);
        if(Cursor||hit>=0||!Close||Aim<0)return hit;
        return Tags.ContainsByPredicate([&](const TargetHot& tag){return tag.Key==Aim&&tag.InReach;})?Aim:-1;
    }
    void SelectPointer(bool enabled)
    {
        PointMode=enabled;
        LastHit=Drag=-1;
        SetPointer(enabled);
    }
    void RequestObject(int token)
    {
        if(State!=Page::Game||Performing||!InField()||ReadNumber(P,TEXT("DoorMode"))>0)return;
        const JO x=Object(token);
        if(!VisibleObject(x))return;
        PinGoal=token;
        if(!CanReach(x))return;
        const int bit=Num(x,TEXT("bit"));
        if(!Pick(x)){
            const int miss=Test.Missing(bit);
            if(miss){
                const int score=Test.Current.Points();
                Test.Fault(1,bit);
                if(Test.Current.Points()<score){
                    const FString prior=Test.Active()==1&&miss==1?TEXT("전원 차단을 먼저 요청하세요"):TEXT("먼저 할 일  ·  ")+Missing(miss);
                    ShowPenalty(prior);
                }
                PinGoal=-1;return;
            }
            const int need=Num(x,TEXT("depend"))&~Test.Current.Placed;
            if(need){
                for(int j=0;j<Parts().Num();j++)if(need&Tile(j)){
                    PinGoal=j;break;
                }
                return;
            }
            if(Source(x)>=0&&!Held(Source(x))){
                PinGoal=Source(x);return;
            }
        }
        Chosen=token;LastHit=-1;Drag=-1;PinGoal=-1;
        if(Source(x)>=0)ActiveSlot=Source(x);
        Selected=bit;Alternate=Yes(x,TEXT("alternate"));
        UE_LOG(LogTemp,Display,TEXT("SF_HAND_USE S%02d token=%d take=%d bit=%d label=%s"),Test.Active(),token,Pick(x),bit,*Str(x,TEXT("label")));
        if(CompleteWith(x)){
            SetPointer(true);
            Ask(bit,Alternate);
        }else BeginObject();
    }
    void Click(const PointerEvent& e)
    {
        for(const auto& hit:Targets)if(hit.Owner==State&&hit.Contains(e.Pt)){
            if(e.Down&&!e.Double)Press(hit.Key);
            return;
        }
        if(State==Page::Manual){ExerciseClick(e);return;}
        if(State==Page::Reason||Speaking){
            if(!e.Down)return;
            if(State==Page::Reason){
                if(Hot>=11)Step(Hot-11);return;
            }
            if(Hot==1)DialogueAction();
            else if(Hot==2)DialogueNext();
            else if(Hot==3)Show(Page::Game);
            return;
        }
        if(Performing||State!=Page::Game||!InField())return;
        const int slot=Cursor?SlotFor(e.Pt):-1;
        const int token=PointTarget(e.Pt);
        if(e.Down&&slot>=0){
            SetTool(slot);Drag=slot;DragOrigin=e.Pt;
            if(e.Double&&ReadyFor(Object(PinGoal))&&CanReach(Object(PinGoal)))RequestObject(PinGoal);
            return;
        }
        if(!e.Down){
            if(Drag>=0&&slot<0&&token>=0&&V2::DistSquared(DragOrigin,e.Pt)>64.){
                const auto op=Object(token);
                if(Source(op)>=0&&Str(Object(Source(op)),TEXT("item"))==Str(Object(Drag),TEXT("item")))RequestObject(token);
            }
            Drag=-1;return;
        }
        if(token<0){LastHit=-1;return;}
        if((LastHit==token&&(e.Double||e.When-LastTap<=.48))){
            LastHit=-1;RequestObject(token);
        }else{
            LastTap=e.When;LastHit=token;
            if(CanReach(Object(token))||ReadyFor(Object(token)))PinGoal=token;
        }
    }
    void HandlePointer()
    {
        if(Pointer.Num()){
            TArray<PointerEvent> events=MoveTemp(Pointer);
            for(auto& e:events)Click(e);
        }
    }
    bool PointInput(FKey key,EInputEvent e)
    {
        if(!PC||!Live||!IsValid(P))return false;
        if(key==EKeys::RightMouseButton&&InField()&&State==Page::Game){
            if(e==IE_Pressed||e==IE_DoubleClick)SelectPointer(false);
            return true;
        }
        if(key==EKeys::LeftMouseButton&&MouseContext()){
            bool down=e==IE_Pressed||e==IE_DoubleClick;
            if(down||e==IE_Released){
                float mx=0.f,my=0.f;
                const bool ui=Cursor||PC->bShowMouseCursor||Speaking||State!=Page::Game;
                const V2 pt=ui&&PC->GetMousePosition(mx,my)?V2(mx,my)/UiScale:AimPoint;
                Pointer.Add({pt,down,e==IE_DoubleClick,FPlatformTime::Seconds()});
            }
            return true;
        }
        return false;
    }
    void UpdateCursor()
    {
        if(Speaking)return;
        // World markers and inventory are passive. Only an explicit choice
        // or an actual UI panel may release a captured game mouse.
        if(State!=Page::Game||!InField()||Quiet||Performing)PointMode=false;
        SetPointer(!Targets.IsEmpty()||State==Page::Pod||State==Page::Reason||State==Page::Manual||PointMode);
    }
    #include "Manual.inl"
    #include "Gesture.inl"
    #include "Pockets.inl"
