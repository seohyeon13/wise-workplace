    #include "Guide.inl"
    // C02-2. The single top line uses the current assignment, never sample grades.
    void FieldObjective(const Paint& b)
    {
        const bool exercise=Test.Phase==Stage::Task&&Test.Active();
        const bool visiting=Test.Phase==Stage::Off;
        FString instruction=visiting?Header:Task;
        if(exercise){
            if(!Stopped()&&!AwaitPartner()&&Task.StartsWith(TEXT("작업자와 대화해")))
                instruction=TEXT("작업자와 대화해 작업을 멈추세요");
            else if(Test.Done())instruction=TEXT("작업반장에게 인계하세요");
        }
        if(instruction.IsEmpty())instruction=Header;
        const FString session=visiting?TEXT("자유 탐방"):Test.Practice?TEXT("현장 연습"):
            TEXT("점검 ")+Ito(FMath::Min(6,Test.Closed.Num()+1))+TEXT(" / 6");
        const double side=FMath::Min(b.W*.305,450.);
        const double start=26.,jobX=start+b.Size(session,19.)+18.;
        b.Rect(0.,0.,b.W,58.,Color(.003f,.007f,.009f,.84f));
        b.Text(session,start,17.,19.,b.White);
        if(exercise)b.Text(Card(Case()),jobX,17.,19.,b.White,side-jobX-12.);
        b.Text(instruction,b.W*.5,13.,24.,b.White,b.W-2.*side,.5,true);
        if(!exercise)return;
        const int current=Count(),total=Test.Count(Test.Active());
        const double edge=b.W-26.;
        const FString score=Ito(Test.Current.Points())+TEXT("점");
        const FString progress=Ito(current)+TEXT(" / ")+Ito(total);
        const double number=edge-b.Size(score,19.)-20.;
        const double bars=number-b.Size(progress,19.)-20.;
        const double cell=FMath::Min(31.,(bars-(b.W-side)-10.)/FMath::Max(1,total));
        const Color done=Color::FromSRGBColor(FColor(143,227,184));
        const Color now=Color::FromSRGBColor(FColor(255,210,87));
        for(int i=0;i<total;i++)
            b.Box(bars-(total-i)*cell,25.,cell-5.,8.,i<current?done:i==current?now:Color(1,1,1,.35f),2.);
        b.End(progress,number,17.,19.,b.White);
        b.Text(score,edge,17.,19.,b.White,80.,1.,true);
    }
    // E06-1. The event source owns its category. Layout never inspects
    // translated strings or changes the actions, scoring, or item selection.
    void NoticeGlyph(const Paint& b,V2 p,Color ink) const
    {
        auto line=[&](double a,double c,double d,double e){
            b.Line(p.X+a,p.Y+c,p.X+d,p.Y+e,ink,2.7);
        };
        switch(NoticeType){
        case Notice::Got:b.Check(p.X,p.Y,ink,1.67);break;
        case Notice::Near:
            line(-14,0,4,0);line(-2,-6,4,0);line(-2,6,4,0);line(11,-10,11,10);break;
        case Notice::Order:
            b.Text(TEXT("1"),p.X-14.,p.Y-16.,12.,ink);b.Text(TEXT("2"),p.X-14.,p.Y-2.,12.,ink);
            line(-2,-9,13,-9);line(-2,0,13,0);line(-2,9,13,9);break;
        case Notice::Radio:
            line(-9,-4,5,-4);line(-9,13,5,13);line(-9,-4,-9,13);line(5,-4,5,13);
            line(-6,-5,-6,-15);line(-5,2,1,2);line(-5,7,1,7);
            for(double r:{4.,9.}){
                line(3+r*.65,-9-r*.72,3+r,-9);line(3+r,-9,3+r*.65,-9+r*.72);
            }
            break;
        case Notice::Route:
            b.Disc(p-V2(0.,3.),10.,ink);b.Disc(p-V2(0.,3.),7.,b.Ink);b.Disc(p-V2(0.,3.),3.,ink);
            line(-8,2,0,13);line(0,13,8,2);break;
        default:b.Disc(p,11.,ink);b.Center(TEXT("!"),p.X,p.Y-11.,17.,b.Ink);break;
        }
    }
    void FieldNotice(const Paint& b,bool occupied) const
    {
        if(Now>=ToastEnd||Toast.IsEmpty())return;
        const bool minus=NoticeType==Notice::Minus,radio=NoticeType==Notice::Radio;
        const bool got=NoticeType==Notice::Got,route=NoticeType==Notice::Route;
        const bool detail=!NoticeDetail.IsEmpty();
        const double slide=12.*(1.-Ease((Now-NoticeAt)/.19));
        const Color alert=Color::FromSRGBColor(FColor(255,154,139));
        const Color green=Color::FromSRGBColor(FColor(143,227,184));
        const Color ink=Warning?alert:radio?Color::FromSRGBColor(FColor(169,210,255)):
            (got||route)?green:Color::FromSRGBColor(FColor(255,210,87));
        const Color base(.004f,.009f,.012f,.94f);
        if(minus){
            const double width=FMath::Min(b.W-60.,FMath::Max(b.Size(Toast,23.),b.Size(NoticeDetail,19.))+225.);
            const double x=(b.W-width)*.5-slide;
            b.Fade(x,72.,width*.70,86.,base,Color(.004f,.009f,.012f,.78f),true);
            b.Fade(x+width*.70,72.,width*.30,86.,Color(.004f,.009f,.012f,.78f),Color(.004f,.009f,.012f,0),true);
            b.Text(TEXT("−1점"),x+17.,80.,49.,alert,108.,0.,true);
            b.Text(Toast,x+140.,82.,23.,b.White,width-221.,0.,true);
            b.ShadowText(NoticeDetail,x+140.,116.,19.,b.White,width-188.);
            return;
        }
        const double px=route?21.:radio||got?22.:23.;
        const double maxW=radio?510.:got?448.:route?344.:624.;
        const double textWidth=FMath::Max(b.Size(Toast,px),b.Size(NoticeDetail,19.));
        const double w=FMath::Clamp(textWidth+97.,route?330.:238.,maxW);
        const double h=54.+(detail?26.:0.)+(radio?28.:0.);
        double x=(b.W-w)*.5,y=b.H-h-(occupied?161.:88.)+slide;
        if(radio){x=b.W-w-20.;y=78.-slide;}
        if(route){x=b.W-w-25.;y=b.H-h-99.+slide;}
        if(got){
            x=SlotOrigin.X;
            for(int i=0;i<4&&Slots.IsValidIndex(i);++i)if(Slots[i].Id==NoticeItem){
                const double a=SlotOrigin.X+i*84.-3.,top=SlotOrigin.Y-3.;
                x=FMath::Min(a+3.,b.W-w-34.);
                // Draw only the outside border. Keep the selected item's image
                // and stack count, with the same mouse hit area as before.
                const double opacity=FMath::Clamp((ToastEnd-Now)*3.,0.,1.);
                Color rim=green;rim.A=float(opacity);
                b.Line(a+6.,top,a+78.,top,rim,4.);
                b.Line(a+6.,top+70.,a+78.,top+70.,rim,4.);
                b.Line(a,top+6.,a,top+64.,rim,4.);b.Line(a+84.,top+6.,a+84.,top+64.,rim,4.);
                for(double u:{0.,1.})for(double v:{0.,1.}){
                    const double xx=a+u*84.,yy=top+v*70.;
                    b.Line(xx+(1.-2.*u)*6.,yy,xx,yy+(1.-2.*v)*6.,rim,4.);
                }
                break;
            }
        }
        b.Box(x,y,w,h,base,9.);
        NoticeGlyph(b,{x+33.,y+h*.5},ink);
        const double left=x+62.;
        if(radio)b.Text(TEXT("현장 연락"),left,y+10.,18.,ink,w-78.,0.,true);
        const double top=y+(radio?36.:11.);
        b.Text(Toast,left,top,px,b.White,w-90.,0.,true);
        if(detail)b.Text(NoticeDetail,left,top+31.,19.,b.White,w-90.);
    }
    void Proximity(const Paint& b,const V& at,const FString& title,const FString& verb,bool enabled=true)const
    {
        V2 screen(0.,0.);
        const bool visible=PC&&PC->ProjectWorldLocationToScreen(Area.Origin+at,screen);
        screen/=b.S;
        if(!visible||screen.ContainsNaN()){
            const double turn=FMath::UnwindDegrees((at-Here).Rotation().Yaw-Compass);
            screen=V2(turn<0.?30.:b.W-30.,b.H*.45);
        }
        if(Now<ToastEnd&&NoticeType==Notice::Radio&&screen.X>b.W-930.&&screen.Y<196.)screen.Y=196.;
        if(Now<ToastEnd&&NoticeType==Notice::Route&&screen.X>b.W-705.&&screen.Y>b.H-247.)screen.Y=b.H-247.;
        b.SideKey(screen,title,verb,enabled);
    }
    void Overlay(const Paint& b)
    {
        if(State==Page::Manual){ExercisePanel(b);return;}
        if(State==Page::Pod){PodLight(b);return;}
        if(Trip.Inside()){DrivePanel(b);return;}
        if(State==Page::Film||State==Page::Briefing){
            // Only isolated offline takes replace the HUD with timed captions.
            if(!Quiet||Script.IsEmpty()||!Arg(TEXT("FieldLineQA")))RenderMovie(b);
            return;
        }
        if(State==Page::Call){DrawSupport(b);return;}
        if(State!=Page::Game){Pages(b);return;}
        if(Performing==STOP){
            const double time=Now-MotionStart;
            if(!Quiet){
                b.Rect(0.,b.H-113.,b.W,113.,b.Ink);
                b.Center(WatchingWithdrawal?TEXT("작업을 중지한 뒤   /   안전구역 도착 확인"):TEXT("작업 중지 · 안전구역 대피 요청"),
                         b.W*.5,b.H-92.,21.,b.Mint);
                FString sub;
                if(WatchingWithdrawal)sub=Test.Active()==7?TEXT("세척과 용접을 멈췄습니다. 두 사람 모두 안전구역에 도착했습니다."):
                       Test.Active()==3?TEXT("지게차 운전원이 정차를 알렸습니다. 보행자도 안전구역으로 이동했습니다."):
                       Test.Active()==24?TEXT("정비를 멈췄습니다. 용기실에 들어가지 않고 안전구역에 있겠습니다."):
                       TEXT("작업을 멈추고 물러났습니다. 안전구역에서 대기하겠습니다.");
                else sub=Test.Active()==7?(ConfirmOther?TEXT("두 분 모두 작업을 멈추세요. 바로 대피해 주세요."):TEXT("함께 안전구역으로 이동해 주세요.")):
                    TEXT("지금 작업을 중지하고 안전구역으로 대피해 주세요.");
                b.Center(sub,b.W*.5,b.H-51.,19.,b.White,b.W-83.);
            }
            const double cover=ConfirmOther?0.:Ease((time-.68)/.26)*(1.-Ease((time-1.08)/.21));
            if(cover>.001)b.Rect(0,0,b.W,b.H,Color(.001f,.006f,.011f,float(cover)));
            return;
        }
        if(Quiet)return;
        if(Manipulating()){ObjectStrip(b);return;}
        DrawTargets(b);
        const bool travel=Test.Phase==Stage::Entrance||Test.Phase==Stage::Transfer||
                          (Test.Phase==Stage::Phone&&!Test.OutsideFifth);
        if(travel&&!Close)TravelGuide(b);
        FieldObjective(b);
        RouteArt.Keys(b,Test.Phase!=Stage::Task);
        const FieldAction action=NearbyAction();
        if(Performing){
            b.ShadowText(Performing==512?TEXT("인계 중"):TEXT("현장 조치 중"),b.W*.5,b.H-132.,21.,b.White,411.,.5);
        }else if(!action.Verb.IsEmpty()){
            Proximity(b,action.Anchor,action.Title,action.Verb,action.CanPress);
        }
        if(Test.Active()){
            DrawSlots(b);
            if(!Performing&&action.Verb.IsEmpty())ObjectHint(b);
        }
        FieldNotice(b,InField()&&(Close||Cursor||Hover(Pointed())>=0));
    }
    // Optional developer measurements, never displayed on the live HUD.
    double SampleTime=0.;
    int SampleFrames=0;
    bool Profiled=false;
    void MeasureView()
    {
        static const bool enabled=Arg(TEXT("FieldPerf"));
        if(!enabled||!SceneReady())return;
        const double clock=FPlatformTime::Seconds();
        if(SampleTime<=0.){SampleTime=clock;return;}
        ++SampleFrames;
        if(clock-SampleTime<2.)return;
        UE_LOG(LogTemp,Display,TEXT("SF_FRAME seconds=%.2f frames=%d fps=%.2f"),clock-SampleTime,SampleFrames,SampleFrames/(clock-SampleTime));
        SampleTime=clock;SampleFrames=0;
        if(Profiled)return;
        Profiled=true;
        TMap<FString,int32> visible;
        for(TActorIterator<AActor> it(World.Get());it;++it){
            TInlineComponentArray<UMeshComponent*> batch;
            it->GetComponents(batch);
            for(auto* node:batch){
                if(!node->IsRegistered()||node->GetLastRenderTimeOnScreen()<Now-.16)continue;
                if(auto* fixed=Cast<UStaticMeshComponent>(node)){
                    if(UStaticMesh* asset=fixed->GetStaticMesh()){
                        if(auto* group=Cast<UInstancedStaticMeshComponent>(fixed)){
                            UE_LOG(LogTemp,Display,TEXT("SF_FOREST %s instances=%d tris0=%d trisLast=%d"),*asset->GetName(),
                                group->GetInstanceCount(),asset->GetNumTriangles(0),asset->GetNumTriangles(asset->GetNumLODs()-1));
                        }else visible.FindOrAdd(asset->GetName())+=asset->GetNumTriangles(0);
                    }
                }else if(auto* rig=Cast<USkinnedMeshComponent>(node)){
                    const int32 lod=rig->GetPredictedLODLevel();
                    const auto* data=rig->GetSkeletalMeshRenderData();
                    if(data&&data->LODRenderData.IsValidIndex(lod))
                        visible.FindOrAdd(GetNameSafe(rig->GetSkinnedAsset())+TEXT(" / ")+Ito(lod))+=data->LODRenderData[lod].GetTotalFaces();
                }else if(auto* part=Cast<UProceduralMeshComponent>(node)){
                    const Surface* surf=Area.Model.FindByPredicate([&](const Surface& f){return f.Mesh==part;});
                    int32& count=visible.FindOrAdd(surf?surf->Key:TEXT("Other dynamic"));
                    if(auto* backdrop=Cast<UFieldBackdropMesh>(part))count+=backdrop->Triangles;
                    else for(int j=0;j<part->GetNumSections();j++)if(auto* sub=part->GetProcMeshSection(j))count+=sub->ProcIndexBuffer.Num()/3;
                }
            }
        }
        visible.ValueSort([](int a,int b){return a>b;});
        int n=0,sum=0;
        for(const auto& pair:visible){
            if(++n<=28)UE_LOG(LogTemp,Display,TEXT("SF_DRAW %d %s"),pair.Value,*pair.Key);
            sum+=pair.Value;
        }
        UE_LOG(LogTemp,Display,TEXT("SF_RENDERED meshes=%d topLOD=%d"),visible.Num(),sum);
    }
    void Tick(UCanvas* canvas)
    {
        PC=World->GetFirstPlayerController();
        P=PC->GetPawn();
        HUD=PC->GetHUD();
        Now=World->GetTimeSeconds();Delta=World->GetDeltaSeconds();
        ++Frame;
        if(Frame<8)return;
        if(Frame==8){
            UE_LOG(LogTemp,Display,TEXT("SF_FIELD_VIEWPORT %d %d"),canvas->SizeX,canvas->SizeY);
            if(Arg(TEXT("FieldTrace")))TraceWorld(World.Get());
            InitQA();
            if(Arg(TEXT("FieldAcademy")))BootWeb();
            else if(Arg(TEXT("Exam")))Start();
            else if(Arg(TEXT("Field"))||Arg(TEXT("Shipyard"))||Arg(TEXT("FieldMenu"))){
                GoFree(Arg(TEXT("Shipyard")));
                if(!Error&&Arg(TEXT("FieldMenu"))){Home=true;Opening=Now;ToastEnd=0.;Show(Page::Notes);}
            }
        }
        if(CrossingToPort(canvas))return;
        if(!PollWeb())return;
        if(Error){
            WebStatus();
            Paint b(canvas);
            b.Rect(30,25,680,70,b.Ink);b.Text(Err,55,49,19,b.Brick,631);
            return;
        }
        Here=P->GetActorLocation()-Area.Origin;
        Compass=PC->GetControlRotation().Yaw;Yaw=P->GetActorRotation().Yaw;
        Door=int(ReadNumber(HUD,TEXT("DoorKey")));
        Hint=int(ReadNumber(HUD,TEXT("DoorHint")));
        if(Live){
            if(Here.Z< -1400. || V::DistSquared2D(Here,V::ZeroVector)>FMath::Square(52000.)){
                Goto(TEXT("Gate"));Message(TEXT("정문으로 돌아왔습니다."));}
            if(!Trip.Inside())OnEnter();
            Objective();
        }
        // Keys from PlayerInput and controller remappers may bypass InputKey.
        if(Live && State!=Page::Pod)for(FKey k:{EKeys::Q,EKeys::R,EKeys::E,EKeys::N,EKeys::G,EKeys::M,EKeys::H,EKeys::Tab,EKeys::Escape,EKeys::Enter,
                    EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine})
            if(PC->WasInputKeyJustPressed(k))Keys.AddUnique(k);
        HandlePointer();
        // Keyboard focus can change inside Press (e.g. Pod or dialogue).
        // LoseInput may clear Keys there. Dispatch a separate, stable batch.
        if(Keys.Num()){
            TArray<FKey> pending=MoveTemp(Keys);
            for(auto& k:pending)Press(k);
        }
        if(!Trip.Inside())Speed();
        RunQA();
        if(!Live||!Area.Root)return;
        DriveTick();
        if(CrossingToPort(canvas))return;
        Act();
        TickSupport();
        PressState();
        const bool lockWalk=State!=Page::Game||Move.Aligned||Trip.Inside();
        if(lockWalk&& !Hold){PC->SetIgnoreMoveInput(true);PC->SetIgnoreLookInput(true);Hold=true;}
        else if(!lockWalk&&Hold){PC->SetIgnoreMoveInput(false);PC->SetIgnoreLookInput(false);Hold=false;}
        const bool reason=State==Page::Reason;
        const int talk=(State==Page::Stop||(reason&&Selected==STOP)||Performing==STOP)?1:
                       (State==Page::Sign||(reason&&Selected==512)||Performing==512)?2:0;
        if(Home)HomeFrame();
        if(Watched>=0&&!Script.IsEmpty())CellCaptureFrame();
        if(State==Page::Film||State==Page::Briefing)FrameMovie();
        else Area.Update(Cam.IsValid()&&PC->GetViewTarget()==Cam.Get()?CameraCenter:Here,Test.Active(),LiveMask(),Now,Delta,talk);
        RunEncounter(talk);
        LooseObjects();
        const V workEye=State==Page::Film?Film.LookAt:
            (Cam.IsValid()&&PC->GetViewTarget()==Cam.Get()?CameraCenter:Here);
        FactoryWork.Tick(Area,workEye,Test.Active(),State==Page::Film?0:Test.Current.Mask,State==Page::Film&&Film.Paused?0.:Delta);
        MovePod();
        if(TraceHands)TraceHandFrame();
        const bool inView=Cam.IsValid()&&PC->GetViewTarget()==Cam.Get();
        const double hearing=State==Page::Call?(Calling?.085:.23):State==Page::Film?0.:State==Page::Game?(Move.Aligned?.69:1.):.32;
        Mixer.Tick(Area,FactoryWork,inView?workEye:Here+V(0.,0.,58.),
            inView?Cam->GetActorRotation().Yaw:Compass,Move.Aligned?64*Test.Active()+Chosen:-1,
            Now-MotionStart,Now,Delta,hearing);
        Objective(true);
        Paint panel(canvas);
        UiScale=panel.S;
        Targets.Reset();
        Overlay(panel);
        UpdateCursor();
        SceneRendered();
        MeasureView();
        if(!LinkHome.IsEmpty()){PostResult();WebStatus();}
    }
