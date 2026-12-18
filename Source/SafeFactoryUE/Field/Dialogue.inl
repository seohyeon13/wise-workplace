    // Dialogue is anchored to the actual actor. Preserve the previous view,
    // including first person, when leaving a conversation or returning to work.
    bool Speaking=false,HadCursor=false,WasHidden=false;
    int LineIndex=0;
    double TalkStarted=0.,ViewYaw=0.;
    Rot ViewBefore=Rot::ZeroRotator;
    V FaceCenter=V::ZeroVector;
    TWeakObjectPtr<AActor> PrevView;
    TWeakObjectPtr<ACameraActor> Portrait;
    int Hot=0;
    double ChoicePan=0.;
    JO Speaker()const
    {
        if(Partner>0)return Item(Job(),TEXT("also"),Partner-1);
        return Job();
    }
    bool IsChat(Page p)const{return p==Page::Stop||p==Page::Sign;}
    void EndConversation()
    {
        if(!Speaking)return;
        Speaking=false;
        if(PC){
            PC->SetViewTarget(PrevView.IsValid()?PrevView.Get():P);
            PC->SetControlRotation(ViewBefore);
            PC->PlayerCameraManager->SetGameCameraCutThisFrame();
            PC->bShowMouseCursor=HadCursor;
            if(!HadCursor)PC->SetInputMode(FInputModeGameOnly());
        }
        if(P)P->SetActorHiddenInGame(WasHidden);
        PrevView.Reset();
        if(Portrait.IsValid()){Portrait->Destroy();Portrait.Reset();}
        Hot=0;
    }
    void Speak(bool boss,int who=0)
    {
        if(!Job()||!Before.Action.On)return;
        SetPointer(false);
        Partner=boss?0:who;
        if(!boss&&!Stopped()&&(!WorkerReach(Job())||NearestWorker!=who))return;
        Show(boss?Page::Sign:Page::Stop);
        TalkStarted=Now;LineIndex=0;Hot=0;ChoicePan=1.;
        const V at=boss?Pos(Job(),TEXT("lead")):Before.At(Partner);
        FaceCenter=boss?at+V(0,0,155.):Before.At(Partner,true);
        ViewYaw=boss?(Here-at).Rotation().Yaw:Real(Before.Role(Partner),Before.Retired?TEXT("safeFace"):TEXT("face"));
        ViewBefore=PC->GetControlRotation();
        PrevView=PC->GetViewTarget();
        WasHidden=P->IsHidden();
        HadCursor=PC->bShowMouseCursor;
        Portrait=World->SpawnActor<ACameraActor>();
        if(Portrait.IsValid()){
            Portrait->GetCameraComponent()->bConstrainAspectRatio=false;
            PC->SetViewTarget(Portrait.Get());
            PC->PlayerCameraManager->SetGameCameraCutThisFrame();
            P->SetActorHiddenInGame(true);
        }
        Speaking=true;
        PC->bShowMouseCursor=true;
        PC->SetInputMode(FInputModeGameAndUI().SetLockMouseToViewportBehavior(EMouseLockMode::LockOnCapture).SetHideCursorDuringCapture(false));
        UE_LOG(LogTemp,Display,TEXT("SF_TALK id=%d who=%d distance=%.1f p=%s"),Test.Active(),boss?-1:Partner,V::Dist2D(Here,at),*at.ToString());
    }
    void ConversationCamera()
    {
        if(!Speaking||!Portrait.IsValid())return;
        const bool boss=State==Page::Sign||(State==Page::Reason&&Selected==512);
        if(!boss&&Before.Action.On){
            const V head=Before.At(Partner,true);
            FaceCenter=FMath::Lerp(FaceCenter,head,FMath::Clamp(Delta*13.,0.,1.));
        }else if(boss){
            for(auto& a:Area.Crowd)if(a.Rig&&a.Story==Test.Active()&&a.Chief){
                const int h=a.Rig->GetBoneIndex(TEXT("head"));
                if(h>=0){
                    V head=a.Rig->GetBoneLocation(TEXT("head"))-Area.Origin;
                    if(V::DistSquared2D(head,a.At)<112.*112.)
                        FaceCenter=FMath::Lerp(FaceCenter,head,FMath::Clamp(Delta*9.,0.,1.));
                }
                break;
            }
        }
        const double t=Now-TalkStarted;
        const double angle=ViewYaw+(boss?-11.5:12.25);
        // Keep the press operator in front of passing colleagues.
        const double distance=(Test.Active()==24||Test.Active()==1)&&!boss?119.:188.-3.*Ease(t/2.);
        const V eye=FaceCenter+Facing(angle)*distance+V(0,0,12.);
        const V target=FaceCenter-V(0,0,boss?5.:Test.Active()==11||(Test.Active()==7&&Partner==1)?1.:6.6);
        int32 w=0,h=0;
        PC->GetViewportSize(w,h);
        const double aspect=h>0?double(w)/h:16./9.;
        // Centre the face in the visible strip above the dialogue. Ease out
        // when the choices replace it, without panning across the actor.
        ChoicePan+=((IsChat(State)?1.:0.)-ChoicePan)*(1.-FMath::Exp(-13.*Delta));
        const Rot aim=(target-eye).Rotation();
        const double height=49.5-ChoicePan*7.5;
        Portrait->SetActorLocationAndRotation(Area.Origin+eye,aim,false,nullptr,ETeleportType::TeleportPhysics);
        Portrait->GetCameraComponent()->SetFieldOfView(float(FMath::RadiansToDegrees(2.*FMath::Atan(height*aspect/distance))));
    }
    void RunEncounter(int talk)
    {
        if(State==Page::Film)return;
        int id=Test.Active();
        if(Before.Action.On&&id!=Before.Action.Id)Before.Close(Area,PC,P);
        if(!id)return;
        if(!Before.Action.On&&!Before.Begin(Area,PC,P,id,Stopped(),Film.All)){
            if(!Error)ErrorOut(TEXT("작업 장면 자료를 읽지 못했습니다.  ")+Id(id));
            return;
        }
        Before.Update(Area,talk==1?Partner:-1,Stopped()||Performing==STOP||AwaitPartner(),Delta,State==Page::Briefing&&Now-DebriefTime<.23);
        ConversationCamera();
    }
    void DialogueAction()
    {
        if(State==Page::Stop){
            if(Stopped()){Alert=TEXT("작업 중지와 안전구역 대피를 확인했습니다.");return;}
            if(AwaitPartner()){
                // Both activities were halted together. Ask the second
                // person in the same bay in person and assess the reason once.
                Selected=STOP;Alternate=false;BeginDirective();
            }else Ask(STOP);
        }else if(State==Page::Sign){
            if(!Test.Done()||!Stopped()){
                Alert=TEXT("아직 확인하지 못한 조치가 남아 있습니다. 작업자와 설비 상태를 다시 확인해 주세요.");
                return;
            }
            Ask(512);
        }
    }
    void DialogueNext()
    {
        if(State==Page::Stop&&!Stopped()&&!AwaitPartner()&&LineIndex+1<List(Speaker(),TEXT("words")).Num())++LineIndex;
        else Show(Page::Game);
    }
    // D01-16 and D06 share the same frame, actor camera and button targets.
    void DialogPage(const Paint& b)
    {
        const bool boss=State==Page::Sign,confirmed=!boss&&Stopped();
        const auto who=Speaker();
        const auto& lines=List(who,TEXT("words"));
        const bool next=!boss&&!confirmed&&!AwaitPartner()&&LineIndex+1<lines.Num();
        FString name=boss?Str(Job(),TEXT("chief")):Str(who,TEXT("speaker"));
        int32 space;
        if(!boss&&name.FindChar(TEXT(' '),space))name.LeftInline(space);
        FString line=Alert;
        if(line.IsEmpty()){
            if(boss)line=Test.Done()?TEXT("요청한 조치를 모두 확인했습니까? 마지막으로 기록을 함께 확인하죠."):
                TEXT("작업자와 설비를 모두 확인한 뒤 최종 확인을 요청해 주세요. 하나라도 남아 있으면 인계할 수 없습니다.");
            else if(confirmed)line=Str(Job(),TEXT("ack"));
            else if(AwaitPartner())line=Partner?TEXT("토치도 껐습니다. 저도 작업대를 떠나면 될까요?"):TEXT("세척을 멈추고 있기만 하면 되나요? 어디로 이동할까요?");
            else line=lines.IsValidIndex(LineIndex)?lines[LineIndex]->AsString():Str(Case(),TEXT("speech"));
        }
        const Color night=Color::FromSRGBColor(FColor(7,9,10)),yellow=Color::FromSRGBColor(FColor(255,210,87));
        const double bottom=b.H-180.,left=FMath::Max(60.,(b.W-1430.)*.5),right=b.W-left;
        const double x=right-390.,w=x-left-48.;
        b.Rect(0.,0.,b.W,56.,night);
        b.Rect(0.,bottom,b.W,180.,night);
        const double px=FMath::Min(29.,29.*(2.72*w)/FMath::Max(1.,b.Size(line,29.)));
        const int rows=b.Size(line,px)<=w?1:b.Size(line,px)<=1.82*w?2:3;
        const double textTop=bottom+(180.-34.-rows*(px+10.))*.5;
        b.Text(name,left,textTop,20.,yellow,w,0.,true);
        b.Wrap(line,left,textTop+34.,w,px,Alert.IsEmpty()?b.White:b.Brick,3,10.,true);
        Hot=0;
        if(!confirmed){
            const bool over=MenuTarget(EKeys::One,x,bottom+26.,390.,62.);
            if(over)Hot=1;
            const FString label=boss?FString(TEXT("최종 확인 요청")):
                AwaitPartner()?FString(TEXT("안전구역으로 대피해 주세요")):Str(Job(),TEXT("request"));
            b.Box(x,bottom+26.,390.,62.,over?b.White:yellow,7.);
            b.Text(label,x+195.,bottom+43.,21.,night,364.,.5,true);
        }
        const double by=bottom+(confirmed?62.:98.);
        const bool more=MenuTarget(EKeys::E,x,by,266.,56.);
        const bool quit=MenuTarget(EKeys::Escape,x+276.,by,114.,56.);
        if(more)Hot=2;else if(quit)Hot=3;
        const Color accent=more?yellow:b.White;
        b.Box(x,by,266.,56.,accent,6.);
        b.Box(x+2.,by+2.,262.,52.,night,4.);
        const FString advance=next?TEXT("다음 대사"):TEXT("대화 마치기");
        const double keyX=x+(266.-43.-b.Size(advance,20.))*.5;
        b.Keycap(TEXT("E"),keyX,by+12.,32.,32.,accent,night,true);
        b.Text(advance,keyX+43.,by+15.,20.,accent,169.,0.,true);
        b.Text(TEXT("Esc 닫기"),right-57.,by+15.,20.,quit?yellow:b.White,110.,.5,true);
        if(Now-TalkStarted<.31)b.Rect(0,0,b.W,b.H,Color(0,0,0,float(1.-Ease((Now-TalkStarted)/.31))));
    }
