    // Slate retains composition and IME state for Korean input. Bind the
    // callbacks as shared-pointer delegates and remove the panel on travel.
    TSharedPtr<SWidget> PodPanel;
    TWeakObjectPtr<UGameViewportClient> PodViewport;
    FEditableTextBoxStyle PodInputStyle;
    TSharedPtr<SEditableTextBox> PodField;
    TSharedPtr<SScrollBox> PodLog;
    TSharedPtr<STextBlock> PodCost;
    using WidgetRef=TSharedRef<SWidget>;
    static const FSlateBrush* PodFill(){return FCoreStyle::Get().GetBrush(TEXT("WhiteBrush"));}
    // Rounded, soft shapes for the Pod conversation. Linear colours:
    // cream paper, lavender chips, navy actions and a white input pill.
    static Color PodCream(){return Color(1.f,.918f,.80f);}
    static Color PodLavender(){return Color(.74f,.77f,.93f);}
    static Color PodNavy(){return Color(.035f,.058f,.215f);}
    static Color PodInk(){return Color(.012f,.022f,.085f);}
    FSlateRoundedBoxBrush PodPaperBrush{Color(1.f,.918f,.80f),36.f,Color(.62f,.66f,.90f),4.f};
    FSlateRoundedBoxBrush PodChipBrush{Color::White,26.f};
    FSlateRoundedBoxBrush PodTagBrush{Color::White,14.f};
    FSlateRoundedBoxBrush PodInputBrush{Color::White,26.f,Color(.62f,.66f,.90f),2.f};
    static WidgetRef PodText(const FString& text,int pt,Color color,bool bold=false,double wrap=0.)
    {
        return SNew(STextBlock).Text(FText::FromString(text)).Font(FCoreStyle::GetDefaultFontStyle(bold?TEXT("Bold"):TEXT("Regular"),pt))
            .ColorAndOpacity(color).WrapTextAt(float(wrap)).LineHeightPercentage(1.15f);
    }
    // Leave the lens undimmed while the answer is projected in front of it.
    void PodLight(const Paint& b)const
    {
        const double x=(b.W-1280.)*.5,y=(b.H-720.)*.5;
        const V2 centre(x+292.,y+222.);
        const Color dark(.005f,.010f,.031f,.72f),warm(1.f,.91f,.68f,.39f);
        constexpr double radius=62.;
        const double left=centre.X-radius,top=centre.Y-radius;
        b.Rect(0,0,b.W,top,dark);
        b.Rect(0,top+2.*radius,b.W,b.H-top-2.*radius,dark);
        b.Rect(0,top,left,2.*radius,dark);
        b.Rect(left+2.*radius,top,b.W-left-2.*radius,2.*radius,dark);
        for(int i=0;i<24;i++){
            auto ring=[&](int j,bool square){
                const double angle=2.*PI*j/24.;
                const V2 point(FMath::Cos(angle),FMath::Sin(angle));
                return centre+point*(square?radius/FMath::Max(FMath::Abs(point.X),FMath::Abs(point.Y)):52.);
            };
            const V2 a=ring(i,false),c=ring(i,true),d=ring(i+1,false),e=ring(i+1,true);
            b.Facet(a,c,d,dark,dark,dark);b.Facet(c,e,d,dark,dark,dark);
        }
        // A soft tail from the lens into the rounded speech bubble (drawn in Slate).
        const V2 tip(centre.X+29.,centre.Y+5.);
        b.Facet(tip,{x+484.,y+150.},{x+484.,y+330.},Color(1,.96f,.72f,.11f),warm,warm);
    }
    void PodBubble(bool mine,const FString& text,const FString& source=FString())
    {
        if(!PodLog)return;
        const Color body=PodInk(),muted(.068f,.095f,.149f);
        auto item=SNew(SVerticalBox);
        const bool title=!mine&&source.IsEmpty()&&text.Len()<=22;
        const int size=title?31:mine?13:text.Len()<85?20:15;
        item->AddSlot().AutoHeight()[PodText(text,size,mine?muted:body,true,673.)];
        // The source is a small rounded tag under the answer.
        if(!source.IsEmpty())item->AddSlot().AutoHeight().HAlign(HAlign_Left).Padding(0,10,0,0)
            [SNew(SBorder).BorderImage(&PodTagBrush).BorderBackgroundColor(PodLavender()).Padding(FMargin(14.f,5.f))
                [PodText(source,11,PodNavy(),true,640.)]];
        PodLog->AddSlot().HAlign(HAlign_Fill).Padding(0,0,12,9)[item];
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
        if(!PodCost)return;
        const FString caption=Test.Active()?
            FString::Printf(TEXT("새 힌트를 보면 1점이 줄어듭니다. 지금 %d점입니다."),Test.Current.Points()):TEXT("탐방 안내 무료");
        PodCost->SetText(FText::FromString(caption));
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
        if(option==-2)SubmitPod(PodField->GetText().ToString());
        else PodField->SetText(FText::FromString(PodPrompt(option)));
        return FReply::Handled().SetUserFocus(PodField.ToSharedRef(),EFocusCause::SetDirectly);
    }
    WidgetRef PodButton(const FString& caption,int option)
    {
        const bool question=option>=0;
        // Suggested questions are lavender pills with a chevron; actions are navy pills.
        TSharedRef<SWidget> label=PodText(caption,13,Color::White,true);
        if(question){
            TSharedRef<SHorizontalBox> row=SNew(SHorizontalBox);
            row->AddSlot().FillWidth(1).VAlign(VAlign_Center)[PodText(caption,18,PodNavy(),true)];
            row->AddSlot().AutoWidth().VAlign(VAlign_Center)[PodText(TEXT("›"),22,PodNavy(),true)];
            label=row;
        }
        return SNew(SButton).ButtonStyle(FCoreStyle::Get(),TEXT("NoBorder"))
            .IsFocusable(false).ContentPadding(0).HAlign(HAlign_Fill).VAlign(VAlign_Fill)
            .OnClicked(AsShared(),&FFieldShift::PodChoice,option)
            [
                SNew(SBorder).BorderImage(&PodChipBrush).BorderBackgroundColor(question?PodLavender():PodNavy())
                .HAlign(question?HAlign_Fill:HAlign_Center).VAlign(VAlign_Center)
                .Padding(question?FMargin(26.f,0.f,22.f,0.f):FMargin(0.f))
                [label]
            ];
    }
    void DetachPod()
    {
        CancelWebHint();
        if(!PodPanel)return;
        if(PodViewport.IsValid())PodViewport->RemoveViewportWidgetContent(PodPanel.ToSharedRef());
        PodPanel.Reset();PodField.Reset();PodLog.Reset();PodCost.Reset();PodViewport.Reset();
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
        auto choices=SNew(SVerticalBox);
        for(int i=0;i<3;i++)
            choices->AddSlot().FillHeight(1.f).Padding(0,4,0,6).HAlign(HAlign_Left)
                [SNew(SBox).WidthOverride(470.f)[PodButton(PodPrompt(i),i)]];
        PodInputStyle=FCoreStyle::Get().GetWidgetStyle<FEditableTextBoxStyle>(TEXT("NormalEditableTextBox"));
        PodInputStyle.SetBackgroundImageNormal(*PodFill()).SetBackgroundImageHovered(*PodFill())
            .SetBackgroundImageFocused(*PodFill()).SetBackgroundImageReadOnly(*PodFill());
        const Color ink(.01f,.024f,.06f);
        auto field=SNew(SHorizontalBox)
            +SHorizontalBox::Slot().FillWidth(1).Padding(14,0,12,0).VAlign(VAlign_Center)
            [SAssignNew(PodField,SEditableTextBox)
                .Font(FCoreStyle::GetDefaultFontStyle(TEXT("Regular"),14))
                .Style(&PodInputStyle).BackgroundColor(Color::White).ForegroundColor(ink).FocusedForegroundColor(ink).ReadOnlyForegroundColor(ink)
                .HintText(FText::FromString(Test.Active()?TEXT("현장에 대해 질문하세요"):TEXT("길 찾기나 탐방 방법을 물어보세요")))
                .ClearKeyboardFocusOnCommit(false).SelectAllTextOnCommit(false)
                .IsCaretMovedWhenGainFocus(false).Padding(FMargin(6.f,7.f))
                .OnKeyDownHandler(AsShared(),&FFieldShift::PodKey)
                .OnTextCommitted(AsShared(),&FFieldShift::CommitPod)]
            +SHorizontalBox::Slot().AutoWidth()[SNew(SBox).WidthOverride(118.f)[PodButton(TEXT("보내기"),-2)]];
        auto entry=SNew(SBorder).BorderImage(&PodInputBrush).BorderBackgroundColor(Color::White)
            .Padding(FMargin(4.f))[field];
        // A lavender pill labels the free-form question box.
        auto ask=SNew(SBorder).BorderImage(&PodChipBrush).BorderBackgroundColor(PodLavender())
            .HAlign(HAlign_Center).VAlign(VAlign_Center)[PodText(TEXT("직접 묻기"),12,PodNavy(),true)];
        auto bubble=SNew(SBorder).BorderImage(&PodPaperBrush).BorderBackgroundColor(Color::White);
        auto paper=SNew(SVerticalBox)
            +SVerticalBox::Slot().FillHeight(1.f)
                [SAssignNew(PodLog,SScrollBox).ConsumeMouseWheel(EConsumeMouseWheel::Always)]
            +SVerticalBox::Slot().AutoHeight().Padding(0,5,0,0)
                [SNew(SBox).HeightOverride(201.f)[choices]];
        auto position=[](float x,float y,float w,float h,WidgetRef child)->WidgetRef{
            return SNew(SBox).HAlign(HAlign_Left).VAlign(VAlign_Top).Padding(FMargin(x,y,0,0))
                [SNew(SBox).WidthOverride(w).HeightOverride(h)[child]];
        };
        auto scene=SNew(SOverlay)
            +SOverlay::Slot()[position(470,73,765,485,bubble)]
            +SOverlay::Slot()[position(516,101,680,437,paper)]
            +SOverlay::Slot()[position(45,573,137,55,PodButton(TEXT("닫기   Esc"),-1))]
            +SOverlay::Slot()[position(452,574,96,52,ask)]
            +SOverlay::Slot()[position(555,574,680,52,entry)]
            +SOverlay::Slot()[position(470,639,765,44,SAssignNew(PodCost,STextBlock)
                .Font(FCoreStyle::GetDefaultFontStyle(TEXT("Regular"),12)).ColorAndOpacity(Color::White))];
        ShowCost();
        PodPanel=SNew(SScaleBox).Stretch(EStretch::ScaleToFit)
            .HAlign(HAlign_Center).VAlign(VAlign_Center)
            [SNew(SBox).WidthOverride(1280.f).HeightOverride(720.f)[scene]];
        if(Test.Active()){
            if(Test.Current.Hints.IsEmpty())PodBubble(false,TEXT("어떤 조치가 고민되세요?"));
            else PodReceipt(Test.Current.Hints.Last());
        }else{
            if(OpenGuide.IsEmpty())PodBubble(false,PodRoute(),TEXT("현장 안내"));
            else PodReceipt(OpenGuide.Last());
        }
        PodViewport=viewport;
        viewport->AddViewportWidgetContent(PodPanel.ToSharedRef(),90);
        PC->SetInputMode(FInputModeGameAndUI().SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock)
             .SetHideCursorDuringCapture(false).SetWidgetToFocus(PodField));
        RequestPodFocus();
    }
