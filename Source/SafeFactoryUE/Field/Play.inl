// Field controls. The original Blueprint keeps locomotion, camera, physical doors
// and hand IK. This layer only owns the expanded field and its training controls.
using namespace SF;
struct FFieldShift : TSharedFromThis<FFieldShift>
{
    enum class Page:uint8 { Game, Notes, Sites, Explore, Drills, Cases, Map, Stop, Reason=9, Result, Sign, Call, Finish, Review, Proof, Travel, Help, Film, Briefing, Exit, Pod=22, Settings, Types, Manual };
    TWeakObjectPtr<UWorld> World;
    TStrongObjectPtr<UCanvas> Slate;
    int PressBits=-999;
    void PressState()
    {
        if(Area.Yard){PressBits=-999;return;}
        const int bits=Test.Active()==1?(1024|(State==Page::Film?0:LiveMask())):STOP|7;
        if(bits==PressBits)return;
        PressBits=bits;
        const bool dial=(bits&1024)&&Area.Model.ContainsByPredicate([](const Surface& part){
            return part.Key==TEXT("S01 · CP02 rotary grip");
        });
        for(TActorIterator<AActor> It(World.Get());It;++It){
            auto* a=*It;
            const FString k=a->GetClass()->GetName();
            if(k==TEXT("BP_PanelLive_C"))a->SetActorHiddenInGame(dial||(bits&1)!=0);
            if(k==TEXT("BP_PanelStop_C"))a->SetActorHiddenInGame(dial||!(bits&1));
            if(k==TEXT("BP_PanelLock_C"))a->SetActorHiddenInGame(dial||!(bits&2));
            if(k==TEXT("BP_PanelTag_C"))a->SetActorHiddenInGame(dial||!(bits&4));
            if(k==TEXT("BP_ShiftService_C")||k==TEXT("BP_ShiftSigned_C")){
                // ShiftService's skeletal collision follows its hand and hip.
                // Visibility alone used to leave an invisible worker blocking
                // the electrical isolator after an evacuation in assessment 1.
                bool hidden=(bits&1024)!=0||(((bits&7)==7)==(k==TEXT("BP_ShiftService_C")));
                a->SetActorHiddenInGame(hidden);
                a->SetActorEnableCollision(!hidden);
            }
        }
    }
    APlayerController* PC=nullptr;
    APawn* P=nullptr;
    AHUD* HUD=nullptr;
    Site Area;
    TArray<FString> ExamTypes;
    TransferCar Coupe;
    WorkFloor FactoryWork;
    FloorMixer Mixer;
    WorkEncounter Before;
    int Partner=0;
    int NearestWorker=0;
    bool ConfirmOther=false;
    V WorkerSpot=V::ZeroVector;
    WalkGuide Route;
    Assessment Test;
    int Frame=0,Facility=0,Door=0,Hint=0,Selected=0,Number=0,Detail=0,Proof=0;
    bool Live=false,Quiet=false,Alternate=false,IsGoal=false,HasVia=false,Close=false,Error=false;
    bool OldTap=false,Hold=false,Alive=true;
    Page State=Page::Game,ReturnTo=Page::Game,InfoBack=Page::Game;
    TArray<FKey> Keys;
    TArray<int> Answers;
    TArray<FString> ExploreKeys;
    FString Header,Task,Alert,Toast,Err,Foot;
    V Here=V::ZeroVector,Goal=V::ZeroVector,Via=V::ZeroVector;
    double Now=0.,Delta=0.,ToastEnd=0.,MotionStart=-20.,Settle=0.,Compass=0.,Yaw=0.;
    Point Target,Last;
    int Performing=0,LastMask=0;
    bool AltPerform=false,Warning=false;
    JO Seen,Dialog;
    JO Where() const {return Test.Floor();}
    JO Job() const {return Area.Jobs.FindRef(Test.Active());}
    JO Case() const {return Test.Record();}
    FString Code() const {return Str(Where(),TEXT("code"));}
    FString NameOf(int idx)const{return Str(Test.Floor(idx),TEXT("title"));}
    FString SiteLabel()const{return Code()+TEXT("   ")+NameOf(Test.Current.Floor);}
    bool Stopped()const{return (Test.Current.Mask&STOP)!=0;}
    bool NeedTalk() const {return Test.Active()&&!Stopped();}
    bool AwaitPartner() const {return NeedTalk()&&Test.Active()==7&&Test.Current.Heard!=0;}
    JO Interview(int index)const{return index?Item(Job(),TEXT("also"),index-1):Job();}
    V Meeting()const{return Pos(Interview(NearestWorker),TEXT("talk"));}
    int Count() const
    {
        int n=Stopped()?1:0;
        for(int a:{1,2,4,8,HELPER})if(Test.Current.Mask&a)n++;
        return n;
    }
    FString Id(int id)const{return TEXT("S")+S2(id);}
    static FString Card(const JO& c){return Str(c,TEXT("name"));}
    static FString Caption(const JO& c){return Str(c,TEXT("label"));}
    JO Reason()const
    {
        if(Selected==STOP)return Child(Test.Book,TEXT("stop"));
        if(Selected==512)return Child(Test.Book,TEXT("verify"));
        return Child(Test.Goal(Test.Active(),Selected),TEXT("reason"));
    }
    FString Label(int id,int bit,bool alt=false)const
    {
        const JO goal=Test.Goal(id,bit);
        if(alt && bit==1&&!List(goal,TEXT("other")).IsEmpty())return Caption(Item(goal,TEXT("other"),0));
        return Test.Caption(id,bit);
    }
    JO Basis(int id,int bit,bool alt=false)const
    {
        const JO goal=Test.Goal(id,bit);
        if(alt && bit==1&&!List(goal,TEXT("other")).IsEmpty())return Item(goal,TEXT("other"),0);
        return goal;
    }
    FString Missing(int bits)const
    {
        FString names;
        for(int bit:{STOP,1,2,4,8,HELPER})if(bit&bits){
            if(!names.IsEmpty())names+=TEXT(" / ");
            names+=Test.Caption(Test.Active(),bit);
        }
        return names;
    }
    enum class Notice : uint8 { Info, Minus, Order, Near, Got, Radio, Route };
    Notice NoticeType=Notice::Info;
    FString NoticeDetail,NoticeItem;
    double NoticeAt=0.;
    void Notify(Notice kind,const FString& title,const FString& detail=FString(),bool red=false,double seconds=4.,const FString& item=FString())
    {
        NoticeType=kind;
        Toast=title;NoticeDetail=detail;NoticeItem=item;
        NoticeAt=Now;ToastEnd=Now+seconds;Warning=red;
    }
    void Message(const FString& text,bool red=false,double seconds=4.)
    {
        Notify(Notice::Info,text,FString(),red,seconds);
    }
    void CallFromField()
    {
        const auto item=Case();
        if(!item)return;
        const FString brief=Str(item,TEXT("brief"));
        if(brief.IsEmpty())return;
        if(Test.Active()==1&&brief==TEXT("정비 요청이 들어온 프레스 라인을 확인해 주세요.")){
            Notify(Notice::Radio,TEXT("프레스 라인을 확인해 주세요"),TEXT("정비 요청이 들어왔습니다."));return;
        }
        const int stop=brief.Find(TEXT(". "));
        if(stop>0&&stop+2<brief.Len())Notify(Notice::Radio,brief.Mid(stop+2),brief.Left(stop+1));
        else Notify(Notice::Radio,brief,Str(Job(),TEXT("zone")));
    }
    void ErrorOut(const FString& e)
    {
        Error=true;Err=e;
        UE_LOG(LogTemp,Error,TEXT("SF_FIELD_ERROR %s"),*e);
    }
    #include "Drive.inl"
    #include "Sprint.inl"
    #include "Home.inl"
    struct PanelTarget
    {
        Page Owner;
        FKey Key;
        double X,Y,W,H;
        bool Contains(const V2& p)const{return p.X>=X&&p.X<X+W&&p.Y>=Y&&p.Y<Y+H;}
    };
    TArray<PanelTarget> Targets;
    bool ViewingField=false;
    bool MenuTarget(const FKey& key,double x,double y,double w,double h)
    {
        PanelTarget item{State,key,x,y,w,h};
        Targets.Add(item);
        float mx=0.f,my=0.f;
        return PC->GetMousePosition(mx,my)&&item.Contains(V2(mx,my)/UiScale);
    }
    bool CanReadNotes()const
    {
        return State==Page::Game&&Live&&!Trip.Inside()&&!Performing&&!Move.Aligned&&ReadNumber(P,TEXT("DoorMode"))<=0;
    }
    void Show(Page next)
    {
        if(State!=next && (next==Page::Settings||State==Page::Settings) && LinkHome.IsEmpty()){
            PC->FlushPressedKeys();
            UGameplayStatics::SetGamePaused(World.Get(),next==Page::Settings);
        }
        if(State==Page::Pod&&next!=Page::Pod)DetachPod();
        if(State==Page::Call&&next!=Page::Call)CloseSupport();
        if(Speaking&&!IsChat(next)&&next!=Page::Reason)EndConversation();
        if(next!=State)UE_LOG(LogTemp,Verbose,TEXT("SF_PAGE %d"),int(next));
        if(next==Page::Game){CloseHome();OnShelf=false;}
        if(next==Page::Notes)ReadShelf();
        if(next!=Page::Finish&&State==Page::Finish){CasePrint.Reset();PrintId=0;}
        if(next==Page::Finish&&State!=Page::Review)SelectedRow=-1;
        if(State!=next){ResetTaps();ViewingField=false;}
        State=next;
        Alert.Empty();
        if(State!=Page::Game){
            if(auto* c=Cast<ACharacter>(P))c->GetCharacterMovement()->StopMovementImmediately();
        }
    }
    void Go(const Point& point,bool prime=true)
    {
        if(!Area.Root)return;
        ResetTaps();PaceClock=0;
        Route.Empty();
        V loc=Area.Origin+point.At+V(0,0,94.);
        JumpTo(PC,P,loc,point.Yaw,-9.);
        Last=point;Here=loc-Area.Origin;
        Compass=Yaw=point.Yaw;
        Door=0;WriteNumber(HUD,TEXT("DoorKey"),0);
        Settle=Now+.35;
        if(prime)Area.Update(Here,Test.Active(),LiveMask(),Now,Delta,false,true);
    }
    void Goto(const FString& key)
    {
        if(!Area.Spots.Contains(key)){Message(TEXT("위치를 찾을 수 없습니다."),true);return;}
        Go(Area.Spot(key));
        Notify(Notice::Route,Area.Spot(key).Caption,FString(),false,2.2);
    }
    bool Open(bool port)
    {
        if(!Test.Read()){ErrorOut(TEXT("사례 자료를 읽을 수 없습니다.  Content/FieldData/Training.json"));return false;}
        if(!Area.Root||Area.Yard!=port){
            Coupe.Gate(Area,false);
            Coupe.Audio.Close();
            Coupe=TransferCar();
            Before.Close(Area,PC,P);
            if(!Area.Load(World.Get(),HUD,port,Test.Active(),Test.Current.Mask)){
                ErrorOut(port?TEXT("조선소 현장 자료가 없습니다.  Content/FieldData/Port"):TEXT("공장 현장 자료가 없습니다.  Content/FieldData/Main"));
                return false;
            }
            if(!Coupe.Create(Area)){
                UE_LOG(LogTemp,Error,TEXT("SF_COUPE_ASSET_ERROR"));
            }else CarAnchor();
            FactoryWork.Open(Area);
            Mixer.Open(Area,FactoryWork);
        }
        if(!Live){
            Live=true;
            if(HUD){
                HUD->bShowHUD=false;
                HUD->DisableInput(PC);
                WriteNumber(HUD,TEXT("Quiet"),1);
                WriteFlag(HUD,TEXT("Quiet"),true);
            }
        }
        return true;
    }
    int Assigned()const
    {
        return Test.Current.Scenario;
    }
    JO Arrival()const
    {
        return Child(Area.Jobs.FindRef(Assigned()),TEXT("arrival"));
    }
    void Approach(bool shortcut)
    {
        JO dest=Arrival();
        if(!dest){ErrorOut(TEXT("배정된 작업 구역의 위치를 불러오지 못했습니다."));return;}
        const Point step(Child(dest,TEXT("approach")));
        const int n=Assigned();
        // Only unattended tests request the second placement at the aisle.
        // A formal ship visit preserves the walk up the gangway.
        const bool board=n==24&&!Test.Practice;
        if(shortcut && !board && (Range(Here,step.At,725.,206.)||
               V::Dist2D(Here,Pos(dest))<738.)){
            Go(Point(dest));
        }else{
            Go(step);
            Notify(Notice::Route,Str(dest,TEXT("text")),Str(dest,TEXT("hint")));
        }
    }
    void GoFree(bool port)
    {
        ResetHands();OnShelf=false;
        Test.Phase=Stage::Off;
        Test.Current=Round();
        Test.Closed.Reset();
        Test.Practice=false;
        Show(Page::Game);
        if(Open(port))Goto(TEXT("Gate"));
    }
    void Start(int drill=0,bool resume=false,TArray<FString> retry={})
    {
        if(!Test.Read()){ErrorOut(TEXT("훈련 자료 로드 실패"));return;}
        ResetHands();CloseHome();OnShelf=false;
        Before.Close(Area,PC,P);
        if(drill)Test.StartDrill(drill);
        else if(!resume||!Test.Pending()||Test.Practice){
            if(!Test.Begin(resume,retry.IsEmpty()?ExamTypes:retry)){
                ErrorOut(TEXT("점검 기록 또는 출제 유형을 확인해 주세요."));return;
            }
        }
        bool ship=Test.Current.Floor==5 && Test.Phase!=Stage::Phone && Test.Phase!=Stage::Transfer;
        if(!Open(ship))return;
        Show(Page::Game);
        if(Test.Phase==Stage::Phone){
            if(Test.OutsideFifth){
                Go(Point(FifthExit(),90.,TEXT("화학소재 공장 출구")));
                RingSupport();
            }else{
                const auto previous=Area.Jobs.FindRef(FifthCase());
                Go(Point(Pos(previous,TEXT("report")),90.,TEXT("작업반장 인계 지점")));
            }
        }else if(Test.Phase==Stage::Transfer)Goto(TEXT("Depart"));
        else if(Test.Phase==Stage::Task){
            Goto(Str(Job(),TEXT("start")));
            if(!Test.Current.Watched)RollFilm();
        }
        else if(drill || Test.Current.Floor>0)Approach(false);
        else Goto(TEXT("Gate"));
        if(!drill){
            if(!resume)UE_LOG(LogTemp,Display,TEXT("SF_NEW_ASSESSMENT gate=%s"),*Here.ToString());
            if(resume)Message(TEXT("저장한 평가를 이어갑니다."));
            else ToastEnd=0.;
        }
    }
    void Sail()
    {
        if(Test.Phase==Stage::Transfer){
            if(!Open(true))return;
            Test.Transfer();
            Show(Page::Game);Goto(TEXT("Gate"));
            Notify(Notice::Route,TEXT("해진조선 정문"),TEXT("방문 등록 후 현장에 진입하세요."));
        }
    }
    void ApproachWorker(const JO& j)
    {
        const V stand=Meeting();
        const V at=Before.Action.On?Before.At(NearestWorker):Pos(j,TEXT("worker"));
        const V delta=at-stand;
        const double pitch=FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(delta.Z-37.,delta.Size2D()+260.)), -14.,31.);
        const double yaw=delta.Rotation().Yaw;
        Go(Point(stand,yaw,TEXT("현장 대화 위치")));
        PC->SetControlRotation(Rot(pitch,yaw-10.4,0.));
    }
    void TravelMenu()
    {
        ExploreKeys.Reset();
        for(const auto& v:List(Area.Graph,TEXT("tour")))ExploreKeys.Add(v->AsString());
        Show(Page::Explore);
    }
    void OnEnter()
    {
        if(Test.Phase!=Stage::Entrance||State!=Page::Game||Performing||ReadNumber(P,TEXT("DoorMode"))>0)return;
        JO bounds=Arrival();
        if(!bounds)return;
        const auto& zone=List(bounds,TEXT("rect"));
        if(zone.Num()<4||Here.X<N(zone,0)||Here.Y<N(zone,1)||Here.X>N(zone,2)||Here.Y>N(zone,3)
            ||FMath::Abs(Here.Z-Real(bounds,TEXT("level"))-93)>63)return;
        Test.Enter();
        if(!Job()){ErrorOut(TEXT("작업 구역 자료 확인 필요   ")+Id(Test.Active()));return;}
        CallFromField();
        UE_LOG(LogTemp,Display,TEXT("SF_ZONE %s : %s %s %.0f %.0f %.0f"),*Code(),*Id(Test.Active()),*Str(bounds,TEXT("text")),Here.X,Here.Y,Here.Z);
        if(!Test.Practice)Reminder();
        RollFilm();
    }
    void Reminder()
    {
        if(!Test.Healthy)Message(TEXT("진행 상태를 저장하지 못했습니다. 저장 폴더의 권한과 용량을 확인해 주세요."),true,9.);
    }
    static V Face(const JO& j,const TCHAR* name,double h)
    {
        return Pos(j,name)+V(0,0,h);
    }
    bool WorkerReach(const JO& j)
    {
        NearestWorker=0;
        if(!Before.Action.On||Before.Action.Id!=Test.Active()){
            WorkerSpot=Pos(j,TEXT("worker"));return false;
        }
        double best=1.e25;
        const int seen=Test.Current.Heard;
        // The position must belong to a live worker on this walkable floor.
        // Neither the former approach point nor a hotkey grants permission.
        for(int i=0;i<=List(j,TEXT("also")).Num();++i){
            if(seen&(1<<i))continue;
            if(!Before.Role(i))continue;
            V foot=Before.At(i);
            if(foot.IsNearlyZero())continue;
            double d=V::DistSquared(Here,foot+V(0,0,91.));
            if(d<best){NearestWorker=i;WorkerSpot=foot;best=d;}
        }
        const int id=Test.Active();
        const double vertical=FMath::Abs(Here.Z-WorkerSpot.Z-91.);
        const double radius=id==18?303.:244.;
        if(best>=FMath::Square(radius)||vertical>=(id==13?122.:93.))return false;
        // A loaded carrier can pass through the edge of the talk radius
        // while walking onto the landing. Keep guiding toward the worker's
        // resting place until the reply will stay in conversational range.
        if((id==16||id==3||id==5)&&best>FMath::Square(175.)){
            const V destination=Pos(Before.Role(NearestWorker),TEXT("foot"));
            if(V::Dist2D(Here,destination)>radius-9.)return false;
        }
        return true;
    }
    void Objective(bool route=false)
    {
        IsGoal=Close=HasVia=false;Task.Empty();Header.Empty();Foot.Empty();
        if(!Live||!Area.Root||Trip.Inside())return;
        V floor=V::ZeroVector;
        switch(Test.Phase){
        case Stage::Entrance:{
            JO arrival=Arrival();
            if(!arrival)break;
            Target=Point(Child(arrival,TEXT("approach")));
            Header=Code()+TEXT("   ")+Str(arrival,TEXT("text"));
            Foot=NameOf(Test.Current.Floor)+TEXT("   ·   도착하면 사고 장면 재생");
            Task=Str(arrival,TEXT("hint"));
            Goal=Pos(arrival);IsGoal=arrival.IsValid();
            // The press hall can be entered through either sliding door.
            if(Assigned()==1&&Here.X>35.){
                Goal.X=FMath::Abs(Goal.X);Target.At.X=FMath::Abs(Target.At.X);
            }
            floor=Goal;
            const V step=Target.At;
            if(IsGoal && V::Dist2D(step,Here)>510. && V::Dist2D(Here,Goal)>V::Dist2D(step,Goal)+284.){Via=step;HasVia=true;}
            break;
        }
        case Stage::Task:{
            int id=Test.Active();
            auto c=Case();auto j=Job();
            if(!j)break;
            Header=Id(id)+TEXT("   ")+Card(c);
            Foot=Str(j,TEXT("zone"));
            if(!Stopped()){
                Close=WorkerReach(j);
                floor=Meeting();
                Goal=WorkerSpot+V(0.,0.,139.);
                Task=AwaitPartner()?TEXT("다른 작업자에게도 직접 대피 요청"):TEXT("작업자와 대화해 작업 중지와 대피 요청");
                Foot=Str(Interview(NearestWorker),TEXT("speaker"))+TEXT("    ·    가까이 가서 대화");
                if(id==24&&Here.Z<644.)Task=TEXT("의장 안벽 승선 통로로 선박에 오르기");
                if((id==4||id==19)&&Here.Z<195.)Task=TEXT("점검 계단을 올라 작업자와 대화");
            }else if(Test.Done()){
                Task=TEXT("작업반장과 조치 내역 확인 후 인계");
                floor=Pos(j,TEXT("report"));Goal=Face(j,TEXT("lead"),126.);
                Close=Range(Here,Goal,204.,124.);
            }else ObjectObjective(floor);
            IsGoal=true;
            if(!Close){
                const auto& path=List(j,TEXT("via"));
                for(auto& v:path){
                    V a=Vec(v->AsArray());
                    if(V::Dist2D(Here,Goal)>V::Dist2D(a,Goal)+380. && V::Dist2D(a,Here)>345.){Via=a;HasVia=true;break;}
                }
            }
            break;
        }
        case Stage::Phone:
            if(Test.OutsideFifth){
                Header=TEXT("해진조선   ·   부재중 전화");Task=TEXT("안전관리팀과 통화하기");Close=true;
            }else{
                Header=TEXT("F3   화학소재 공장   ·   인계 완료");
                Task=FifthCase()==5?TEXT("점검로 계단을 내려가 외부 통로로 이동"):TEXT("출입문을 지나 공장 밖으로 이동");
                Foot=TEXT("본단지 점검 5건 완료");
                Goal=floor=FifthExit();IsGoal=true;
            }
            break;
        case Stage::Transfer:{
            Header=TEXT("해진조선   /   출장 지원");
            Goal=Area.Spot(TEXT("Depart")).At;floor=Goal;Close=AtCar();IsGoal=true;
            Task=Close?TEXT("출장 차량에 탑승하기"):TEXT("바닥 화살표를 따라 G1 승차장으로 이동");
            break;
        }
        case Stage::Results:Header=Test.Practice?TEXT("연습 기록"):TEXT("평가 종료");Task=TEXT("결과와 근거 다시 보기");Close=true;break;
        default:
            Header=Area.Yard?TEXT("해진조선"):TEXT("세이프팩토리 본단지");
            Task=TEXT("Esc   현장 메뉴");
            break;
        }
        if(!route)return;
        if(!IsGoal||Close){Route.Empty();return;}
        if(State==Page::Film||State==Page::Briefing)return;
        Route.Update(Area.Yard,Here,floor,Now);
        if(!Route.Line.IsEmpty())HasVia=Route.Next(Via);
    }
    #include "Film.inl"
    #include "Hands.inl"
    #include "Dialogue.inl"
    #include "Dispatch.inl"
    #include "Pod.inl"
    #include "Control.inl"
    #include "Screens.inl"
    #include "Tests.inl"
    #include "Marker.inl"
    #include "Academy.inl"
    #include "Loop.inl"
};
