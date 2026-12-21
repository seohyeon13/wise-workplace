    // The show is a reenactment of the risk, separate from the saved intervention.
    Shoot Film;
    // One reusable circular alpha mask. Crop its UVs to the visible film
    // rectangle so the radius always ends at a corner, even after a resize.
    TStrongObjectPtr<UTexture2D> ImpactMask;
    void PrepareImpactMask()
    {
        if(ImpactMask.IsValid())return;
        constexpr int side=256;
        TArray<FColor> pixels;
        pixels.SetNumUninitialized(side*side);
        for(int y=0;y<side;++y)for(int x=0;x<side;++x){
            const double radius=V2(2.*(x+.5)/side-1.,2.*(y+.5)/side-1.).Size();
            const double alpha=FMath::Clamp((radius-.45)/.55,0.,1.);
            pixels[y*side+x]=FColor(200,20,10,uint8(FMath::RoundToInt(255.*alpha)));
        }
        ImpactMask.Reset(UTexture2D::CreateTransient(side,side,PF_B8G8R8A8,NAME_None,
            TConstArrayView64<uint8>(reinterpret_cast<const uint8*>(pixels.GetData()),pixels.Num()*sizeof(FColor))));
        if(!ImpactMask.IsValid())return;
        ImpactMask->SRGB=true;
        ImpactMask->Filter=TF_Bilinear;
        ImpactMask->AddressX=ImpactMask->AddressY=TA_Clamp;
        ImpactMask->NeverStream=true;
        ImpactMask->UpdateResource();
    }
    bool BaselineTake=false;
    void DrawImpact(const Paint& b,double elapsed,double top,double bottom)const
    {
        // BaselineTake is restricted to unattended image comparisons.
        if(BaselineTake||elapsed<=-.30||elapsed>=1.50||!ImpactMask.IsValid())return;
        const double pulse=.55+.45*FMath::Abs(FMath::Cos(elapsed*9.));
        const double fade=Ease((elapsed+.30)/.08)*Ease((1.50-elapsed)/.18);
        const V2 size(b.W,b.H-top-bottom);
        const V2 uv=size/size.Size();
        b.C->K2_DrawTexture(ImpactMask.Get(),V2(0.,top*b.S),size*b.S,(V2(1.,1.)-uv)*.5,uv,
            Color(1.f,1.f,1.f,float(.65*pulse*fade)),BLEND_Translucent);
    }
    double DebriefTime=0.;
    struct ParkedShaft {int Index;double Shaft,Velocity,DropAt,Last,ExitSpeed;};
    TArray<ParkedShaft> SavedShafts;
    TArray<double> ParkedLines;
    bool HiddenAtBrief=false;
    bool RollFilm(bool replay=false)
    {
        if(!Test.Active()||!Job()||Performing)return false;
        if(FApp::IsUnattended()&&!Script.IsEmpty()&&!Arg(TEXT("FieldMovies")))return false;
        Before.Close(Area,PC,P);
        if(!Film.Begin(Area,PC,P,Test.Active(),replay)){
            UE_LOG(LogTemp,Warning,TEXT("SF_REPLAY_UNAVAILABLE %d"),Test.Active());
            SystemWarning(TEXT("재구성 장면을 불러올 수 없습니다. 현장에서 계속할 수 있습니다."));
            return false;
        }
        // A replay has a separate equipment clock. A cut must never spin up
        // a stopped shaft in the saved job, even for a single pre-roll frame.
        SavedShafts.Reset();ParkedLines.Reset();
        for(int i=0;i<Area.Model.Num();++i){
            auto& s=Area.Model[i];if(!s.Motor)continue;
            if(replay)SavedShafts.Add({i,s.Shaft,s.Velocity,s.DropAt,s.LastSample,s.ExitSpeed});
            s.Velocity=-1.;s.DropAt=-1.;
        }
        if(replay)for(auto& lane:FactoryWork.Cells)ParkedLines.Add(lane.Holding?lane.Frame:-1.);
        PrepareImpactMask();
        ToastEnd=0.;Show(Page::Film);
        Film.Render(Area,PC);
        return true;
    }
    // B04. Case-specific still on the left, live pre-incident scene on the
    // right. Loading one indexed entry also works after an immediate skip.
    TStrongObjectPtr<UTexture2D> Earlier;
    void PrepareEarlier(){ReadStill(Test.Active(),Earlier,false);}
    void ReadStill(int32 id,TStrongObjectPtr<UTexture2D>& image,bool summary)
    {
        image.Reset();
        if(id<1||id>24)return;
        TUniquePtr<FArchive> file(IFileManager::Get().CreateFileReader(*Data(TEXT("Debrief.sfrecap")),FILEREAD_Silent));
        if(!file||file->TotalSize()<392)return;
        uint32 format=0,count=0,start=0,bytes=0;
        *file<<format<<count;
        if(file->IsError()||format!=0x32524653u||count!=24)return;
        file->Seek(8+(id-1+(summary?24:0))*8);*file<<start<<bytes;
        if(file->IsError()||start<392||!bytes||bytes>(1u<<20)||int64(start)+bytes>file->TotalSize())return;
        const int32 width=summary?416:1024,height=summary?208:576;
        TArray<uint8> packed,plane;
        packed.SetNumUninitialized(int32(bytes));plane.SetNumUninitialized(width*height*(summary?3:1));
        file->Seek(start);file->Serialize(packed.GetData(),bytes);
        if(file->IsError()||!FCompression::UncompressMemory(NAME_Zlib,plane.GetData(),plane.Num(),packed.GetData(),bytes))return;
        TArray<FColor> rgba;
        rgba.SetNumUninitialized(width*height);
        for(int32 i=0;i<rgba.Num();i++){
            if(summary){
                rgba[i]=FColor(plane[3*i],plane[3*i+1],plane[3*i+2],255);
                continue;
            }
            const uint8 grey=uint8(FMath::Clamp((int32(plane[i])*61-709)/100,0,148));
            rgba[i]=FColor(grey,grey,grey,255);
        }
        image.Reset(UTexture2D::CreateTransient(width,height,PF_B8G8R8A8,NAME_None,
            TConstArrayView64<uint8>(reinterpret_cast<const uint8*>(rgba.GetData()),rgba.Num()*sizeof(FColor))));
        if(!image.IsValid())return;
        image->SRGB=true;image->Filter=TF_Bilinear;
        image->AddressX=image->AddressY=TA_Clamp;
        image->NeverStream=true;image->UpdateResource();
    }
    void ReviewMoment(const Paint& b)
    {
        const double w=b.W,h=b.H,leftTop=w*.43,leftBottom=w*.29;
        if(Earlier.IsValid()&&Earlier->GetResource()){
            const double uv=FMath::Min(.94,w/h*9./16.);
            const double u=.5-.19*uv;
            b.Facet({0,0},{leftTop,0},{leftBottom,h},Color::White,Color::White,Color::White,
                    Earlier.Get(),{u,0},{u+.43*uv,0},{u+.29*uv,1});
            b.Facet({0,0},{leftBottom,h},{0,h},Color::White,Color::White,Color::White,
                    Earlier.Get(),{u,0},{u+.29*uv,1},{u,1});
            b.Line(leftTop,0,leftBottom,h,b.White,9.);
            b.ShadowText(TEXT("사고 재연"),54.,40.,38.,Color(.67f,.70f,.73f));
            b.ShadowText(TEXT("사고 직전"),leftTop+40.,40.,38.,b.White);
        }else b.ShadowText(TEXT("사고 직전"),54.,40.,38.,b.White);
        b.Fade(0,h-300.,w,300.,Color(0,0,0,0),Color(0,0,0,.87f));
        const double left=w*.35,bx=w-223.,by=h-120.,bw=163.,bh=70.;
        const bool over=MenuTarget(EKeys::E,bx,by,bw,bh);
        b.ShadowText(TEXT("사고를 예방해 봅시다"),left,by+6.,44.,b.White,bx-left-30.);
        const Color edge=over?Color::White:Color(1.f,1.f,1.f,.88f);
        const Color bg=over?Color(.020f,.048f,.063f):Color(.003f,.007f,.010f,.84f);
        b.Box(bx,by,bw,bh,bg,6.);
        // Draw only the perimeter so the scene still shows through the button.
        const double x0=bx+1.,x1=bx+bw-1.,y0=by+1.,y1=by+bh-1.;
        for(const double y:{y0,y1})b.Line(x0+4.,y,x1-4.,y,edge,2.);
        for(const double x:{x0,x1}){
            const double dx=x==x0?4.:-4.;
            b.Line(x,y0+4.,x,y1-4.,edge,2.);
            b.Line(x,y0+4.,x+dx,y0,edge,2.);
            b.Line(x,y1-4.,x+dx,y1,edge,2.);
        }
        b.Keycap(TEXT("E"),bx+23.,by+18.,34.,34.,b.Ink,Color::White);
        b.Text(TEXT("점검 시작"),bx+68.,by+22.,20.,b.White,79.,0.,true);
        if(Now-DebriefTime<.34)b.Rect(0,0,w,h,Color(0,0,0,float(1.-Ease((Now-DebriefTime)/.34))));
    }
    void Brief()
    {
        const bool was=Film.Recap;
        Film.End(Area,PC,P);
        for(auto& s:Area.Model)if(s.Motor){s.Velocity=-1.;s.DropAt=-1.;}
        for(auto& saved:SavedShafts)if(Area.Model.IsValidIndex(saved.Index)){
            auto& s=Area.Model[saved.Index];
            s.Shaft=saved.Shaft;s.Velocity=saved.Velocity;s.LastSample=Now;
            s.DropAt=saved.DropAt<0.?-1.:Now-(saved.Last-saved.DropAt);
            s.ExitSpeed=saved.ExitSpeed;
        }
        for(int i=0;i<ParkedLines.Num();++i)if(ParkedLines[i]>=0.&&FactoryWork.Cells.IsValidIndex(i)){
            auto& lane=FactoryWork.Cells[i];
            lane.Holding=true;lane.Frame=lane.LastSample=ParkedLines[i];
            lane.HoldSince=FactoryWork.Clock-1.;lane.LastEval=-1.;
        }
        SavedShafts.Reset();ParkedLines.Reset();
        PressBits=-999;
        Test.Current.Watched=true;
        Test.Save();
        const auto j=Job();
        if(!j)return;
        JO shot=Child(Child(Film.Script,TEXT("before")),TEXT("shot"));
        if(!shot)shot=Child(Child(Area.Graph,TEXT("cameras")),*(Id(Test.Active())+TEXT("-work")));
        DebriefTime=Now;
        UE_LOG(LogTemp,Display,TEXT("SF_REPLAY_END id=%d time=%.3f recap=%d"),Test.Active(),Film.Clock,was);
        if(was||!shot){
            Show(Page::Game);
            Area.Update(Here,Test.Active(),LiveMask(),Now,Delta,0,true);
            return;
        }
        PrepareEarlier();
        HiddenAtBrief=P->IsHidden();
        P->SetActorHiddenInGame(true);
        Show(Page::Briefing);
        Camera(Pos(shot,TEXT("fromPt")),Pos(shot,TEXT("to")),Real(shot,TEXT("fov"),65.));
    }
    void StartChecking()
    {
        Earlier.Reset();
        P->SetActorHiddenInGame(HiddenAtBrief);
        PC->SetViewTarget(P);PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        Show(Page::Game);
        Area.Update(Here,Test.Active(),LiveMask(),Now,Delta,0,true);
        ToastEnd=0.;
        Reminder();
    }
    void ReelControl(FKey k)
    {
        if(State==Page::Briefing){
            if(k==EKeys::E||k==EKeys::Enter)StartChecking();
            return;
        }
        if(k==EKeys::Tab)Brief();
    }
    void FrameMovie()
    {
        if(State==Page::Film&&Film.On){
            if(!Film.Paused && ++Film.Ticked>=4){
                if(!Film.Shown){Film.Shown=true;Film.Sound(World.Get());}
                else Film.Clock=FMath::Min(Film.Total,Film.Clock+FMath::Min(.175,Delta));
            }
            Area.Update(Film.LookAt,Test.Active(),0,Film.ActionTime(),Delta,0);
            Film.Render(Area,PC);
            if(Film.Clock>=Film.Total-.00005)Brief();
        }
        if(State==Page::Briefing){
            Area.Update(Pos(Job(),TEXT("worker")),Test.Active(),LiveMask(),Now,Delta,0);
        }
    }
    void RenderMovie(const Paint& b)
    {
        if(State==Page::Briefing){ReviewMoment(b);return;}
        const double t=Film.Clock;
        const double elapsed=t-Real(Film.Script,TEXT("impact"),9.);
        b.Fade(0,b.H-221.,b.W,221.,Color(0,0,0,0),Color(0,0,0,.74f));
        DrawImpact(b,elapsed,0.,0.);
        FString text;
        for(const auto& line:List(Film.Script,TEXT("lines"))){
            const auto& words=line->AsArray();
            if(words.Num()>=2&&N(words,0)<=t)text=words[1]->AsString();
        }
        TArray<FString> chunks;
        text.ParseIntoArray(chunks,TEXT("\n"));
        const double height=chunks.Num()>1?42.:48.;
        double cy=b.H-54.-height*chunks.Num();
        for(auto& phrase:chunks){
            b.ShadowText(phrase,b.W*.5,cy,chunks.Num()>1?30.:33.,b.White,b.W-115.,.5);
            cy+=height;
        }
        const double dark=FMath::Max(1.-Ease(t/.45),Ease((t-Film.Total+.56)/.45));
        if(dark>.001)b.Rect(0,0,b.W,b.H,Color(0,0,0,float(dark)));
    }
