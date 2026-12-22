// Field controls. The original Blueprint keeps locomotion, camera, physical doors
// and hand IK. This layer only owns the expanded field and its training controls.
using namespace SF;
struct FFieldShift : TSharedFromThis<FFieldShift>
{
    // Numeric page ids are shared with the web client. Former travel pickers used 2 and 3.
    enum class Page:uint8 { Game, Notes, Drills=4, Cases, Map, Stop, Reason=9, Result, Sign, Finish=13, Review, Proof, Help=17, Film, Briefing, Exit, Pod=22, Settings, Types, Manual, HudGuide, TrainingIntro };
    TWeakObjectPtr<UWorld> World;
    TStrongObjectPtr<UCanvas> Slate;
    // Optional percentages exported by HUD-Size.html and Route-Size.html.
    struct HudSizes {
        double Quiz=.64,Result=.64,Pod=.71,PodBot=1.;
        double TrainingIntro=1.,IncidentReview=.76;
        double Objective=1.,Route=1.,Shortcuts=1.;
        double ObjectiveHeight()const{return 58.*Objective;}
        double YellowBox=.70,YellowText=.70,WhiteBox=.70,WhiteText=.70;
        void Load(){
            const FString path=Data(TEXT("HudSizes.json"));
            if(!IFileManager::Get().FileExists(*path))return;
            const JO sizes=Json(path);
            auto scale=[&](const TCHAR* key,double& value,int low=50,int high=150){
                int32 percent;
                if(sizes&&sizes->TryGetNumberField(key,percent)&&percent>=low&&percent<=high)
                    value=percent/100.;
            };
            scale(TEXT("quiz"),Quiz,40,115);
            scale(TEXT("result"),Result,40,115);
            scale(TEXT("trainingIntro"),TrainingIntro,40,120);
            scale(TEXT("incidentReview"),IncidentReview,40,120);
            scale(TEXT("objective"),Objective,40,150);
            scale(TEXT("route"),Route,40,150);
            scale(TEXT("shortcuts"),Shortcuts,40,150);
            scale(TEXT("pod"),Pod,40,110);
            scale(TEXT("podBot"),PodBot,40,130);
            scale(TEXT("yellowBox"),YellowBox);
            scale(TEXT("yellowText"),YellowText);
            scale(TEXT("whiteBox"),WhiteBox);
            scale(TEXT("whiteText"),WhiteText);
        }
    } Sizes;
    int PressBits=-999;
    void PressState()
    {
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
    struct Neighbour { Site Tile; WorkFloor Work; };
    Site Campus,Area;
    TArray<TUniquePtr<Neighbour>> Others;
    TArray<FString> ExamTypes,DraftTypes;
    bool CourseRun=false;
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
    FString Header,Task,Alert,Toast,Err,Foot;
    V Here=V::ZeroVector,Goal=V::ZeroVector,Via=V::ZeroVector;
    double Now=0.,Delta=0.,ToastEnd=0.,MotionStart=-20.,Settle=0.,Compass=0.,Yaw=0.;
    Point Target,Last;
    int Performing=0,LastMask=0;
    bool AltPerform=false,PenaltyVisible=false;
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
    // Only an actual point loss opens the E06 banner. A technical failure
    // uses a separate warning style and never claims a deduction.
    double NoticeAt=0.;
    void ShowPenalty(const FString& title)
    {
        Toast=title;NoticeAt=Now;ToastEnd=Now+4.;PenaltyVisible=true;
    }
    void SystemWarning(const FString& text,double seconds=4.)
    {
        Toast=text;ToastEnd=Now+seconds;PenaltyVisible=false;
    }
    void ErrorOut(const FString& e)
    {
        Error=true;Err=e;
        UE_LOG(LogTemp,Error,TEXT("SF_FIELD_ERROR %s"),*e);
    }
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
    bool ReviewingFinalReason=false;
    bool MenuTarget(const FKey& key,double x,double y,double w,double h)
    {
        PanelTarget item{State,key,x,y,w,h};
        Targets.Add(item);
        if(InteractionPanel()&&!Cursor)return false;
        float mx=0.f,my=0.f;
        return PC->GetMousePosition(mx,my)&&item.Contains(V2(mx,my)/UiScale);
    }
    bool CanReadNotes()const
    {
        return State==Page::Game&&Live&&!Performing&&!Move.Aligned&&ReadNumber(P,TEXT("DoorMode"))<=0;
    }
    void Show(Page next)
    {
        const auto pauses=[](Page page){return page==Page::Settings||page==Page::HudGuide;};
        if(pauses(State)!=pauses(next)&&LinkHome.IsEmpty()){
            PC->FlushPressedKeys();
            UGameplayStatics::SetGamePaused(World.Get(),pauses(next));
        }
        if(State==Page::HudGuide&&next!=State){GuideWorkshop.Reset();GuideMap.Reset();}
        if(State==Page::Pod&&next!=Page::Pod)DetachPod();
        if(Speaking&&!IsChat(next)&&next!=Page::Reason)EndConversation();
        if(next!=State)UE_LOG(LogTemp,Verbose,TEXT("SF_PAGE %d"),int(next));
        if(next==Page::Game){CloseHome();OnShelf=false;}
        if(next==Page::Notes)ReadShelf();
        if(next!=State&&(State==Page::Cases||State==Page::Finish))NotebookPhotos.Reset();
        if(next!=Page::Finish&&State==Page::Finish){CasePrint.Reset();PrintId=0;}
        if(next==Page::Finish&&State!=Page::Review)SelectedRow=-1;
        if(State!=next){ResetTaps();ReviewingFinalReason=false;PendingObject=-1;}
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
        if(prime){Area.Update(Here,Test.Active(),LiveMask(),Now,Delta,0,true);Surroundings(Here,true);}
    }
    void Surroundings(const V& eye,bool prime=false)
    {
        const V worldEye=Area.Origin+eye;
        Campus.Update(worldEye,Test.Active(),LiveMask(),Now,Delta,0,prime);
        for(auto& part:Others){
            auto& tile=part->Tile;
            const V local=worldEye-tile.Origin;
            tile.Update(local,0,0,Now,Delta,0,prime);
            if(!prime)part->Work.Tick(tile,local,0,0,Delta);
        }
    }
    // Switch coordinate frames in place. No level load, player jump or
    // change of camera heading occurs between two consecutive assignments.
    bool FocusZone(int zone)
    {
        if(Area.Zone==zone)return true;
        for(auto& other:Others)if(other->Tile.Zone==zone){
            Before.Close(Area,PC,P);
            const int pod=Num(Area.Graph,TEXT("pod"),-1);
            if(Area.Model.IsValidIndex(pod)&&Area.Model[pod].Mesh)Area.Model[pod].Mesh->SetVisibility(false);
            Swim.Valid=false;
            const V worldLast=Last.At+Area.Origin;
            Swap(Area,other->Tile);
            Swap(FactoryWork,other->Work);
            Last.At=worldLast-Area.Origin;
            Here=P->GetActorLocation()-Area.Origin;
            Mixer.Open(Area,FactoryWork);
            Route.Empty();
            return true;
        }
        ErrorOut(TEXT("연결 구역 데이터를 확인해 주세요."));
        return false;
    }
    TArray<TravelRect> ZoneBounds;
    int WalkZone(const V& pos)const
    {
        for(int i=1;i<ZoneBounds.Num();++i)if(ZoneBounds[i].Contains(pos))return i;
        return 0;
    }
    bool FocusAssignment()
    {
        const int id=Assigned();
        if(Area.Jobs.Contains(id))return true;
        for(auto& other:Others)if(other->Tile.Jobs.Contains(id))return FocusZone(other->Tile.Zone);
        ErrorOut(TEXT("배정된 사고 상황의 위치가 없습니다."));
        return false;
    }
    void Goto(const FString& key)
    {
        if(!Campus.Spots.Contains(key)){SystemWarning(TEXT("위치를 찾을 수 없습니다."));return;}
        Point at=Campus.Spot(key);
        if(Test.Phase==Stage::Off&&!FocusZone(WalkZone(at.At)))return;
        at.At-=Area.Origin;
        Go(at);
    }
    bool Open(bool port)
    {
        if(!Test.Read()){ErrorOut(TEXT("사례 자료를 읽을 수 없습니다.  Content/FieldData/Training.json"));return false;}
        if(!Campus.Root){
            auto layout=Json(Data(TEXT("Campus.json")));
            auto main=Json(Data(TEXT("Main.json")));
            auto yard=Json(Data(TEXT("Port.json")));
            if(!layout||!main||!yard||List(layout,TEXT("zones")).Num()<5||
               !Campus.Load(World.Get(),HUD,layout,JO(),Test.Active(),Test.Current.Mask)){
                ErrorOut(TEXT("통합 현장 자료를 확인해 주세요.  Content/FieldData/Campus"));return false;
            }
            ZoneBounds.Reset();
            TravelLanes.Reset();
            for(const auto& lane:List(layout,TEXT("travelLanes"))){
                const JA& box=lane->AsArray();
                if(box.Num()==4)TravelLanes.Add(TravelRect(box));
            }
            for(int i=0;i<List(layout,TEXT("zones")).Num();++i){
                auto tile=Item(layout,TEXT("zones"),i);
                Neighbour* neighbour=i?Others.Add_GetRef(MakeUnique<Neighbour>()).Get():nullptr;
                Site& place=neighbour?neighbour->Tile:Area;
                WorkFloor& work=neighbour?neighbour->Work:FactoryWork;
                if(!tile||Num(tile,TEXT("id"),-1)!=i||
                   !place.Load(World.Get(),HUD,i==4?yard:main,tile,0,0,i>0&&i!=4?&Area:nullptr)){
                    ErrorOut(TEXT("공장 또는 조선소 자료가 없습니다.  Content/FieldData"));return false;
                }
                const JA& box=List(tile,TEXT("walkRect"));
                if(i&&box.Num()!=4){ErrorOut(TEXT("통합 현장의 보행 구역 자료를 확인해 주세요."));return false;}
                ZoneBounds.Add(TravelRect(box));
                work.Open(place);
            }
            Mixer.Open(Area,FactoryWork);
        }
        if(Test.Phase==Stage::Task||Test.Phase==Stage::Entrance){
            if(!FocusAssignment())return false;
        }else if(!FocusZone(port?4:0))return false;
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
        }else Go(step);
    }
    void GoFree(bool port=false)
    {
        if(Test.Pending()&&!Test.Practice)Test.Save();
        ResetHands();OnShelf=false;
        Test.Phase=Stage::Off;
        Test.Current=Round();
        Test.Closed.Reset();
        Test.Practice=false;
        Show(Page::Game);
        if(Open(port))Goto(port?TEXT("Harbour"):TEXT("Gate"));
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
        if(!Open(Test.Current.Floor==5))return;
        Show(Page::Game);
        if(Test.Phase==Stage::Results){
            Goto(TEXT("Gate"));Show(Page::Finish);return;
        }
        if(Test.Phase==Stage::Task){
            Goto(Str(Job(),TEXT("start")));
            if(!Test.Current.Watched)RollFilm();
        }
        else if(drill)Approach(false);
        else if(resume&&!Test.Closed.IsEmpty()){
            for(auto& entry:List(Campus.Graph,TEXT("stations"))){
                if(Num(entry->AsObject(),TEXT("number"))==Test.Closed.Last().Scenario){
                    Go(Point(Pos(entry->AsObject(),TEXT("report"))-Area.Origin,-90.,TEXT("이전 인계 위치")));
                    break;
                }
            }
        }else{
            Goto(TEXT("Gate"));
            // A web course may start from a pre-assigned, untouched checkpoint.
            // The gate card explains the controls. Keep the longer guide on T.
            GuideChecked=true;
            Show(Page::TrainingIntro);
        }
        if(!drill){
            if(!resume||(CourseRun&&Test.Closed.IsEmpty()&&Test.Phase==Stage::Entrance))
                UE_LOG(LogTemp,Display,TEXT("SF_NEW_ASSESSMENT gate=%s"),*Here.ToString());
            ToastEnd=0.;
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
        UE_LOG(LogTemp,Display,TEXT("SF_ZONE %s : %s %s %.0f %.0f %.0f"),*Code(),*Id(Test.Active()),*Str(bounds,TEXT("text")),Here.X,Here.Y,Here.Z);
        if(!Test.Practice)Reminder();
        RollFilm();
    }
    void Reminder()
    {
        if(!Test.Healthy)SystemWarning(TEXT("진행 상태를 저장하지 못했습니다. 저장 폴더의 권한과 용량을 확인해 주세요."),9.);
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
        if(!Live||!Area.Root)return;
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
        case Stage::Results:Header=Test.Practice?TEXT("연습 기록"):TEXT("평가 종료");Task=TEXT("결과와 근거 다시 보기");Close=true;break;
        default:
            Header=Area.Yard?TEXT("해진조선"):TEXT("세이프팩토리 본단지");
            Task=TEXT("Esc   현장 메뉴");
            break;
        }
        if(!route)return;
        if(!IsGoal||Close){Route.Empty();return;}
        if(State==Page::Film||State==Page::Briefing)return;
        Route.Update(Area.Origin,Here,floor,Now,Test.Phase==Stage::Entrance);
        if(!Route.Line.IsEmpty())HasVia=Route.Next(Via);
    }
    #include "TrainingCards.inl"
    #include "Film.inl"
    #include "Hands.inl"
    #include "Dialogue.inl"
    #include "Pod.inl"
    #include "Control.inl"
    #include "Notebook.inl"
    #include "Screens.inl"
    #include "Tests.inl"
    #include "OperatorMask.inl"
    #include "Marker.inl"
    #include "Academy.inl"
    #include "HudGuide.inl"
    #include "Loop.inl"
};
