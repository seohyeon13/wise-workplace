// Interpretation of the reviewed case data. Only the 'needs' mask creates a
// dependency. In particular the UI's presentation order never affects scoring.
namespace SF
{
enum class Stage : uint8 { Off, Entrance, Task, Results=5 };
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
    // Order is indexed by attempt number. Multiple attempts can share a
    // facility or even a case. A location is never a progress counter.
    static constexpr int Size=5;
    TArray<FString> Types;
    TArray<int32> Order;
    bool Practice=false,Legacy=false;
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
        for(const Round& r:Closed)if(Failed(r))return true;
        return false;
    }
    int PassLine() const {return Num(Book,TEXT("pass"),6);}
    bool Failed(const Round& r) const
    {
        return !Practice && (Legacy?(Yes(Case(r.Scenario),TEXT("sif"))&&r.Points()==0):r.Points()<PassLine());
    }
    bool Passed() const
    {
        return !Practice && !Critical() && (Legacy?(Closed.Num()==6&&Score()>=40):Closed.Num()==Size);
    }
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
            List(data,TEXT("floors")).Num()!=6 || Num(data,TEXT("examSize"))!=Size || Num(data,TEXT("pass"))!=6)return false;
        Book=data;
        return true;
    }
    TArray<FString> Categories()const
    {
        TArray<FString> kinds;
        for(const auto& c:List(Book,TEXT("cases")))kinds.AddUnique(Str(c->AsObject(),TEXT("typeId")));
        return kinds;
    }
    FString CategoryName(const FString& type)const
    {
        for(const auto& c:List(Book,TEXT("cases")))
            if(Str(c->AsObject(),TEXT("typeId"))==type)return Str(c->AsObject(),TEXT("category"));
        return FString();
    }
    JA EncodeTypes()const
    {
        JA result;
        for(const auto& t:Types)result.Add(MakeShared<FJsonValueString>(t));
        return result;
    }
    bool DecodeTypes(const JO& source,TArray<FString>& result)const
    {
        TArray<FString> kinds;
        for(const auto& v:List(source,TEXT("types"))){
            if(!v||v->Type!=EJson::String)return false;
            const FString k=v->AsString();
            if(CategoryName(k).IsEmpty()||kinds.Contains(k))return false;
            kinds.Add(k);
        }
        if(kinds.IsEmpty())return false;
        result=MoveTemp(kinds);
        return true;
    }
    int Scheduled(int index) const {return Order.IsValidIndex(index)?Order[index]:0;}
    bool ValidOrder()const
    {
        if(Order.Num()!=Size || Types.IsEmpty())return false;
        TArray<int32> counts;
        counts.Init(0,Types.Num());
        for(int i=0;i<Size;i++){
            const int id=Order[i];
            if(id<1||id>24)return false;
            int k=Types.IndexOfByKey(Str(Case(id),TEXT("typeId")));
            if(k==INDEX_NONE)return false;
            ++counts[k];
            if(Types.Num()==1&&i==Size-1){
                if(Order.Find(id)>=i-1)return false;
            }else if(Order.Find(id)!=i)return false;
        }
        for(int n:counts)if(n<Size/Types.Num() || n>(Size+Types.Num()-1)/Types.Num())return false;
        return true;
    }
    bool ShortestOrder()
    {
        // Directed distances from the game's walking guide, in millimetres.
        // Row zero starts at the gate. We stop at the fifth site.
        const auto& trips=List(Book,TEXT("tripMm"));
        if(trips.Num()!=25*25||!ValidOrder())return false;
        TArray<int32> candidate=Order;
        candidate.Sort();
        int64 best=MAX_int64;
        do{
            if(Types.Num()==1&&candidate.Find(candidate.Last())>=Size-2)continue;
            int64 cost=0;
            int from=0;
            for(int to:candidate){
                const int leg=int(N(trips,25*from+to));
                if(leg<=0)return false;
                cost+=leg;
                from=to;
            }
            if(cost<best){best=cost;Order=candidate;}
        }while(std::next_permutation(candidate.GetData(),candidate.GetData()+Size));
        UE_LOG(LogTemp,Display,TEXT("SF_EXAM_ROUTE %d %d %d %d %d distance=%.3fm"),
            Order[0],Order[1],Order[2],Order[3],Order[4],double(best)/1000.);
        return best!=MAX_int64&&ValidOrder();
    }
    bool Draw(const TArray<FString>& selected)
    {
        Types=selected.IsEmpty()?Categories():selected;
        TArray<int32> kinds;
        for(int i=0;i<Types.Num();i++)kinds.Add(i);
        Shuffle(kinds);
        Order.Reset();
        for(int i=0;i<kinds.Num()&&i<Size;i++){
            TArray<int32> pool;
            for(const auto& v:List(Book,TEXT("cases"))){
                const auto& c=v->AsObject();
                if(Str(c,TEXT("typeId"))==Types[kinds[i]])pool.Add(Num(c,TEXT("number")));
            }
            if(pool.Num()!=4)return false;
            Shuffle(pool);
            // Four distinct cases per type. A single-type paper repeats
            // exactly one earlier case at the end, never back-to-back.
            int used=0;
            for(int j=i;j<Size;j+=kinds.Num()){
                const int id=used<pool.Num()?pool[used++]:pool[Rand.RandRange(0,pool.Num()-2)];
                Order.Add(id);
            }
        }
        return ShortestOrder();
    }
    void OpenCase(int id)
    {
        Current=Round();
        Current.Scenario=id;
        Current.Floor=Num(Case(id),TEXT("facility"));
        Phase=Stage::Entrance;
    }
    void StartDrill(int id)
    {
        if(!Case(id))return;
        RunId=FGuid::NewGuid().ToString(EGuidFormats::DigitsWithHyphens);
        Practice=true;Legacy=false;
        Closed.Reset();Order.Reset();Types.Reset();OpenCase(id);
    }
    bool Archive()
    {
        if(!HaveSave())return true;
        const FString backup=FPaths::GetPath(File())/TEXT("History")/
            (FPaths::GetBaseFilename(File())+TEXT("-")+FGuid::NewGuid().ToString(EGuidFormats::Digits)+TEXT(".json"));
        IFileManager::Get().MakeDirectory(*FPaths::GetPath(backup),true);
        Healthy=IFileManager::Get().Copy(*backup,*File(),false)==COPY_OK;
        return Healthy;
    }
    bool Begin(bool resume,const TArray<FString>& selected)
    {
        if(resume){
            if(!Restore())return false;
            if(Num(Json(File()),TEXT("version"))==2&&!Legacy){
                if(!Archive())return false;
                Save();
            }
            return true;
        }
        // Retain the exact previous paper even when it predates version 3.
        const JO prior=HaveSave()?Json(File()):JO();
        Sheet=FMath::Clamp(Num(prior,TEXT("sheet"),-1),-1,999998)+1;
        if(!Archive()||!Draw(selected))return false;
        RunId=FGuid::NewGuid().ToString(EGuidFormats::DigitsWithHyphens);
        Practice=Legacy=false;
        Closed.Reset();OpenCase(Order[0]);Save();return true;
    }
    void Enter()
    {
        if(Phase!=Stage::Entrance)return;
        if(!Case(Current.Scenario))return;
        Phase=Stage::Task;
        UE_LOG(LogTemp,Display,TEXT("SF_INCIDENT floor=%d case=%02d drill=%d"),Current.Floor,Active(),Practice?1:0);
        Save();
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
            if(Practice||Closed.Num()==Size){
                Phase=Stage::Results;
                UE_LOG(LogTemp,Display,TEXT("SF_ASSESSMENT_DONE score=%d pass=%d"),Score(),Passed()?1:0);
            }else OpenCase(Scheduled(Closed.Num()));
        }else{
            Current.Mask|=bit|(alt?ALT:0);
            Current.Trail.Add(bit);
        }
        Save();
        return true;
    }
    void Save()
    {
        if(Practice||Legacy||Testing()||Phase==Stage::Off)return;
        JO doc=MakeShared<FJsonObject>();
        doc->SetNumberField(TEXT("version"),3);
        doc->SetNumberField(TEXT("stage"),int(Phase));
        doc->SetStringField(TEXT("attempt"),RunId);
        doc->SetArrayField(TEXT("types"),EncodeTypes());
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
        if(!Case(r.Scenario)||r.Scenario!=Scheduled(idx)||r.Floor!=Num(Case(r.Scenario),TEXT("facility"))||
            r.Mistakes<0||r.Mistakes>100000||r.Actions<0||r.Reasons<0||r.Premature<0||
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
        const int version=Num(doc,TEXT("version"));
        const int stage=Num(doc,TEXT("stage"));
        if(version!=2&&version!=3)return false;
        Sheet=Num(doc,TEXT("sheet"),-1);
        if(Sheet<0||Sheet>999999)return false;
        Order.Reset();Legacy=false;
        const auto& done=List(doc,TEXT("completed"));
        if(version==2){
            // Import the original case IDs in their original order. An old
            // completed result keeps its score. A pending trip ends at five.
            const int group=Num(doc,TEXT("group"),-1);
            const auto& cycles=List(Book,TEXT("cycles"));
            const auto& rows=List(doc,TEXT("order"));
            if(!cycles.IsValidIndex(group)||rows.Num()!=4||!rows.IsValidIndex(Sheet))return false;
            const int row=int(N(rows,Sheet));
            if(row<0||row>3||stage<1||stage>5)return false;
            Types=Categories();
            Legacy=stage==5&&done.Num()==6;
            for(int i=0;i<(Legacy?6:Size);i++)Order.Add(int(N(cycles[group]->AsArray(),row*6+i)));
        }else{
            if(!DecodeTypes(doc,Types))return false;
            for(const auto& v:List(doc,TEXT("order"))){
                if(!v||v->Type!=EJson::Number)return false;
                Order.Add(int(v->AsNumber()));
            }
        }
        if(!Legacy&&!ValidOrder())return false;
        TArray<Round> loaded;
        for(auto& t:done){
            if(!t||t->Type!=EJson::Object)return false;
            Round r;r.Decode(t->AsObject());
            if(!Order.IsValidIndex(loaded.Num())||!ValidRound(r,loaded.Num(),true))return false;
            loaded.Add(r);
        }
        const int count=loaded.Num();
        const bool finished=count==Order.Num();
        const Stage proposed=version==2&&finished?Stage::Results:static_cast<Stage>(stage);
        if((proposed==Stage::Results)!=finished||(!finished&&stage!=1&&stage!=2))return false;
        Round current;
        if(!finished){
            if(!Child(doc,TEXT("current")))return false;
            current.Decode(Child(doc,TEXT("current")));
            if(version==2&&stage==1)current.Scenario=Scheduled(count);
            if(!ValidRound(current,count,false))return false;
            if(stage==1&&(current.Mask||current.Heard||current.Watched||current.Mistakes))return false;
        }
        RunId=Str(doc,TEXT("attempt"));
        FGuid id;
        if(!FGuid::Parse(RunId,id))RunId=FGuid::NewGuid().ToString(EGuidFormats::DigitsWithHyphens);
        Practice=false;
        Current=finished?loaded.Last():current;
        Closed=MoveTemp(loaded);Phase=proposed;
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
