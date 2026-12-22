    // This optional link lives only for the child process started by the local
    // Django server. Only session files leave the engine. UE owns gameplay,
    // case assignment, checkpointing, the action graph and the final score.
    FString LinkHome,LastNotice,PublishedRun,WaitingHint;
    bool WebStarted=false,WebConnected=false,WebPaused=false;
    // Draw runs after the world has already rendered this frame. Teleporting
    // here cannot replace the old camera image in that frame. Block the
    // startup view, then publish only after the new camera has drawn twice.
    int SceneFrames=0;
    bool SceneReady() const {return SceneFrames>=5;}
    bool HideInitialScene() const {return !Error && SceneFrames<3;}
    void SceneRendered()
    {
        if(SceneReady()||Error||!Live||!Area.Root||!PC->PlayerCameraManager)return;
        const V focus=PC->GetViewTarget()==Cam.Get()&&Cam.IsValid()?
            Cam->GetActorLocation():P->GetActorLocation();
        const V eye=PC->PlayerCameraManager->GetCameraLocation();
        if(eye.ContainsNaN() || V::DistSquared(eye,focus)>FMath::Square(1600.)){
            SceneFrames=0;
            return;
        }
        ++SceneFrames;
        if(SceneReady())UE_LOG(LogTemp,Display,TEXT("SF_INITIAL_VIEW_OK frame=%d site=%s page=%d case=%d"),Frame,Area.Yard?TEXT("Port"):TEXT("Main"),int(State),Test.Active());
    }
    double NextCheck=0.,HintLimit=0.,LastContact=0.;
    PodLine PendingLine;
    FString LinkFile(const TCHAR* key)const{return LinkHome/key;}
    bool WebSend(const FString& base,const JO& data)const
    {
        if(LinkHome.IsEmpty())return false;
        FString text;
        auto json=TJsonWriterFactory<>::Create(&text);
        if(!FJsonSerializer::Serialize(data.ToSharedRef(),json))return false;
        const FString dest=LinkHome/base,tmp=dest+TEXT(".writing");
        return FFileHelper::SaveStringToFile(text,*tmp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)&&
               IFileManager::Get().Move(*dest,*tmp,true,true);
    }
    JO WebRead(const TCHAR* name)const
    {
        const FString path=LinkFile(name);
        return IFileManager::Get().FileExists(*path)?Json(path):nullptr;
    }
    void BootWeb()
    {
        LinkHome=FPlatformMisc::GetEnvironmentVariable(TEXT("SF_TRAINING_LINK"));
        if(LinkHome.IsEmpty()||!WebRead(TEXT("session.json"))){
            ErrorOut(TEXT("현장 연결을 확인해 주세요."));return;
        }
        UE_LOG(LogTemp,Display,TEXT("SF_ACADEMY_READY"));
    }
    void BeginWeb()
    {
        if(WebStarted)return;
        WebStarted=true;
        JO setup=WebRead(TEXT("session.json"));
        const FString mode=Str(setup,TEXT("mode"));
        const int drill=Num(setup,TEXT("case"));
        if(!Test.Read()||(setup->HasField(TEXT("types"))&&!Test.DecodeTypes(setup,ExamTypes))){
            ErrorOut(TEXT("관리자 출제 유형을 확인해 주세요."));return;
        }
        // Course checkpoints are seeded by Django with the assigned order.
        // Reopening one must never draw another paper or start a drill.
        CourseRun=mode==TEXT("resume")&&!Str(setup,TEXT("course")).IsEmpty();
        if(CourseRun){
            Start(0,true);
            if(!Error&&(!Test.RunId.Equals(Str(setup,TEXT("course")),ESearchCase::IgnoreCase)||
                Test.Types!=ExamTypes||Test.Practice))
                ErrorOut(TEXT("교육 과정과 점검 기록이 일치하지 않습니다."));
        }else if(mode==TEXT("visit")||mode==TEXT("yard"))GoFree();
        else if(drill>=1&&drill<=24){
            Start(drill);
            if(Error)return;
            if(mode==TEXT("film"))Go(Point(Arrival()));
            if(mode==TEXT("field")){
                Test.Enter();
                Test.Current.Watched=true;
                Goto(Str(Job(),TEXT("start")));
            }
        }else Start(0,mode==TEXT("resume"));
        UE_LOG(LogTemp,Display,TEXT("SF_ACADEMY_STARTED"));
    }
    void PostResult()
    {
        if(LinkHome.IsEmpty()||Test.Phase!=Stage::Results||Test.RunId.IsEmpty()||
            Test.RunId==PublishedRun)return;
        JO details=MakeShared<FJsonObject>();
        details->SetStringField(TEXT("key"),Test.RunId);
        details->SetBoolField(TEXT("practice"),Test.Practice);
        if(!Test.Practice&&!Test.Legacy)details->SetArrayField(TEXT("types"),Test.EncodeTypes());
        JA saved;
        for(auto& r:Test.Closed)saved.Add(MakeShared<FJsonValueObject>(r.Encode()));
        details->SetArrayField(TEXT("completed"),saved);
        if(WebSend(TEXT("result-")+Test.RunId+TEXT(".json"),details)){
            PublishedRun=Test.RunId;
            UE_LOG(LogTemp,Display,TEXT("SF_ACADEMY_RESULT %d"),Test.Score());
        }
    }
    // Only a delivered answer can debit a point. Leaving the conversation
    // invalidates its ticket, even if a remote reply is still in flight.
    void CancelWebHint()
    {
        WaitingHint.Empty();
        PendingLine=PodLine();
        HintLimit=0.;
    }
    bool AskWeb(const PodLine& local)
    {
        if(LinkHome.IsEmpty()||!Test.Active()||!local.Charged)return false;
        if(!WaitingHint.IsEmpty())return true;
        const FString request=FGuid::NewGuid().ToString(EGuidFormats::Digits);
        JO q=MakeShared<FJsonObject>();
        q->SetStringField(TEXT("key"),Test.RunId);
        q->SetStringField(TEXT("ticket"),request);
        q->SetStringField(TEXT("question"),local.Question);
        q->SetStringField(TEXT("directions"),local.Reply);
        q->SetStringField(TEXT("basis"),local.Source);
        q->SetBoolField(TEXT("specific"),!local.Key.IsEmpty()||NeedTalk()||Test.Done());
        q->SetObjectField(TEXT("current"),Test.Current.Encode());
        if(!WebSend(TEXT("hint-")+request+TEXT(".json"),q)){
            PodBubble(false,TEXT("포드에 연결할 수 없어요. 점수는 그대로예요."));
            return true;
        }
        PendingLine=local;WaitingHint=request;
        HintLimit=FPlatformTime::Seconds()+26.;
        if(PodCost)PodCost->SetText(FText::FromString(TEXT("포드가 현장을 확인하고 있어요…")));
        if(PodField)PodField->SetText(FText::GetEmpty());
        return true;
    }
    void ReadWebHint(double clock)
    {
        if(WaitingHint.IsEmpty()||State!=Page::Pod||!PodLog)return;
        JO response=WebRead(*(WaitingHint+TEXT(".reply")));
        if(!response&&clock<HintLimit)return;
        PodLine line=PendingLine;
        const bool ok=Str(response,TEXT("ticket"))==WaitingHint&&!Str(response,TEXT("answer")).IsEmpty();
        CancelWebHint();
        if(ok){
            line.Reply=Str(response,TEXT("answer")).Left(1600);
            line.Source=Str(response,TEXT("basis")).Left(250);
            line.Generated=Str(response,TEXT("source"))==TEXT("ai");
            line.Charged=Yes(response,TEXT("charge"));
        }else{
            line.Source+=TEXT("    ·    포드 연결 지연, 감점 없음");
            line.Charged=false;
        }
        const bool repeat=line.Charged&&Test.Current.Hints.ContainsByPredicate([&](const PodLine& h){
            return (line.Reply==h.Reply&&line.Source==h.Source)||(!line.Key.IsEmpty()&&h.Key==line.Key);
        });
        PodReceipt(line,repeat);
        if(line.Charged&&!repeat)Test.ReceiveHint(line);
        ShowCost();
    }
    void WebStatus()
    {
        if(LinkHome.IsEmpty())return;
        const bool pod=State==Page::Pod&&PodField.IsValid();
        const bool pointer=PC->bShowMouseCursor||Cursor||Speaking||pod||State==Page::Reason||State==Page::Manual;
        const bool sheet=State==Page::Finish&&Test.Phase==Stage::Results&&!OnShelf;
        const FString prompt=pod?PodField->GetText().ToString().Left(500):FString();
        const FString key=FString::Printf(TEXT("%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%d:%s:%s:%s"),
            int(State),int(Test.Phase),Test.Active(),SceneReady(),pointer,sheet,Test.Current.Mistakes,
            Test.Current.Mask,Test.Closed.Num(),Test.Practice,CanReadNotes(),*Test.RunId,*WaitingHint,*prompt)
            +(State==Page::Manual?Manual.Id+Ito(Manual.Step):FString());
        if(key==LastNotice&&!Error)return;
        JO m=MakeShared<FJsonObject>();
        m->SetBoolField(TEXT("ready"),WebStarted&&SceneReady()&&!Error);
        m->SetBoolField(TEXT("pointer"),pointer);
        if(State==Page::Manual){
            m->SetStringField(TEXT("exercise"),Manual.Id);
            m->SetNumberField(TEXT("step"),Manual.Step);
        }
        m->SetBoolField(TEXT("pod"),pod);
        if(pod)m->SetNumberField(TEXT("podScale"),Sizes.Pod);
        m->SetBoolField(TEXT("notebook"),CanReadNotes());
        if(State==Page::Notes&&!Home){
            JO notes=MakeShared<FJsonObject>();
            notes->SetStringField(TEXT("resume"),ContinueTest()?ContinueLabel():FString());
            notes->SetNumberField(TEXT("records"),Paper().Closed.Num());
            notes->SetBoolField(TEXT("saved"),OnShelf);
            m->SetObjectField(TEXT("notes"),notes);
        }
        m->SetBoolField(TEXT("menuKey"),State==Page::Game||State==Page::Film||State==Page::Briefing||
            State==Page::TrainingIntro||State==Page::Finish);
        m->SetBoolField(TEXT("finish"),sheet);
        m->SetBoolField(TEXT("practice"),Test.Practice);
        m->SetBoolField(TEXT("course"),CourseRun);
        m->SetBoolField(TEXT("waiting"),!WaitingHint.IsEmpty());
        m->SetStringField(TEXT("prompt"),prompt);
        m->SetStringField(TEXT("key"),Test.RunId);
        m->SetNumberField(TEXT("page"),int(State));
        m->SetNumberField(TEXT("case"),Test.Active());
        m->SetNumberField(TEXT("complete"),Test.Closed.Num());
        m->SetNumberField(TEXT("phase"),int(Test.Phase));
        m->SetNumberField(TEXT("mistakes"),Test.Current.Mistakes);
        m->SetNumberField(TEXT("mask"),Test.Current.Mask);
        if(Error)m->SetStringField(TEXT("error"),Err);
        if(WebSend(TEXT("view.json"),m))LastNotice=key;
    }
    bool PollWeb()
    {
        if(LinkHome.IsEmpty())return true;
        const double clock=FPlatformTime::Seconds();
        if(clock>=NextCheck){
            NextCheck=clock+.055;
            if(IFileManager::Get().FileExists(*LinkFile(TEXT("quit")))){
                PostResult();
                FPlatformMisc::RequestExit(false);
                return false;
            }
            if(!LastContact||IFileManager::Get().FileExists(*LinkFile(TEXT("alive")))){
                LastContact=clock;
                IFileManager::Get().Delete(*LinkFile(TEXT("alive")),false,true,true);
            }
            if(clock-LastContact>95.){PostResult();FPlatformMisc::RequestExit(false);return false;}
            const bool connected=IFileManager::Get().FileExists(*LinkFile(TEXT("playing")));
            if(WebConnected!=connected){
                WebConnected=connected;
                if(!connected){
                    LoseInput();
                    PC->FlushPressedKeys();
                    WebPaused=UGameplayStatics::SetGamePaused(World.Get(),true);
                }else{
                    if(WebPaused)UGameplayStatics::SetGamePaused(World.Get(),false);
                    WebPaused=false;
                    BeginWeb();
                }
            }
            if(JO edit=WebRead(TEXT("input.json"))){
                IFileManager::Get().Delete(*LinkFile(TEXT("input.json")),false,true,true);
                const FString op=Str(edit,TEXT("op"));
                if(op==TEXT("blur")){
                    LoseInput();
                    PC->FlushPressedKeys();
                }else if(op==TEXT("notebook")&&WebConnected&&CanReadNotes()){
                    LoseInput();
                    PC->FlushPressedKeys();
                    Show(Page::Notes);
                }else if(op==TEXT("noteChoice")&&State==Page::Notes&&!Home&&WebConnected){
                    const FString choice=Str(edit,TEXT("text"));
                    if(choice==TEXT("close"))Show(Page::Game);
                    else if(choice.Len()==1&&choice[0]>=TEXT('1')&&choice[0]<=TEXT('6'))
                        Press(NumberKey(choice[0]-TEXT('0')));
                }else if(State==Page::Pod&&PodField&&WebConnected){
                    if(op==TEXT("back"))Show(Page::Game);
                    else if(WaitingHint.IsEmpty()){
                        FString prompt=Str(edit,TEXT("text")).Left(500);
                        if(op==TEXT("send"))SubmitPod(prompt);
                        else if(op==TEXT("edit"))PodField->SetText(FText::FromString(prompt));
                    }
                }
            }
            if(WebConnected)ReadWebHint(clock);
        }
        if(!WebConnected||!WebStarted){WebStatus();return false;}
        return true;
    }
