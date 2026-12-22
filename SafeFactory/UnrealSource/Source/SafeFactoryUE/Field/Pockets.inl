    void ToolImage(const Paint& b,int icon,V2 center,double width)
    {
        if(icon<0)return;
        if(!ToolIcons.IsValid())ToolIcons=Area.Res.Picture(TEXT("HandTools.png"));
        if(!ToolIcons.IsValid())return;
        b.C->K2_DrawTexture(ToolIcons.Get(),(center-V2(width*.5,width*.5))*b.S,V2(width,width)*b.S,
                             {double(icon%7)/7.,double(icon/7)/6.},{1./7.,1./6.},b.White,BLEND_Translucent);
    }
    void DrawSlots(const Paint& b)
    {
        if(!Test.Active()||Quiet)return;
        if(State!=Page::Game&&State!=Page::Reason)return;
        RefreshSlots();
        MarkerBrush brush{b,PC,Area.Origin,{},MarkerTag};
        const double left=(b.W-330.)*.5,y=b.H-77.;
        for(int i=0;i<4;++i){
            bool filled=Slots.IsValidIndex(i);
            auto item=filled?Object(Slots[i].Token):JO();
            bool selected=filled&&Slots[i].Token==ActiveSlot;
            V2 mid(left+39.+84.*i,y+32.);
            auto line=selected?b.Gold:Color(.57f,.72f,.77f,.71f);
            brush.RoundBox(mid+V2(1.,2.),80.,66.,10.,Color(.0f,.02f,.03f,.24f));
            brush.RoundBox(mid,78.,64.,10.,line);
            brush.RoundBox(mid,selected?74.:76.,selected?60.:62.,9.,
                filled?Color(.019f,.033f,.042f,.95f):Color(.024f,.046f,.06f,.75f));
            b.Text(Ito(i+1),mid.X-32.,y+4.,11.4,selected?b.Gold:b.Fog);
            if(!item)continue;
            ToolImage(b,Num(item,TEXT("icon"),-1),mid-V2(0.,8.1),37.);
            b.Center(Str(item,TEXT("name")),mid.X,y+44.,12.2,b.White,69.);
            if(Slots[i].Amount>1){
                b.Rect(mid.X+13,y+5,22,17,b.Teal);
                b.Center(TEXT("×")+Ito(Slots[i].Amount),mid.X+24,y+5.5,12.,b.White);
            }
        }
    }
    // The object itself and the work to be done use the same type face.
    // Readiness still controls interaction, independently of marker colour.
    static FString ActionCaption(const JO& x,int count)
    {
        const FString verb=Str(x,TEXT("verb"));
        if(verb==TEXT("희석제 통 넣기"))
            return count>1?TEXT("희석제 통 ")+Ito(count)+TEXT("개 보관"):FString(TEXT("희석제 통 보관"));
        if(verb==TEXT("안전콘 놓기"))return TEXT("안전콘 설치");
        if(verb==TEXT("난로 앞 울타리 펼치고 양쪽 고정하기"))return TEXT("울타리 설치");
        return verb.IsEmpty()?Str(x,TEXT("label")):verb;
    }
    struct LabelBox { V2 World,Title; double Half,HalfHeight; };
    TArray<LabelBox,TInlineAllocator<22>> Tags;
    // Keep the offset from the projected object, never a stale world position.
    struct LabelTrack {
        V2 Anchor=V2::ZeroVector,Offset=V2::ZeroVector,Goal=V2::ZeroVector;
        double Seen=-10.,Blocked=-1.;
    };
    TArray<LabelTrack,TInlineAllocator<22>> LabelTracks;
    void DrawObjectMarks(const Paint& b,const FBox2D& arrow)
    {
        if(!InField()||Performing||State!=Page::Game||Quiet)return;
        MarkerBrush brush{b,PC,Area.Origin,{},MarkerTag};
        const V2 pointer(b.W*.5,b.H*.5);
        const Color yellow=Color::FromSRGBColor(FColor(255,218,103));
        const Color dark(.005f,.009f,.012f,.86f);
        constexpr double radius=10.;
        bool highlighted=false;
        // Stable token order prevents aim and distance changes from moving
        // every other label. Gameplay still selects the nearest usable item.
        LabelTracks.SetNum(Parts().Num());
        TArray<int,TInlineAllocator<22>> visible;
        TArray<V2,TInlineAllocator<22>> pins;
        for(int i=0;i<Parts().Num();i++){
            const auto item=Object(i);
            if(!VisibleObject(item))continue;
            visible.Add(i);
            V2 pin;
            if(V::Dist2D(Here,Pos(item))<=1580.&&brush.Project(Pos(item),pin))pins.Add(pin);
        }
        FBox2D prompt(ForceInit);
        const auto action=NearbyAction();
        V2 dot;
        if(!action.Verb.IsEmpty()&&brush.Project(action.Anchor,dot)){
            const double row=FMath::Min(334.,FMath::Max(b.Size(action.Title,20.),b.Size(action.Verb,32.)+(action.CanPress?54.:0.)));
            const double left=dot.X+80.+row>b.W-25.?dot.X-80.-row:dot.X+80.;
            const double y=FMath::Clamp(dot.Y,dot.X>b.W-625.?187.:140.,b.H-202.);
            prompt=FBox2D(V2(left-6.,y-54.),V2(left+row+6.,y+30.));
        }
        // Two cans can share one cabinet. Group only equal actions on the
        // same fitting, retaining the actual socket when carrying a can.
        int grouped=0;
        for(int i:visible){
            if(grouped&Tile(i))continue;
            const auto x=Object(i);
            const bool pick=Pick(x),near=CanReach(x);
            bool current=i==Aim;
            V spot=Pos(x);
            int count=1;
            if(!pick&&Source(x)>=0){
                for(int j:visible){
                    if(j==i||(grouped&Tile(j)))continue;
                    const auto other=Object(j);
                    if(Pick(other)||Source(other)<0||Num(x,TEXT("group"))!=Num(other,TEXT("group"))||
                       Str(x,TEXT("label"))!=Str(other,TEXT("label"))||Str(x,TEXT("verb"))!=Str(other,TEXT("verb"))||
                       V::DistSquared(Pos(x),Pos(other))>100.*100.)continue;
                    grouped|=Tile(j);
                    ++count;
                    if(j==Aim){spot=Pos(other);current=true;}
                    else if(!current)spot+=(Pos(other)-spot)/double(count);
                }
            }
            const double distance=V::Dist2D(Here,spot);
            if(distance>1580.)continue;
            V2 loc;
            if(!brush.Project(spot,loc)||loc.X<14.||loc.X>b.W-14.||loc.Y<Sizes.ObjectiveHeight()+7.||loc.Y>b.H-84.)continue;
            const Color tone=pick?Color::White:yellow;
            const bool merged=current&&arrow.bIsValid&&arrow.ExpandBy(radius+2.).IsInside(loc);
            if(!merged){
                PlayerMask.Region+=FBox2D(loc-V2(12.,12.),loc+V2(12.,12.));
                const Color rim(0.f,0.f,0.f);
                brush.Ring(loc,radius+1.,4.,rim);
                brush.Ring(loc,radius,2.,tone);
                brush.Circle(loc,4.8,rim);
                brush.Circle(loc,3.8,tone);
            }
            auto& track=LabelTracks[i];
            const double age=Now-track.Seen;
            const bool keep=age>=0.&&age<.35&&V2::DistSquared(track.Anchor,loc)<180.*180.;
            if(distance>(keep?1030.:963.)&&!current)continue;
            const FString word=pick?Str(x,TEXT("label")):ActionCaption(x,count);
            const double box=pick?Sizes.WhiteBox:Sizes.YellowBox;
            const double font=18.*(pick?Sizes.WhiteText:Sizes.YellowText);
            const double height=FMath::Max(43.*box,1.35*font+6.*box);
            const double w=FMath::Clamp(b.Size(word,font)+40.*box,130.*box,354.*FMath::Max(box,font/18.));
            const double gap=36.+w*.5;
            const double side=loc.X<b.W*.5?-1.:1.;
            const V2 offsets[]={V2(side*62.,-122.),V2(-side*62.,-122.),V2(0.,-174.),
                V2(side*gap,-72.),V2(-side*gap,-72.),V2(side*gap,66.),V2(-side*gap,66.),
                V2(0.,-67.),V2(0.,96.),V2(side*gap,-164.),V2(-side*gap,-164.),
                V2(side*gap,0.),V2(-side*gap,0.),V2(0.,-222.),V2(0.,151.)};
            const V2 border(w*.5+6.,height*.5+5.);
            // Don't run a new leader through a label already on the screen,
            // or place a new label across an existing leader.
            auto crosses=[](V2 start,V2 end,V2 center,double half,double halfHeight){
                const V2 delta=end-start;
                double lo=0.,hi=1.;
                auto clip=[&](double origin,double step,double extent){
                    if(FMath::Abs(step)<.001)return FMath::Abs(origin)<=extent;
                    const double a=(-extent-origin)/step,c=(extent-origin)/step;
                    lo=FMath::Max(lo,FMath::Min(a,c));
                    hi=FMath::Min(hi,FMath::Max(a,c));
                    return lo<=hi;
                };
                return clip(start.X-center.X,delta.X,half+3.)&&clip(start.Y-center.Y,delta.Y,halfHeight+3.5);
            };
            auto fit=[&](V2 p){
                return V2(FMath::Clamp(p.X,border.X+4.,b.W-border.X-4.),
                          FMath::Clamp(p.Y,Sizes.ObjectiveHeight()+9.5+height*.5,b.H-90.5-height*.5));
            };
            auto clear=[&](V2 p){
                if(FMath::Abs(p.X-loc.X)<border.X+10.&&FMath::Abs(p.Y-loc.Y)<border.Y+10.)return false;
                if(p.X+border.X>b.W-25.-249.*Sizes.Shortcuts&&p.Y+height*.5>b.H-128.5)return false;
                if(FMath::Abs(p.X-MarkerTag.X)<w*.5+218.&&FMath::Abs(p.Y-MarkerTag.Y)<height*.5+49.5)return false;
                const FBox2D bounds(p-border,p+border);
                if((arrow.bIsValid&&arrow.Intersect(bounds))||(prompt.bIsValid&&prompt.Intersect(bounds)))return false;
                // Reserve later pins too, so an early label cannot cover a nearby item.
                for(const V2& pin:pins)
                    if(FMath::Abs(p.X-pin.X)<w*.5+16.&&FMath::Abs(p.Y-pin.Y)<height*.5+14.)return false;
                for(const auto& a:Tags){
                    if((FMath::Abs(p.X-a.Title.X)<w*.5+a.Half+10.&&FMath::Abs(p.Y-a.Title.Y)<height*.5+a.HalfHeight+8.)||
                       (FMath::Abs(p.X-a.World.X)<w*.5+16.&&FMath::Abs(p.Y-a.World.Y)<height*.5+14.)||
                       crosses(loc,p,a.Title,a.Half,a.HalfHeight)||crosses(a.World,a.Title,p,w*.5,height*.5)){
                        return false;
                    }
                }
                return true;
            };
            // A brief contact with another leader should not swap sides.
            V2 target=fit(loc+track.Goal);
            if(!keep||clear(target))track.Blocked=-1.;
            else if(track.Blocked<0.)track.Blocked=Now;
            if(!keep||(track.Blocked>=0.&&Now-track.Blocked>=.10)){
                double best=1.e12;
                auto consider=[&](V2 candidate){
                    const V2 p=fit(candidate);
                    if(V2::DistSquared(p,loc)>260.*260.)return;
                    double cost=keep?V2::DistSquared(p,loc+track.Offset):V2::DistSquared(p,candidate);
                    if(keep){
                        const V2 from=loc+track.Offset;
                        for(const auto& a:Tags)
                            if(crosses(from,p,a.Title,w*.5+a.Half,a.HalfHeight))cost+=260.*260.;
                    }
                    if(cost<best&&clear(p)){target=p;best=cost;}
                };
                // Slide a little before trying a different side of the object.
                if(keep)for(double n:{24.,52.,84.}){
                    const V2 from=loc+track.Offset;
                    consider(from+V2(n,0.));consider(from-V2(n,0.));
                    consider(from+V2(0.,n));consider(from-V2(0.,n));
                }
                for(const V2& d:offsets){
                    consider(loc+d);
                    if(best==0.)break;
                }
                if(best==1.e12){
                    for(double y:{-106.,-55.,55.,106.,-158.,158.,-209.,209.})
                        for(double dx:{0.,40.,-40.,86.,-86.,134.,-134.,182.,-182.})
                            consider(loc+V2(side*dx,y));
                }
                if(best==1.e12){
                    if(!keep||Now-track.Blocked>.28)continue;
                }else{
                    track.Goal=target-loc;
                    track.Blocked=-1.;
                }
            }
            V2 at=target;
            if(keep){
                const V2 from=loc+track.Offset;
                const double dt=FMath::Clamp(age,0.,.05);
                const V2 change=target-from;
                const double length=change.Size();
                if(length>.5)
                    at=fit(from+change*FMath::Min(1.-FMath::Exp(-16.*dt),440.*dt/length));
                // Keep text boxes apart while easing past the screen edge.
                for(const auto& a:Tags){
                    const V2 delta=at-a.Title;
                    const double dx=w*.5+a.Half+2.-FMath::Abs(delta.X);
                    const double separation=height*.5+a.HalfHeight;
                    const double dy=separation+2.-FMath::Abs(delta.Y);
                    if(dx<=0.||dy<=0.)continue;
                    const V2 last=from-a.Title;
                    if(FMath::Abs(last.X)-w*.5-a.Half>FMath::Abs(last.Y)-separation)
                        at=fit(V2(a.Title.X+(last.X<0.?-1.:1.)*(w*.5+a.Half+2.),at.Y));
                    else
                        at=fit(V2(at.X,a.Title.Y+(last.Y<0.?-1.:1.)*(separation+2.)));
                }
            }
            track.Anchor=loc;track.Offset=at-loc;track.Seen=Now;
            const double hitRadius=near?(pick?46.:35.):19.;
            const bool hover=V2::Distance(pointer,loc)<hitRadius||
                (FMath::Abs(pointer.X-at.X)<w*.5&&FMath::Abs(pointer.Y-at.Y)<height*.5);
            const V2 dir=(at-loc).GetSafeNormal();
            if(!merged&&(FMath::Abs(at.X-loc.X)>border.X+radius||FMath::Abs(at.Y-loc.Y)>border.Y+radius)){
                const V2 start=loc+dir*(radius+1.);
                const V2 end=at-dir*(1./FMath::Max(FMath::Abs(dir.X)/(w*.5-5.),FMath::Abs(dir.Y)/(height*.5-5.)));
                b.Line(start.X,start.Y,end.X,end.Y,tone,1.7);
            }
            const double edge=hover?2.5:1.7;
            brush.RoundBox(at+V2(0.,2.),w+2.,height+2.,10.*box+1.,Color(0,0,0,.29f));
            brush.RoundBox(at,w,height,10.*box,tone);
            brush.RoundBox(at,w-2.*edge,height-2.*edge,10.*box-edge,pick?dark:Color(.021f,.017f,.006f,.95f));
            b.Center(word,at.X,at.Y-font*.67,font,tone,w-20.*box);
            PlayerMask.Region+=FBox2D(at-border,at+border);
            Tags.Add({loc,at,w*.5,height*.5});
            highlighted|=hover;
        }
        if(!Cursor&&!Tags.IsEmpty()){
            brush.Circle(pointer,4.2,b.Ink);
            brush.Circle(pointer,2.6,highlighted?b.Gold:b.White);
        }
    }
    void ObjectStrip(const Paint& b)
    {
        const JO x=Object(Chosen);
        if(!x||Quiet)return;
        auto hint=Str(x,TEXT("hint"));
        if(hint.IsEmpty())hint=Str(x,TEXT("label"));
        const auto expert=Str(x,TEXT("expert"));
        if(!expert.IsEmpty())hint=expert+TEXT("    ·    ")+hint;
        if(!Move.Caption.IsEmpty())hint=Move.Caption;
        double width=FMath::Clamp(FMath::Max(b.Size(hint,15.)+66.,b.Size(Str(x,TEXT("verb")),21.)+70.),376.,742.);
        double y=b.H-111.,x0=(b.W-width)*.5;
        const bool done=Move.Committed>=0.;
        const auto action=Move.Aligned?Str(x,TEXT("verb")):TEXT("작업 위치로 이동");
        b.Rect(x0,y,width,83,b.Ink);
        b.Rect(x0,y,4,83,b.Gold);
        b.Center(action,b.W*.5,y+10.,21.,b.White,width-38.);
        const auto result=Str(x,TEXT("result"));
        b.Center(done&&!result.IsEmpty()?result:hint,b.W*.5,y+46.,15.,done?b.Mint:b.Fog,width-37.);
        b.Progress(x0,y+80,width,Move.Aligned?(Now-MotionStart)/Move.Length:0.,b.Mint);
    }
    void ObjectHint(const Paint& b)
    {
        if(!InField()||Performing||State!=Page::Game||Quiet)return;
        if(!Close||Aim<0)return;
        const JO x=Object(Aim);
        const bool ready=ReadyFor(x);
        FString label;
        if(ready){
            label=TEXT("두 번    ")+Str(x,TEXT("verb"));
        }else if(Source(x)>=0&&!Held(Source(x))){
            label=Str(Object(Source(x)),TEXT("where"))+TEXT("에서 ")+Str(x,TEXT("name"))+TEXT(" 집기");
        }else{
            const int miss=Test.Missing(Num(x,TEXT("bit")));
            const int need=Num(x,TEXT("depend"))&~Test.Current.Placed;
            if(miss)label=TEXT("먼저    ")+Missing(miss);
            else for(int j=0;j<Parts().Num();j++)if(need&Tile(j)){
                label=TEXT("먼저    ")+Str(Object(j),TEXT("verb"));break;
            }
        }
        if(label.IsEmpty())return;
        double w=FMath::Clamp(b.Size(label,16.)+(ready?83.:50.),229.,581.),y=b.H-124.;
        if(ready){
            b.Rect((b.W-w)*.5,y-9.,w,54.,b.Ink);
            b.Interaction(label,b.W*.5,y+18.,w-28.,b.White);
            return;
        }
        b.Rect((b.W-w)*.5,y,w,36.,b.Ink);
        b.Center(label,b.W*.5,y+6.,16.,b.White,w-24.);
    }
