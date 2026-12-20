    // The fifth handover and the external support request are separate.
    // Keep the visitor at the actual report position until they walk outside.
    int FifthCase()const
    {
        return Test.Closed.Num()==5?Test.Closed.Last().Scenario:0;
    }
    V FifthExit()const
    {
        switch(FifthCase()){
        case 5:return V(12930.,-1466.,0.);
        case 9:return V(14881.,-1174.,0.);
        case 19:return V(11083.,2234.,0.);
        default:return V(15085.,2234.,0.);
        }
    }
    bool LeftFifth()const
    {
        // Leave by any exit, including a side door to the central gallery.
        // Collision and navigation use the same factory footprint in cm.
        if(Here.Z<63.||Here.Z>124.)return false;
        switch(FifthCase()){
        case 5:return Here.X>=12864.;
        case 9:return Here.X<13330.||Here.X>16432.||Here.Y< -3094.||Here.Y> -1364.;
        case 19:return Here.X<9566.||Here.X>12456.||Here.Y< -969.||Here.Y>1993.;
        case 8:return Here.X<13328.||Here.X>16470.||Here.Y< -969.||Here.Y>1993.;
        default:return false;
        }
    }
    bool Calling=false,CallHidden=false,PhonePose=false;
    int RingCount=0,Handset=-1,CallShot=-1;
    double RingStart=0.,VoiceStart=0.;
    TakeBuffer DispatchPose;
    FilmActor Visitor;
    TStrongObjectPtr<USoundWaveProcedural> CallWave;
    TWeakObjectPtr<UAudioComponent> DispatchAudio;
    FTransform DispatchRoot=FTransform::Identity;
    Rot DispatchLook=Rot::ZeroRotator;
    JO Dispatch()const{return Child(Area.Graph,TEXT("dispatch"));}
    void EndVoice()
    {
        if(DispatchAudio.IsValid()){
            DispatchAudio->Stop();
            DispatchAudio->DestroyComponent();
        }
        DispatchAudio.Reset();CallWave.Reset();
    }
    void VoiceClip(const TCHAR* clip,float volume)
    {
        EndVoice();
        if(Arg(TEXT("NoSound"))||!World.IsValid())return;
        TArray<uint8> raw;
        if(!FFileHelper::LoadFileToArray(raw,*Data(clip))||raw.Num()<32||raw.Num()>24000*60)return;
        CallWave.Reset(NewObject<USoundWaveProcedural>());
        CallWave->SetSampleRate(24000);
        CallWave->NumChannels=1;CallWave->bLooping=false;
        CallWave->Duration=raw.Num()/48000.f;
        CallWave->SoundGroup=SOUNDGROUP_Voice;
        CallWave->QueueAudio(raw.GetData(),raw.Num());
        DispatchAudio=UGameplayStatics::SpawnSound2D(World.Get(),CallWave.Get(),volume,1.f,0.f,nullptr,false,false);
    }
    void CloseSupport()
    {
        EndVoice();
        if(IsValid(Visitor.Body))Visitor.Body->DestroyComponent();
        Visitor=FilmActor();
        DispatchPose=TakeBuffer();
        if(Area.Model.IsValidIndex(Handset)){
            auto& unit=Area.Model[Handset];
            if(IsValid(unit.Mesh))unit.Mesh->SetVisibility(false);
            unit.Controlled=false;
        }
        if(PhonePose){
            P->SetActorHiddenInGame(CallHidden);
            PC->SetControlRotation(DispatchLook);
            PC->SetViewTarget(P);
            PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        }
        Handset=CallShot=-1;Calling=PhonePose=false;
    }
    void RingSupport()
    {
        if(Test.Phase!=Stage::Phone||!Test.OutsideFifth||Area.Yard)return;
        Show(Page::Call);
        RingStart=Now;RingCount=1;Calling=false;ToastEnd=0.;
        VoiceClip(TEXT("VisitorRing.pcm"),.83f);
        UE_LOG(LogTemp,Display,TEXT("SF_CALL_RING from=S%02d here=%s"),FifthCase(),*Here.ToString());
    }
    bool HoldPhone(const JO& info)
    {
        ACharacter* ch=Cast<ACharacter>(P);
        if(!ch||!ch->GetMesh()||!info)return false;
        const int model=Num(info,TEXT("mesh"),-1);
        if(!Area.Model.IsValidIndex(model)||!Component(model))return false;
        TArray<uint8> raw;
        DispatchPose.Frames=Num(info,TEXT("frames"));
        if(!FFileHelper::LoadFileToArray(raw,*Data(TEXT("VisitorCall.pose")))||raw.Num()%4||raw.Num()>1200000||
           DispatchPose.Frames<2||DispatchPose.Frames>601)return false;
        DispatchPose.Values.SetNumUninitialized(raw.Num()/4);
        FMemory::Memcpy(DispatchPose.Values.GetData(),raw.GetData(),raw.Num());
        const int sample=Num(info,TEXT("carry"),-1);
        if(!DispatchPose.Legal(sample,10))return false;
        Visitor.Spawn(Area,Area,info,DispatchPose,ch->GetMesh());
        if(!IsValid(Visitor.Body))return false;
        Handset=model;Area.Model[Handset].Controlled=true;
        CallHidden=P->IsHidden();DispatchLook=PC->GetControlRotation();
        P->SetActorHiddenInGame(true);
        const double sole=ch->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        DispatchRoot=FTransform(Rot(0,Yaw,0),Here-V(0,0,sole-.36));
        return true;
    }
    void AnswerSupport()
    {
        if(Calling||State!=Page::Call||Test.Phase!=Stage::Phone||!Test.OutsideFifth)return;
        Calling=true;VoiceStart=Now;CallShot=-1;
        PhonePose=HoldPhone(Dispatch());
        VoiceClip(TEXT("VisitorCall.pcm"),1.f);
        UE_LOG(LogTemp,Display,TEXT("SF_CALL_PICKUP pose=%d handset=%d duration=%.3f"),PhonePose,Handset,Real(Dispatch(),TEXT("length")));
    }
    void EndSupport()
    {
        if(!Calling||State!=Page::Call)return;
        Test.Phone();Show(Page::Game);
        Notify(Notice::Route,TEXT("G1 승차장으로 이동하세요"),TEXT("해진조선 출장 차량이 대기 중입니다."));
        Reminder();
    }
    void SupportKey(const FKey& key)
    {
        if(Calling){
            if((key==EKeys::Tab||key==EKeys::Escape||key==EKeys::BackSpace)&&Now-VoiceStart>.65)EndSupport();
            return;
        }
        if(key==EKeys::E||key==EKeys::Enter||key==EKeys::SpaceBar)AnswerSupport();
        if(key==EKeys::Tab||key==EKeys::Escape||key==EKeys::BackSpace){
            Show(Page::Game);Notify(Notice::Radio,TEXT("해진조선 부재중 전화"),TEXT("E로 다시 전화할 수 있습니다."));
        }
    }
    void TickSupport()
    {
        if(Test.Phase!=Stage::Phone||Area.Yard)return;
        if(State==Page::Game&&!Test.OutsideFifth&&!Performing&&ReadNumber(P,TEXT("DoorMode"))<=0&&LeftFifth()){
            if(ACharacter* ch=Cast<ACharacter>(P))if(ch->GetCharacterMovement()->IsFalling())return;
            Test.ReachExit();RingSupport();return;
        }
        if(State!=Page::Call)return;
        if(!Calling){
            if(RingCount<3&&Now-RingStart>=3.28*RingCount){
                ++RingCount;VoiceClip(TEXT("VisitorRing.pcm"),.65f);
            }
            return;
        }
        const double elapsed=Now-VoiceStart;
        const auto spec=Dispatch();
        const double span=Real(spec,TEXT("length"),19.44);
        if(elapsed>=span){EndSupport();return;}
        if(!PhonePose)return;
        // Keep both ends at natural speed. Lengthen only the listening pose.
        const double t=elapsed<1.76?elapsed:elapsed>span-1.81?13.-(span-elapsed):
            1.76+(elapsed-1.76)*9.43/(span-3.57);
        const double frame=t*30.;
        Visitor.Play(DispatchPose,t,frame);
        const V anchor=DispatchRoot.TransformPosition(Visitor.Body->GetRelativeLocation());
        Visitor.Body->SetRelativeLocationAndRotation(anchor,DispatchRoot.GetRotation());
        auto* mobile=Area.Model[Handset].Mesh;
        const auto pose=DispatchPose.Sample(Num(spec,TEXT("carry")),frame,10,true);
        mobile->SetRelativeTransform(pose*DispatchRoot);
        const bool raised=t>.266&&t<12.71;
        if(mobile->IsVisible()!=raised)mobile->SetVisibility(raised);
        // Compose from the handset side, backing off automatically at a wall.
        const int shot=t<1.84?0:t<10.72?1:2;
        const double r=Ease((t-2.)/8.4);
        const V offset=shot==0?V(156.,167.,148.):shot==1?V(125.+21.*r,119.-19.*r,164.):V(146.,196.,148.);
        const V gaze=DispatchRoot.TransformPosition(shot==1?V(5.,2.,154.):V(6.,1.,136.));
        V eye=DispatchRoot.TransformPosition(offset);
        FHitResult block;
        FCollisionQueryParams args(SCENE_QUERY_STAT(SFCallLens),false,P);
        if(World->SweepSingleByChannel(block,Area.Origin+gaze,Area.Origin+eye,FQuat::Identity,
           ECC_Camera,FCollisionShape::MakeSphere(8.f),args)&&block.Time>.25f){
            eye=FMath::Lerp(gaze,eye,double(block.Time)-.03);
        }
        if(shot!=CallShot||!Cam.IsValid()||PC->GetViewTarget()!=Cam.Get()){
            Camera(eye,gaze,shot==1?42.:49.);CallShot=shot;
        }else{
            CameraCenter=gaze;
            Cam->SetActorLocationAndRotation(Area.Origin+eye,(gaze-eye).Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
        }
    }
    void DrawSupport(const Paint& b)
    {
        const double t=FMath::Max(0.,Now-(Calling?VoiceStart:RingStart));
        const double cx=b.W*.5;
        if(!Calling){
            // F01. Keep the world and route visible while the phone rings.
            const double w=610.,x=cx-w*.5,y=30.-142.*(1.-Ease(t/.29)),cy=y+53.;
            const Color ink(.008f,.014f,.017f),green(.008f,.16f,.10f),light(.833f,.86f,.88f);
            b.Box(x,y+6.,w,106.,Color(0,0,0,.24f),53.);
            b.Box(x,y,w,106.,Color(.987f,.993f,.995f),53.);
            const double pulse=FMath::Sin(t*26.)*1.6*FMath::Pow(FMath::Max(0.,FMath::Cos(t*3.1)),3.);
            const V2 a(x+45.+pulse,cy);
            b.Line(a.X-14.,a.Y-13.,a.X-9.,a.Y+1.,green,4.);
            b.Line(a.X-9.,a.Y+1.,a.X+1.,a.Y+10.,green,4.);
            b.Line(a.X+1.,a.Y+10.,a.X+14.,a.Y+14.,green,4.);
            b.Line(a.X-15.,a.Y-14.,a.X-6.,a.Y-16.,green,7.);
            b.Line(a.X+15.,a.Y+6.,a.X+13.,a.Y+15.,green,7.);
            b.Text(TEXT("해진조선"),x+85.,y+19.,25.,ink,182.);
            b.Text(TEXT("협력사 안전관리팀"),x+85.,y+58.,15.,ink,182.);
            const bool later=MenuTarget(EKeys::Tab,x+275.,y+15.,137.,76.);
            const bool answer=MenuTarget(EKeys::E,x+424.,y+15.,170.,76.);
            b.Box(x+275.,y+15.,137.,76.,later?Color(.635f,.704f,.75f):light,38.);
            b.Box(x+424.,y+15.,170.,76.,answer?Color(.009f,.26f,.175f):green,38.);
            b.Center(TEXT("Tab  나중에"),x+343.5,y+41.,18.,ink,115.);
            b.Keycap(TEXT("E"),x+442.,y+39.,29.,28.,b.White,answer?Color(.009f,.26f,.175f):green,true);
            b.Text(TEXT("전화 받기"),x+481.,y+41.,18.,b.White,96.);
            return;
        }
        const JO call=Dispatch();
        b.Rect(0.,0.,b.W,55.,b.Black);
        b.Spot({30.,27.},b.Mint,5.);
        b.Text(TEXT("해진조선  ·  안전관리팀"),49.,15.,18.,b.White,345.);
        b.Text(TEXT("통화 중    00:")+S2(FMath::FloorToInt(t)),318.,17.,15.,b.Mint,180.);
        b.End(TEXT("TAB    통화 장면 건너뛰기"),b.W-29.,17.,15.,b.Fog);
        b.Rect(0.,b.H-96.,b.W,96.,b.Black);
        for(const auto& row:List(call,TEXT("caption"))){
            const auto msg=row->AsObject();
            if(t<Real(msg,TEXT("begin"))||t>Real(msg,TEXT("end"))+.17)continue;
            const bool reply=Yes(msg,TEXT("reply"));
            b.Center(reply?TEXT("나"):TEXT("해진조선 안전관리팀"),cx,b.H-82.,15.,reply?b.Gold:b.Mint);
            b.Center(Str(msg,TEXT("text")),cx,b.H-55.,23.,b.White,b.W-140.);
            break;
        }
        b.Progress(0.,b.H-4.,b.W,t/Real(call,TEXT("length"),19.44),b.Mint);
    }
