    // Slate retains keyboard focus and Korean IME composition. The portrait
    // is the live companion in the world, centred in the same 1280x720 frame.
    TSharedPtr<SWidget> PodPanel,PodHome,PodAnswer;
    TWeakObjectPtr<UGameViewportClient> PodViewport;
    FButtonStyle PodQuestionStyle,PodSendStyle;
    TSharedPtr<SEditableText> PodField;
    TSharedPtr<SScrollBox> PodLog;
    TSharedPtr<STextBlock> PodCost,PodScore;
    using WidgetRef=TSharedRef<SWidget>;
    static const FSlateBrush* PodFill(){return FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));}
    static Color PodRGB(uint32 rgb){return Color::FromSRGBColor(FColor(uint8(rgb>>16),uint8(rgb>>8),uint8(rgb)));}
    static Color PodIce(){return PodRGB(0x98f0fc);}
    static Color PodInk(){return PodRGB(0xf3f8ff);}
    static Color PodMuted(){return PodRGB(0xb8cbe2);}
    static Color PodNavy(){return PodRGB(0x0e2139);}
    FSlateRoundedBoxBrush PodPaperBrush{Color(.0045f,.014f,.039f,.966f),24.f,PodRGB(0x47738e),2.f};
    FSlateRoundedBoxBrush PodTagBrush{PodRGB(0x1d3955),9.f};
    FSlateRoundedBoxBrush PodEscBrush{PodRGB(0x224763),6.f,PodRGB(0x476985),1.f};
    FSlateRoundedBoxBrush PodInputBrush{PodNavy(),11.f,PodRGB(0x3a5878),1.8f};
    static WidgetRef PodText(const FString& text,int pt,Color color,bool bold=false,double wrap=0.)
    {
        auto font=FCoreStyle::GetDefaultFontStyle(bold?TEXT("Bold"):TEXT("Regular"),pt);
        font.LetterSpacing=bold?-49:-24;
        if(bold&&pt>=23){font.OutlineSettings.OutlineSize=1;font.OutlineSettings.OutlineColor=color;}
        // The packaged Korean fallback has no separate bold face at small sizes.
        return SNew(STextBlock).Text(FText::FromString(text)).Font(font)
            .ShadowOffset(bold&&pt<23?FVector2D(.65,0.):FVector2D::ZeroVector).ShadowColorAndOpacity(color)
            .ColorAndOpacity(color).WrapTextAt(float(wrap)).LineHeightPercentage(1.05f);
    }
    // Simple stroke icons avoid relying on symbol fallback in packaged fonts.
    enum class PodGlyph { Bot,Score,Next,Pen,Send,Info,Ring };
    class SPodIcon : public SLeafWidget
    {
        PodGlyph Kind=PodGlyph::Bot;
        Color Tint=Color::White;
    public:
        SLATE_BEGIN_ARGS(SPodIcon){} SLATE_END_ARGS()
        void Construct(const FArguments&,PodGlyph kind,Color ink){Kind=kind;Tint=ink;}
        virtual FVector2D ComputeDesiredSize(float)const override{return FVector2D(24.,24.);}
        virtual int32 OnPaint(const FPaintArgs&,const FGeometry& geo,const FSlateRect&,FSlateWindowElementList& out,
                              int32 layer,const FWidgetStyle&,bool)const override
        {
            const float scale=float(FMath::Min(geo.GetLocalSize().X,geo.GetLocalSize().Y))/24.f;
            auto stroke=[&](std::initializer_list<FVector2f> points,float width=1.8f){
                TArray<FVector2f> path;
                for(const auto& v:points)path.Add(v*scale);
                FSlateDrawElement::MakeLines(out,layer,geo.ToPaintGeometry(),MoveTemp(path),ESlateDrawEffect::None,Tint,true,width*scale);
            };
            switch(Kind){
            case PodGlyph::Bot:
                stroke({{4,6},{20,6},{21,7},{21,19},{20,20},{4,20},{3,19},{3,7},{4,6}});
                stroke({{9,2},{15,2}});stroke({{12,2},{12,6}});
                for(float x:{8.f,16.f})stroke({{x,11},{x,15}},2.4f);
                for(float x:{1.f,23.f})stroke({{x,11},{x,16}});
                break;
            case PodGlyph::Score:
                stroke({{12,2},{15,9},{22,10},{17,15},{18,22},{12,18.5f},{6,22},{7,15},{2,10},{9,9},{12,2}});
                break;
            case PodGlyph::Pen:
                stroke({{3,21},{4,16},{17,3},{21,7},{8,20},{3,21}});stroke({{13,21},{22,21}});break;
            case PodGlyph::Next:stroke({{9,4},{17,12},{9,20}});break;
            case PodGlyph::Send:stroke({{3,12},{21,12}});stroke({{13,4},{21,12},{13,20}});break;
            case PodGlyph::Ring:{
                const float unit=scale*24.f/296.f;
                auto arc=[&](float radius,int start,int steps,float width,float opacity){
                    TArray<FVector2f> points;
                    points.Reserve(steps+1);
                    for(int j=start;j<=start+steps;j++){
                        const float a=j*UE_PI/72.f;
                        points.Add(FVector2f(148.f+radius*FMath::Cos(a),148.f+radius*FMath::Sin(a))*unit);
                    }
                    Color ice=Tint;ice.A=opacity;
                    FSlateDrawElement::MakeLines(out,layer,geo.ToPaintGeometry(),MoveTemp(points),ESlateDrawEffect::None,ice,true,width*unit);
                };
                arc(147,-72,144,1,.28f);
                for(int j=0;j<144;j+=2)arc(120,j,1,1.6f,.46f);
                arc(137,-27,36,3,1);arc(137,45,36,3,1);
                break;
            }
            case PodGlyph::Info:{
                TArray<FVector2f> circle;
                for(int j=0;j<=32;j++){
                    const float a=j*UE_PI/16.f;
                    circle.Add(FVector2f(12+10*FMath::Cos(a),12+10*FMath::Sin(a))*scale);
                }
                FSlateDrawElement::MakeLines(out,layer,geo.ToPaintGeometry(),MoveTemp(circle),ESlateDrawEffect::None,Tint,true,1.7f*scale);
                stroke({{12,7},{12,9}},2.2f);stroke({{12,11},{12,17}},2.2f);break;
            }}
            return layer;
        }
    };
    static WidgetRef PodIcon(PodGlyph kind,Color tint,float side)
    {
        return SNew(SBox).WidthOverride(side).HeightOverride(side)[SNew(SPodIcon,kind,tint)];
    }
    static WidgetRef PodRule(float width,float height)
    {
        return SNew(SBox).WidthOverride(width).HeightOverride(height)
            [SNew(SBorder).BorderImage(PodFill()).BorderBackgroundColor(PodRGB(0x34506b)).Padding(0)];
    }
    void PodLight(const Paint& b)const
    {
        const V2 centre=V2(b.W*.5,b.H*.5)+PodScreenOffset();
        const Color dark(.003f,.009f,.031f,.64f),glow(.006f,.063f,.105f,.34f);
        const double r=148.*Sizes.PodBot,left=centre.X-r,top=centre.Y-r;
        b.Rect(0,0,b.W,top,dark);
        b.Rect(0,top+2*r,b.W,b.H-top-2*r,dark);
        b.Rect(0,top,left,2*r,dark);
        b.Rect(left+2*r,top,b.W-left-2*r,2*r,dark);
        // Reach the field tint at the circle, including at the diagonals.
        constexpr int count=72;
        auto radial=[](int i){
            const double a=2.*UE_DOUBLE_PI*i/count;
            return V2(FMath::Cos(a),FMath::Sin(a));
        };
        auto square=[&](V2 v){return centre+v*(r/FMath::Max(FMath::Abs(v.X),FMath::Abs(v.Y)));};
        for(int i=0;i<count;++i){
            const V2 u=radial(i),v=radial(i+1),a=centre+u*(79.*Sizes.PodBot),d=centre+v*(79.*Sizes.PodBot);
            const V2 c=centre+u*r,e=centre+v*r;
            b.Facet(centre,a,d,Color(0,0,0,0),glow,glow);
            b.Facet(a,c,d,glow,dark,glow);b.Facet(c,e,d,dark,dark,glow);
            b.Facet(c,square(u),e,dark,dark,dark);b.Facet(square(u),square(v),e,dark,dark,dark);
        }
        const Color beam(.063f,.46f,.72f,.31f);
        const V2 panelEdge(b.W*.5+242.-342.*Sizes.Pod,b.H*.5);
        b.Facet(centre+V2(52.*Sizes.PodBot,0.),panelEdge-V2(0.,180.*Sizes.Pod),
                panelEdge+V2(0.,60.*Sizes.Pod),Color(0,0,0,0),beam,beam);
    }
    void PodShowQuestions(bool show)
    {
        if(PodHome)PodHome->SetVisibility(show?EVisibility::Visible:EVisibility::Collapsed);
        if(PodAnswer)PodAnswer->SetVisibility(show?EVisibility::Collapsed:EVisibility::Visible);
    }
    void PodBubble(bool mine,const FString& text,const FString& source=FString())
    {
        if(!PodLog)return;
        PodShowQuestions(false);
        auto item=SNew(SVerticalBox);
        item->AddSlot().AutoHeight()[PodText(text,mine?14:text.Len()<85?19:15,mine?PodMuted():PodInk(),!mine,568.)];
        if(!source.IsEmpty())item->AddSlot().AutoHeight().HAlign(HAlign_Left).Padding(0,16,0,0)
            [SNew(SBorder).BorderImage(&PodTagBrush).Padding(FMargin(13.f,7.f))
                [PodText(source,12,PodIce(),true,536.)]];
        PodLog->AddSlot().HAlign(HAlign_Fill).Padding(0,0,12,14)[item];
    }
    void PodReceipt(const PodLine& line,bool repeat=false)
    {
        // Retain the history in the assessment. The light shows the last pair.
        if(PodLog)PodLog->ClearChildren();
        PodBubble(true,line.Question);
        FString credit=line.Source;
        if(repeat)credit+=TEXT("    ·    다시 보기   감점 없음");
        else if(line.Charged)credit+=TEXT("    ·    −1점");
        PodBubble(false,line.Reply,credit);
        if(PodLog)PodLog->ScrollToStart();
    }
    void ShowCost()
    {
        if(PodScore)PodScore->SetText(FText::FromString(Test.Active()?Ito(Test.Current.Points())+TEXT("점"):FString()));
        if(PodCost)PodCost->SetText(FText::FromString(Test.Active()?TEXT("같은 힌트는 다시 봐도 감점 없음"):TEXT("탐방 질문은 점수에 영향을 주지 않아요.")));
    }
    void RequestPodFocus()
    {
        if(PodField&&FSlateApplication::IsInitialized())
            FSlateApplication::Get().SetKeyboardFocus(PodField,EFocusCause::SetDirectly);
    }
    void SubmitPod(FString query)
    {
        if(State!=Page::Pod||!PodField||!PodLog)return;
        query.TrimStartAndEndInline();
        if(query.IsEmpty()){RequestPodFocus();return;}
        if(query.Len()>500){
            PodBubble(false,TEXT("질문을 500자 이내로 줄여 주세요. 점수는 그대로예요."));
            PodLog->ScrollToEnd();RequestPodFocus();return;
        }
        PodLine line=ComposePod(query);
        if(line.Reply.IsEmpty())return;
        const bool repeat=line.Charged&&Test.Current.Hints.ContainsByPredicate([&](const PodLine& v){
            return (v.Reply==line.Reply&&v.Source==line.Source)||
                   (!line.Key.IsEmpty()&&v.Key==line.Key);
        });
        if(!repeat&&AskWeb(line))return;
        PodReceipt(line,repeat);
        if(line.Charged&&!repeat)Test.ReceiveHint(line);
        if(!Test.Active()){
            if(OpenGuide.Num()>=16)OpenGuide.RemoveAt(0);
            OpenGuide.Add(line);
        }
        ShowCost();
        PodField->SetText(FText::GetEmpty());
        RequestPodFocus();
    }
    void CommitPod(const FText& text,ETextCommit::Type mode)
    {
        if(mode==ETextCommit::OnEnter)SubmitPod(text.ToString());
    }
    FReply PodKey(const FGeometry&,const FKeyEvent& event)
    {
        if(event.GetKey()!=EKeys::Escape)return FReply::Unhandled();
        if(State==Page::Pod)Show(Page::Game);
        return FReply::Handled();
    }
    FReply PodChoice(int option)
    {
        if(State!=Page::Pod||!PodField)return FReply::Unhandled();
        if(option==-1){Show(Page::Game);return FReply::Handled();}
        if(option==-3)PodShowQuestions(true);
        else if(option==-2)SubmitPod(PodField->GetText().ToString());
        else PodField->SetText(FText::FromString(PodPrompt(option)));
        return FReply::Handled().SetUserFocus(PodField.ToSharedRef(),EFocusCause::SetDirectly);
    }
    WidgetRef PodButton(const FString& caption,int option)
    {
        const bool question=option>=0,send=option==-2;
        auto row=SNew(SHorizontalBox);
        if(question){
            row->AddSlot().AutoWidth().VAlign(VAlign_Center)
                [PodText(FString::Printf(TEXT("%02d"),option+1),14,PodIce(),true)];
            row->AddSlot().AutoWidth().Padding(20,0).VAlign(VAlign_Center)[PodRule(1,26)];
            row->AddSlot().FillWidth(1).VAlign(VAlign_Center)[PodText(caption,15,PodInk(),true)];
            row->AddSlot().AutoWidth().VAlign(VAlign_Center)[PodIcon(PodGlyph::Next,PodIce(),21)];
        }else if(option==-1){
            row->AddSlot().AutoWidth().VAlign(VAlign_Center)[PodText(caption,12,PodMuted(),true)];
            row->AddSlot().AutoWidth().Padding(8,0,0,0).VAlign(VAlign_Center)
                [SNew(SBorder).BorderImage(&PodEscBrush).Padding(FMargin(7.f,4.f))[PodText(TEXT("Esc"),11,PodMuted(),true)]];
        }else{
            row->AddSlot().AutoWidth().VAlign(VAlign_Center)[PodText(caption,14,send?PodNavy():PodIce(),true)];
            row->AddSlot().AutoWidth().Padding(10,0,0,0).VAlign(VAlign_Center)
                [PodIcon(PodGlyph::Send,send?PodNavy():PodIce(),20)];
        }
        const auto* style=send?&PodSendStyle:option==-1?
            &FCoreStyle::Get().GetWidgetStyle<FButtonStyle>(TEXT("NoBorder")):&PodQuestionStyle;
        return SNew(SButton).ButtonStyle(style).IsFocusable(false)
            .ContentPadding(question?FMargin(20.f,0.f):FMargin(0.f)).HAlign(question?HAlign_Fill:HAlign_Center).VAlign(VAlign_Center)
            .OnClicked(AsShared(),&FFieldShift::PodChoice,option)[row];
    }
    void DetachPod()
    {
        CancelWebHint();
        if(!PodPanel)return;
        if(PodViewport.IsValid())PodViewport->RemoveViewportWidgetContent(PodPanel.ToSharedRef());
        PodPanel.Reset();PodField.Reset();PodLog.Reset();PodCost.Reset();PodViewport.Reset();
        PodHome.Reset();PodAnswer.Reset();PodScore.Reset();
        if(World.IsValid()&&IsValid(PC)&&PC==World->GetFirstPlayerController())SetPointer(false);
    }
    void OpenPod()
    {
        UGameViewportClient* viewport=World->GetGameViewport();
        if(!viewport||!FSlateApplication::IsInitialized()||PodPanel||Speaking)return;
        if(PodSession!=PodName()){OpenGuide.Reset();PodSession=PodName();}
        Show(Page::Pod);
        PendingObject=-1;Pointer.Reset();
        SetPointer(true);
        const bool active=Test.Active()!=0;
        PodQuestionStyle.SetNormal(FSlateRoundedBoxBrush(PodRGB(0x182f4b),11.f,PodRGB(0x305171),1.2f))
            .SetHovered(FSlateRoundedBoxBrush(PodRGB(0x224763),11.f,PodIce(),1.6f))
            .SetPressed(FSlateRoundedBoxBrush(PodRGB(0x295470),11.f,PodIce(),1.6f));
        PodSendStyle.SetNormal(FSlateRoundedBoxBrush(PodIce(),8.f))
            .SetHovered(FSlateRoundedBoxBrush(PodRGB(0xc4f8ff),8.f))
            .SetPressed(FSlateRoundedBoxBrush(PodRGB(0x78d4e6),8.f));
        auto bar=SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[PodIcon(PodGlyph::Bot,PodIce(),26)]
            +SHorizontalBox::Slot().FillWidth(1).Padding(11,0,0,0).VAlign(VAlign_Center)
                [PodText(TEXT("안전 도우미 포드"),14,PodIce(),true)]
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[PodIcon(PodGlyph::Score,PodIce(),21)]
            +SHorizontalBox::Slot().AutoWidth().Padding(7,0,5,0).VAlign(VAlign_Center)
                [PodText(active?TEXT("현재"):TEXT("자유 탐방"),12,PodMuted(),true)]
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)
                [SAssignNew(PodScore,STextBlock).Font(FCoreStyle::GetDefaultFontStyle(TEXT("Bold"),15)).ColorAndOpacity(PodInk())]
            +SHorizontalBox::Slot().AutoWidth().Padding(22,0,0,0).VAlign(VAlign_Center)[PodButton(TEXT("닫기"),-1)];
        auto home=SNew(SVerticalBox);
        home->AddSlot().AutoHeight()[PodText(active?TEXT("어떤 조치가 고민되세요?"):TEXT("어디로 안내할까요?"),23,PodInk(),true)];
        home->AddSlot().FillHeight(1.f).Padding(0,10,0,4)
            [PodText(TEXT("추천 질문을 고르거나 직접 입력해 보세요."),13,PodMuted())];
        for(int i=0;i<3;i++)
            home->AddSlot().AutoHeight().Padding(0,i?10.f:0.f,0,0)
                [SNew(SBox).HeightOverride(74.f)[PodButton(PodPrompt(i),i)]];
        PodHome=home;
        PodAnswer=SNew(SVerticalBox)
            +SVerticalBox::Slot().FillHeight(1.f)
                [SAssignNew(PodLog,SScrollBox).ConsumeMouseWheel(EConsumeMouseWheel::Always)]
            +SVerticalBox::Slot().AutoHeight().HAlign(HAlign_Left).Padding(0,12,0,0)
                [SNew(SBox).WidthOverride(202.f).HeightOverride(46.f)[PodButton(TEXT("추천 질문으로"),-3)]];
        auto field=SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth().Padding(16,0,10,0).VAlign(VAlign_Center)
                [PodIcon(PodGlyph::Pen,PodMuted(),23)]
            +SHorizontalBox::Slot().FillWidth(1).Padding(6,0,16,0).VAlign(VAlign_Center)
            [SAssignNew(PodField,SEditableText)
                .Font(FCoreStyle::GetDefaultFontStyle(TEXT("Regular"),13))
                .ColorAndOpacity(PodInk()).HintColorAndOpacity(PodMuted())
                .HintText(FText::FromString(active?TEXT("현장에 대해 질문하세요"):TEXT("길 찾기나 탐방 방법을 물어보세요")))
                .ClearKeyboardFocusOnCommit(false).SelectAllTextOnCommit(false)
                .IsCaretMovedWhenGainFocus(false)
                .OnKeyDownHandler(AsShared(),&FFieldShift::PodKey)
                .OnTextCommitted(AsShared(),&FFieldShift::CommitPod)]
            +SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(112.f)[PodButton(TEXT("보내기"),-2)]];
        auto entry=SNew(SBorder).BorderImage(&PodInputBrush).Padding(FMargin(8.f))[field];
        auto footer=SNew(SHorizontalBox)
            +SHorizontalBox::Slot().AutoWidth().VAlign(VAlign_Center)[PodIcon(PodGlyph::Info,PodMuted(),19)]
            +SHorizontalBox::Slot().AutoWidth().Padding(7,0,0,0).VAlign(VAlign_Center)
                [PodText(active?TEXT("새 힌트"):TEXT("탐방 안내"),12,PodMuted())]
            +SHorizontalBox::Slot().AutoWidth().Padding(7,0,0,0).VAlign(VAlign_Center)
                [PodText(active?TEXT("−1점"):TEXT("무료"),12,PodIce(),true)]
            +SHorizontalBox::Slot().AutoWidth().Padding(12,0).VAlign(VAlign_Center)[PodRule(1,15)]
            +SHorizontalBox::Slot().FillWidth(1).VAlign(VAlign_Center)
                [SAssignNew(PodCost,STextBlock).Font(FCoreStyle::GetDefaultFontStyle(TEXT("Regular"),11)).ColorAndOpacity(PodMuted())];
        auto position=[](float x,float y,float w,float h,WidgetRef child)->WidgetRef{
            return SNew(SBox).HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(FMargin(x,y,0,0))
                [SNew(SBox).WidthOverride(w).HeightOverride(h)[child]];
        };
        // The chat scales around (881,360), independently of the companion.
        // LiveGame.vue scales the browser's Korean input about that same point.
        auto chat=SNew(SOverlay)
            +SOverlay::Slot()[SNew(SBorder).BorderImage(&PodPaperBrush).Padding(0)]
            +SOverlay::Slot()[position(37,19,609,49,bar)]
            +SOverlay::Slot()[position(37,76,609,1,PodRule(609,1))]
            +SOverlay::Slot()[position(37,105,609,353,PodHome.ToSharedRef())]
            +SOverlay::Slot()[position(37,105,609,353,PodAnswer.ToSharedRef())]
            +SOverlay::Slot()[position(37,490,609,70,entry)]
            +SOverlay::Slot()[position(37,572,609,32,footer)];
        const V2 centre=V2(640.,360.)+PodScreenOffset();
        const float radius=float(148.*Sizes.PodBot),scale=float(Sizes.Pod);
        auto scene=SNew(SOverlay)
            +SOverlay::Slot()[position(float(centre.X)-radius,float(centre.Y)-radius,2*radius,2*radius,
                PodIcon(PodGlyph::Ring,PodIce(),2*radius))]
            +SOverlay::Slot()[position(881-342*scale,360-314*scale,684*scale,628*scale,
                SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
                    [SNew(SBox).WidthOverride(684.f).HeightOverride(628.f)[chat]])];
        ShowCost();
        PodPanel=SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
            .HAlign(HAlign_Center).VAlign(VAlign_Center)
            [SNew(SBox).WidthOverride(1280.f).HeightOverride(720.f)[scene]];
        PodShowQuestions(true);
        if(active&&!Test.Current.Hints.IsEmpty())PodReceipt(Test.Current.Hints.Last());
        else if(!active&&!OpenGuide.IsEmpty())PodReceipt(OpenGuide.Last());
        PodViewport=viewport;
        viewport->AddViewportWidgetContent(PodPanel.ToSharedRef(),90);
        PC->SetInputMode(FInputModeGameAndUI().SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock)
             .SetHideCursorDuringCapture(false).SetWidgetToFocus(PodField));
        RequestPodFocus();
    }
