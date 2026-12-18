    // Reuse the pawn's actual skeletal mesh and material overrides. The
    // short sampled pose overrides locomotion only while both feet are planted.
    struct MoveSession {
        TakeBuffer Data;
        FilmActor Operator,Partner;
        int CutIndex=0,FollowMesh=-1;
        FString Caption;
        int Part=-1,Channel=-1;
        bool Matched=false,Aligned=false,OldHidden=false,Sounded=false,Complete=false,Cut=false,Triggered=false;
        double Length=0.,Committed=-1.;
        Rot Look=Rot::ZeroRotator;
        V Eye=V::ZeroVector,Focus=V::ZeroVector;
        double Fov=59.;
        TArray<int> Driven;
    } Move;
    bool Manipulating()const{return Performing&&Performing!=STOP&&Performing!=512;}
    int LiveMask()const
    {
        int flags=Test.Current.Mask;
        if(!Test.Active()||State==Page::Film)return flags;
        for(auto& row:Parts()){
            const auto x=row->AsObject();
            const int bit=Num(x,TEXT("bit"));
            const bool now=Move.Triggered&&IndexOf(x)==Chosen;
            if(now&&CompleteWith(x))flags|=bit|(AltPerform?ALT:0);
            if(now||DoneAt(IndexOf(x))||(flags&bit))flags|=Num(x,TEXT("operates"));
        }
        return flags;
    }
    UProceduralMeshComponent* Component(int index)
    {
        if(!Area.Model.IsValidIndex(index))return nullptr;
        auto& s=Area.Model[index];
        if(!s.Mesh&&!Area.Build(s))return nullptr;
        return s.Mesh;
    }
    void PutMesh(int index,const V& at,double yaw,bool visible)
    {
        if(!Area.Model.IsValidIndex(index))return;
        auto& s=Area.Model[index];
        auto* mesh=s.Mesh;
        if(!mesh&&visible&&s.DistanceTo(Here)<3400.)mesh=Component(index);
        if(!mesh)return;
        if(visible){
            mesh->SetRelativeLocationAndRotation(at,Rot(0.,yaw,0.));
            mesh->SetRelativeScale3D(V::OneVector);
        }
        if(visible!=mesh->IsVisible())mesh->SetVisibility(visible);
    }
    void LooseObjects()
    {
        if(!Test.Active())return;
        const bool film=State==Page::Film;
        // A pickup stays between the fingers on its final frame. The slot
        // takes over when the camera returns to the moving player.
        const bool working=Manipulating()&&Move.Aligned&&(Move.Committed<0.||Pick(Object(Chosen)));
        for(auto& v:Parts()){
            JO x=v->AsObject();
            if(!Pick(x))continue;
            const int mesh=Num(x,TEXT("mesh"),-1);
            if(!Area.Model.IsValidIndex(mesh)||(working&&Move.Part==mesh))continue;
            int slot=IndexOf(x);
            // An employee may be carrying the actual pickup in the
            // re-enactment. The loose copy waits on its base after the stop.
            if(Yes(x,TEXT("carrier"))&&(film||(!Stopped()&&Before.Action.On&&Performing!=STOP))){
                PutMesh(mesh,Pos(x,TEXT("base")),0.,false);
                continue;
            }
            if(film||!(Test.Current.Taken&Tile(slot))){
                PutMesh(mesh,Pos(x,TEXT("base")),Real(x,TEXT("orientation")),true);
                continue;
            }
            bool placed=false;
            if(!Held(slot)){
                for(auto& dest:List(x,TEXT("slots"))){
                    const int k=int(dest->AsNumber());
                    auto end=Object(k);
                    if(!DoneAt(k)||!Yes(end,TEXT("keep")))continue;
                    PutMesh(mesh,Pos(end,TEXT("base")),Real(end,TEXT("orientation")),true);
                    placed=true;break;
                }
            }
            if(!placed)PutMesh(mesh,V::ZeroVector,0.,false);
        }
    }
    void ReleaseDrives()
    {
        const int completed=LiveMask();
        for(int index:Move.Driven)if(Area.Model.IsValidIndex(index)){
            auto& s=Area.Model[index];
            s.Controlled=false;
            if(s.Inventory)continue; // LooseObjects applies the actual saved placement.
            // The shaft already reached the off detent under the hand track.
            // Do not replay its deceleration when handing it back to the site.
            if(s.Motion==7 && Move.Committed>=0. && s.Motor==Test.Active() && (completed&s.Brake)){
                s.Velocity=0.;s.LastSample=Now;
            }
            if(auto* m=s.Mesh){
                m->SetRelativeTransform(FTransform(FQuat::Identity,s.At));
                m->SetVisibility(s.If.Visible(Test.Active(),completed));
            }
        }
        Move.Driven.Reset();
    }
    void FinishMove(bool success)
    {
        const bool active=Move.Aligned;
        WriteNumber(P,TEXT("DoorMode"),0.);
        if(active){
            if(IsValid(Move.Partner.Body))Move.Partner.Body->DestroyComponent();
            if(IsValid(Move.Operator.Body))Move.Operator.Body->DestroyComponent();
            P->SetActorHiddenInGame(Move.OldHidden);
            PC->SetControlRotation(Move.Look);
            PC->SetViewTarget(P);PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        }
        ReleaseDrives();
        Move=MoveSession();
        Performing=0;Chosen=-1;LastHit=-1;
        Area.LastFlags=-32;
        LastMove=Now;
        if(!success)Message(TEXT("조작 위치에 설 공간이 부족합니다. 표시된 지점의 정면으로 다가가세요."),true,3.8);
    }
    void BeginObject()
    {
        const auto x=Object(Chosen);
        if(!ReadyFor(x)||!CanReach(x))return;
        Show(Page::Game);
        if(ACharacter* ch=Cast<ACharacter>(P)){
            ch->UnCrouch();
            ch->GetCharacterMovement()->StopMovementImmediately();
        }
        SetPointer(false);Pointer.Reset();ResetTaps();LastHit=-1;Drag=-1;
        Performing=Num(x,TEXT("bit"));AltPerform=Yes(x,TEXT("alternate"));MotionStart=Now;
        ToastEnd=0.;Selected=Performing;Alternate=AltPerform;
        Move=MoveSession();
        Move.Look=PC->GetControlRotation();
        // Use the same collision-aware short approach as a doorway. Never
        // teleport the operator into a cabinet or across a protective barrier.
        WriteVector(P,TEXT("DoorStand"),Area.Origin+Pos(x,TEXT("stand")));
        WriteNumber(P,TEXT("DoorYaw"),Real(x,TEXT("yaw")));
        WriteNumber(P,TEXT("DoorMode"),1);
        WriteFlag(P,TEXT("AtPanel"),false);
        WriteFlag(P,TEXT("IsPointing"),false);
        WriteNumber(P,TEXT("GestureLength"),0.);
    }
    bool PoseOperator(const JO& x)
    {
        const FString file=Data(Area.Label+TEXT(".hands"));
        TUniquePtr<FArchive> in(IFileManager::Get().CreateFileReader(*file));
        const int start=Num(x,TEXT("offset")),size=Num(x,TEXT("samples"));
        Move.Data.Frames=Num(x,TEXT("frames"));
        if(!in||start<4||size<=0||size>1500000||int64(start)+int64(size)*4>in->TotalSize()||
           Move.Data.Frames<15||Move.Data.Frames>450)return false;
        Move.Data.Values.SetNumUninitialized(size);
        in->Seek(start);
        in->Serialize(Move.Data.Values.GetData(),size*4);
        if(in->IsError())return false;
        JO row=MakeShared<FJsonObject>();
        row->SetStringField(TEXT("role"),TEXT("Operator"));
        row->SetArrayField(TEXT("at"),List(x,TEXT("stand")));
        row->SetArrayField(TEXT("bones"),List(Area.Graph,TEXT("operatorBones")));
        row->SetNumberField(TEXT("data"),0.);
        ACharacter* player=Cast<ACharacter>(P);
        if(!player||!player->GetMesh())return false;
        Move.Operator.Spawn(Area,Area,row,Move.Data,player->GetMesh());
        if(!Move.Operator.Body)return false;
        if(auto spec=Child(x,TEXT("partner")))Move.Partner.Spawn(Area,Area,spec,Move.Data);
        for(auto& v:List(x,TEXT("rig"))){
            const auto part=v->AsObject();
            const int index=Num(part,TEXT("mesh"),-1);
            if(!Area.Model.IsValidIndex(index)||!Move.Data.Legal(Num(part,TEXT("data"),-1),10))continue;
            Area.Model[index].Controlled=true;Move.Driven.AddUnique(index);
        }
        Move.OldHidden=P->IsHidden();Move.Aligned=true;
        Move.Part=Num(x,TEXT("mesh"),-1);
        Move.Channel=Num(x,TEXT("carry"),-1);
        Move.Length=(Move.Data.Frames-1)/30.;
        if(Move.Channel>=0&&(!Move.Data.Legal(Move.Channel,10)||!Component(Move.Part)))return false;
        // Reserve the carried part as well as its animated sub-components.
        // A latch uses two timed tracks for the housing and bow. The loose
        // pickup must stay hidden on every frame of both tracks.
        if(Area.Model.IsValidIndex(Move.Part)){
            Area.Model[Move.Part].Controlled=true;
            Move.Driven.AddUnique(Move.Part);
        }
        P->SetActorHiddenInGame(true);
        WriteNumber(P,TEXT("DoorMode"),0.);
        player->GetCharacterMovement()->StopMovementImmediately();
        V target=Pos(x);
        V origin=Pos(x,TEXT("stand"));
        const V dir=Facing(Real(x,TEXT("yaw")));
        const V side=Facing(Real(x,TEXT("yaw"))+90.);
        const double level=target.Z-origin.Z;
        const bool below=level<77.;
        const bool two=Yes(x,TEXT("bulk"));
        Move.Eye=target+side*(two?213.:145.)-dir*(two?107.:71.)+V(0,0,below?87.:57.);
        Move.Focus=target-dir*18.+V(0,0,below?27.:9.);
        Move.Fov=two?55.:59.;
        if(const auto angle=Child(x,TEXT("view"))){
            Move.Eye=Pos(angle,TEXT("fromPt"));Move.Focus=Pos(angle,TEXT("to"));Move.Fov=Real(angle,TEXT("fov"),59.);
        }
        Move.Operator.Play(Move.Data,0.,0.);
        Camera(Move.Eye,Move.Focus,Move.Fov);
        MotionStart=Now;
        Move.Matched=Mixer.BeginHand(Test.Active(),Chosen);
        UE_LOG(LogTemp,Display,TEXT("SF_GRIP S%02d token=%d bones=%d gap=%.1f hold=%.2f"),Test.Active(),Chosen,Move.Operator.Slots.Num(),
           V::Dist2D(Here,origin),Move.Length);
        return true;
    }
    int SurfaceIndex(const FString& k)const
    {
        return Area.Model.IndexOfByPredicate([&](const Surface& part){return part.Key==k;});
    }
    void DriveDevice(const JO& spec,double progress)
    {
        const int id=SurfaceIndex(Str(spec,TEXT("key")));
        if(!Area.Model.IsValidIndex(id))return;
        auto& part=Area.Model[id];
        auto* m=Component(id);
        if(!m)return;
        if(!Move.Driven.Contains(id)){
            Move.Driven.Add(id);
            part.Controlled=true;
        }
        const auto op=Str(spec,TEXT("mode"));
        const double a=Real(spec,TEXT("t0"),.34),b=Real(spec,TEXT("t1"),.79);
        const double u=Ease((progress-a)/FMath::Max(.001,b-a));
        const int axis=Num(spec,TEXT("axis"),2);
        V dir=axis==0?V::ForwardVector:axis==1?V::RightVector:V::UpVector;
        V pivot=List(spec,TEXT("base")).Num()?Pos(spec,TEXT("base")):part.At;
        const V relative=part.At-pivot;
        V at=part.At,scale=V::OneVector;FQuat angle=FQuat::Identity;
        bool on=true;
        if(op==TEXT("grow")||op==TEXT("shrink")){
            scale[axis]=FMath::Max(.008,op==TEXT("grow")?u:1.-u);
            at=pivot+relative*scale;on=scale[axis]>.01;
        }else if(op==TEXT("slide")||op==TEXT("lower")||op==TEXT("rise")){
            const V change=Pos(spec,TEXT("delta"));
            at+=change*(op==TEXT("rise")?1.-u:u);
            on=op!=TEXT("rise")||progress>a;
        }else if(op==TEXT("swing")||op==TEXT("tilt")||op==TEXT("rotate")){
            angle=FQuat(dir,FMath::DegreesToRadians(Real(spec,TEXT("degrees"),90.)*u));
            at=pivot+angle.RotateVector(relative);
        }else if(op==TEXT("bifold")){
            // The second leaf follows the moving knuckle of the outside
            // leaf and rotates by the opposite angle. Both handles remain
            // in front of the slide, clear of the worker and receptacle.
            auto outer=FQuat(dir,FMath::DegreesToRadians(Real(spec,TEXT("degrees"))*u));
            at=pivot+outer.RotateVector(relative);
            angle=outer.Inverse();
        }else if(op==TEXT("reveal"))on=progress>=a;
        else if(op==TEXT("remove"))on=progress<a;
        m->SetRelativeTransform(FTransform(angle,at,scale));
        m->SetVisibility(on);
    }
    void PoseParts(const JO& x,double t,double f,double u)
    {
        if(!Pick(x)&&!Move.Triggered&&u>=Real(x,TEXT("switchAt"),1.2)&&(CompleteWith(x)||Num(x,TEXT("operates"))!=0)){
            Move.Triggered=true;
            if(!Move.Matched)Sound(TEXT("Latch"),.38f);
            UE_LOG(LogTemp,Display,TEXT("SF_MACHINE S%02d token=%d progress=%.3f mask=%d"),Test.Active(),Chosen,u,LiveMask());
        }
        // A dolly shot follows the sampled part itself. Its offset and
        // the lens are fixed for a shot, without a new cut every tick.
        bool freshShot=false;
        const auto& shots=List(x,TEXT("cuts"));
        while(shots.IsValidIndex(Move.CutIndex)&&Real(shots[Move.CutIndex]->AsObject(),TEXT("begin"))<=t){
            auto frame=shots[Move.CutIndex++]->AsObject();
            Move.Caption=Str(frame,TEXT("caption"));
            if(!List(frame,TEXT("fromPt")).IsEmpty()){
                Move.Eye=Pos(frame,TEXT("fromPt"));
                Move.Focus=Pos(frame,TEXT("to"));
                Move.Fov=Real(frame,TEXT("fov"),57.);
                Move.FollowMesh=Num(frame,TEXT("follow"),-1);
                freshShot=true;
                Move.Cut=true;
            }
        }
        for(auto& v:List(x,TEXT("rig"))){
            JO part=v->AsObject();
            int mesh=Num(part,TEXT("mesh"),-1),start=Num(part,TEXT("data"),-1);
            if(!Move.Data.Legal(start,10))continue;
            if(auto* m=Component(mesh)){
                const bool on=t>=Real(part,TEXT("from"),0.)&&t<Real(part,TEXT("through"),100.);
                if(on)m->SetRelativeTransform(Move.Data.Sample(start,f,10,true));
                m->SetVisibility(on);
            }
        }
        if(Move.FollowMesh>=0){
            if(auto* rider=Component(Move.FollowMesh)){
                const V at=rider->GetRelativeLocation();
                const V eye=at+Move.Eye;
                const V aim=at+Move.Focus;
                if(freshShot||!Cam.IsValid()||PC->GetViewTarget()!=Cam.Get())Camera(eye,aim,Move.Fov);
                else{
                    CameraCenter=aim;
                    Cam->SetActorLocationAndRotation(Area.Origin+eye,(aim-eye).Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
                }
            }
        }else if(freshShot)Camera(Move.Eye,Move.Focus,Move.Fov);
        if(!Move.Cut&&u>=Real(x,TEXT("cutAt"),1.2)){
            if(auto view=Child(x,TEXT("outcome"))){
                Camera(Pos(view,TEXT("fromPt")),Pos(view,TEXT("to")),Real(view,TEXT("fov"),57.));
                Move.Cut=true;
            }
        }
        if(Move.Channel>=0){
            if(auto* m=Component(Move.Part)){
                auto pose=Move.Data.Sample(Move.Channel,f,10,true);
                const double hide=Real(x,TEXT("transfer"),1.2);
                const double fit=Real(x,TEXT("fitScale"),1.);
                if(fit!=1.){
                    double scale=FMath::Lerp(1.,fit,Ease((u-.09)/.21));
                    V grip=Pos(x,TEXT("mount"));
                    pose.AddToTranslation(pose.GetRotation().RotateVector(grip)*(1.-scale));
                    pose.SetScale3D(V(scale));
                }
                m->SetRelativeTransform(pose);
                m->SetVisibility(u<hide);
            }
        }
        if(!Pick(x))for(auto& v:List(Job(),TEXT("machinery"))){
            const auto spec=v->AsObject();
            const int token=Num(spec,TEXT("token"),-1);
            if(Num(spec,TEXT("bit"))!=Performing||(token>=0?token!=Chosen:!CompleteWith(x)))continue;
            DriveDevice(spec,u);
        }
    }
    void TakeEffect(const JO& x)
    {
        Number=Test.Active();LastMask=Test.Current.Mask;
        auto& c=Test.Current;
        const int bit=Performing;
        c.Trace(TEXT("object"),Chosen,bit);
        if(Pick(x)){
            c.Taken|=Tile(Chosen);
            c.Pack.AddUnique(Chosen);
            SetTool(Chosen);
            if(!Move.Matched)Sound(TEXT("Catch"),.27f);
            Test.Save();
        }else{
            c.Placed|=Tile(Chosen);
            if(Source(x)>=0)c.Pack.Remove(Source(x));
            if(ActiveSlot==Source(x))ActiveSlot=-1;
            PinGoal=-1;
            if(CompleteWith(x)){
                if(!Test.Confirm(bit,AltPerform)){ErrorOut(TEXT("조치 상태를 확인해 주세요."));return;}
                Move.Complete=true;
            }else Test.Save();
            if(!Move.Triggered&&!Move.Matched)Sound(TEXT("Latch"),.38f);
        }
        RefreshSlots();Reminder();
        UE_LOG(LogTemp,Display,TEXT("SF_HAND_END S%02d token=%d pick=%d taken=%x placed=%x pack=%d mask=%d"),Test.Active(),Chosen,Pick(x),
               c.Taken,c.Placed,c.Pack.Num(),c.Mask);
    }
    void ObjectMotion()
    {
        const JO x=Object(Chosen);
        if(!x){FinishMove(false);return;}
        double t=Now-MotionStart;
        if(!Move.Aligned){
            V stand=Pos(x,TEXT("stand"));
            const double gap=V::Dist2D(Here,stand);
            if(gap>6.7||FMath::Abs(FMath::UnwindDegrees(Yaw-Real(x,TEXT("yaw"))))>11.){
                if(t<2.94)return;
                FHitResult blocker;
                ClearApproach(stand,&blocker);
                UE_LOG(LogTemp,Warning,TEXT("SF_CONTACT_LIMIT %s %s radius=%.1f"),*GetNameSafe(blocker.GetActor()),*GetNameSafe(blocker.GetComponent()),
                    CastChecked<ACharacter>(P)->GetCapsuleComponent()->GetScaledCapsuleRadius());
                UE_LOG(LogTemp,Warning,TEXT("SF_HAND_BLOCK S%02d token=%d d=%.2f z=%.2f yaw=%.1f target=%.1f"),Test.Active(),Chosen,gap,
                    Here.Z-stand.Z,Yaw,Real(x,TEXT("yaw")));
                FinishMove(false);return;
            }
            if(FMath::Abs(Here.Z-stand.Z-90.)>25.){
                if(t<1.03)return;
                FinishMove(false);return;
            }
            if(!PoseOperator(x)){
                FinishMove(false);ErrorOut(TEXT("작업 동작 자료를 확인해 주세요."));return;
            }
            t=0.;
        }
        const double u=FMath::Clamp(t/Move.Length,0.,1.);
        const double f=FMath::Min(t*30.,double(Move.Data.Frames-1));
        if(Move.Committed<0.){
            Move.Operator.Play(Move.Data,t,f);
            if(Move.Partner.Body)Move.Partner.Play(Move.Data,t,f);
            PoseParts(x,t,f,u);
            if(!Move.Sounded&&!Move.Matched&&t>=(Pick(x)?.94:1.52)){
                Sound(TEXT("Contact"),.31f);Move.Sounded=true;
            }
            if(t<Move.Length)return;
            Move.Committed=Now;
            TakeEffect(x);
            ReleaseDrives();
            if(!Pick(x)&&!Yes(x,TEXT("keep")))PutMesh(Move.Part,V::ZeroVector,0.,false);
            if(!Move.Cut)if(auto cam=Child(x,TEXT("outcome"))){
                Camera(Pos(cam,TEXT("fromPt")),Pos(cam,TEXT("to")),Real(cam,TEXT("fov"),57.));
            }
        }
        if(Now-Move.Committed<(Pick(x)?.04:Child(x,TEXT("outcome"))?1.84:.84))return;
        const bool result=Move.Complete;
        FinishMove(true);
        if(result)Show(Page::Result);
        else {
            if(Pick(x)){
                const FString name=Str(x,TEXT("name"));
                const FString label=Str(Object(PinGoal),TEXT("label"));
                const FString next=label.IsEmpty()?FString():TEXT("사용 위치  ·  ")+label;
                Notify(Notice::Got,name+TEXT(" 획득"),next,false,4.,Str(x,TEXT("item")));
            }else Message(Str(x,TEXT("result"),TEXT("완료")),false,2.3);
        }
    }
