    // The same route readout is used by first- and third-person cameras.
    struct GuideSheet
    {
        struct Label{uint32 X,Y,W,Advance;};
        static constexpr int Width=384,Height=1536;
        TStrongObjectPtr<UTexture2D> Image;
        TMap<uint32,Label> Labels;
        bool Read=false;
        enum class Direction { Straight, Left, Right, Behind };
        Direction FacingHint=Direction::Straight;
        double Last=-10.;
        int LastSite=0;

        static uint32 IdOf(const FString& caption)
        {
            uint32 h=2166136261u;
            for(TCHAR c:caption)h=(h^uint32(c))*16777619u;
            return h;
        }
        void Load()
        {
            if(Read)return;
            Read=true;
            TUniquePtr<FArchive> file(IFileManager::Get().CreateFileReader(*Data(TEXT("Route.sfhud")),FILEREAD_Silent));
            if(!file||file->TotalSize()<12)return;
            uint32 head=0,count=0,bytes=0;
            *file<<head<<count<<bytes;
            if(head!=0x31475253u||count>64||count<15||!bytes||bytes>512*1024||
               file->TotalSize()!=12+20*int64(count)+bytes)return;
            for(uint32 i=0;i<count;++i){
                uint32 id=0;
                Label a{};
                *file<<id<<a.X<<a.Y<<a.W<<a.Advance;
                if(!id||!a.W||a.W>Width||a.X>Width-a.W||a.Y>Height-44||
                   !a.Advance||a.Advance>Width*256||Labels.Contains(id))return;
                Labels.Add(id,a);
            }
            TArray<uint8> packed,mask;
            packed.SetNumUninitialized(bytes);mask.SetNumUninitialized(Width*Height);
            file->Serialize(packed.GetData(),bytes);
            if(file->IsError()||!FCompression::UncompressMemory(NAME_Zlib,mask.GetData(),mask.Num(),packed.GetData(),bytes))return;
            TArray<FColor> pixels;
            pixels.SetNumUninitialized(mask.Num());
            for(int j=0;j<pixels.Num();++j)pixels[j]=FColor(255,255,255,mask[j]);
            Image.Reset(UTexture2D::CreateTransient(Width,Height,PF_B8G8R8A8,NAME_None,
                TConstArrayView64<uint8>(reinterpret_cast<const uint8*>(pixels.GetData()),pixels.Num()*sizeof(FColor))));
            if(!Image.IsValid())return;
            Image->SRGB=true;
            Image->Filter=TF_Bilinear;
            Image->AddressX=Image->AddressY=TA_Clamp;
            Image->NeverStream=true;Image->UpdateResource();
            UE_LOG(LogTemp,Display,TEXT("SF_ROUTE_ART loaded %d"),Labels.Num());
        }
        bool Ready()const{return Image.IsValid()&&Image->GetResource();}
        void Strip(const Paint& b,V2 centre,V2 right,V2 down,V2 from,V2 size,Color tint)const
        {
            const V2 a=centre-right-down,c=centre+right+down;
            const V2 uv(from.X/Width,from.Y/Height),end((from.X+size.X)/Width,(from.Y+size.Y)/Height);
            b.Facet(a,centre+right-down,c,tint,tint,tint,Image.Get(),uv,V2(end.X,uv.Y),end);
            b.Facet(a,c,centre-right+down,tint,tint,tint,Image.Get(),uv,end,V2(uv.X,end.Y));
        }
        const Label* Find(const FString& caption)const{return Labels.Find(IdOf(caption));}
        void Stamp(const Paint& b,const Label& row,double x,double y,Color ink)const
        {
            const double fw=row.W*.5;
            Strip(b,{FMath::RoundToDouble(x)+fw,FMath::RoundToDouble(y)+22.},{fw,0.},{0.,22.},
                {double(row.X),double(row.Y)},{row.W*1.,44.},ink);
        }
        // The needle follows the camera continuously. Separate enter/exit
        // thresholds keep the word steady when walking along a grid boundary.
        const TCHAR* Bearing(double degrees,double now,int site)
        {
            const bool recent=LastSite==site&&now>=Last&&now-Last<.45;
            Last=now;LastSite=site;
            const double a=FMath::Abs(degrees);
            const double straight=recent&&FacingHint==Direction::Straight?19.:15.;
            const double behind=recent&&FacingHint==Direction::Behind?151.:157.;
            if(a<=straight){FacingHint=Direction::Straight;return TEXT("직진");}
            if(a>=behind){FacingHint=Direction::Behind;return TEXT("뒤쪽");}
            FacingHint=degrees<0.?Direction::Left:Direction::Right;
            return degrees<0.?TEXT("왼쪽"):TEXT("오른쪽");
        }
        static void Panel(const Paint& b,double left,double y,double width)
        {
            // Use shared edges for the gradient and curved ends. Rounding each
            // strip separately leaves a bright seam at fractional stream scales.
            const auto layer=[&](double dy,double r,Color top,Color bottom){
                const double half=15.+r;
                const V2 middle(left+width*.5,y+dy);
                const V2 core(width*.5-19.,15.);
                const V2 corners[]={{core.X,-core.Y},core,{-core.X,core.Y},-core};
                const Color mid=(top+bottom)*.5f;
                V2 last(left+19.,middle.Y-half);
                Color ink=top;
                for(int k=0;k<4;++k){
                    for(int i=0;i<=8;++i){
                        const double a=(k*8+i)*(UE_DOUBLE_PI/16.);
                        const V2 p=middle+corners[k]+V2(FMath::Sin(a),-FMath::Cos(a))*r;
                        const Color shade=FMath::Lerp(top,bottom,float(.5+(p.Y-middle.Y)/(2.*half)));
                        b.Facet(middle,last,p,mid,ink,shade);
                        ink=shade;
                        last=p;
                    }
                }
            };
            const Color shadow(0,0,0,.28f),rim=Color::FromSRGBColor(FColor(89,99,101));
            layer(3.5,20.,shadow,shadow);
            layer(0.,20.,rim,rim);
            layer(0.,19.,Color::FromSRGBColor(FColor(44,54,58)),Color::FromSRGBColor(FColor(13,22,25)));
        }
        static void Dial(const Paint& b,V2 center,double degrees,Color gold,double now)
        {
            b.Disc(center,26.,Color::FromSRGBColor(FColor(70,79,81)));
            b.Disc(center,24.5,Color::FromSRGBColor(FColor(8,15,19)));
            const double a=FMath::DegreesToRadians(degrees);
            const V2 forward(FMath::Sin(a),-FMath::Cos(a)),right(-forward.Y,forward.X);
            const double pulse=.7+.26*FMath::Sin(now*2.85);
            const Color arc(gold.R*pulse,gold.G*pulse,gold.B*pulse);
            V2 last=V2::ZeroVector;
            for(int i=-6;i<=6;++i){
                const double angle=a+FMath::DegreesToRadians(i*8.);
                const V2 p=center+V2(FMath::Sin(angle),-FMath::Cos(angle))*25.;
                if(i>-6)b.Line(last.X,last.Y,p.X,p.Y,arc,3.2);
                last=p;
            }
            const V2 tip=center+forward*19.,notch=center-forward*6.8;
            const V2 tail=center-forward*14.5;
            const Color light=Color::FromSRGBColor(FColor(255,235,138));
            const Color shade=Color::FromSRGBColor(FColor(255,189,32));
            b.Facet(tip,notch,tail-right*16.5,light,light,light);
            b.Facet(tip,tail+right*16.5,notch,light,shade,shade);
        }
        static constexpr double KeyInset=25.,KeyGap=11.,KeyHeight=47.;
        double KeyWidth(const Paint& b,const FString& label)const
        {
            const Label* word=Find(label);
            return 67.+(word?FMath::CeilToDouble(word->Advance/256.):b.Size(label,19.));
        }
        void Readout(const Paint& screen,const FString& caption,double length,double degrees,double now,int site,double scale,double shortcuts)
        {
            const Paint b=screen.Scaled(scale);
            if(!Read){
                Load();
                if(!Image.IsValid())UE_LOG(LogTemp,Warning,TEXT("SF_ROUTE_ART fallback"));
            }
            const FString heading=Bearing(degrees,now,site);
            const FString range=Ito(FMath::Max(1,FMath::RoundToInt(length*.01)))+TEXT("m");
            const Color gold=Color::FromSRGBColor(FColor(255,211,81));
            const Label* name=Find(caption);
            bool art=name&&Ready();
            double rw=0.;
            TArray<const Label*,TInlineAllocator<9>> digits;
            if(art)for(TCHAR ch:range){
                const Label* row=Find(FString::Chr(ch));
                if(!row){art=false;break;}
                digits.Add(row);rw+=row->Advance/256.;
            }
            const double nw=art?name->Advance/256.:b.Size(caption,23.);
            // Keep the dial and distance slots stable when digits change.
            const double width=FMath::Max(354.,FMath::CeilToDouble(nw+268.));
            // Shift only when the centered route would overlap the travel keys.
            const double keys=KeyWidth(b,TEXT("튜토리얼"))+KeyWidth(b,TEXT("지도"))+KeyWidth(b,TEXT("포드"))+2.*KeyGap;
            const double edge=(screen.W-KeyInset-(keys+16.)*shortcuts)/scale;
            const double left=FMath::RoundToDouble(FMath::Min((b.W-width)*.5,edge-width));
            const double y=b.H-13./scale-35.;
            const double bar=left+145.,text=bar+26.,distance=left+width-54.;
            Panel(b,left,y,width);
            Dial(b,V2(left+40.,y),degrees,gold,now);
            b.Text(heading,left+105.,y-13.,23.,gold,63.,.5,true);
            b.Rect(bar,y-14.,1.6,28.,Color(1,1,1,.34f));
            if(art){
                Stamp(b,*name,text,y-19.,Color::White);
                double dx=distance-rw*.5;
                for(const Label* row:digits){
                    Stamp(b,*row,dx,y-19.,gold);
                    dx+=row->Advance/256.;
                }
            }else{
                b.Text(caption,text,y-15.,23.,Color::White,nw,0.,true);
                b.Text(range,distance,y-14.,21.,gold,84.,.5,true);
            }
        }
        void Keys(const Paint& screen,bool showMap,double scale)
        {
            Load();
            const Paint b=screen.Scaled(scale);
            // Right-align the separate keys. Q stays put when the map is hidden.
            double right=b.W-KeyInset/scale;
            const double top=b.H-KeyInset/scale-KeyHeight;
            const Color keyInk=Color::FromSRGBColor(FColor(18,32,37));
            const auto key=[&](const FString& hot,const FString& label){
                const Label* a=Find(hot);
                const Label* word=Find(label);
                const double width=KeyWidth(b,label),left=right-width;
                right=left-KeyGap;
                b.Box(left,top+3.,width,48.,Color(.002f,.007f,.009f,.17f),13.);
                b.Box(left,top,width,KeyHeight,Color(.28f,.34f,.35f,.45f),12.);
                b.Box(left+1.,top+1.,width-2.,45.,Color(.004f,.011f,.014f,.96f),11.);
                const double cap=left+8.;
                b.Box(cap,top+9.,32.,31.,Color::FromSRGBColor(FColor(183,197,196)),7.);
                b.Box(cap,top+7.,32.,31.,Color::FromSRGBColor(FColor(248,251,250)),7.);
                if(a&&word&&Ready()){
                    Stamp(b,*a,cap+(32.-a->Advance/256.)*.5,top+3.,keyInk);
                    Stamp(b,*word,left+51.,top+4.,Color::White);
                }else{
                    b.Text(hot,cap+16.,top+10.,19.,keyInk,28.,.5,true);
                    b.Text(label,left+51.,top+11.,19.,Color::White,width-67.,0.,true);
                }
            };
            key(TEXT("Q"),TEXT("포드"));
            if(showMap)key(TEXT("M"),TEXT("지도"));
            key(TEXT("T"),TEXT("튜토리얼"));
        }
    };
    GuideSheet RouteArt;

    TWeakObjectPtr<UProceduralMeshComponent> Directions;
    double LastPaint=-1.;
    void FloorDirections()
    {
        const bool show=State==Page::Game&&!Quiet&&!Close&&!Performing&&IsGoal&&
            Test.Phase==Stage::Entrance&&!Route.Line.IsEmpty()&&IsValid(Campus.Root);
        if(!show){
            if(Directions.IsValid())Directions->SetVisibility(false);
            LastPaint=-1.;
            return;
        }
        if(!Directions.IsValid()){
            auto* mesh=NewPart<UProceduralMeshComponent>(Campus.Root,V::ZeroVector);
            mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            mesh->SetGenerateOverlapEvents(false);
            mesh->SetCastShadow(false);
            mesh->SetMaterial(0,Campus.Palette[2]); // YardLamp uses linear RGB in UV1/2.
            mesh->RegisterComponent();
            Directions=mesh;
        }else if(LastPaint==Route.Checked)return;
        LastPaint=Route.Checked;
        // Real floor geometry keeps arrows behind doors, workers and the
        // player. Both rows flank the boots when looking straight ahead.
        FProcMeshSection part;
        auto triangle=[&](V a,V b,V c,FColor ink){
            const uint32 base=part.ProcVertexBuffer.Num();
            for(V point:{a,b,c}){
                auto& v=part.ProcVertexBuffer.AddDefaulted_GetRef();
                v.Position=point;v.Normal=V::UpVector;v.Color=ink;
                const Color tint=Color::FromSRGBColor(ink);
                v.UV1=V2(tint.R,tint.G)*.51;
                v.UV2=V2(tint.B*.51,1.);
                part.SectionLocalBox+=point;
            }
            part.ProcIndexBuffer.Add(base);
            part.ProcIndexBuffer.Add(base+2);
            part.ProcIndexBuffer.Add(base+1);
        };
        V from=Here-V(0.,0.,90.);
        double travelled=0.,next=82.;
        for(const V& to:Route.Line){
            const double distance=V::Dist2D(from,to);
            const V dir=(to-from).GetSafeNormal2D(),side(-dir.Y,dir.X,0.);
            if(distance>=52.){
                // Count backwards from the bend to hold the paint still.
                const double first=FMath::Fmod(distance-40.,155.);
                for(double d=first;d<distance&&travelled+d<=2050.;d+=155.){
                    if(travelled+d<next)continue;
                    const V at=from+(to-from)*(d/distance);
                    const int x=Route.GridX(at.X),y=Route.GridY(at.Y);
                    if(x<0||x>=Route.W||y<0||y>=Route.H)continue;
                    const int cell=Route.ID(x,y);
                    if(!Route.Cost(cell))continue;
                    next=travelled+d+104.;
                    V centre=Area.Origin+V(at.X,at.Y,Route.Z(cell)+3.5);
                    auto arrow=[&](V p,double size,FColor ink){
                        const V tip=p+dir*size,rear=p-dir*size*.68,notch=p-dir*size*.06;
                        triangle(tip,rear+side*size,notch,ink);
                        triangle(tip,notch,rear-side*size,ink);
                    };
                    if(Route.Marked(cell)){
                        for(double sign:{-1.,1.}){
                            const V p=centre+side*(sign*46.);
                            if(!Route.OnPath(p-Area.Origin))continue;
                            arrow(p,24.,FColor(5,89,62));
                            arrow(p+V(0.,0.,.6),19.,FColor(195,255,221));
                        }
                    }else arrow(centre,25.,FColor(26,215,136));
                }
            }
            from=to;travelled+=distance;
            if(travelled>=2050.)break;
        }
        Directions->SetVisibility(!part.ProcIndexBuffer.IsEmpty());
        if(!part.ProcIndexBuffer.IsEmpty())Directions->SetProcMeshSection(0,part);
    }

    void TravelGuide(const Paint& b)
    {
        if(!PC||!IsGoal||Close||Performing||Test.Phase!=Stage::Entrance)return;
        const bool routed=!Route.Line.IsEmpty();
        const double length=routed?Route.Length:V::Dist2D(Here,Goal);
        if(length<48.)return;
        // Objective resolves the next visible corner in the current site's
        // coordinate frame. Keep the full walking distance on the readout.
        const V aim=HasVia?Via:(routed?Route.Line.Last():Goal);
        const double yaw=PC->PlayerCameraManager?PC->PlayerCameraManager->GetCameraRotation().Yaw:Compass;
        const double turn=FMath::UnwindDegrees((aim-Here).Rotation().Yaw-yaw);
        FString title=Str(Arrival(),TEXT("text"),NameOf(Test.Current.Floor));
        const int end=title.Find(TEXT(" · "));
        if(end!=INDEX_NONE)title.LeftInline(end);
        title.ReplaceInline(TEXT("  "),TEXT(" "));
        if(!title.IsEmpty())RouteArt.Readout(b,title,length,turn,Now,Assigned(),Sizes.Route,Sizes.Shortcuts);
    }
