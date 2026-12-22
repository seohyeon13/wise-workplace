    // Page changes never advance an assessment. Only a confirmed, still valid
    // action can do that, at the end of the operator's gesture.
    void Sound(const FString& clip,float volume=.4f)
    {
        if(Arg(TEXT("NoSound")))return;
        auto* s=Asset<USoundBase>(FString(SoundPath)+TEXT("SW_Floor_")+clip);
        if(s)UGameplayStatics::PlaySound2D(World.Get(),s,volume);
    }
    void Contact()
    {
        const JO j=Job();
        const int id=Test.Active();
        if(!j || !id)return;
        if(!Stopped()){
            Speak(false,NearestWorker);
        }else if(!Test.Done()){
            UseObject();
        }else{
            Speak(true);
        }
    }
    int MarkedChoice=INDEX_NONE;
    double ReasonReadyAt=0.;
    bool ShowingCorrectReason()const{return State==Page::Reason&&ReasonReadyAt>0.;}
    void Ask(int bit,bool alt=false)
    {
        if(!bit){
            Test.Fault(0);
            Alert=TEXT("−1점   이 선택으로는 현장의 위험이 해소되지 않습니다. 다른 조치를 선택하세요.");
            Sound(TEXT("Catch"),.25f);
            return;
        }
        if(Test.Current.Mask&bit){Alert=TEXT("이미 확인한 조치입니다. 다시 선택해도 점수는 바뀌지 않습니다.");return;}
        const int need=Test.Missing(bit);
        if(need){
            Test.Fault(1,bit);
            Alert=TEXT("−1점   먼저 필요한 조치   /   ")+Missing(need);
            Sound(TEXT("Catch"),.23f);
            return;
        }
        ReturnTo=State;
        Selected=bit;
        Alternate=alt;
        MarkedChoice=INDEX_NONE;
        ReasonReadyAt=0.;
        Answers.Reset();
        const JA& options=List(Reason(),TEXT("options"));
        for(int n=0;n<options.Num();n++)Answers.Add(n);
        if(Answers.IsEmpty()){ErrorOut(TEXT("근거 문항 없음   ")+Id(Test.Active()));return;}
        Test.Shuffle(Answers);
        Show(Page::Reason);
    }
    void Step(int index)
    {
        if(State!=Page::Reason||ShowingCorrectReason()||!Answers.IsValidIndex(index))return;
        MarkedChoice=index;
        if(Answers[index]!=Num(Reason(),TEXT("index"),-1)){
            Test.Fault(2,Selected,Answers[index]);
            Alert=TEXT("−1점   이 조치가 막으려는 사고를 생각해 보세요.");
            Sound(TEXT("Catch"),.27f);
            return;
        }
        // Keep the answer on the live HUD before starting the gesture. The
        // world clock pauses with the game, including the streamed session.
        Alert.Empty();
        ReasonReadyAt=Now+.9;
    }
    void BeginDirective()
    {
        if(Selected==STOP && (Stopped()||!Speaking||Partner!=NearestWorker))return;
        Show(Page::Game);
        Performing=Selected;
        AltPerform=Alternate;
        ConfirmOther=Performing==STOP&&Test.Active()==7&&!Test.Current.Heard;
        MotionStart=Now;
        {
            const V target=Performing==STOP?Before.At(Partner):Pos(Job(),TEXT("lead"));
            const double dir=(target-Here).Rotation().Yaw;
            P->SetActorRotation(Rot(0,dir,0));
            WriteFlag(P,TEXT("AtPanel"),false);
            WriteFlag(P,TEXT("IsPointing"),true);
            WriteNumber(P,TEXT("GestureYaw"),dir);
            WriteNumber(P,TEXT("GestureClock"),0.);
            WriteNumber(P,TEXT("GestureStart"),Performing==STOP?34.5:32.666667);
            WriteNumber(P,TEXT("GestureLength"),Performing==STOP?1.5:1.8);
        }
        ToastEnd=0;
    }
    bool WatchingWithdrawal=false,HiddenAtHalt=false;
    void AssemblyView()
    {
        if(WatchingWithdrawal)return;
        Before.Arrive(Job(),0.);
        const JO angle=Child(Job(),TEXT("assemblyView"));
        if(!angle)return;
        WatchingWithdrawal=true;HiddenAtHalt=P->IsHidden();
        P->SetActorHiddenInGame(true);
        Camera(Pos(angle,TEXT("fromPt")),Pos(angle,TEXT("to")),Real(angle,TEXT("fov"),66.));
    }
    void Act()
    {
        if(State==Page::Manual){ExerciseTick();return;}
        if(ShowingCorrectReason()){
            if(Now<ReasonReadyAt)return;
            ReasonReadyAt=0.;
            MarkedChoice=INDEX_NONE;
            if(Selected==STOP||Selected==512)BeginDirective();
            else BeginObject();
            return;
        }
        if(!Performing)return;
        const double t=Now-MotionStart;
        if(Performing!=STOP&&Performing!=512){ObjectMotion();return;}
        if(ConfirmOther){
            if(t<1.39)return;
            Test.Current.Trace(TEXT("talk"),Partner,STOP);
            Test.Current.Heard|=1<<Partner;Test.Save();Reminder();
            WriteFlag(P,TEXT("IsPointing"),false);
            Performing=0;ConfirmOther=false;
            return;
        }
        if(Performing==STOP){
            if(t>=.98)AssemblyView();
            if(t<2.99)return;
            if(WatchingWithdrawal){
                WatchingWithdrawal=false;
                P->SetActorHiddenInGame(HiddenAtHalt);
                PC->SetViewTarget(P);
                PC->PlayerCameraManager->SetGameCameraCutThisFrame();
            }
        }else if(t<1.53)return;
        WriteNumber(P,TEXT("DoorMode"),0);
        WriteFlag(P,TEXT("AtPanel"),false);
        WriteFlag(P,TEXT("IsPointing"),false);
        int bit=Performing;Performing=0;
        Number=Test.Active();LastMask=Test.Current.Mask;
        if(bit==STOP)Test.Current.Trace(TEXT("talk"),Partner,STOP);
        if(!Test.Confirm(bit,AltPerform))return;
        if(bit==512){
            LastMask|=512;ResetHands();
            if(Test.Phase==Stage::Entrance&&!FocusAssignment())return;
            if(CourseRun)UE_LOG(LogTemp,Display,TEXT("SF_COURSE_RESULT slot=%d case=%d points=%d position=%s"),
                Test.Closed.Num(),Number,Test.Closed.Last().Points(),*(Area.Origin+Here).ToString());
        }
        Reminder();
        Show(Page::Result);
        if(bit==512)Sound(TEXT("Latch"),.42f);
    }
    void Next()
    {
        if(CourseRun&&Selected==512&&Test.Phase==Stage::Entrance)
            UE_LOG(LogTemp,Display,TEXT("SF_COURSE_NEXT case=%d position=%s"),Assigned(),*(Area.Origin+Here).ToString());
        Show(Page::Game);
        if(Test.Phase==Stage::Results)Show(Page::Finish);
    }
    bool DoorHere() const
    {
        if(Door<=0||!Campus.Doors.Contains(Door))return false;
        // The CO₂ compartment remains under access control throughout the
        // exercise. Crossing its frontage is not a request to open it.
        return !(Area.Yard&&Test.Active()==24&&Campus.Doors.FindRef(Door).StartsWith(TEXT("CO₂")));
    }
    FString DoorAction()const
    {
        if(!DoorHere())return FString();
        FString cmd;
        switch(Hint){
        case 1:cmd=TEXT("닫기");break;
        case 2:cmd=TEXT("열리는 중");break;
        case 3:cmd=TEXT("닫히는 중");break;
        case 4:cmd=TEXT("통로를 비운 후 닫기");break;
        default:cmd=TEXT("열기");break;
        }
        return cmd;
    }
    int OtherTalk()const
    {
        if(!Test.Active()||!Before.Action.On||Performing)return 0;
        const JO j=Job();
        const double boss=V::Dist2D(Here,Pos(j,TEXT("lead")));
        const double worker=V::Dist2D(Here,Before.At(0));
        if(Close)return 0;
        if(!Test.Done()&&boss<177.&&(Stopped()||boss+21.<worker)
           && Range(Here,Pos(j,TEXT("lead")),180.,133.))return 2;
        if(Stopped()&&worker<172.&&(!Test.Done()||worker+26.<boss)&&Range(Here,Before.At(0),174.,135.))return 1;
        return 0;
    }
    // C05-1. Resolve the same target for the key and for the prompt.
    // Object interaction stays with Hands and Pockets, including both taps.
    enum class ActionKind : uint8 { None,Talk,Lead,Contact,Report,Door };
    struct FieldAction {
        ActionKind Kind=ActionKind::None;
        V Anchor=V::ZeroVector;
        FString Title,Verb;
        bool CanPress=true;
    };
    FieldAction NearbyAction() const
    {
        using K=ActionKind;
        if(Performing||State!=Page::Game)return {};
        const int other=OtherTalk();
        if(other==2||(Close&&Test.Active()&&Test.Done()))
            return {K::Lead,Pos(Job(),TEXT("lead"))+V(0.,0.,146.),TEXT("작업반장"),TEXT("대화하기")};
        if(other==1)return {K::Talk,Before.At(0,true)-V(0.,0.,19.),TEXT("작업자"),TEXT("대화하기")};
        if(Close){
            if(NeedTalk()){
                const FString role=Str(Interview(NearestWorker),TEXT("host"));
                const FString name=role==TEXT("금형 정비")?TEXT("정비 작업자"):role.IsEmpty()?TEXT("작업자"):role+TEXT(" 작업자");
                V head=Before.At(NearestWorker,true);
                if(head.IsNearlyZero())head=WorkerSpot+V(0.,0.,160.);
                return {K::Contact,head-V(0.,0.,16.),name,TEXT("대화하기")};
            }
            if(Test.Phase==Stage::Task)return {K::Contact,V::ZeroVector,FString(),FString()};
            if(Test.Phase==Stage::Results)return {K::Report,Here+V(0.,0.,38.),TEXT("점검 결과"),TEXT("기록 보기")};
            return {};
        }
        if(DoorHere()){
            V at=Here+Facing(Compass)*148.;
            for(const TCHAR* group:{TEXT("doors"),TEXT("entryNames")}){
                for(const auto& row:List(Campus.Graph,group)){
                    const JO door=row->AsObject();
                    if(Num(door,TEXT("index"))==Door){at=Pos(door)-Area.Origin+V(0.,0.,132.);break;}
                }
            }
            FString name=Campus.Doors.FindRef(Door);
            int sep=INDEX_NONE;
            if(name.FindChar(' ',sep)&&sep==2&&FChar::IsDigit(name[1]))name=name.Mid(3).TrimStartAndEnd();
            return {K::Door,at,name,DoorAction(),Hint<2};
        }
        return {};
    }
    void Use()
    {
        using K=ActionKind;
        const auto target=NearbyAction();
        switch(target.Kind){
        case K::Talk:Speak(false);return;
        case K::Lead:Speak(true);return;
        case K::Contact:Contact();return;
        case K::Report:Show(Page::Finish);return;
        case K::Door:
            if(Hint<2)WriteNumber(HUD,TEXT("DoorPulse"),ReadNumber(HUD,TEXT("DoorPulse"))+1.);
            return;
        default:break;
        }
    }
    void Back()
    {
        switch(State){
        case Page::Game:if(LinkHome.IsEmpty())Show(Page::Settings);break;
        case Page::Settings:Show(Page::Game);break;
        case Page::Notes:if(!Home&&LinkHome.IsEmpty())Show(Page::Settings);else Show(Page::Game);break;
        case Page::Exit:Show(Page::Notes);break;
        case Page::Finish:if(Home||OnShelf)Show(Page::Notes);else Show(Page::Game);break;
        case Page::Cases:Show(Page::Drills);break;
        case Page::Types:case Page::Drills:Show(Page::Notes);break;
        case Page::Help:Show(InfoBack==Page::Settings?Page::Settings:Page::Notes);break;
        case Page::Review:Show(Page::Finish);break;
        case Page::Proof:Show(Page::Review);break;
        case Page::Reason:Show(ReturnTo);break;
        case Page::Result:Next();break;
        default:Show(Page::Game);break;
        }
    }
    static int Digit(FKey K)
    {
        if(K==EKeys::One||K==EKeys::NumPadOne)return 1;
        if(K==EKeys::Two||K==EKeys::NumPadTwo)return 2;
        if(K==EKeys::Three||K==EKeys::NumPadThree)return 3;
        if(K==EKeys::Four||K==EKeys::NumPadFour)return 4;
        if(K==EKeys::Five||K==EKeys::NumPadFive)return 5;
        if(K==EKeys::Six||K==EKeys::NumPadSix)return 6;
        if(K==EKeys::Seven||K==EKeys::NumPadSeven)return 7;
        if(K==EKeys::Eight||K==EKeys::NumPadEight)return 8;
        if(K==EKeys::Nine||K==EKeys::NumPadNine)return 9;
        return 0;
    }
    bool ViewingFinalPaper()const
    {
        return State==Page::Finish&&Paper().Phase==Stage::Results&&!Paper().Practice&&!Paper().Closed.IsEmpty();
    }
    void Press(FKey k)
    {
        if(State==Page::TrainingIntro){
            if(k==EKeys::Enter||k==EKeys::E)Show(Page::Game);
            return;
        }
        if(State==Page::HudGuide){HudGuideKey(k);return;}
        if(ShowingCorrectReason())return;
        if(State==Page::Manual){
            if((k==EKeys::Escape||k==EKeys::BackSpace)&&Manual.ReadyAt<=0.)CancelExercise();
            return;
        }
        if(State==Page::Pod){if(k==EKeys::Escape)Show(Page::Game);return;}
        if(State==Page::Film||State==Page::Briefing){ReelControl(k);return;}
        const int number=Digit(k);
        const int i=number-1;
        const bool ok=k==EKeys::E||k==EKeys::Enter||k==EKeys::SpaceBar;
        if(Performing || ReadNumber(P,TEXT("DoorMode"))>0)return;
        if(!Live){
            if(k==EKeys::Escape && Open(false))Show(Page::Settings);
            return;
        }
        if(k==EKeys::T&&(CanReadNotes()||State==Page::Help||State==Page::Settings)){
            OpenHudGuide();return;
        }
        if(k==EKeys::Q&&State==Page::Game){OpenPod();return;}
        if(k==EKeys::Tab&&(State==Page::Game||State==Page::Result)){
            if(CourseRun&&State==Page::Result&&Selected==512&&!Test.Closed.IsEmpty())
                ReviewingFinalReason=!ReviewingFinalReason;
            return;
        }
        if(CourseRun&&State==Page::Result&&Selected==512){
            if(ok)Next();
            return;
        }
        if(k==EKeys::Tab&&ViewingFinalPaper()&&Paper().Closed.IsValidIndex(SelectedRow)){
            Detail=SelectedRow;Show(Page::Review);return;
        }
        if(k==EKeys::Escape || k==EKeys::BackSpace || k==EKeys::Tab){
            if(State!=Page::Game||k==EKeys::Escape)Back();
            return;
        }
        if(k==EKeys::H){Quiet=!Quiet;return;}
        if(k==EKeys::M){Show(State==Page::Map?Page::Game:Page::Map);return;}
        switch(State){
        case Page::Game:
            if(k==EKeys::E||(ok&&!(InField()&&Close)))Use();
            else if(InField()&&Slots.IsValidIndex(i))SetTool(Slots[i].Token);
            break;
        case Page::Map:if(ok)Show(Page::Game);break;
        case Page::Settings:
            if(ok)Show(Page::Game);
            else if(number==1)Show(Page::Notes);
            else if(number==4){InfoBack=Page::Settings;Show(Page::Help);}
            else if(number==9){if(Test.Pending()&&!Test.Practice)Test.Save();Show(Page::Exit);}
            break;
        case Page::Notes:
            if(CourseRun&&number>=1&&number<=3)break;
            if(number==1||(ok&&Home)){
                if(LinkHome.IsEmpty()){
                    DraftTypes=ExamTypes.IsEmpty()?Test.Categories():ExamTypes;
                    Show(Page::Types);
                }else Start();
            }
            else if(number==2)GoFree();
            else if(number==3)Show(Page::Drills);
            else if(number==4){InfoBack=Page::Notes;Show(Page::Help);}
            else if(number==5 && !Paper().Closed.IsEmpty())Show(Page::Finish);
            else if(number==6 && ContinueTest())Start(0,true);
            else if(number==9){if(Test.Pending()&&!Test.Practice)Test.Save();Show(Page::Exit);}
            else if(ok)Show(Page::Game);
            break;
        case Page::Drills:
            if(i>=0&&i<6){Facility=i;Show(Page::Cases);}
            break;
        case Page::Cases:{
            const JA& rows=List(Test.Floor(Facility),TEXT("choices"));
            if(rows.IsValidIndex(i))Start(int(N(rows,i)));
            break;
        }
        case Page::Stop:case Page::Sign:
            if(number==1)DialogueAction();
            else if(ok)DialogueNext();
            break;
        case Page::Reason:Step(i);break;
        case Page::Result:if(ok)Next();break;
        case Page::Pod:break;
        case Page::Types:{
            const auto kinds=Test.Categories();
            if(kinds.IsValidIndex(i)){
                if(DraftTypes.Contains(kinds[i]))DraftTypes.Remove(kinds[i]);
                else DraftTypes.Add(kinds[i]);
            }else if(number==7){
                if(DraftTypes.Num()==kinds.Num())DraftTypes.Reset();else DraftTypes=kinds;
            }else if(ok&&!DraftTypes.IsEmpty()){
                ExamTypes=DraftTypes;
                Start();
            }
            break;
        }
        case Page::Manual:case Page::HudGuide:case Page::TrainingIntro:break;
        case Page::Finish:
            if(CourseRun&&(number==9||k==EKeys::R||k==EKeys::N))break;
            if(Paper().Closed.IsValidIndex(i)){
                SelectedRow=i;
                // Practice and in-progress summaries open the selected record directly.
                if(!ViewingFinalPaper()){Detail=i;Show(Page::Review);}
            }
            else if(k==EKeys::R&&!Paper().Practice&&Paper().Phase==Stage::Results&&Paper().Closed.IsValidIndex(SelectedRow)){
                const int practice=Paper().Closed[SelectedRow].Scenario;
                Start(practice);
            }
            else if(ok)Back();
            else if(number==9&&!Paper().Practice)Start(0,false,Paper().Types);
            else if(k==EKeys::N&&Paper().Practice&&Paper().Phase==Stage::Results)Start();
            break;
        case Page::Review:
            if(Paper().Closed.IsValidIndex(Detail) && i>=0){
                const auto& r=Paper().Closed[Detail];
                if(i<=r.Trail.Num()){Proof=i==r.Trail.Num()?512:r.Trail[i];Show(Page::Proof);}
            }break;
        case Page::Proof:if(ok)Back();break;
        case Page::Help:if(ok)Back();break;
        case Page::Exit:if(k==EKeys::Enter||k==EKeys::E)FPlatformMisc::RequestExit(false);break;
        }
    }
    static bool Control(FKey k)
    {
        return k==EKeys::Q||k==EKeys::E||k==EKeys::G||k==EKeys::N||k==EKeys::H||k==EKeys::M||k==EKeys::Tab||
            k==EKeys::Enter||k==EKeys::Escape||k==EKeys::BackSpace||Digit(k)>0;
    }
    // Mouse axes arrive already summed for this frame. Let menus
    // keep their existing controls. On foot only, consume each sum once so
    // desktop mouse smoothing cannot replay a delayed Pixel Streaming sample.
    bool FieldLook(const FKey& axis,float raw,float seconds,int32 samples)
    {
        const bool horizontal=axis==EKeys::MouseX;
        if(!horizontal&&axis!=EKeys::MouseY)return false;
        if(!Live||!IsValid(PC)||!IsValid(P))return false;
        if(ChoicePanel()&&LinkHome.IsEmpty()&&!WebPaused&&!Cursor&&
            FMath::IsFinite(raw)&&FMath::Abs(raw)>=2.f&&FMath::Abs(raw)<193.f)
            PanelMouseUsed=true;
        if(State!=Page::Game||WebPaused||PC->bShowMouseCursor||Cursor||Speaking||
           Move.Aligned||Performing||PC->GetViewTarget()!=P||PC->IsLookInputIgnored())return true;
        if(!FMath::IsFinite(raw)||!FMath::IsFinite(seconds)||FMath::IsNearlyZero(raw))return true;
        // Reject pointer recentering and whole-screen lock/unlock jumps.
        // A normal sweep (many samples) keeps its direction, even at low FPS.
        if((samples<=1&&FMath::Abs(raw)>(horizontal?193.f:141.f))||
            FMath::Abs(raw)>(horizontal?670.f:450.f))return true;
        const bool fp=Flag(P,TEXT("FirstPerson"));
        const float dt=FMath::Clamp(seconds,.008f,.040f);
        const float gain=horizontal?(fp?.043f:.052f):(fp?.032f:.039f);
        const float cap=dt*(horizontal?(fp?105.f:128.f):(fp?61.f:73.f));
        const float v=FMath::Abs(raw)*gain,soft=.63f*cap;
        const float amount=v<=soft?v:soft+(cap-soft)*(1.f-FMath::Exp(-(v-soft)/(cap-soft)));
        const float signedAmount=FMath::Sign(raw)*amount;
        if(horizontal)PC->AddYawInput(signedAmount);
        else PC->AddPitchInput(-signedAmount);
        static const bool trace=Arg(TEXT("FieldLookQA"));
        if(trace)UE_LOG(LogTemp,Display,TEXT("SF_LOOK %d %s raw=%.1f count=%d limited=%.3f dt=%.4f fp=%d"),
            Frame,horizontal?TEXT("X"):TEXT("Y"),raw,samples,signedAmount,dt,int(fp));
        return true;
    }
    bool Intercept(const FKey& k,EInputEvent event)
    {
        if(State==Page::Pod){
            if(k==EKeys::Escape&&event==IE_Pressed)Keys.AddUnique(k);
            return event!=IE_Released;
        }
        if(PointInput(k,event))return true;
        if(Live&&(State==Page::HudGuide||(k==EKeys::T&&(State==Page::Game||State==Page::Settings||State==Page::Help)))){
            if(event==IE_Pressed)Keys.AddUnique(k);
            return event!=IE_Released;
        }
        if(State==Page::Manual&&ExerciseKey(k,event))return true;
        if(SpeedInput(k,event))return true;
        if(!Live && k!=EKeys::Escape)return false;
        if((Speaking&&k==EKeys::LeftMouseButton)||(k==EKeys::R&&(Test.Active()||State==Page::Finish))||Control(k) || (Live && State!=Page::Game && k==EKeys::SpaceBar)){
            if(event==IE_Pressed){
                // Preserve two separate key-down events even on a slow frame. Ignore auto-repeat.
                if(k==EKeys::E&&State==Page::Game&&InField()&&Close)Keys.Add(k);
                else Keys.AddUnique(k);
            }
            return true;
        }
        if(Live && (State!=Page::Game||Performing) && event!=IE_Released &&
           (k==EKeys::W||k==EKeys::A||k==EKeys::S||k==EKeys::D||k==EKeys::Up||k==EKeys::Down||k==EKeys::Left||k==EKeys::Right||k==EKeys::SpaceBar||k==EKeys::V||k==EKeys::C))return true;
        return false;
    }
