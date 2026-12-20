    // C01 option 8. Layout is in the same 1280 x 720 units as the HTML.
    // pack-route.cjs rasterises the actual embedded font and all seven SVG paths.
    struct GuideSheet
    {
        // Canvas is composited after the 3D scene. Test the animated player's
        // projected limbs so the route never paints over the worker. The
        // original path samples, headings and pulse phase stay unchanged.
        struct PlayerMask
        {
            struct Limb{V2 A,B; double Radius;};
            TArray<Limb,TInlineAllocator<16>> Limbs;
            void Project(const Paint& b,APlayerController* pc,ACharacter* player)
            {
                auto* mesh=player?player->GetMesh():nullptr;
                if(!mesh||!mesh->IsVisible()||!pc->PlayerCameraManager||pc->GetViewTarget()!=player)return;
                const APlayerCameraManager* camera=pc->PlayerCameraManager;
                const V right=FRotationMatrix(camera->GetCameraRotation()).GetUnitAxis(EAxis::Y);
                const V origin=player->GetActorLocation();
                V2 base,edge;
                if(!pc->ProjectWorldLocationToScreen(origin,base)||
                   !pc->ProjectWorldLocationToScreen(origin+right*10.,edge))return;
                const double scale=(base-edge).Size()/(10.*b.S);
                auto point=[&](FName bone,double z=0.){
                    V2 p;
                    if(!pc->ProjectWorldLocationToScreen(mesh->GetSocketLocation(bone)+V(0.,0.,z),p))return base/b.S;
                    return p/b.S;
                };
                auto limb=[&](V2 a,V2 end,double radius){Limbs.Add({a,end,radius*scale+2.});};
                const V2 belt=point(TEXT("belt")),neck=point(TEXT("head"));
                limb(neck,point(TEXT("head"),13.),15.);
                limb(belt,neck+(belt-neck)*.21,22.);
                auto side=[&](FName arm,FName sleeve,FName glove,FName thigh,FName shin,FName boot){
                    const V2 elbow=point(sleeve),knee=point(shin),foot=point(boot);
                    limb(point(arm),elbow,10.);
                    limb(elbow,point(glove,-4.),10.);
                    limb(point(thigh),knee,10.);
                    limb(knee,foot,8.5);
                    limb(foot,point(boot,-4.),9.);
                };
                side(TEXT("armL"),TEXT("sleeveL"),TEXT("gloveL"),TEXT("thighL"),TEXT("shinL"),TEXT("bootL"));
                side(TEXT("armR"),TEXT("sleeveR"),TEXT("gloveR"),TEXT("thighR"),TEXT("shinR"),TEXT("bootR"));
            }
            double Clearance(V2 p)const
            {
                double gap=1.e6;
                for(const auto& limb:Limbs){
                    const V2 nearPoint=FMath::ClosestPointOnSegment2D(p,limb.A,limb.B);
                    gap=FMath::Min(gap,(p-nearPoint).Size()-limb.Radius);
                }
                return gap;
            }
            double ClearAbove(double x,double half,double bottom)const
            {
                for(const auto& limb:Limbs){
                    if(x+half<FMath::Min(limb.A.X,limb.B.X)-limb.Radius||
                       x-half>FMath::Max(limb.A.X,limb.B.X)+limb.Radius)continue;
                    bottom=FMath::Min(bottom,FMath::Min(limb.A.Y,limb.B.Y)-limb.Radius);
                }
                return bottom;
            }
        };
        struct Label{uint32 X,Y,W,Advance;};
        static constexpr int Width=384,Height=1536;
        TStrongObjectPtr<UTexture2D> Image;
        TMap<uint32,Label> Labels;
        bool Read=false;
        double Last=-10.,Birth=0.;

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
        void Begin(double now)
        {
            if(!Read){
                Load();
                if(!Image.IsValid())UE_LOG(LogTemp,Warning,TEXT("SF_ROUTE_ART fallback"));
            }
            if(now-Last>.7||now<Last)Birth=now;
            Last=now;
        }
        // Invert the time component of CSS ease-in-out, cubic-bezier(.42,0,.58,1).
        static double EaseCSS(double x)
        {
            double t=x;
            for(int k=0;k<4;++k)
                t=FMath::Clamp(t-(t*(1.26+t*(-.78+.52*t))-x)/(1.26+t*(-1.56+1.56*t)),0.,1.);
            return t*t*(3.-2.*t);
        }
        double Opacity(int i)const
        {
            const double t=FMath::Fmod(Last-Birth+1.5-.14*i,1.5)/1.5;
            const double a=t<=.25?t/.25:t<.6?(.6-t)/.35:0.;
            return .62+.38*EaseCSS(a);
        }
        bool Ready()const{return Image.IsValid()&&Image->GetResource();}
        void Strip(const Paint& b,V2 centre,V2 right,V2 down,V2 from,V2 size,Color tint)const
        {
            const V2 a=centre-right-down,c=centre+right+down;
            const V2 uv(from.X/Width,from.Y/Height),end((from.X+size.X)/Width,(from.Y+size.Y)/Height);
            b.Facet(a,centre+right-down,c,tint,tint,tint,Image.Get(),uv,V2(end.X,uv.Y),end);
            b.Facet(a,c,centre-right+down,tint,tint,tint,Image.Get(),uv,end,V2(uv.X,end.Y));
        }
        void Mark(const Paint& b,int i,V2 at,V2 forward,Color color,const PlayerMask& mask)const
        {
            constexpr double sizes[]={1.,.8,.64,.5,.39,.3,.23};
            const double clearance=mask.Clearance(at),radius=46.*sizes[i];
            if(clearance<=-radius)return;
            color.A=float(Opacity(i));
            const V2 side(-forward.Y,forward.X);
            if(Ready()){
                const V2 from(double(i%4)*96.,1320.+double(i/4)*64.);
                if(clearance>=radius+4.)Strip(b,at,side*48.,-forward*32.,from,{96.,64.},color);
                else MaskedArrow(b,mask,at,side,-forward,from,color);
                return;
            }
            if(clearance<radius)return;
            const double z=sizes[i];
            const V2 top=at+forward*17.*z;
            for(double s:{-1.,1.}){
                const V2 p=at-forward*17.*z+side*(s*34.*z);
                b.Line(top.X,top.Y,p.X,p.Y,color,17.*z);
                b.Disc(p,8.5*z,color);
            }
            b.Disc(top,8.5*z,color);
        }
        // Only subdivide arrows that straddle the silhouette. Keep the same
        // UVs across the boots and the gaps between limbs, in one canvas batch.
        void MaskedArrow(const Paint& b,const PlayerMask& mask,V2 at,V2 side,V2 down,V2 from,Color ink)const
        {
            struct Vertex{V2 Point,UV;Color Tint;};
            constexpr int step=4,cols=96/step;
            Vertex grid[2][cols+1];
            TArray<FCanvasUVTri> tris;
            auto emit=[&](const Vertex& a,const Vertex& v,const Vertex& c){
                if(a.Tint.A+v.Tint.A+c.Tint.A<=0.f)return;
                auto& tri=tris.AddDefaulted_GetRef();
                tri.V0_Pos=a.Point;tri.V1_Pos=v.Point;tri.V2_Pos=c.Point;
                tri.V0_UV=a.UV;tri.V1_UV=v.UV;tri.V2_UV=c.UV;
                tri.V0_Color=a.Tint;tri.V1_Color=v.Tint;tri.V2_Color=c.Tint;
            };
            for(int j=0;j<=64/step;++j){
                auto& row=grid[j%2];
                const auto& prev=grid[1-j%2];
                for(int k=0;k<=cols;++k){
                    const V2 p=at+side*(k*step-48)+down*(j*step-32);
                    Color tint=ink;
                    tint.A*=float(FMath::Clamp((mask.Clearance(p)-1.)/3.,0.,1.));
                    row[k]={p*b.S,V2((from.X+k*step)/Width,(from.Y+j*step)/Height),tint};
                    if(k&&j){
                        emit(prev[k-1],prev[k],row[k]);
                        emit(prev[k-1],row[k],row[k-1]);
                    }
                }
            }
            if(!tris.IsEmpty()){
                FCanvasTriangleItem item(tris,Image->GetResource());
                item.BlendMode=SE_BLEND_Translucent;
                b.C->DrawItem(item);
            }
        }
        const Label* Find(const FString& caption)const{return Labels.Find(IdOf(caption));}
        void Stamp(const Paint& b,const Label& row,double x,double y,Color ink)const
        {
            const double fw=row.W*.5;
            Strip(b,{FMath::RoundToDouble(x)+fw,FMath::RoundToDouble(y)+22.},{fw,0.},{0.,22.},
                {double(row.X),double(row.Y)},{row.W*1.,44.},ink);
        }
        void Destination(const Paint& b,V2 pin,const FString& caption,const FString& range,Color gold,const PlayerMask& mask)const
        {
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
            if(!art)rw=b.Size(range,20.);
            const double width=FMath::RoundToDouble(nw+rw+50.);
            // Keep the caption, white stem and yellow pin on one axis,
            // including when a long name would cross the screen edge.
            constexpr double boxHeight=55.,lineWidth=3.;
            const double half=width*.5;
            pin.X=FMath::Clamp(pin.X,21.+half,b.W-21.-half);
            const double x=pin.X-half;
            const double limit=mask.ClearAbove(pin.X,half,b.H)-boxHeight-6.;
            const double top=FMath::Max(22.,FMath::Min3(pin.Y-138.,limit,b.H-211.));
            if(top>limit)return;
            const Color dark=Color::FromSRGBColor(FColor(12,22,25));
            const Color box(dark.R,dark.G,dark.B,.88f);
            const double bottom=top+boxHeight;
            pin.Y=FMath::Max(pin.Y,bottom+17.);
            const double end=mask.ClearAbove(pin.X,lineWidth,pin.Y);
            if(end>bottom+10.)b.Rect(pin.X-lineWidth*.5,bottom,lineWidth,end-bottom,Color::White);
            if(mask.Clearance(pin)>8.&&end==pin.Y){
                if(Ready())Strip(b,pin,{8.,0.},{0.,8.},{328.,1408.},{16.,16.},gold);
                else b.Disc(pin,6.,gold);
            }
            b.Box(x,top,width,boxHeight,box,9.);
            if(art){
                Stamp(b,*name,x+18.,top+8.,Color::White);
                double dx=x+32.+nw;
                for(const Label* row:digits){
                    Stamp(b,*row,dx,top+8.,gold);
                    dx+=row->Advance/256.;
                }
            }else{
                b.Text(caption,x+18.,top+11.,23.,Color::White,nw,0.,true);
                b.Text(range,x+32.+nw,top+14.,20.,gold,rw,0.,true);
            }
        }
        void Keys(const Paint& b,bool showMap)const
        {
            const auto key=[&](double left,const FString& hot,const FString& label){
                const double top=b.H-62.;
                const Label* a=Find(hot);
                const Label* word=Find(label);
                if(a&&word&&Ready()){
                    b.Box(left,top,32.,32.,Color::White,7.);
                    Stamp(b,*a,left+(32.-a->Advance/256.)*.5,top-4.,Color::FromSRGBColor(FColor(16,27,32)));
                    Stamp(b,*word,left+41.,top-3.,Color(.002f,.004f,.005f,.80f));
                    Stamp(b,*word,left+41.,top-5.,Color::White);
                }else{
                    b.Keycap(hot,left,top,32.,32.,b.Ink,Color::White);
                    b.ShadowText(label,left+41.,top+3.,19.,Color::White);
                }
            };
            if(showMap)key(b.W-201.,TEXT("M"),TEXT("지도"));
            key(b.W-106.,TEXT("Q"),TEXT("포드"));
        }
    };
    mutable GuideSheet RouteArt;
    // C01-8 applies only to travel between sites. A task retains its
    // own object markers. M still opens the full interactive site plan.
    void TravelGuide(const Paint& b)const
    {
        if(!PC||!IsGoal||Close||Performing||Test.Phase==Stage::Task)return;
        const V start=Here-V(0.,0.,90.);
        const bool routed=!Route.Line.IsEmpty();
        const V at=routed?Route.Line.Last():V(Goal.X,Goal.Y,start.Z);
        const double length=routed?Route.Length:V::Dist2D(start,at);
        const auto along=[&](double offset){
            V a=start;
            for(const V& v:Route.Line){
                const double size=V::Dist(a,v);
                if(size>.01&&offset<=size)return a+(v-a)*(offset/size);
                offset-=size;a=v;
            }
            if(!routed)return start+(at-start)*FMath::Clamp(offset/FMath::Max(length,1.),0.,1.);
            return a;
        };
        FString title=Str(Arrival(),TEXT("text"),NameOf(Test.Current.Floor));
        int end=title.Find(TEXT(" · "));
        if(end!=INDEX_NONE)title.LeftInline(end);
        title.ReplaceInline(TEXT("  "),TEXT(" "));
        GroundGuide(b,title,length,along);
    }
    template<class Sampler>
    void GroundGuide(const Paint& b,const FString& title,double length,const Sampler& along)const
    {
        if(!PC||length<48.||title.IsEmpty())return;
        RouteArt.Begin(Now);
        const Color gold=Color::FromSRGBColor(FColor(255,210,87));
        const FString range=Ito(FMath::Max(0,FMath::RoundToInt(length*.01)))+TEXT("m");
        const double w=b.W,h=b.H;
        const double yaw=PC->PlayerCameraManager?PC->PlayerCameraManager->GetCameraRotation().Yaw:Compass;
        // Preserve the reference's screen-space rhythm through FoV changes.
        // Only the heading and bends come from the actual navigation path.
        {
            constexpr double px[]={640.,640.,639.,637.,635.,633.,632.};
            constexpr double py[]={598.,528.,470.,422.,384.,354.,330.};
            constexpr double s[]={0.,96.,218.,373.,577.,826.,1130.,1520.};
            const auto direction=[&](double from,double to,double fallback){
                const V step=along(FMath::Min(length,to))-along(FMath::Min(length,from));
                if(step.SizeSquared2D()<9.)return fallback;
                const double a=FMath::UnwindDegrees(step.Rotation().Yaw-yaw);
                // A small lateral offset at the gate still uses the same straight
                // pedestrian lane. Ease into actual bends instead of flickering.
                return a*FMath::Clamp((FMath::Abs(a)-12.)/10.,0.,1.);
            };
            const double turn=direction(0.,185.,0.);
            const bool first=Flag(P,TEXT("FirstPerson"));
            GuideSheet::PlayerMask mask;
            if(!first)mask.Project(b,PC,Cast<ACharacter>(P));
            const double pitch=FRotator::NormalizeAxis(PC->GetControlRotation().Pitch);
            const double level=pitch< -14.?FMath::Max(-85.,(pitch+14.)*2.):
                pitch> -4.?FMath::Min(65.,(pitch+4.)*3.):0.;
            V2 pin(w*.5-8.,h-412.+level);
            if(FMath::Abs(turn)>108.){
                const double side=turn<0.?-1.:1.;
                pin=V2(side<0.?64.:w-64.,h*.485);
                RouteArt.Mark(b,2,pin+V2(0.,42.),V2(side,0.),gold,mask);
            }else{
                // Preserve the original left-turn lane and straight-ahead axis.
                const bool leftLane=!first&&turn< -26.;
                V2 point(w*.5-(leftLane?212.:0.),h-122.+level);
                double previous=turn;
                const auto vectorAt=[](double deg){
                    const double a=FMath::DegreesToRadians(deg);
                    return V2(FMath::Sin(a),-FMath::Cos(a));
                };
                V2 centers[7],directions[7];
                int count=0;
                double offset=0.;
                for(int i=0;i<7;++i){
                    const double a=direction(s[i],s[i+1],previous);
                    const double bend=i?FMath::FindDeltaAngleDegrees(previous,a):0.;
                    const double angle=previous+FMath::Clamp(bend,-54.,54.);
                    V2 dir=vectorAt(angle);
                    if(i){
                        const V2 next=vectorAt(FMath::Clamp((angle+previous)*.5,-83.,83.));
                        point+=next*(py[i-1]-py[i])+V2(px[i]-px[i-1],0.);
                    }
                    if(point.Y>h-42.||point.X<33.||point.X>w-33.)break;
                    centers[i]=point;directions[i]=dir;++count;
                    if(!first){
                        const double boundary=leftLane?1068.-px[i]:px[i];
                        if(leftLane)offset=FMath::Min(offset,w*.5+boundary-640.-point.X);
                        else offset=FMath::Max(offset,w*.5+boundary-640.-point.X);
                    }
                    previous=angle;
                    if(i>=1&&length<=s[i+1]&&length<245.)break;
                }
                // Apply the original single offset to all seven samples.
                for(int j=0;j<count;++j){
                    const V2 at=centers[j]+V2(offset,0.);
                    RouteArt.Mark(b,j,at,directions[j],gold,mask);
                    pin=at+V2(0.,-22.);
                }
            }
            RouteArt.Destination(b,pin,title,range,gold,mask);
            return;
        }
    }
