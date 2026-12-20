    void ToolImage(const Paint& b,int icon,V2 center,double width)
    {
        if(icon<0)return;
        if(!ToolIcons.IsValid())ToolIcons=Area.Res.Picture(TEXT("HandTools.png"));
        if(!ToolIcons.IsValid())return;
        b.C->K2_DrawTexture(ToolIcons.Get(),(center-V2(width*.5,width*.5))*b.S,V2(width,width)*b.S,
                             {double(icon%7)/7.,double(icon/7)/6.},{1./7.,1./6.},b.White,BLEND_Translucent);
    }
    V2 Pointed()const
    {
        float x=0.f,y=0.f;
        if(!Cursor)return AimPoint;
        if(!PC->GetMousePosition(x,y))return V2(-240.,-240.);
        return V2(x,y)/UiScale;
    }
    void DrawSlots(const Paint& b)
    {
        if(!Test.Active()||Quiet)return;
        if(State!=Page::Game&&State!=Page::Reason)return;
        RefreshSlots();
        MarkerBrush brush{b,PC,Area.Origin,{},MarkerTag};
        const double left=(b.W-330.)*.5,y=b.H-77.;
        SlotOrigin=V2(left,y);UiScale=b.S;
        V2 pos=Pointed();
        if(InField()&&State==Page::Game&&!Performing){
            b.Keycap(TEXT("Tab"),left-151.,y+17.,44.,30.,b.Ink,b.White);
            b.ShadowText(PointMode?TEXT("시선 이동"):TEXT("커서 선택"),left-96.,y+21.,16.,b.White,86.,0.);
        }
        for(int i=0;i<4;++i){
            bool filled=Slots.IsValidIndex(i);
            auto item=filled?Object(Slots[i].Token):JO();
            bool selected=filled&&Slots[i].Token==ActiveSlot;
            bool hover=filled&&SlotFor(pos)==Slots[i].Token;
            V2 mid(left+39.+84.*i,y+32.);
            auto line=selected?b.Gold:hover?b.Mint:Color(.57f,.72f,.77f,.71f);
            brush.RoundBox(mid+V2(1.,2.),80.,66.,10.,Color(.0f,.02f,.03f,.24f));
            brush.RoundBox(mid,78.,64.,10.,line);
            brush.RoundBox(mid,selected||hover?74.:76.,selected||hover?60.:62.,9.,
                filled?Color(.019f,.033f,.042f,.95f):Color(.024f,.046f,.06f,.75f));
            brush.Flush();
            b.Text(Ito(i+1),mid.X-32.,y+4.,11.4,selected?b.Gold:b.Fog);
            if(!item)continue;
            ToolImage(b,Num(item,TEXT("icon"),-1),mid-V2(0.,8.1),37.);
            b.Center(Str(item,TEXT("name")),mid.X,y+44.,12.2,b.White,69.);
            if(Slots[i].Amount>1){
                b.Rect(mid.X+13,y+5,22,17,b.Teal);
                b.Center(TEXT("×")+Ito(Slots[i].Amount),mid.X+24,y+5.5,12.,b.White);
            }
        }
        if(Drag>=0&&V2::DistSquared(DragOrigin,pos)>144.)
            ToolImage(b,Num(Object(Drag),TEXT("icon"),-1),pos,47.);
    }
    void DrawObjectMarks(const Paint& b)
    {
        Tags.Reset();
        if(!InField()||Performing||State!=Page::Game||Quiet)return;
        MarkerBrush brush{b,PC,Area.Origin,{},MarkerTag};
        AimPoint=V2(b.W*.5,b.H*.5);
        const V2 pointer=Pointed();
        TArray<int,TInlineAllocator<22>> sorted;
        for(int i=0;i<Parts().Num();i++)if(VisibleObject(Object(i)))sorted.Add(i);
        auto rank=[&](int i){
            JO x=Object(i);
            return i==Aim?-99999.:V::Dist2D(Here,Pos(x))+(ReadyFor(x)?0.:940.);
        };
        sorted.Sort([&](int i,int k){return rank(i)<rank(k);});
        for(int i:sorted){
            const auto x=Object(i);
            const bool pick=Pick(x),near=CanReach(x),enabled=ReadyFor(x);
            const V spot=Pos(x);
            const double distance=V::Dist2D(Here,spot);
            if(distance>1580.||(!enabled&&!near&&distance>470.))continue;
            V2 loc;
            if(!brush.Project(spot,loc)||loc.X<14||loc.X>b.W-14.||loc.Y<14.||loc.Y>b.H-84.)continue;
            const bool current=i==Aim;
            const bool packed=Source(x)>=0&&Held(Source(x));
            const Color tone=!enabled?Color(.44f,.56f,.58f):pick?b.Gold:packed?b.Mint:Color(1.f,.283f,.044f);
            const double circ=near?13.:current?11.:7.25;
            const double rad=circ+1.68*FMath::Sin(Now*4.+i*.55);
            brush.Circle(loc,rad+2.,Color(.002f,.014f,.021f,.66f));
            brush.Circle(loc,rad,tone);
            brush.Circle(loc,rad*.75,Color(.005f,.012f,.025f,.84f));
            if(!pick&&enabled){
                b.Line(loc.X-rad*.41,loc.Y,loc.X+rad*.41,loc.Y,tone,1.96);
                b.Line(loc.X,loc.Y-rad*.41,loc.X,loc.Y+rad*.41,tone,1.96);
            }else brush.Circle(loc,rad*.39,tone);
            if(distance>963.&&!current)continue;
            bool covered=false;
            if(!pick&&!enabled)for(auto& a:Tags)if(V2::DistSquared(a.World,loc)<52.*52.){covered=true;break;}
            if(covered)continue;
            FString word=Str(x,TEXT("label"));
            if(pick)word=TEXT("집기   ")+word;
            else if(!enabled&&Source(x)>=0&&!packed)word+=TEXT("   ·   ")+Str(x,TEXT("name"));
            else if(packed)word=Str(x,TEXT("name"))+TEXT("   →   ")+word;
            const double font=current||near?15.:13.3;
            const double w=FMath::Clamp(b.Size(word,font)+24.,67.,247.);
            V2 at=loc-V2(0.,41.);
            const double gap=22.+w*.5;
            const V2 offsets[]={V2(0.,-45.),V2(gap,-28.),V2(-gap,-28.),V2(gap,18.),V2(-gap,18.),V2(0.,-88.),V2(0.,49.),
                               V2(gap,-69.),V2(-gap,-69.),V2(0.,-128.),V2(gap,58.),V2(-gap,58.)};
            bool ok=false;
            for(auto d:offsets){
                V2 p=loc+d;
                if(p.X<w*.5+9.||p.X>b.W-w*.5-9.||p.Y<23.||p.Y>b.H-109.||
                   (p.X-w*.5<441.&&p.Y<181.)||(p.X+w*.5>b.W-261.&&p.Y>b.H-246.))continue;
                if(FMath::Abs(p.X-MarkerTag.X)<w*.5+139.&&p.Y>MarkerTag.Y-52.&&p.Y<MarkerTag.Y+99.)continue;
                bool hit=false;
                for(auto& a:Tags){
                    if(FMath::Abs(p.X-a.Title.X)<w*.5+a.Half+9. && FMath::Abs(p.Y-a.Title.Y)<36.)hit=true;
                    if(FMath::Abs(p.X-a.World.X)<w*.5+14. && FMath::Abs(p.Y-a.World.Y)<29.)hit=true;
                }
                if(!hit){at=p;ok=true;break;}
            }
            if(!ok&&!near&&!current)continue;
            if(!ok){
                at.X=FMath::Clamp(at.X,w*.5+8.,b.W-w*.5-8.);
                at.Y=FMath::Clamp(at.Y,179.,b.H-109.);
            }
            const double hitRadius=near?(pick?46.:35.):19.;
            bool hover=V2::Distance(pointer,loc)<hitRadius||(FMath::Abs(pointer.X-at.X)<w*.5&&FMath::Abs(pointer.Y-at.Y)<17.);
            V2 dir=(at-loc).GetSafeNormal();
            b.Line(loc.X+dir.X*rad,loc.Y+dir.Y*rad,at.X,at.Y,tone,1.45);
            brush.CardAt(at,w,30.,hover?b.White:tone,false);
            b.Center(word,at.X,at.Y-font*.67,font,hover?b.White:tone,w-14.);
            Tags.Add({i,loc,at,w*.5,hitRadius,near});
        }
        if(!Cursor&&!Tags.IsEmpty()){
            const int hit=Hover(AimPoint);
            brush.Circle(AimPoint,4.2,b.Ink);
            brush.Circle(AimPoint,2.6,hit>=0?b.Gold:b.White);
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
        int h=PointTarget(Pointed());
        const bool reachable=h>=0;
        if(h<0&&Close)h=Aim;
        FString label;
        bool keyboard=false;
        if(h>=0){
            const JO x=Object(h);
            if(!CanReach(x))label=Str(x,TEXT("label"))+TEXT(" 가까이로 이동");
            else if(!ReadyFor(x)&&Source(x)>=0&&!Held(Source(x)))label=Str(Object(Source(x)),TEXT("where"))+TEXT("에서 ")+Str(x,TEXT("name"))+TEXT(" 집기");
            else if(!ReadyFor(x)){
                const int miss=Test.Missing(Num(x,TEXT("bit")));
                const int need=Num(x,TEXT("depend"))&~Test.Current.Placed;
                if(miss)label=TEXT("먼저    ")+Missing(miss);
                else for(int j=0;j<Parts().Num();j++)if(need&Tile(j)){
                    label=TEXT("먼저    ")+Str(Object(j),TEXT("verb"));break;
                }
            }
            else{
                // Keyboard activation targets Aim, while the mouse may be over
                // a different prop. Never label that prop with a false shortcut.
                keyboard=Close&&h==Aim;
                label=keyboard?(reachable?TEXT("두 번   /   더블클릭    "):TEXT("두 번    "))+Str(x,TEXT("verb")):
                    TEXT("더블클릭    ")+Str(x,TEXT("verb"));
            }
        }else if(Cursor)label=TEXT("더블클릭   집기 · 설치     /     우클릭   시선 이동");
        if(label.IsEmpty())return;
        double w=FMath::Clamp(b.Size(label,16.)+(keyboard?83.:50.),229.,581.),y=b.H-124.;
        if(keyboard){
            b.Rect((b.W-w)*.5,y-9.,w,54.,b.Ink);
            b.Interaction(label,b.W*.5,y+18.,w-28.,b.White);
            return;
        }
        b.Rect((b.W-w)*.5,y,w,36.,b.Ink);
        b.Center(label,b.W*.5,y+6.,16.,b.White,w-24.);
    }
