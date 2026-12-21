// A second reader samples only the bounded pre-incident part of the take.
// It never owns the camera. Starting or scrubbing a film leaves the score
// and every completed intervention untouched.
namespace SF
{
struct WorkEncounter
{
    Shoot Action;
    JO Cue;
    int Listening=-1;
    double Elapsed=0.,Answer=0.,Tick=0.,First=0.,Last=0.,Fade=0.,Rate=1.;
    double Initial=0.;
    bool Once=false,Stopped=false,ResetParts=false,Retired=false;
    double SafeTime=0.;
    TArray<V> Muster;
    void Arrive(const JO& j,double time)
    {
        if(!Action.On||Retired)return;
        SafeTime=time;
        const auto& points=List(j,TEXT("muster"));
        Muster.Init(V::ZeroVector,Action.CastList.Num());
        int count=0;
        for(int n=0;n<points.Num();++n){
            const int who=Performer(n);
            if(!Action.CastList.IsValidIndex(who))continue;
            auto& a=Action.CastList[who];
            const int sample=Num(Item(Action.Script,TEXT("players"),who),TEXT("retire"),-1);
            if(!Action.DataFile.Legal(sample,a.Stride))continue;
            a.First=sample;
            a.StageAt=Muster[who]=Vec(points[n]->AsArray());
            a.Reply=-1;a.End=14.;
            count++;
        }
        Retired=count>0;
        UE_LOG(LogTemp,Display,TEXT("SF_MUSTER id=%d arrived=%d expected=%d at=%.2f"),Action.Id,count,points.Num(),time);
    }
    void Close(Site& site,APlayerController* pc,APawn* pawn)
    {
        if(Action.On)Action.End(site,pc,pawn);
        Listening=-1;Elapsed=Answer=SafeTime=0.;Stopped=ResetParts=Retired=false;Muster.Reset();Cue.Reset();
    }
    JO Role(int n=0)const{return Item(Cue,TEXT("people"),n);}
    int Performer(int n)const{return Num(Role(n),TEXT("actor"),-1);}
    V At(int n,bool head=false)const
    {
        const int idx=Performer(n);
        const auto& cast=Action.CastList;
        if(cast.IsValidIndex(idx)){
            const auto& a=cast[idx];
            if(IsValid(a.Body)){
                V at=a.Mark(head?a.Head:a.Foot);
                // Elevated work clips park the ground shadow 850 cm below
                // the platform. Its XY remains live. Use the support height
                // while the employee is still on the ladder or in the pipe.
                if(!head&&!Retired&&(Action.Id==6||Action.Id==13))
                    at.Z=Pos(Role(n),TEXT("foot")).Z;
                return at;
            }
        }
        return Pos(Role(n),TEXT("foot"))+V(0,0,head?153.:0.);
    }
    bool Begin(Site& site,APlayerController* pc,APawn* pawn,int id,bool held,const JO& catalog)
    {
        if(catalog)Action.All=catalog;
        if(!Action.Begin(site,pc,pawn,id,false,true))return false;
        Cue=Child(Action.Script,TEXT("before"));
        First=Real(Cue,TEXT("first"));
        Last=Real(Cue,TEXT("last"));
        Fade=Real(Cue,TEXT("fade"));
        Rate=Real(Cue,TEXT("rate"),1.);
        Once=Yes(Cue,TEXT("once"));
        if(!Cue||First>=Last||Last>=Real(Action.Script,TEXT("impact"))||!Action.CastList.IsValidIndex(Performer(0))){
            Close(site,pc,pawn);return false;
        }
        Initial=Once?0.:.41*(Last-First);
        Elapsed=Initial;
        Tick=First+Initial;
        Stopped=held;Answer=held?2.45:0.;Listening=-1;ResetParts=Retired=false;
        if(held)Arrive(site.Jobs.FindRef(id),3.62);
        return true;
    }
    void Update(Site& site,int who,bool stop,double dt,bool freeze=false)
    {
        if(!Action.On)return;
        const double step=FMath::Clamp(dt,0.,.124);
        if(stop&&!Stopped){
            Stopped=true;
            UE_LOG(LogTemp,Display,TEXT("SF_PREVENT_HALT id=%d t=%.2f"),Action.Id,Tick);
        }
        // An ordinary conversation holds the operation. Cancel it and the
        // worker resumes at the very same point. A confirmed stop is permanent.
        if(who>=0)Listening=who;
        if(Stopped || who>=0)Answer+=step;
        else if(Answer>0.){
            Answer=FMath::Max(0.,FMath::Min(Answer,1.48)-step*1.3);
            if(!Answer)Listening=-1;
        }else if(!freeze)Elapsed+=step*Rate;
        const double span=Last-First;
        double blend=0.;
        if(Once){
            // A loaded carrier approaches once, then waits for the decision.
            // Never play the journey backwards or jump a truck to the start.
            Tick=First+FMath::Min(span,Elapsed);
        }else{
            const double pos=FMath::Fmod(Elapsed,span+Fade);
            Tick=First+FMath::Min(span,pos);
            if(pos>span)blend=Ease((pos-span)/Fade);
        }
        const double frame=Tick*30.;
        // Walking into the ready stance is a one-shot section. A separate
        // work clip keeps the employee and the carried item alive indefinitely.
        const double duty=(Elapsed<12.95?Elapsed:8.+4.95*FMath::Cos((Elapsed-12.95)/4.95))*30.;
        const double rest=Answer<7.72?Answer:4.58+1.57*(1.+FMath::Cos((Answer-7.72)*1.01));
        const double retreat=Ease(Answer/.42);
        int focus=Performer(Listening);
        if(Retired)SafeTime+=step;
        const double safe=SafeTime<10.?SafeTime:7.+3.*FMath::Cos((SafeTime-10.)/3.);
        for(int i=0;i<Action.CastList.Num();++i){
            auto& a=Action.CastList[i];
            if(Retired&&Muster.IsValidIndex(i)&&!Muster[i].IsNearlyZero()){
                a.Play(Action.DataFile,safe,safe*30.);
                continue;
            }
            const bool act=Answer>0.&&(Stopped||focus==i)&&a.Reply>=0;
            a.Play(Action.DataFile,Tick,a.Duty?duty:frame,act?retreat:(a.Duty?0.:blend),act?rest*30.:First*30.,act);
        }
        if(Stopped&&!ResetParts){
            for(auto& prop:Action.Props)if(prop.Existing)prop.Restore();
            site.LastFlags=-9;
            ResetParts=true;
        }
        for(auto& it:Action.Props){
            const bool badge=it.Reply>=0;
            const bool speaking=Answer>0.&&(Stopped||focus==it.Person);
            if(!IsValid(it.Mesh))continue;
            if(Stopped&&it.Existing)continue;
            if(Retired){
                if(it.Safe>=0&&Muster.IsValidIndex(it.Person)){
                    it.Sample=it.Safe;
                    it.Drive(Action.DataFile,safe,safe*30.);
                    it.Mesh->SetRelativeLocation(it.Mesh->GetRelativeLocation()+Muster[it.Person]);
                }else if(it.Remain)it.Drive(Action.DataFile,Tick,frame);
                else it.Mesh->SetVisibility(false);
                continue;
            }
            if(!badge){
                if((Stopped&&!it.Remain) || (Answer>.15&&!it.Existing&&(it.Lamp||it.Plume||
                    it.Key.Contains(TEXT("스패터"))||it.Key.Contains(TEXT("drop"))||it.Key.Contains(TEXT("liquid"))))){
                    it.Mesh->SetVisibility(false);continue;
                }
                if(Answer>.16 && !it.Existing && it.Person==focus && focus>=0){it.Mesh->SetVisibility(false);continue;}
            }
            if(badge&&speaking)it.Drive(Action.DataFile,Tick,it.Duty?duty:frame,retreat,rest*30.,true);
            else if(it.Duty)it.Drive(Action.DataFile,Tick,duty);
            else if(Tick>=it.Start&&Tick<it.End&&First>=it.Start&&First<it.End)
                it.Drive(Action.DataFile,Tick,frame,blend,First*30.);
            else if(blend>0.&&First>=it.Start&&First<it.End)it.Drive(Action.DataFile,First,First*30.);
            else if(blend>0. && (it.Plume||it.Lamp||it.End<Last+1.))it.Mesh->SetVisibility(false);
            else it.Drive(Action.DataFile,Tick,frame);
        }
    }
};
}
