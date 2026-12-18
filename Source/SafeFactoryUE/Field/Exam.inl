// Interpretation of the reviewed case data. Only the 'needs' mask creates a
// dependency. In particular the UI's presentation order never affects scoring.
namespace SF
{
enum class Stage : uint8 { Off, Entrance, Task, Phone, Transfer, Results };
struct PodLine
{
    FString Question,Reply,Source;
    bool Charged=false;
    FString Key;
    bool Generated=false;
};
struct Round
{
    int Scenario=0,Floor=0,Mask=0,Mistakes=0,Actions=0,Reasons=0,Premature=0;
    bool Watched=false;
    // Acknowledgements and loose tools persist independently of a scored fix.
    int Heard=0,Taken=0,Placed=0;
    TArray<int32> Pack;
    TArray<int32> Trail;
    TArray<PodLine> Hints;
    // Compact, replayable transcript. These IDs never decide points or order.
    JA Events;
    void Trace(const TCHAR* kind,int id,int bit,int choice=-1)
    {
        if(Events.Num()>=2048)return;
        JO e=MakeShared<FJsonObject>();
        e->SetStringField(TEXT("kind"),kind);
        e->SetNumberField(TEXT("id"),id);
        e->SetNumberField(TEXT("bit"),bit);
        if(choice>=0)e->SetNumberField(TEXT("choice"),choice);
        Events.Add(MakeShared<FJsonValueObject>(e));
    }
    JO Encode() const
    {
        JO out=MakeShared<FJsonObject>();
        out->SetBoolField(TEXT("viewed"),Watched);
        out->SetNumberField(TEXT("heard"),Heard);
        out->SetNumberField(TEXT("taken"),Taken);
        out->SetNumberField(TEXT("placed"),Placed);
        JA bag;
        for(int id:Pack)bag.Add(MakeShared<FJsonValueNumber>(id));
        out->SetArrayField(TEXT("pack"),bag);
        out->SetNumberField(TEXT("id"),Scenario);out->SetNumberField(TEXT("site"),Floor);
        out->SetNumberField(TEXT("mask"),Mask);out->SetNumberField(TEXT("mistakes"),Mistakes);
        out->SetNumberField(TEXT("choices"),Actions);out->SetNumberField(TEXT("reasons"),Reasons);
        out->SetNumberField(TEXT("early"),Premature);
        JA pod;
        for(const auto& hint:Hints){
            JO m=MakeShared<FJsonObject>();
            m->SetStringField(TEXT("question"),hint.Question);
            m->SetStringField(TEXT("answer"),hint.Reply);
            m->SetStringField(TEXT("basis"),hint.Source);
            if(hint.Generated)m->SetBoolField(TEXT("ai"),true);
            if(!hint.Key.IsEmpty())m->SetStringField(TEXT("key"),hint.Key);
            pod.Add(MakeShared<FJsonValueObject>(m));
        }
        if(!pod.IsEmpty())out->SetArrayField(TEXT("pod"),pod);
        if(!Events.IsEmpty())out->SetArrayField(TEXT("events"),Events);
        JA list;
        for(auto n:Trail)list.Add(MakeShared<FJsonValueNumber>(n));
        out->SetArrayField(TEXT("trail"),list);return out;
    }
    void Decode(const JO& o)
    {
        Scenario=Num(o,TEXT("id"));Floor=Num(o,TEXT("site"));Mask=Num(o,TEXT("mask"));
        Watched=Yes(o,TEXT("viewed"),Mask!=0);
        Heard=Num(o,TEXT("heard"))&(Scenario==7?3:1);
        Taken=Num(o,TEXT("taken"))&0x0fffffff;
        Placed=Num(o,TEXT("placed"))&0x0fffffff;
        Pack.Reset();
        for(auto& v:List(o,TEXT("pack"))){
            const int key=int(v->AsNumber());
            if(key>=0&&key<28&&(Taken&(1<<key)))Pack.AddUnique(key);
        }
        if(!(Mask&STOP)){
            if(Scenario!=7||Heard==3)Heard=0;
            Pack.Reset();Taken=Placed=0;
        }
        Mistakes=Num(o,TEXT("mistakes"));Actions=Num(o,TEXT("choices"));
        Reasons=Num(o,TEXT("reasons"));Premature=Num(o,TEXT("early"));
        Hints.Reset();
        for(const auto& v:List(o,TEXT("pod"))){
            auto line=v->AsObject();
            PodLine hint{Str(line,TEXT("question")).Left(500),Str(line,TEXT("answer")).Left(1600),Str(line,TEXT("basis")).Left(256),true,Str(line,TEXT("key")).Left(90)};
            hint.Generated=Yes(line,TEXT("ai"));
            if(!hint.Reply.IsEmpty()&&!hint.Question.IsEmpty())Hints.Add(MoveTemp(hint));
        }
        Events.Reset();
        for(const auto& v:List(o,TEXT("events"))){
            if(!v||v->Type!=EJson::Object||Events.Num()>=2048)break;
            const auto& e=v->AsObject();
            Trace(*Str(e,TEXT("kind")).Left(16),Num(e,TEXT("id")),Num(e,TEXT("bit")),Num(e,TEXT("choice"),-1));
        }
        Trail.Reset();
        for(const auto& v:List(o,TEXT("trail")))Trail.Add(int(v->AsNumber()));
    }
    int Points() const {return FMath::Max(0,10-Mistakes);}
};
struct Assessment
{
    JO Book;
    FString RunId;
    TArray<Round> Closed;
    Round Current;
    Stage Phase=Stage::Off;
    int Sheet=0;
    int Group=0;
    TArray<int32> Order;
    bool Practice=false,OutsideFifth=false;
    FRandomStream Rand;
    double SavedTime=0.;
    bool Healthy=true;

    static FString File()
    {
        // The local web launcher gives each browser profile a private slot.
        // Native saves continue using their original location.
        if(Arg(TEXT("FieldAcademy"))){
            const FString save=FPlatformMisc::GetEnvironmentVariable(TEXT("SF_TRAINING_SAVE"));
            if(!save.IsEmpty())return save;
        }
        return FPaths::ProjectSavedDir()/TEXT("Field")/(Arg(TEXT("FieldPersistQA"))?TEXT("QATraining.json"):TEXT("Training.json"));
    }
    static bool Testing(){return FApp::IsUnattended()&&!Arg(TEXT("FieldPersistQA"))&&!Arg(TEXT("FieldAcademy"));}
    static bool HaveSave(){return !Testing() && IFileManager::Get().FileExists(*File());}
    JO Case(int no) const {return Item(Book,TEXT("cases"),no-1);}
    JO Record() const {return Case(Current.Scenario);}
    JO Floor(int n=-1) const {return Item(Book,TEXT("floors"),n<0?Current.Floor:n);}
    int SiteIndex() const {return Current.Floor;}
    int Active() const {return Phase==Stage::Task?Current.Scenario:0;}
    int All(int n) const {return Num(Case(n),TEXT("fullMask"));}
    int Score() const
    {
        int sum=0;
        for(auto& r:Closed)sum+=r.Points();
        return sum;
    }
    bool Critical() const
    {
        for(auto& r:Closed)if(Yes(Case(r.Scenario),TEXT("sif")) && r.Points()==0)return true;
        return false;
    }
    int PassLine() const {return Num(Book,TEXT("pass"),40);}
    bool Passed() const {return !Critical() && Score()>=PassLine() && Closed.Num()==6;}
    bool Pending() const {return Phase!=Stage::Off && Phase!=Stage::Results;}
    int Count(int n) const {return 1+List(Case(n),TEXT("fixes")).Num()+List(Case(n),TEXT("helper")).Num();}
    bool Done() const {return Active() && (Current.Mask&All(Active()))==All(Active());}
    JO Goal(int id,int bit) const
    {
        const JO c=Case(id);
        if(bit==STOP)return Child(Book,TEXT("stop"));
        if(bit==512)return Child(c,TEXT("close"));
        if(bit==HELPER)return Item(c,TEXT("helper"),0);
        for(auto& f:List(c,TEXT("fixes")))if(Num(f->AsObject(),TEXT("bit"))==bit)return f->AsObject();
        return JO();
    }
    static int Bit(const JO& act){return Num(act,TEXT("bit"));}
    FString Caption(int id,int bit) const
    {
        return bit==STOP?TEXT("작업 중지 · 안전구역 대피 요청"):Str(Goal(id,bit),TEXT("label"));
    }
    int Need(int action) const
    {
        if(action==STOP)return 0;
        if(action==512)return All(Active())|STOP;
        return Num(Goal(Active(),action),TEXT("needs"))|STOP;
    }
    int Missing(int action) const {return Need(action)&~Current.Mask;}
    void Shuffle(TArray<int32>& a)
    {
        for(int i=a.Num()-1;i>0;--i)a.Swap(i,Rand.RandRange(0,i));
    }
    bool Read()
    {
        if(Book)return true;
        int seed=int(FPlatformTime::Cycles());
        if(FApp::IsUnattended())FParse::Value(FCommandLine::Get(),TEXT("FieldSeed="),seed);
        Rand.Initialize(seed);
        JO data=Json(Data(TEXT("Training.json")));
        if(Num(data,TEXT("version"))!=2 || List(data,TEXT("cases")).Num()!=24 ||
            List(data,TEXT("floors")).Num()!=6 || List(data,TEXT("cycles")).IsEmpty())return false;
        Book=data;
        return true;
    }
    // Draw one complete Latin assignment at a time. The four rows are shuffled
    // independently so even the first location can have any of its four tasks.
    void NewGroup()
    {
        Group=Rand.RandRange(0,List(Book,TEXT("cycles")).Num()-1);
        Sheet=0;Order={0,1,2,3};Shuffle(Order);
    }
    int Scheduled(int floor) const
    {
        if(!Order.IsValidIndex(Sheet))return 0;
        const auto& cycles=List(Book,TEXT("cycles"));
        if(!cycles.IsValidIndex(Group))return 0;
        return int(N(cycles[Group]->AsArray(),Order[Sheet]*6+floor));
    }
    void OpenSite(int floor)
    {
        Current=Round();Current.Floor=floor;OutsideFifth=false;
        Phase=Stage::Entrance;
    }
    void StartDrill(int id)
    {
        if(!Case(id))return;
        RunId=FGuid::NewGuid().ToString(EGuidFormats::DigitsWithHyphens);
        Practice=true;
        Closed.Reset();OpenSite(Num(Case(id),TEXT("facility")));Current.Scenario=id;
    }
    bool Begin(bool resume)
    {
        const bool carry=Restore();
        if(resume&&carry&&Pending())return true;
        if(carry&&Pending()){
            // A new assessment never jumps to the middle of the last case.
            // Preserve the previous paper before replacing the live slot.
            if(HaveSave()){
                const FString backup=FPaths::GetPath(File())/TEXT("History")/
                    (FPaths::GetBaseFilename(File())+TEXT("-")+FDateTime::UtcNow().ToString(TEXT("%Y%m%d-%H%M%S-%s"))+TEXT(".json"));
                IFileManager::Get().MakeDirectory(*FPaths::GetPath(backup),true);
                if(IFileManager::Get().Copy(*backup,*File(),false)!=COPY_OK){
                    Healthy=false;return false;
                }
            }
            NewGroup();
        }else if(!carry||Sheet>=3)NewGroup();
        else Sheet++;
        RunId=FGuid::NewGuid().ToString(EGuidFormats::DigitsWithHyphens);
        Practice=false;Closed.Reset();OpenSite(0);Save();return true;
    }
    void Enter()
    {
        if(Phase!=Stage::Entrance)return;
        if(!Practice)Current.Scenario=Scheduled(Current.Floor);
        if(!Case(Current.Scenario))return;
        Phase=Stage::Task;
        UE_LOG(LogTemp,Display,TEXT("SF_INCIDENT floor=%d case=%02d drill=%d"),Current.Floor,Active(),Practice?1:0);
        Save();
    }
    void ReachExit()
    {
        if(Phase!=Stage::Phone||OutsideFifth)return;
        OutsideFifth=true;
        UE_LOG(LogTemp,Display,TEXT("SF_SUPPORT_CALL incoming"));
        Save();
    }
    void Phone()
    {
        if(Phase!=Stage::Phone||!OutsideFifth)return;
        Phase=Stage::Transfer;
        UE_LOG(LogTemp,Display,TEXT("SF_SUPPORT_CALL answered"));
        Save();
    }
    void Transfer()
    {
        if(Phase!=Stage::Transfer)return;
        OpenSite(5);Save();
        UE_LOG(LogTemp,Display,TEXT("SF_SUPPORT_DEPART"));
    }
    void ReceiveHint(const PodLine& hint)
    {
        if(!Active()||!hint.Charged||hint.Reply.IsEmpty()||hint.Question.IsEmpty())return;
        Current.Trace(TEXT("hint"),Current.Hints.Num(),0);
        Current.Hints.Add(hint);
        ++Current.Mistakes;
        UE_LOG(LogTemp,Display,TEXT("SF_POD_HINT case=%02d receipts=%d points=%d"),Active(),Current.Hints.Num(),Current.Points());
        Save();
    }
    void Fault(int kind,int bit=0,int choice=-1)
    {
        if(!Active())return;
        Current.Trace(TEXT("fault"),kind,bit,choice);
        ++Current.Mistakes;
        if(kind==1)Current.Premature++;
        else if(kind==2)Current.Reasons++;
        else Current.Actions++;
        UE_LOG(LogTemp,Display,TEXT("SF_PENALTY case=%02d cause=%d points=%d"),Active(),kind,Current.Points());
        Save();
    }
    bool Confirm(int bit,bool alt=false)
    {
        if(!Active() || !Goal(Active(),bit) || (Current.Mask&bit) || Missing(bit))return false;
        if(alt && (Active()!=6 || bit!=1))return false;
        Current.Trace(TEXT("confirm"),0,bit);
        UE_LOG(LogTemp,Display,TEXT("SF_OBJECTIVE case=%02d bit=%d alt=%d"),Active(),bit,alt?1:0);
        if(bit==512){
            Closed.Add(Current);
            UE_LOG(LogTemp,Display,TEXT("SF_HANDOVER case=%02d total=%d points=%d"),Active(),Closed.Num(),Current.Points());
            if(Practice||Closed.Num()==6){
                Phase=Stage::Results;
                UE_LOG(LogTemp,Display,TEXT("SF_ASSESSMENT_DONE score=%d pass=%d"),Score(),Passed()?1:0);
            }else if(Closed.Num()==5){
                OpenSite(5);
                Phase=Stage::Phone;
                UE_LOG(LogTemp,Display,TEXT("SF_SUPPORT_EXIT pending"));
            }else OpenSite(Closed.Num());
        }else{
            Current.Mask|=bit|(alt?ALT:0);
            Current.Trail.Add(bit);
        }
        Save();
        return true;
    }
    void Save()
    {
        if(Practice||Testing()||Phase==Stage::Off)return;
        JO doc=MakeShared<FJsonObject>();
        doc->SetNumberField(TEXT("version"),2);
        doc->SetNumberField(TEXT("stage"),int(Phase));
        doc->SetStringField(TEXT("attempt"),RunId);
        if(Phase==Stage::Phone)doc->SetBoolField(TEXT("outsideFifth"),OutsideFifth);
        doc->SetNumberField(TEXT("group"),Group);
        doc->SetNumberField(TEXT("sheet"),Sheet);
        doc->SetObjectField(TEXT("current"),Current.Encode());
        JA r;for(int i:Order)r.Add(MakeShared<FJsonValueNumber>(i));doc->SetArrayField(TEXT("order"),r);
        JA j;for(auto& x:Closed)j.Add(MakeShared<FJsonValueObject>(x.Encode()));doc->SetArrayField(TEXT("completed"),j);
        FString text;
        auto writer=TJsonWriterFactory<>::Create(&text);
        if(!FJsonSerializer::Serialize(doc.ToSharedRef(),writer)){Healthy=false;return;}
        const FString path=File(),temp=path+TEXT(".writing");
        IFileManager::Get().MakeDirectory(*FPaths::GetPath(path),true);
        Healthy=FFileHelper::SaveStringToFile(text,*temp,FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM)
                && IFileManager::Get().Move(*path,*temp,true,true);
        if(!Healthy)UE_LOG(LogTemp,Warning,TEXT("SF_CHECKPOINT_FAILED"));
    }
    bool ValidRound(const Round& r,int idx,bool completed) const
    {
        if(!r.Scenario)return !completed && r.Floor==idx&&r.Mask==0&&r.Trail.IsEmpty();
        if(r.Scenario!=Scheduled(idx)||r.Floor!=idx || r.Mistakes<0 || r.Mistakes>100000 ||
            r.Mistakes!=r.Actions+r.Reasons+r.Premature+r.Hints.Num())return false;
        int actual=0;
        for(auto bit:r.Trail){
            JO g=Goal(r.Scenario,bit);
            if(!g||bit==512 || bit<1 || (actual&bit) || (bit!=STOP && !(actual&STOP)) || (Num(g,TEXT("needs"))&~actual))return false;
            actual|=bit;
        }
        if((r.Mask&ALT)&&(r.Scenario!=6||!(actual&1)))return false;
        return actual==(r.Mask&~ALT) && (!completed || actual==(STOP|All(r.Scenario)));
    }
    bool Restore()
    {
        if(!HaveSave())return false;
        auto doc=Json(File());
        if(Num(doc,TEXT("version"))!=2)return false;
        const int phase=Num(doc,TEXT("stage"));
        Group=Num(doc,TEXT("group"),-1);
        Sheet=Num(doc,TEXT("sheet"),-1);
        Order.Reset();
        for(auto& t:List(doc,TEXT("order")))Order.AddUnique(int(t->AsNumber()));
        if(phase<=0||phase>int(Stage::Results)||Group<0||Group>=List(Book,TEXT("cycles")).Num()
           || !Order.IsValidIndex(Sheet)||Order.Num()!=4)return false;
        for(int n:Order)if(n<0||n>3)return false;
        TArray<Round> loaded;
        for(auto& t:List(doc,TEXT("completed"))){
            Round r;r.Decode(t->AsObject());
            if(loaded.Num()>=6||!ValidRound(r,loaded.Num(),true))return false;
            loaded.Add(r);
        }
        Round current;current.Decode(Child(doc,TEXT("current")));
        const Stage proposed=static_cast<Stage>(phase);
        const int count=loaded.Num();
        if((proposed==Stage::Results)!=(count==6))return false;
        if((proposed==Stage::Transfer||proposed==Stage::Phone)&&count!=5)return false;
        if(count<6&&(!ValidRound(current,count,false)||((proposed==Stage::Task)!=(current.Scenario!=0))))return false;
        RunId=Str(doc,TEXT("attempt"));
        FGuid id;
        if(!FGuid::Parse(RunId,id))RunId=FGuid::NewGuid().ToString(EGuidFormats::DigitsWithHyphens);
        Practice=false;
        Current=count==6?loaded.Last():current;
        Closed=MoveTemp(loaded);Phase=proposed;
        // Legacy phase-3 saves were made with the incoming call already open.
        OutsideFifth=Phase==Stage::Phone&&Yes(doc,TEXT("outsideFifth"),true);
        UE_LOG(LogTemp,Display,TEXT("SF_CHECKPOINT_OK sheet=%d completed=%d active=%d mask=%d"),Sheet+1,Closed.Num(),Active(),Current.Mask);
        return true;
    }
    // Original labels that merely substitute a sign for a real control are
    // distinguished from an action already done or a legitimate alternate.
    int Lookup(const FString& key,bool& alt) const
    {
        alt=false;
        for(auto& t:List(Record(),TEXT("fixes"))){
            auto e=t->AsObject();
            if(key==Str(e,TEXT("action")))return Bit(e);
            for(auto& a:List(e,TEXT("other")))if(Str(a->AsObject(),TEXT("action"))==key){alt=true;return Bit(e);}
        }
        if(key==TEXT("special") && !List(Record(),TEXT("helper")).IsEmpty())return HELPER;
        if(key==TEXT("instruct_worker"))return STOP;
        return 0;
    }
};
}
