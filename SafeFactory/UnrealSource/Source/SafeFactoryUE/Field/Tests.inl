    // Runs only with -unattended -FieldTest=<name>. A replay can only read
    // an alphanumeric file name inside Saved/FieldReview/Tests.
    TArray<JV> Script;
    TOptional<V2> ExerciseTestPointer;
    V CameraCenter=V::ZeroVector;
    int Seq=0,Delay=0,WaitFrames=0;
    bool TraceHands=false;
    void TraceLockFrame()
    {
        if(!TraceHands||!Move.Aligned||!Manipulating())return;
        const auto item=Object(Chosen);
        if(!item||Str(item,TEXT("style"))!=TEXT("lock"))return;
        auto shown=[&](int i){
            if(!Area.Model.IsValidIndex(i))return false;
            const auto* model=Area.Model[i].Mesh;
            return IsValid(model)&&model->IsVisible();
        };
        bool caseOn=false,bowOn=false;
        for(const auto& track:List(item,TEXT("rig"))){
            const int index=Num(track->AsObject(),TEXT("mesh"),-1);
            if(!shown(index))continue;
            const auto& key=Area.Model[index].Key;
            if(key.EndsWith(TEXT(" housing")))caseOn=true;
            if(key.EndsWith(TEXT(" bow")))bowOn=true;
        }
        const bool loose=shown(Move.Part);
        // In a multi-tool task the physical switch can close before
        // completion of the remaining steps (meter, tag or reading).
        const int channel=Num(item,TEXT("operates"));
        const bool expected=(LiveMask()&(channel?channel:Performing))!=0;
        bool attached=false;
        if(Test.Active()==1){
            attached=shown(SurfaceIndex(TEXT("S01 : captive lock")));
            for(TActorIterator<AActor> it(World.Get());it;++it){
                auto* node=*it;
                if(node->GetClass()->GetName()==TEXT("BP_PanelLock_C")&&!node->IsHidden()){
                    UE_LOG(LogTemp,Error,TEXT("SF_CLASP_FAULT legacy press padlock visible"));
                    break;
                }
            }
        }else{
            const FString key=Test.Active()==23?TEXT("C23 · lockout"):
                Test.Active()==13?TEXT("S13 : valve secured"):
                Test.Active()==8?TEXT("S08 · specialist"):
                FString::Printf(TEXT("S%02d · key custody"),Test.Active());
            attached=shown(SurfaceIndex(key));
        }
        UE_LOG(LogTemp,Display,TEXT("SF_CLASP S%02d token=%d t=%.5f loose=%d case=%d bow=%d fixed=%d commit=%d"),
            Test.Active(),Chosen,Now-MotionStart,int(loose),int(caseOn),int(bowOn),int(attached),int(Move.Committed>=0.));
        if(loose||caseOn!=bowOn||caseOn==attached||expected!=attached)
            UE_LOG(LogTemp,Error,TEXT("SF_CLASP_FAULT S%02d token=%d t=%.5f"),Test.Active(),Chosen,Now-MotionStart);
    }
    // Probe the final pre-render state after the scene, work crews and
    // the player's hands have all updated. Enabled only for private QA.
    void TraceHandFrame()
    {
        if(!TraceHands||!Move.Aligned||!Manipulating())return;
        const JO item=Object(Chosen);
        const double t=FMath::Max(0.,Now-MotionStart);
        const bool grip=Move.Committed<0.;
        const double u=FMath::Clamp(t/Move.Length,0.,1.);
        const int mask=LiveMask();
        int checks=0;
        auto checkMesh=[&](int id,bool expected,const TCHAR* use){
            ++checks;
            const bool ok=Area.Model.IsValidIndex(id);
            auto* part=ok?Area.Model[id].Mesh:nullptr;
            const bool on=IsValid(part)&&part->IsVisible()&&part->IsRegistered();
            if(!ok||expected!=on)
                UE_LOG(LogTemp,Error,TEXT("SF_HAND_FAULT S%02d token=%d t=%.5f id=%d use=%s expected=%d actual=%d"),
                    Test.Active(),Chosen,t,id,use,int(expected),int(on));
        };
        const bool carrying=grip||Pick(item);
        if(carrying&&Move.Channel>=0)
            checkMesh(Move.Part,u<Real(item,TEXT("transfer"),1.2),TEXT("carried"));
        for(const auto& candidate:Parts()){
            const JO src=candidate->AsObject();
            if(!Pick(src))continue;
            const int id=Num(src,TEXT("mesh"),-1),k=IndexOf(src);
            if(carrying&&id==Move.Part)continue;
            if(!Area.Model.IsValidIndex(id))continue;
            const auto& prop=Area.Model[id];
            bool place=(Test.Current.Taken&Tile(k))==0;
            V where=Pos(src,TEXT("base"));
            if(!place&&!Held(k))for(const auto& dest:List(src,TEXT("slots"))){
                const auto target=Object(int(dest->AsNumber()));
                if(!DoneAt(IndexOf(target))||!Yes(target,TEXT("keep")))continue;
                place=true;where=Pos(target,TEXT("base"));break;
            }
            if(!place||prop.Mesh||prop.DistanceTo(Here)<3200.)checkMesh(id,place,TEXT("inventory"));
            if(place&&IsValid(prop.Mesh)&&V::DistSquared(prop.Mesh->GetRelativeLocation(),where)>.0625)
                UE_LOG(LogTemp,Error,TEXT("SF_HAND_FAULT S%02d token=%d t=%.5f id=%d use=inventory-offset"),Test.Active(),Chosen,t,id);
        }
        for(const auto& entry:List(item,TEXT("rig"))){
            const auto track=entry->AsObject();
            const int id=Num(track,TEXT("mesh"),-1);
            if(Area.Model.IsValidIndex(id)&&Area.Model[id].CrewLabel){
                checkMesh(id,false,TEXT("crew-label"));
                continue;
            }
            const bool needed=grip?t>=Real(track,TEXT("from"))&&t<Real(track,TEXT("through"),100.):
                Area.Model.IsValidIndex(id)&&Area.Model[id].If.Visible(Test.Active(),mask);
            checkMesh(id,needed,TEXT("rig"));
        }
        if(!Pick(item))for(const auto& entry:List(Job(),TEXT("machinery"))){
            const auto spec=entry->AsObject();
            const int token=Num(spec,TEXT("token"),-1);
            if(Num(spec,TEXT("bit"))!=Performing||(token>=0?token!=Chosen:!CompleteWith(item)))continue;
            const int id=SurfaceIndex(Str(spec,TEXT("key")));
            if(!Area.Model.IsValidIndex(id)){
                checkMesh(id,true,TEXT("missing-device"));continue;
            }
            const double a=Real(spec,TEXT("t0"),.34),b=Real(spec,TEXT("t1"),.79);
            const double f=Ease((u-a)/FMath::Max(.001,b-a));
            const auto mode=Str(spec,TEXT("mode"));
            bool on=true;
            if(!grip)on=Area.Model[id].If.Visible(Test.Active(),mask);
            else if(mode==TEXT("grow"))on=f>.01;
            else if(mode==TEXT("shrink"))on=(1.-f)>.01;
            else if(mode==TEXT("rise"))on=u>a;
            else if(mode==TEXT("reveal"))on=u>=a;
            else if(mode==TEXT("remove"))on=u<a;
            checkMesh(id,on,TEXT("device"));
        }
        if(PC->GetViewTarget()!=Cam.Get()||!P->IsHidden()||!IsValid(Move.Operator.Body)||!Move.Operator.Body->IsVisible())
            UE_LOG(LogTemp,Error,TEXT("SF_HAND_FAULT S%02d token=%d t=%.5f use=actor-or-camera"),Test.Active(),Chosen,t);
        UE_LOG(LogTemp,Display,TEXT("SF_HAND_FRAME S%02d token=%d frame=%d t=%.5f mask=%d checked=%d commit=%d"),
               Test.Active(),Chosen,Frame,t,mask,checks,int(!grip));
        TraceLockFrame();
    }
    FString RunName;
    TWeakObjectPtr<ACameraActor> Cam;
    void InitQA(){
        if(!FApp::IsUnattended())return;
        RunName=Option(TEXT("FieldTest="));
        TraceHands=Arg(TEXT("FieldHandTrace"))&&!RunName.IsEmpty();
        if(RunName.IsEmpty()||RunName.Len()>66)return;
        for(auto c:RunName)if(!FChar::IsAlnum(c)&&c!=TCHAR('_')&&c!=TCHAR('-'))return;
        JO doc=Json(FPaths::ProjectSavedDir()/TEXT("FieldReview/Tests")/(RunName+TEXT(".json")));
        Script=List(doc,TEXT("play"));
        UE_LOG(LogTemp,Display,TEXT("SF_QA %s count=%d"),*RunName,Script.Num());
    }
    void Camera(V eye,V target,double fov)
    {
        CameraCenter=target;
        if(!Cam.IsValid()){
            Cam=World->SpawnActor<ACameraActor>();
            Cam->GetCameraComponent()->bConstrainAspectRatio=false;
        }
        Cam->SetActorLocationAndRotation(Area.Origin+eye,(target-eye).Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
        Cam->GetCameraComponent()->SetFieldOfView(float(fov));
        PC->SetViewTarget(Cam.Get());
        PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        Area.Update(target,Test.Active(),LiveMask(),Now,Delta,false,true);
    }
    void LogState(const FString& line) const
    {
        UE_LOG(LogTemp,Display,TEXT("SF_CHECK %s act=%02d epoch=%d stage=%d ui=%d mask=%d inst=%d hint=%d cmd=%d %s yaw=%.2f grade=%d marks=%d"),
            *line,Test.Active(),Test.Closed.Num(),int(Test.Phase),int(State),Test.Current.Mask,Door,Hint,Performing,*Here.ToString(),Yaw,Test.Score(),Test.Current.Mistakes);
    }
    V QaPos=V::ZeroVector;
    int QaJammed=0,QaPhase=-1,QaDoor=0;
    double QaTouch=-100.;
    bool Hike(const JO& item,const FString& key)
    {
        if(!WaitFrames){
            QaPhase=int(Test.Phase);QaPos=Here;QaJammed=0;QaDoor=0;QaTouch=-100.;
        }
        if(int(Test.Phase)!=QaPhase || Close){
            LogState(TEXT("HIKED_")+key);
            return false;
        }
        ++WaitFrames;
        if(WaitFrames>Num(item,TEXT("max"),3780)||QaJammed>Num(item,TEXT("jam"),76)){
            LogState(TEXT("TIMEOUT_HIKE_")+key);
            if(Arg(TEXT("FieldQAStop")))FPlatformMisc::RequestExit(false);
            return false;
        }
        if(State!=Page::Game||ReadNumber(P,TEXT("DoorMode"))>0||Performing)return true;
        Objective(true);
        if(Route.Line.Num()==0){
            LogState(TEXT("TIMEOUT_PATH_")+key);return false;
        }
        V dest=Route.Line[0];
        if(WaitFrames%61==1){
            UE_LOG(LogTemp,Display,TEXT("SF_WALK %s %d %s to %s (%d points) door=%d:%d"),*key,WaitFrames,*Here.ToString(),*dest.ToString(),Route.Line.Num(),Door,Hint);
        }
        if(V::Dist2D(Here,QaPos)<11.)++QaJammed;else{QaJammed=0;QaPos=Here;}
        if(DoorHere() && Hint==0 && (QaDoor!=Door||Now-QaTouch>3.)){
            Press(EKeys::E);
            QaDoor=Door;QaTouch=Now;
            LogState(TEXT("OPEN_")+key);
            return true;
        }
        if(DoorHere() && (Hint==2||Now-QaTouch<1.36))return true;
        V d=dest-Here;d.Z=0.;
        // A 27 cm look-ahead crosses a 20 cm corner before it is clear.
        // Let the same visibility check as the minimap release the bend.
        if(Route.Line.Num()>1&&d.Size()<.42*Route.Unit){
            const int here=Route.Nearest(Here-V(0.,0.,90.));
            const int next=Route.ID(Route.GridX(Route.Line[1].X),Route.GridY(Route.Line[1].Y));
            if(Route.Straight(here,next)){d=Route.Line[1]-Here;d.Z=0.;}
        }
        if(d.Size()<22. && Route.Line.Num()==1){d=Goal-Here;d.Z=0.;}
        PC->SetControlRotation(Rot(-11.,d.Rotation().Yaw,0.));
        P->AddMovementInput(d.GetSafeNormal(),float(FMath::Clamp(d.Size()/75.,.28,1.)),false);
        return true;
    }
    void RouteAudit()
    {
        const double begin=FPlatformTime::Seconds();
        V gate=Campus.Spot(TEXT("Gate")).At;
        int paths=0;
        double high=0.,sum=0.;
        WalkGuide check;
        if(!check.Load(V::ZeroVector)){LogState(TEXT("TIMEOUT_GRID"));return;}
        if(Arg(TEXT("FieldLaneCollisionQA"))){
            const auto* cap=CastChecked<ACharacter>(P)->GetCapsuleComponent();
            const float radius=cap->GetScaledCapsuleRadius(),height=cap->GetScaledCapsuleHalfHeight();
            const auto shape=FCollisionShape::MakeCapsule(radius,height-2.f);
            FCollisionQueryParams query(SCENE_QUERY_STAT(SFLaneCheck),false,P);
            TSet<const UPrimitiveComponent*> seen;
            int tested=0,blocked=0;
            for(int i=0;i<check.W*check.H;++i){
                if(!check.Marked(i))continue;
                ++tested;
                const V p=check.Center(i)+V(0.,0.,height+1.);
                FHitResult hit;
                if(!World->SweepSingleByChannel(hit,p,p+V(0.,0.,.1),FQuat::Identity,ECC_Pawn,shape,query))continue;
                ++blocked;
                if(seen.Contains(hit.GetComponent()))continue;
                seen.Add(hit.GetComponent());
                const auto* actor=hit.GetActor();
                const FString label=actor&&!actor->Tags.IsEmpty()?actor->Tags[0].ToString():GetNameSafe(actor);
                UE_LOG(LogTemp,Display,TEXT("SF_LANE_HIT %s / %s at=%s bounds=%s"),*label,
                    *GetNameSafe(hit.GetComponent()),*p.ToString(),*hit.GetComponent()->Bounds.BoxExtent.ToString());
            }
            UE_LOG(LogTemp,Display,TEXT("SF_LANE_CELLS tested=%d blocked=%d components=%d radius=%.1f"),tested,blocked,seen.Num(),radius);
        }
        const bool measure=Arg(TEXT("FieldTravelQA"));
        auto inspect=[&](V from,V dest,int source=-1,int target=-1){
            check.Empty();
            // Match the eastern approach used by Objective() for A1.
            if(target==1&&from.X>35.)dest.X=FMath::Abs(dest.X);
            double t=FPlatformTime::Seconds();
            check.Update(V::ZeroVector,from+V(0,0,90.),dest,30.,source>=0);
            high=FMath::Max(high,FPlatformTime::Seconds()-t);
            if(check.Line.IsEmpty()){LogState(TEXT("TIMEOUT_ROUTE"));return;}
            ++paths;
            int last=check.Nearest(from);
            for(V node:check.Line){
                int next=check.Nearest(node,1);
                if(!check.Straight(last,next))LogState(TEXT("TIMEOUT_SEGMENT"));
                last=next;
            }
            sum+=check.Length;
            if(measure&&source>=0){
                V start=from;
                double lane=0.;
                for(const V& end:check.Line){
                    const double length=V::Dist(start,end);
                    const int samples=1+int(length/40.);
                    for(int i=0;i<samples;++i){
                        const V sample=start+(end-start)*((i+.5)/samples);
                        if(sample.Z<55.&&OnLane(sample))lane+=length/samples;
                    }
                    start=end;
                }
                UE_LOG(LogTemp,Display,TEXT("SF_TRIP %02d.%02d meters=%.3f lane=%.3f"),
                       source,target,check.Length*.01,lane*.01);
            }
        };
        const auto& stations=List(Campus.Graph,TEXT("stations"));
        for(auto& pair:stations){
            auto job=pair->AsObject();
            V a=Pos(job,TEXT("talk")),b=a,c=Pos(job,TEXT("report"));
            const JO zone=Child(job,TEXT("arrival"));
            const V entry=Pos(zone),approach=Pos(Child(zone,TEXT("approach")));
            const int id=Num(job,TEXT("number"));
            inspect(gate,entry,0,id);inspect(approach,entry);inspect(entry,a);
            inspect(gate,a);
            for(auto& item:List(job,TEXT("objects"))){
                V at=Pos(item->AsObject(),TEXT("stand"));
                if(V::Dist2D(b,at)>72.)inspect(b,at);
                b=at;
            }
            if(V::Dist2D(b,c)>72.)inspect(b,c);
            if(Arg(TEXT("FieldAllPairs")))for(auto& next:stations){
                if(next!=pair)inspect(c,Pos(Child(next->AsObject(),TEXT("arrival"))),
                                     id,Num(next->AsObject(),TEXT("number")));
            }
        }
        UE_LOG(LogTemp,Display,TEXT("SF_ROUTE_CHECK routes=%d length=%.2fm peak=%.2fms total=%.2fs"),paths,sum*.01,high*1000.,FPlatformTime::Seconds()-begin);
    }
    // The capsule cannot describe a swinging glove. Only a private
    // movement test requests the skinned operator transforms, which are
    // paired with the original vertex weights by test_field_operator.py.
    FString SkinCheck;
    TArray<FTransform> QaBind;
    void SampleOperator()
    {
        auto* c=Cast<ACharacter>(P);
        auto* body=c?c->GetMesh():nullptr;
        auto* asset=body?body->GetSkeletalMeshAsset():nullptr;
        if(!asset)return;
        if(QaBind.IsEmpty()){
            const FReferenceSkeleton& ref=asset->GetRefSkeleton();
            QaBind=ref.GetRefBonePose();
            for(int i=0;i<QaBind.Num();++i){
                const int parent=ref.GetParentIndex(i);
                if(parent>=0)QaBind[i]=QaBind[i]*QaBind[parent];
                const V a=QaBind[i].GetLocation();
                UE_LOG(LogTemp,Display,TEXT("SF_SKIN_BIND %d %s %.4f %.4f %.4f"),
                        i,*ref.GetBoneName(i).ToString(),a.X,a.Y,a.Z);
            }
        }
        const FString tag=SkinCheck;
        UE_LOG(LogTemp,Display,TEXT("SF_SKIN_FRAME %d %s %.5f %.4f %.4f %.4f %.3f %.3f %.4f %.4f"),
               Frame,*tag,Now,Here.X,Here.Y,Here.Z,Yaw,c->GetVelocity().Size2D(),ReadNumber(P,TEXT("MoveAlpha")),ReadNumber(P,TEXT("JumpDriveAlpha")));
        FString row;
        int base=0;
        for(int i=0;i<QaBind.Num();++i){
            const auto t=body->GetBoneTransform(i);
            const V pos=t.GetLocation()-Area.Origin;
            const FQuat rot=t.GetRotation()*QaBind[i].GetRotation().Inverse();
            const V scale=t.GetScale3D();
            row+=FString::Printf(TEXT(" %.4f %.4f %.4f %.6f %.6f %.6f %.6f %.4f %.4f %.4f"),
                    pos.X,pos.Y,pos.Z,rot.X,rot.Y,rot.Z,rot.W,scale.X,scale.Y,scale.Z);
            if(i-base==11||i+1==QaBind.Num()){
                UE_LOG(LogTemp,Display,TEXT("SF_SKIN_DATA %d %d%s"),Frame,base,*row);
                base=i+1;
                row.Reset();
            }
        }
    }
    // Isolated catalog/reel capture only. There is no player hotkey,
    // observer page, directory, or alternate interaction path.
    int Watched=-1,WatchedView=-1,ManualView=-1;
    double ChangedAngle=-9.;
    const ProcessCell* Watching()const
    {
        return FactoryWork.Cells.IsValidIndex(Watched)?&FactoryWork.Cells[Watched]:nullptr;
    }
    V Aisle(int id)const{return Pos(FactoryWork.Cells[id].Script,TEXT("visitor"));}
    void StartCellCapture(const FString& id,int camera)
    {
        if(!Arg(TEXT("FieldLineQA"))||Script.IsEmpty()||Test.Phase!=Stage::Off)return;
        Watched=FactoryWork.Cells.IndexOfByPredicate([&](const ProcessCell& c){return c.Code==id;});
        if(Watched<0){LogState(TEXT("TIMEOUT_TOUR_")+id);return;}
        Show(Page::Game);Quiet=true;ToastEnd=0.;
        P->SetActorHiddenInGame(true);ManualView=camera-1;WatchedView=-1;
    }
    void CellCaptureFrame()
    {
        const auto* c=Watching();
        if(!c){LogState(TEXT("TIMEOUT_REEL"));Watched=-1;return;}
        const auto& angles=List(c->Script,TEXT("views"));
        if(angles.IsEmpty()){LogState(TEXT("TIMEOUT_REEL"));Watched=-1;return;}
        int desired=ManualView;
        const double time=(FactoryWork.Clock+FMath::Min(Delta,.12))+c->Offset;
        const double frame=c->Mounted?c->SourceFrame():c->Holding?c->Frame:FactoryWork.Scrub>=0.?FactoryWork.Scrub*30.:FMath::Fmod(time,c->Period)*30.;
        if(!angles.IsValidIndex(desired)){
            desired=c->Mounted?c->Director(frame):0;
            if(!c->Mounted)for(int i=1;i<angles.Num();++i)if(frame>=N(angles[i]->AsArray(),2))desired=i;
            // Give a new shot time to identify the work station.
            if(WatchedView<0 && !c->Mounted && !c->Holding && FactoryWork.Scrub<0.)desired=0;
            if(WatchedView>=0 && Now-ChangedAngle<1.53 && FactoryWork.Scrub<0.)desired=WatchedView;
        }
        if(!angles.IsValidIndex(desired)){LogState(TEXT("TIMEOUT_REEL"));Watched=-1;return;}
        auto name=angles[desired]->AsArray()[0]->AsString();
        JO shot=Child(Child(c->Mounted?c->Script:Area.Graph,TEXT("cameras")),*name);
        if(!shot){
            UE_LOG(LogTemp,Warning,TEXT("SF_CATALOG_MISSING %s"),*name);
            LogState(TEXT("TIMEOUT_REEL"));Watched=-1;return;
        }
        const int tracking=Num(shot,TEXT("track"),-1);
        const bool pan=c->Live && tracking>=0 && c->Samples.Legal(tracking,10);
        const bool same=desired==WatchedView && Cam.IsValid() && PC->GetViewTarget()==Cam.Get();
        const FString bone=c->Mounted?Str(shot,TEXT("bone")):FString();
        if(same&&!pan&&bone.IsEmpty())return;
        V eye=Pos(shot,TEXT("fromPt"));
        V focus=Pos(shot,TEXT("to"));
        if(!bone.IsEmpty()){
            if(!c->Machine.IsValid()){LogState(TEXT("TIMEOUT_REEL"));Watched=-1;return;}
            const V relative=c->Machine->GetSocketLocation(FName(*bone))-Area.Origin;
            eye+=relative;focus+=relative;
            if(same){
                CameraCenter=focus;
                Cam->SetActorLocationAndRotation(eye+Area.Origin,(focus-eye).Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
                return;
            }
        }
        if(pan){
            // Follow the sampled object rather than guessing from the glove.
            // Only pan, without cutting again or resetting temporal history.
            const V anchor=c->Samples.Sample(tracking,frame,10,true).GetTranslation();
            focus=FMath::Lerp(focus,anchor,FMath::Clamp(Real(shot,TEXT("weight"),.8),0.,1.));
            if(same){
                CameraCenter=focus;
                Cam->SetActorRotation((focus-eye).Rotation(),ETeleportType::TeleportPhysics);
                return;
            }
        }
        WatchedView=desired;ChangedAngle=Now;
        Camera(eye,focus,Real(shot,TEXT("fov"),58.));
        UE_LOG(LogTemp,Display,TEXT("SF_CATALOG cell=%s cam=%s auto=%d stage=%.1f pos=%s mask=%d"),
            *c->Code,*name,ManualView<0,frame,*Here.ToString(),Test.Current.Mask);
    }
    void PlaceForQA()
    {
        if(!Live)return;
        Show(Page::Game);
        switch(Test.Phase){
        case Stage::Off:Goto(TEXT("Gate"));break;
        case Stage::Results:Show(Page::Finish);break;
        case Stage::Entrance:Approach(true);break;
        case Stage::Task:{
            const JO job=Job();
            if(!job)return;
            if(Test.Active()==24 && !Test.Practice && Here.Z<640.){
                Goto(TEXT("Ladder"));
                return;
            }
            if(!Stopped()){
                if(Close)return;
                ApproachWorker(job);
                return;
            }
            if(Test.Done()){
                const V stand=Pos(job,TEXT("report"));
                Go(Point(stand,(Pos(job,TEXT("lead"))-stand).Rotation().Yaw,TEXT("작업반장")));
                return;
            }
            if(VisitObject())return;
            const FString target=Str(job,TEXT("start"));
            if(!Campus.Spots.Contains(target))return;
            Goto(target);break;
        }
        }
    }
    void RunQA()
    {
        ExerciseTestPointer.Reset();
        if(!Script.IsValidIndex(Seq))return;
        if(!SkinCheck.IsEmpty())SampleOperator();
        if(Delay>0){--Delay;return;}
        auto item=Script[Seq]->AsObject();
        const FString op=Str(item,TEXT("do"));
        const FString key=Str(item,TEXT("key"));
        const int n=Num(item,TEXT("n"));
        // Record exactly n successive rendered frames in a private replay.
        // Both the skeleton clock and the real game camera keep running.
        if(op==TEXT("record")&&n>0&&n<=4096&&Arg(TEXT("FieldLineQA"))){
            // Optional tracking shot for inspecting contact from the side.
            if(item->HasField(TEXT("fromPt")) && item->HasField(TEXT("to"))){
                Camera(Here+Pos(item,TEXT("fromPt")),Here+Pos(item,TEXT("to")),Real(item,TEXT("fov"),55.));
            }
            const FString dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("FieldReview/Tests")/RunName);
            if(!WaitFrames)IFileManager::Get().MakeDirectory(*dir,true);
            const FString take=FPaths::GetBaseFilename(key);
            const FString target=dir/FString::Printf(TEXT("%s_%04d.png"),*take,WaitFrames);
            FScreenshotRequest::RequestScreenshot(target,false,false);
            if(const auto* c=Watching();c&&(WaitFrames%12==0||WaitFrames+1==n)){
                UE_LOG(LogTemp,Display,TEXT("SF_TAKE %s %s f=%d view=%d t=%.4f phase=%s"),
                    *take,*c->Code,WaitFrames,WatchedView+1,c->Frame/30.,*c->Task());
            }
            if(Film.On&&(WaitFrames%12==0||WaitFrames+1==n)){
                UE_LOG(LogTemp,Display,TEXT("SF_TAKE_SCENE %s S%02d f=%d t=%.5f step=%.5f shown=%d"),
                    *take,Test.Active(),WaitFrames,Film.Clock,Delta,int(Film.Shown));
            }
            if(Move.Aligned&&(WaitFrames==0||WaitFrames+1==n)){
                UE_LOG(LogTemp,Display,TEXT("SF_TAKE_ACTION %s f=%d t=%.5f"),*take,WaitFrames,Now-MotionStart);
            }
            if(++WaitFrames<n)return;
        }
        if(op==TEXT("seek")&&Film.On){
            Film.Paused=true;Film.Shown=true;Film.Clock=Real(item,TEXT("t"));
            Film.StopAudio();Film.Render(Area,PC);
            LogState(TEXT("SCRUB_")+key);
        }
        if(op==TEXT("at")&&Film.On && Film.Clock<Real(item,TEXT("t")) && ++WaitFrames<1024)return;
        if(op==TEXT("hike")&&Hike(item,key))return;
        if(op==TEXT("routes"))RouteAudit();
        if(op==TEXT("exercise")&&Arg(TEXT("FieldLineQA"))){
            // Drive the same key, drag and release handlers as the player.
            // Never change a quest mask, an inventory or the step counter.
            if(++WaitFrames>Num(item,TEXT("max"),324))LogState(TEXT("TIMEOUT_EXERCISE_")+key);
            else if(State==Page::Manual){
                auto& g=Manual;
                if(WaitFrames==1&&Yes(item,TEXT("probeSpace"))){
                    if(g.Step!=0||g.Progress!=0.||g.Key.IsValid()||g.ReadyAt>0.)LogState(TEXT("TIMEOUT_SPACE_ADVANCED_")+key);
                    else UE_LOG(LogTemp,Display,TEXT("SF_QA ignored Space %s"),*key);
                }
                if(g.ReadyAt>0.)return;
                if(g.Token!=n){LogState(TEXT("TIMEOUT_EXERCISE_TOKEN"));}
                else if(g.HoldStep()){
                    // Offscreen runs have no OS cursor. Keep sampling the pressed point.
                    ExerciseTestPointer=g.PointAt(0);
                    if(!g.Down)ExerciseClick({g.Origin+g.PointAt(0),true,false});
                    return;
                }else if(Yes(item,TEXT("mouse"))||!g.Required().IsValid()){
                    const V2 origin=g.Origin;
                    if(g.Accumulates()){
                        const int before=g.Step;
                        const bool first=g.Progress<.001;
                        auto click=[&](V2 p,bool down){ExerciseClick({origin+p,down,false});};
                        if(g.Wiping()){
                            // Two separate, fast swipes in reverse order. A
                            // second pass on dry floor must not grant credit.
                            const double y=first?217.:127.;
                            click({562.,y},true);click({74.,y},false);
                            if(first){
                                const double saved=g.Progress;
                                click({74.,y},true);click({562.,y},false);
                                if(saved!=g.Progress)UE_LOG(LogTemp,Error,TEXT("SF_QA repeated wipe"));
                            }
                        }else{
                            // Regrip from the other side after one lap. Vary
                            // radius, cross the angle seam and leave the dial.
                            const V2 pivot=g.PointAt(0);
                            auto point=[&](int i){
                                const double angle=(first?.4:3.6)+2.*PI*i/16.;
                                return pivot+V2(FMath::Cos(angle),FMath::Sin(angle))*(i%2?124.:39.);
                            };
                            click(point(0),true);
                            ExerciseSample(point(-1));ExerciseSample(point(0));
                            ExerciseSample(pivot);ExerciseSample(point(0));
                            for(int i=1;i<=16&&g.Down;++i)ExerciseSample(point(i));
                            click(point(16),false);
                        }
                        if(first){
                            if(g.Step!=before||g.Progress<.25||g.Progress>.75||g.Down)
                                UE_LOG(LogTemp,Error,TEXT("SF_QA invalid partial gesture %s"),*key);
                            UE_LOG(LogTemp,Display,TEXT("SF_QA partial %s step=%d progress=%.4f"),*key,before,g.Progress);
                            if(Yes(item,TEXT("snapProgress"))){
                                const FString dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("FieldReview/Tests")/RunName);
                                const FString file=FPaths::GetBaseFilename(key)+TEXT("-partial-")+Ito(before)+TEXT(".png");
                                FScreenshotRequest::RequestScreenshot(dir/file,false,false);
                            }
                        }else if(g.Step!=before+1)UE_LOG(LogTemp,Error,TEXT("SF_QA incomplete gesture %s"),*key);
                        return;
                    }
                    ExerciseClick({origin+g.PointAt(0),true,false});
                    const int count=g.Points();
                    for(int i=1;i<count&&g.Down;++i)ExerciseSample(g.PointAt(i));
                    ExerciseClick({origin+g.PointAt(count-1),false,false});
                    return;
                }else{
                    if(!g.Key.IsValid())ExerciseKey(g.Required(),IE_Pressed);
                    return;
                }
            }else if(!Performing)return;
        }
        if(op==TEXT("clearance")){
            auto* cap=CastChecked<ACharacter>(P)->GetCapsuleComponent();
            const float r=cap->GetScaledCapsuleRadius(),h=cap->GetScaledCapsuleHalfHeight();
            int seen=0,errors=0;
            for(const auto& j:Area.Jobs){
                for(const auto& v:List(j.Value,TEXT("objects"))){
                    JO x=v->AsObject(); V p=Area.Origin+Pos(x,TEXT("stand"))+V(0.,0.,h+1.);
                    if(V::Dist2D(Here+Area.Origin,p)>3400.)continue;
                    FHitResult hit;
                    FCollisionQueryParams query(SCENE_QUERY_STAT(SFCheck),false,P);
                    ++seen;
                    const bool issue=World->SweepSingleByChannel(hit,p,p+V(0.,0.,.1),FQuat::Identity,ECC_Pawn,FCollisionShape::MakeCapsule(r-.8f,h-3.f),query);
                    if(issue){
                        UE_LOG(LogTemp,Display,TEXT("SF_CRAMPED S%02d token=%d %s / %s r=%.1f p=%.1f n=%s"),
                            j.Key,IndexOf(x),*GetNameSafe(hit.GetActor()),*GetNameSafe(hit.GetComponent()),r,hit.PenetrationDepth,*hit.Normal.ToString());
                        ++errors;
                    }
                }
            }
            UE_LOG(LogTemp,Display,TEXT("SF_SPACE active=%d checked=%d radius=%.1f height=%.1f cramped=%d"),Test.Active(),seen,r,h,errors);
        }
        if(op==TEXT("obstacle")){
            V diff=Pos(item)-Here;diff.Z=0.;
            if(++WaitFrames<Num(item,TEXT("max"),34)){
                PC->SetControlRotation(Rot(Real(item,TEXT("pitch"),-13.),diff.Rotation().Yaw,0.));
                P->AddMovementInput(diff.GetSafeNormal(),.881f,false);return;
            }
            const V span=Pos(item,TEXT("half")),delta=(Here-Pos(item,TEXT("center"))).GetAbs();
            const double gap=(delta-span).ComponentMax(V::ZeroVector).Size2D();
            const double radius=CastChecked<ACharacter>(P)->GetCapsuleComponent()->GetScaledCapsuleRadius();
            UE_LOG(LogTemp,Display,TEXT("SF_OBSTACLE %s gap=%.2f r=%.2f at=%s"),*key,gap,radius,*Here.ToString());
            if(gap<radius-.91||gap>radius+Real(item,TEXT("margin"),3.))UE_LOG(LogTemp,Error,TEXT("SF_OBSTACLE_FAULT %s"),*key);
        }
        if(op==TEXT("walk")){
            V target=Pos(item);
            if(Campus.Spots.Contains(key))target=Campus.Spot(key).At-Area.Origin;
            V diff=target-Here; diff.Z=0.;
            const double d=diff.Size();
            if(d>Real(item,TEXT("tolerance"),23.)){
                if(++WaitFrames<Num(item,TEXT("max"),260)){
                    PC->SetControlRotation(Rot(Real(item,TEXT("pitch"),-11.),diff.Rotation().Yaw,0));
                    const float scale=float(FMath::Clamp(d/59.,.28,1.));
                    P->AddMovementInput(diff.GetSafeNormal(),scale,false);
                    return;
                }
                LogState(TEXT("WALK_BLOCKED_")+key);
            }else LogState(TEXT("ARRIVAL_")+key);
        }
        if(op==TEXT("grip")&&(!Move.Aligned||Now-MotionStart<Real(item,TEXT("t"),1.3))&&
            ++WaitFrames<Num(item,TEXT("max"),92)){
            if(WaitFrames>3&&!Performing&&!ShowingCorrectReason()){LogState(TEXT("TIMEOUT_MOTION_")+key);}
            else return;
        }
        if(op==TEXT("await")){
            if((Num(item,TEXT("page"),int(State))!=int(State)||Num(item,TEXT("stage"),int(Test.Phase))!=int(Test.Phase)||
                Num(item,TEXT("mask"),Test.Current.Mask)!=Test.Current.Mask||Performing!=0) && ++WaitFrames<Num(item,TEXT("max"),153))return;
            if(WaitFrames>=Num(item,TEXT("max"),153))LogState(TEXT("TIMEOUT_")+key);
        }
        WaitFrames=0;
        ++Seq;
        Delay=Num(item,TEXT("delay"),2);
        if(op==TEXT("go"))Goto(key);
        if(op==TEXT("drill"))Start(n);
        if(op==TEXT("resume")&&Arg(TEXT("FieldLineQA")))Start(0,true);
        if(op==TEXT("free"))GoFree(n!=0);
        if(op==TEXT("enter"))Go(Point(Arrival()));
        if(op==TEXT("oldgate"))Go(Point(Child(Child(Area.Graph,TEXT("entries")),*Code())));
        if(op==TEXT("site"))Go(Point(Pos(Job(),*key),Real(Job(),TEXT("yaw")),key));
        if(op==TEXT("align")){
            V target=Pos(Job(),*key);
            V toe=Pos(Job(),key==TEXT("lead")?TEXT("report"):TEXT("talk"));
            if(key==TEXT("worker"))ApproachWorker(Job());
            else Go(Point(toe,(target-toe).Rotation().Yaw,key));
        }
        if(op==TEXT("focus")||op==TEXT("hand")){
            const JO x=Object(n);
            if(!x)LogState(TEXT("TIMEOUT_PROP_")+Ito(n));
            else{
                if(op==TEXT("hand")){
                    const V stand=Pos(x,TEXT("stand"));
                    Go(Point(stand,Real(x,TEXT("yaw")),Str(x,TEXT("label"))));
                    LookAtObject(n);
                }
                PinGoal=n;Objective(true);
            }
        }
        if(op==TEXT("target"))LookAtObject(n);
        if(op==TEXT("tap")){
            const bool valid=State==Page::Game&&InField()&&Close&&Aim==n&&CanReach(Object(n));
            UE_LOG(LogTemp,Display,TEXT("SF_OBJECT_KEY n=%d aim=%d near=%d"),n,Aim,valid);
            if(!valid)LogState(TEXT("TIMEOUT_TARGET_")+Ito(n));
            else{
                Press(EKeys::E);
                if(!WaitingForSecondPress()||Performing||State!=Page::Game)
                    LogState(TEXT("TIMEOUT_FIRST_E_")+Ito(n));
                else Press(EKeys::E);
            }
        }
        if(op==TEXT("thing"))RequestObject(n);
        if(op==TEXT("pocket"))SetTool(n);
        if(op==TEXT("checkhand")){
            const JO x=Object(n);
            if(!x||!(Pick(x)?(Test.Current.Taken&Tile(n)):DoneAt(n)))LogState(TEXT("TIMEOUT_ITEM_")+Ito(n));
            else LogState(TEXT("OK_ITEM_")+Ito(n));
        }
        if(op==TEXT("jump"))Go(Point(item));
        if(op==TEXT("lookDelta")&&Arg(TEXT("FieldLookQA"))){
            const float dt=float(Real(item,TEXT("dt"),1./30.));
            PC->GetWorld()->GetGameViewport()->InputAxis(FInputKeyEventArgs(PC->GetWorld()->GetGameViewport()->Viewport,
                IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(),EKeys::MouseX,float(Real(item,TEXT("x"))),dt,n,0));
            PC->GetWorld()->GetGameViewport()->InputAxis(FInputKeyEventArgs(PC->GetWorld()->GetGameViewport()->Viewport,
                IPlatformInputDeviceMapper::Get().GetDefaultInputDevice(),EKeys::MouseY,float(Real(item,TEXT("y"))),dt,n,0));
        }
        if(op==TEXT("lookState")&&Arg(TEXT("FieldLookQA"))){
            const auto look=PC->GetControlRotation().GetNormalized();
            UE_LOG(LogTemp,Display,TEXT("SF_LOOK_STATE %s yaw=%.3f pitch=%.3f fp=%d cursor=%d page=%d"),
                *key,look.Yaw,look.Pitch,int(Flag(P,TEXT("FirstPerson"))),int(PC->bShowMouseCursor),int(State));
            int32 width=0,height=0;
            PC->GetViewportSize(width,height);
            V2 screen;
            if(width>0&&PC->ProjectWorldLocationToScreen(P->GetActorLocation(),screen))
                UE_LOG(LogTemp,Display,TEXT("SF_CAMERA_AXIS %s viewport=%dx%d dx=%.3f"),*key,width,height,screen.X-width*.5);
        }
        if(op==TEXT("look"))PC->SetControlRotation(Rot(Real(item,TEXT("pitch")),Real(item,TEXT("yaw")),0));
        if(op==TEXT("cam")){
            JO shot=key.IsEmpty()?item:Child(Child(Area.Graph,TEXT("cameras")),*key);
            if(shot)Camera(Pos(shot,TEXT("fromPt")),Pos(shot,TEXT("to")),Real(shot,TEXT("fov"),70.));
            else LogState(TEXT("MISSING_CAMERA"));
        }
        if(op==TEXT("player"))PC->SetViewTarget(P);
        if(op==TEXT("quiet"))Quiet=n!=0;
        if(op==TEXT("fixtureStep"))PlaceForQA();
        if(op==TEXT("baseline")&&Arg(TEXT("FieldLineQA")))BaselineTake=n!=0;
        if(op==TEXT("clickui")&&Arg(TEXT("FieldLineQA"))){
            const V2 pt(Real(item,TEXT("x")),Real(item,TEXT("y")));
            if(!Targets.ContainsByPredicate([&](const PanelTarget& q){return q.Owner==State&&q.Contains(pt);}))LogState(TEXT("TIMEOUT_MENU_")+key);
            else Click({pt,true,false});
        }
        if(op==TEXT("clockcheck")&&Arg(TEXT("FieldLineQA"))){
            if(State!=Page::Film||!Film.On||Film.Paused||Film.Clock<Real(item,TEXT("t")))LogState(TEXT("TIMEOUT_MOVIE_")+key);
            else UE_LOG(LogTemp,Display,TEXT("SF_ACTIVE_MOVIE %s %.3f"),*key,Film.Clock);
        }
        if(op==TEXT("press"))Press(FKey(FName(*key)));
        if(op==TEXT("down")||op==TEXT("up")||op==TEXT("repeat")){
            const auto e=op==TEXT("down")?IE_Pressed:op==TEXT("repeat")?IE_Repeat:IE_Released;
            const FKey k{FName(*key)};
            if((Yes(item,TEXT("poll"))||!Intercept(k,e)) && (k==EKeys::W||k==EKeys::Up||k==EKeys::D||k==EKeys::S||k==EKeys::C||k==EKeys::V||k==EKeys::SpaceBar)){
                PC->ConsoleCommand(FString(e==IE_Released?TEXT("Input.-key "):TEXT("Input.+key "))+key,true);
            }
        }
        if(op==TEXT("pose")){
            UE_LOG(LogTemp,Display,TEXT("SF_CHECK CAMERA %s first=%d crouch=%d blend=%.3f run=%.3f cam=%s pawn=%s"),
                *key,Flag(P,TEXT("FirstPerson")),CastChecked<ACharacter>(P)->bIsCrouched,
                ReadNumber(P,TEXT("ViewBlend")),ReadNumber(P,TEXT("RunAlpha")),
                *(PC->PlayerCameraManager->GetCameraLocation()-Area.Origin).ToString(),*Here.ToString());
        }
        if(op==TEXT("cellshot"))StartCellCapture(key,n);
        if(op==TEXT("speed")){
            auto* ch=CastChecked<ACharacter>(P);
            UE_LOG(LogTemp,Display,TEXT("SF_CHECK SPEED %s actual=%.1f cap=%.1f sprint=%d w=%d up=%d phase=%.3f xy=%.0f,%.0f"),
                *key,P->GetVelocity().Size2D(),ch->GetCharacterMovement()->MaxWalkSpeed,Running,Flag(P,TEXT("HeldW")),Flag(P,TEXT("HeldUp")),
                ReadNumber(P,TEXT("StepPhase")),Here.X,Here.Y);
        }
        if(op==TEXT("answer")){
            int correct=Num(Reason(),TEXT("index"),-1);
            for(int j=0;j<Answers.Num();++j)if((Answers[j]==correct)==(n==0)){
                Press(j==0?EKeys::One:j==1?EKeys::Two:EKeys::Three);
                break;
            }
        }
        if(op==TEXT("podtype")&&PodField){
            // Route actual Slate character and keyboard events through the
            // focused editable widget in this private viewport only.
            auto& ui=FSlateApplication::Get();
            const FModifierKeysState keys;
            for(int c=0;c<key.Len();++c)
                ui.ProcessKeyCharEvent(FCharacterEvent(key[c],keys,0,false));
            if(Yes(item,TEXT("commit"))||Yes(item,TEXT("escape"))){
                const FKey k=Yes(item,TEXT("escape"))?EKeys::Escape:EKeys::Enter;
                ui.ProcessKeyDownEvent(FKeyEvent(k,keys,0,false,0,0));
                ui.ProcessKeyUpEvent(FKeyEvent(k,keys,0,false,0,0));
            }
            UE_LOG(LogTemp,Display,TEXT("SF_POD_TEXT ui=%d sent=%d input=%d"),int(State),
                   Test.Current.Hints.Num(),PodField?PodField->GetText().ToString().Len():-1);
        }
        if(op==TEXT("podask")){
            if(State!=Page::Pod||!PodField){UE_LOG(LogTemp,Error,TEXT("SF_POD_FAULT missing input"));}
            else {
                if(key.IsEmpty())PodChoice(n);
                else PodField->SetText(FText::FromString(key));
                if(!Yes(item,TEXT("hold")))CommitPod(PodField->GetText(),ETextCommit::OnEnter);
                const int count=Test.Current.Hints.Num();
                if(count!=Num(item,TEXT("receipts"),count)||Test.Current.Points()!=Num(item,TEXT("points"),Test.Current.Points())){
                    UE_LOG(LogTemp,Error,TEXT("SF_POD_FAULT got=%d points=%d"),count,Test.Current.Points());
                }
                Round copy;copy.Decode(Test.Current.Encode());
                if(count!=copy.Hints.Num()||copy.Points()!=Test.Current.Points())UE_LOG(LogTemp,Error,TEXT("SF_POD_FAULT persistence"));
                UE_LOG(LogTemp,Display,TEXT("SF_POD_CHECK messages=%d points=%d"),count,copy.Points());
            }
        }
        if(op==TEXT("podtrack")){
            const int index=Num(Area.Graph,TEXT("pod"),-1);
            if(!Area.Model.IsValidIndex(index)||!Area.Model[index].Mesh){UE_LOG(LogTemp,Error,TEXT("SF_POD_FAULT no model"));}
            else{
                const auto* mesh=Area.Model[index].Mesh;
                const V coord=mesh->GetComponentLocation()-P->GetActorLocation();
                UE_LOG(LogTemp,Display,TEXT("SF_POD at=%s distance=%.1f roll=%.1f visible=%d"),*coord.ToString(),coord.Size2D(),mesh->GetComponentRotation().Roll,mesh->IsVisible());
                UE_LOG(LogTemp,Display,TEXT("SF_POD_SIGHT %s case=%02d distance=%.1f margin=%.1f size=%.3f visible=%d"),
                    *key,Test.Active(),coord.Size2D(),Swim.Clearance,Swim.Scale,mesh->IsVisible());
                if(mesh->IsVisible()&&(coord.Size2D()<52.||coord.Size2D()>173.))UE_LOG(LogTemp,Error,TEXT("SF_POD_FAULT orbit"));
            }
        }
        if(op==TEXT("snap")){
            FString file=FPaths::GetBaseFilename(key);
            const FString dir=FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir()/TEXT("FieldReview/Tests")/RunName);
            IFileManager::Get().MakeDirectory(*dir,true);
            FScreenshotRequest::RequestScreenshot(dir/(file+TEXT(".png")),State==Page::Pod,false);
            LogState(file);
        }
        if(op==TEXT("skin")&&Arg(TEXT("FieldLineQA")))SkinCheck=key;
        if(op==TEXT("avatar")){
            TArray<USkeletalMeshComponent*> parts;
            P->GetComponents<USkeletalMeshComponent>(parts);
            for(auto* rig:parts){
                UE_LOG(LogTemp,Display,TEXT("SF_PLAYER %s %s skin=%s ref=%d visible=%d world=%s"),
                    *P->GetName(),*rig->GetName(),*GetNameSafe(rig->GetSkeletalMeshAsset()),
                    rig->GetNumBones(),rig->IsVisible(),*(rig->GetComponentLocation()-Area.Origin).ToString());
            }
        }
        if(op==TEXT("live")){
            UE_LOG(LogTemp,Display,TEXT("SF_SHIFT %s id=%d live=%d time=%.3f hold=%d partner=%d chat=%d heard=%d near=%d head=%s"),
                *key,Test.Active(),Before.Action.On,Before.Tick,Before.Stopped,Partner,Speaking,Test.Current.Heard,Close,*Before.At(0,true).ToString());
        }
        if(op==TEXT("work"))FactoryWork.Scrub=Real(item,TEXT("t"),-1.);
        if(op==TEXT("startcell")&&Arg(TEXT("FieldLineQA"))){
            const auto* c=Watching();
            if(c&&!c->Mounted){
                FactoryWork.Scrub=-1.;
                FactoryWork.Clock=c->Period-c->Offset+Real(item,TEXT("t"))-FMath::Min(.12,Delta);
                ChangedAngle=Now-3.;
            }
        }
        if(op==TEXT("lineclip")&&Arg(TEXT("FieldLineQA"))&&!Area.Yard){
            // Offline timing checks on a private test process only.
            const double stamp=Real(item,TEXT("t"),-1.);
            const bool pause=stamp>=0.&&!Yes(item,TEXT("play"));
            FactoryWork.Scrub=pause?0.:-1.;
            if(!pause)ChangedAngle=Now-3.;
            int seen=0;
            for(TActorIterator<AActor> it(World.Get());it;++it){
                auto* rig=it->FindComponentByClass<USkeletalMeshComponent>();
                if(!rig||!rig->GetSkeletalMeshAsset()||rig->GetAnimationMode()!=EAnimationMode::AnimationSingleNode)continue;
                const FString tag=rig->GetSkeletalMeshAsset()->GetName();
                if(!tag.StartsWith(TEXT("SK_Shift"))&&!tag.StartsWith(TEXT("SK_Dock")))continue;
                rig->SetPlayRate(pause?0.f:1.f);
                if(stamp>=0.)rig->SetPosition(float(stamp),false);
                ++seen;
            }
            UE_LOG(LogTemp,Display,TEXT("SF_PRESS_SAMPLE t=%.2f n=%d"),stamp,seen);
        }
        if(op==TEXT("watchlog")){
            if(auto* c=Watching()){
                if(item->HasField(TEXT("cell"))&&Str(item,TEXT("cell"))!=c->Code)LogState(TEXT("TIMEOUT_WRONG_CELL_")+key);
                UE_LOG(LogTemp,Display,TEXT("SF_LOOK %s %s view=%d auto=%d t=%.3f phase=%s speed=%.1f here=%s focus=%s"),
                    *key,*c->Code,WatchedView+1,ManualView<0,c->Frame/30.,*c->Task(),P->GetVelocity().Size(),*Here.ToString(),*CameraCenter.ToString());
            }else LogState(TEXT("TIMEOUT_TOUR_")+key);
        }
        if(op==TEXT("worklog")){
            for(auto& c:FactoryWork.Cells)if(c.Live&&c.Requested){
                UE_LOG(LogTemp,Display,TEXT("SF_WORK %s %s n=%d frame=%.1f hold=%.2f done=%d step=%d %s"),
                    *key,*c.Code,c.People.Num(),c.Frame,c.Retreat,c.Done,c.Stage,*c.Task());
            }
        }
        if(op==TEXT("listen"))Mixer.Inspect(key);
        if(op==TEXT("discharge")){
            int streams=0,live=0,turned=0,falling=0;
            double speed=0.,error=0.,height=0.,drift=0.;
            for(const auto& s:Area.Model)if(s.Motion==11 && s.Motor==Test.Active()&&s.Mesh){
                ++streams;
                speed=FMath::Max(speed,s.Velocity);
                if(!s.Mesh->IsVisible()||s.Mesh->bHiddenInGame)continue;
                ++live;
                const auto delta=s.Mesh->GetRelativeLocation()-s.At;
                const double dt=FMath::Sqrt(FMath::Max(-delta.Z,0.)/490.5);
                const V residual=delta-V(dt*s.Vector.X,dt*s.Vector.Y,-490.5*dt*dt);
                error=FMath::Max(error,residual.Size());
                height=FMath::Max(height,-delta.Z);
                drift=FMath::Max(drift,FMath::Abs(delta.Y));
                turned+=FMath::Abs(s.Mesh->GetRelativeRotation().Roll)>2.?1:0;
                falling+=delta.Z<-.01?1:0;
            }
            UE_LOG(LogTemp,Display,TEXT("SF_DISCHARGE %s streams=%d live=%d falling=%d spin=%d v=%.3f error=%.4f dz=%.3f dy=%.3f"),
                *key,streams,live,falling,turned,speed,error,height,drift);
        }
        if(op==TEXT("discharge")){
            int rafts=0,wet=0,chute=0,drop=0,hidden=0,waves=0;
            for(const auto& s:Area.Model)if(s.Motion==13 && s.Motor==Test.Active()&&s.Mesh)
                waves+=s.Mesh->GetRelativeLocation().Z-s.At.Z>-1.41?1:0;
            double along=0.,side=0.,bottom=0.,maxY=0.,high=0.;
            for(const auto& s:Area.Model)if(s.Motion==12 && s.Motor==Test.Active()&&s.Mesh){
                ++rafts;
                if(!s.Mesh->IsVisible()||s.Mesh->bHiddenInGame){++hidden;continue;}
                const auto delta=s.Mesh->GetRelativeLocation()-s.At;
                along+=delta.Y;
                maxY=FMath::Max(maxY,delta.Y);
                side=FMath::Max(side,FMath::Abs(delta.X));
                high=FMath::Max(high,delta.Z);
                bottom=FMath::Max(bottom,-delta.Z);
                if(delta.Y<=s.Vector.Y-s.Axis)++wet;
                else if(delta.Y<=s.Vector.Y)++chute;
                else ++drop;
            }
            UE_LOG(LogTemp,Display,TEXT("SF_RINSE %s total=%d floating=%d draining=%d falling=%d submerged=%d x=%.3f y=%.3f z=%.3f lift=%.3f travel=%.3f crests=%d"),
                   *key,rafts,wet,chute,drop,hidden,side,maxY,bottom,high,along,waves);
        }
        if(op==TEXT("motor")&&Test.Active()){
            for(auto& unit:Area.Model)if(unit.Motor==Test.Active()&&
                (unit.Motion!=6||unit.Phase==0.||unit.DropAt>=0.)){
                UE_LOG(LogTemp,Display,TEXT("SF_MOTOR S%02d %s time=%.3f speed=%.3f shaft=%.3f visible=%d %s"),Test.Active(),*key,
                       Now,unit.Velocity,unit.Shaft,unit.Mesh&&unit.Mesh->IsVisible(),*unit.Key);
            }
        }
        if(op==TEXT("log"))LogState(key);
        if(op==TEXT("roster")){
            for(auto& a:Area.Crowd){
                if(!a.Rig)continue;
                if(a.Patch>=0){
                    const V base=a.Rig->GetSocketLocation(TEXT("belt"));
                    const double drift=a.Body?V::Dist(a.Body->GetComponentLocation(),base):(a.Patrol?999.:0.);
                    const bool visible=Area.Model.IsValidIndex(a.Patch)&&Area.Model[a.Patch].Mesh&&Area.Model[a.Patch].Mesh->IsVisible();
                    if(visible)LogState(TEXT("TIMEOUT_CREW_LABEL_")+Ito(a.Patch));
                    UE_LOG(LogTemp,Display,TEXT("SF_CREW_PATCH id=%d visible=%d body=%.3f belt=%s name=%s"),
                        a.Patch,visible,drift,*(base-Area.Origin).ToString(),*a.Key);
                }
                const V center=a.Rig->Bounds.Origin-Area.Origin;
                UE_LOG(LogTemp,Display,TEXT("SF_POSE at=%s center=%s alt=%d offset=%.2f time=%.2f name=%s"),
                   *a.At.ToString(),*center.ToString(),a.Uniform,V::Dist2D(a.At,center),a.Rig->GetPosition(),*a.Key);
            }
        }
        if(op==TEXT("audit")){
            for(auto& e:Campus.Doors){
                AActor* a=Campus.Find(FString::Printf(TEXT("FieldDoor%d"),e.Key));
                if(!a)continue;
                UE_LOG(LogTemp,Display,TEXT("SF_ACCESS id=%d real=%.0f pulse=%.0f requested=%.0f at=%s title=%s"),e.Key,
                   ReadNumber(a,TEXT("DoorNumber")),ReadNumber(a,TEXT("Pulse")),ReadNumber(HUD,TEXT("DoorPulse")),
                   *(a->GetActorLocation()-Campus.Origin).ToString(),*e.Value);
            }
        }
        if(op==TEXT("sheet")){
            FString picks;
            for(int i=0;i<Test.Order.Num();++i)picks+=FString::Printf(TEXT(" %d"),Test.Scheduled(i));
            UE_LOG(LogTemp,Display,TEXT("SF_BALLOT %s"),*picks);
        }
        if(Seq==Script.Num()){
            LogState(TEXT("END"));
            if(op==TEXT("quit"))FPlatformMisc::RequestExit(false);
        }
    }
