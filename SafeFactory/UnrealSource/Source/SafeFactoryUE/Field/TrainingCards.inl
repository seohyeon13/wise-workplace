    // The two selected layouts use the 1440 x 810 artboard from Training-UI.html.
    // Scale the canvas and pointer coordinates together, including letterboxed windows.
    Paint TrainingCanvas(const Paint& screen,double scale,double height)
    {
        Paint b=screen;
        const double fit=FMath::Min(1.,527.5/height);
        const double ratio=(1280./1440.)*fit*scale;
        b.S*=ratio;b.W/=ratio;b.H/=ratio;
        UiScale=b.S;
        return b;
    }
    enum class TrainingFace { Body, Bold, Serif, Heading };
    struct TrainingText
    {
        TSharedPtr<const FCompositeFont> Fonts[4];
        TrainingText(){
            int i=0;
            for(const TCHAR* name:{TEXT("FieldSans500.ttf"),TEXT("FieldSans800.ttf"),
                                   TEXT("FieldSerif500.ttf"),TEXT("FieldSerif800.ttf")}){
                const FString path=Data(name);
                if(IFileManager::Get().FileExists(*path))
                    Fonts[i]=MakeShared<FCompositeFont>(NAME_None,path,EFontHinting::None,EFontLoadingPolicy::LazyLoad);
                ++i;
            }
        }
        // Positions refer to the centre line of the text, independent of the font's ascender.
        double Draw(const Paint& b,const FString& text,double x,double cy,double px,Color ink,
                    TrainingFace face,double limit=0.,double anchor=0.,int tracking=-25)const
        {
            if(text.IsEmpty())return 0.;
            const auto& font=Fonts[int(face)];
            if(!font){
                b.Text(text,x,cy-px*.63,px,ink,limit,anchor,face==TrainingFace::Heading||face==TrainingFace::Bold);
                return b.Size(text,px);
            }
            const double em=px*b.S*.75;
            FSlateFontInfo info(font,float(FMath::Max(7,FMath::RoundToInt(em))));
            const auto measure=FSlateApplication::Get().GetRenderer()->GetFontMeasureService();
            const auto extent=measure->Measure(FStringView(text),info);
            const double spacing=tracking*info.Size/750.;
            const double width=extent.X+spacing*(text.Len()-1);
            const double sy=em/info.Size;
            const double sx=limit>0.?FMath::Min(sy,limit*b.S/FMath::Max(1.,width)):sy;
            const double w=width*sx;
            const V2 pos(FMath::RoundToDouble(x*b.S-w*anchor),FMath::RoundToDouble(cy*b.S-extent.Y*sy*.5));
            // Canvas needs a UFont to validate the item and select the runtime cache.
            // The separate Slate descriptor chooses the bundled typeface and size.
            FCanvasTextStringViewItem item(pos,FStringView(text),b.F,ink);
            item.SlateFontInfo=info;
            item.HorizSpacingAdjust=float(spacing);
            item.Scale=V2(sx,sy);
            b.C->DrawItem(item);
            return w/b.S;
        }
    };
    TOptional<TrainingText> CardFonts;
    const TrainingText& TrainingFonts(){
        if(!CardFonts.IsSet())CardFonts.Emplace();
        return CardFonts.GetValue();
    }
    static void TrainingArrow(const Paint& b,double x,double y,Color ink)
    {
        b.Line(x-10.,y,x+9.,y,ink,2.2);
        for(double d:{-1.,1.})b.Line(x+2.,y+d*7.,x+9.,y,ink,2.2);
    }
    void TrainingGate(const Paint& screen)
    {
        using Face=TrainingFace;
        const TrainingText& font=TrainingFonts();
        const Paint b=TrainingCanvas(screen,Sizes.TrainingIntro,657.);
        const double x=b.W*.5+644.*screen.S*(1280./1440.)/b.S-520.,y=(b.H-657.)*.5;
        const double left=x+38.,right=x+482.;
        const Color mint=Color::FromSRGBColor(FColor(143,227,184));
        const Color soft=Color::FromSRGBColor(FColor(195,211,205));
        const Color ink=Color::FromSRGBColor(FColor(11,38,29));
        const Color rule(.45f,.68f,.61f,.32f);
        b.Fade(0.,0.,b.W,b.H,Color(.003f,.008f,.006f,.12f),Color(.003f,.008f,.006f,.54f),true);
        b.Box(x,y,520.,657.,Color(.0048f,.018f,.015f,.976f),16.);
        b.Box(x,y,520.,657.,rule,16.,1.);
        b.Line(left,y+44.,left+38.,y+44.,mint,2.);
        // Safety helmet
        const double cx=left+59.,cy=y+44.;
        b.Box(cx-10.,cy+5.,20.,3.,mint,1.,1.);
        b.Line(cx-8.,cy+5.,cx-8.,cy+1.,mint,1.6);
        b.Line(cx+8.,cy+5.,cx+8.,cy+1.,mint,1.6);
        for(double d:{-1.,1.}){
            b.Line(cx+8.*d,cy+1.,cx+6.*d,cy-4.,mint,1.6);
            b.Line(cx+6.*d,cy-4.,cx+2.*d,cy-6.,mint,1.6);
            b.Line(cx+3.*d,cy-8.,cx+2.*d,cy+1.,mint,1.6);
        }
        b.Line(cx-3.,cy-8.,cx+3.,cy-8.,mint,1.6);
        font.Draw(b,TEXT("본단지 정문"),left+81.,cy,18.,mint,Face::Heading);
        font.Draw(b,TEXT("첫 현장으로 출발하세요"),left,y+93.,34.,b.White,Face::Heading,444.,0.,-48);
        font.Draw(b,TEXT("화면 아래 방향 표시를 따라가세요."),left,y+140.,17.,soft,Face::Body,444.);
        font.Draw(b,TEXT("현장에 도착하면 사고 재연이 시작됩니다."),left,y+166.,17.,soft,Face::Body,444.);
        for(double dy:{198.,348.})b.Rect(left,y+dy,444.,1.,rule);
        auto row=[&](double at,const TCHAR* label,const FString& value,const FString& highlight){
            font.Draw(b,label,left,y+at,18.,soft,Face::Body);
            double w=font.Draw(b,highlight,right,y+at,18.,mint,Face::Bold,150.,1.);
            font.Draw(b,value,right-(w>0.?w+4.:0.),y+at,18.,b.White,Face::Bold,240.,1.);
        };
        row(234.,TEXT("점검 대상"),TEXT("사고 사례 ")+Ito(Assessment::Size)+TEXT("건"),TEXT(""));
        row(273.,TEXT("이수 조건"),TEXT("10점 만점에"),TEXT("각 ")+Ito(Test.PassLine())+TEXT("점 이상"));
        row(312.,TEXT("감점 기준"),TEXT("오답 · 새 힌트마다"),TEXT("−1점"));
        b.Box(left+1.,y+373.,20.,15.,mint,2.,1.5);
        for(int j=0;j<5;++j)for(int i=0;i<2;++i)b.Rect(left+4.+j*3.,y+376.+3.*i,1.4,1.4,mint);
        b.Rect(left+6.,y+383.,10.,1.4,mint);
        font.Draw(b,TEXT("기본 조작"),left+34.,y+380.,19.,mint,Face::Heading);
        auto key=[&](double dx,double dy,const FString& label,double width=27.){
            const double x0=x+dx,y0=y+dy;
            b.Box(x0,y0+2.,width,31.,Color(1,1,1,.12f),6.);
            b.Box(x0,y0,width,31.,Color(.011f,.027f,.024f),6.);
            b.Box(x0,y0,width,31.,Color(1,1,1,.28f),6.,1.);
            if(label.IsEmpty()){
                b.Box(x0+10.,y0+8.,11.,15.,b.White,5.5,1.3);
                b.Rect(x0+15.,y0+10.,1.,4.,b.White);
            }else font.Draw(b,label,x0+width*.5,y0+15.5,15.,b.White,Face::Bold,width-4.,.5);
        };
        int n=0;
        for(const TCHAR* k:{TEXT("W"),TEXT("A"),TEXT("S"),TEXT("D")})key(38.+31.*n++,416.,k);
        key(273.,416.,TEXT(""),31.);
        key(38.,462.,TEXT("E"));key(273.,462.,TEXT("E"));
        key(38.,508.,TEXT("Q"));key(273.,508.,TEXT("M"));
        font.Draw(b,TEXT("두 번"),x+307.,y+477.,14.,soft,Face::Bold,34.);
        auto controls=[&](double at,const TCHAR* a,const TCHAR* c){
            font.Draw(b,a,x+168.,y+at,16.,b.White,Face::Body,95.);
            font.Draw(b,c,x+348.,y+at,16.,b.White,Face::Body,134.);
        };
        controls(431.5,TEXT("이동"),TEXT("시점 조절"));
        controls(477.5,TEXT("대화 · 문 열기"),TEXT("집기 · 사용"));
        controls(523.5,TEXT("포드 호출"),TEXT("지도 보기"));
        const bool over=MenuTarget(EKeys::Enter,left,y+563.,444.,63.);
        b.Box(left,y+563.,444.,63.,over?Color::FromSRGBColor(FColor(171,249,209)):mint,7.);
        b.Box(x+62.,y+581.,55.,31.,Color(0,0,0,.19f),6.);
        b.Box(x+62.,y+579.,55.,31.,mint,6.);
        b.Box(x+62.,y+579.,55.,31.,Color(0,0,0,.28f),6.,1.);
        font.Draw(b,TEXT("Enter"),x+89.5,y+594.5,14.,ink,Face::Bold,49.,.5);
        font.Draw(b,TEXT("교육 시작하기"),x+130.,y+594.5,21.,ink,Face::Bold);
        TrainingArrow(b,x+445.,y+594.5,ink);
    }
    JO IncidentData;
    struct IncidentCard {
        FString Heading,Place,Impact,Title,Source;
        TArray<FString> Lines;
        double Height=533.;
    } Incident;
    void PrepareIncidentReview()
    {
        if(!IncidentData)IncidentData=Json(Data(TEXT("IncidentReviews.json")));
        const JO record=Case(),review=Child(IncidentData,*Id(Test.Active()));
        Incident.Heading=Str(review,TEXT("type"),Str(record,TEXT("category")))+TEXT(" 사고");
        Incident.Place=Str(review,TEXT("info"),Str(record,TEXT("area")));
        Incident.Title=Str(record,TEXT("caseTitle"),Card(record));
        Incident.Source=TEXT("안전보건공단 국내재해사례 · 게시번호 ")+Str(record,TEXT("reference"));
        Incident.Impact=Str(review,TEXT("impact"));
        const FString story=Str(review,TEXT("summary"),Str(record,TEXT("outcome")));
        story.ParseIntoArrayLines(Incident.Lines,true);
        Incident.Height=463.+35.*Incident.Lines.Num()-(Incident.Title.Len()>22?7.:0.);
        UE_LOG(LogTemp,Display,TEXT("SF_INCIDENT_REVIEW %s %s"),*Id(Test.Active()),*Incident.Title);
    }
    void ReviewMoment(const Paint& screen)
    {
        using Face=TrainingFace;
        const TrainingText& font=TrainingFonts();
        const Paint b=TrainingCanvas(screen,Sizes.IncidentReview,Incident.Height);
        const double x=(b.W-810.)*.5,y=(b.H-Incident.Height)*.5,right=x+810.;
        const Color tile(.011f,.014f,.016f),ink(.004f,.006f,.0075f);
        const Color gold(1.f,.624f,.089f),sub(.68f,.69f,.66f),rule(.055f,.065f,.068f),red(.93f,.22f,.15f);
        const Color middle(.006f,.008f,.010f);
        b.Facet({0.,0.},{b.W,0.},{b.W,b.H},tile,middle,ink);
        b.Facet({0.,0.},{b.W,b.H},{0.,b.H},tile,ink,ink);
        b.Disc(V2(x+4.,y+13.5),4.,gold);
        font.Draw(b,TEXT("사고 결과"),x+20.,y+13.5,17.,gold,Face::Heading,155.,0.,40);
        font.Draw(b,TEXT("CASE REVIEW"),right-80.,y+13.5,14.,sub,Face::Heading,155.,1.,125);
        for(int i=0;i<4;++i){
            const double u=right-59.+i*13.,v=y+13.5;
            const Color stripe(gold.R,gold.G,gold.B,.25f*(i+1));
            b.Facet({u,v+8.5},{u+10.,v-8.5},{u+19.,v-8.5},stripe,stripe,stripe);
            b.Facet({u,v+8.5},{u+19.,v-8.5},{u+9.,v+8.5},stripe,stripe,stripe);
        }
        font.Draw(b,Incident.Heading,x,y+89.,69.,b.White,Face::Heading,810.,0.,-50);
        b.Rect(x,y+159.,810.,1.,rule);
        font.Draw(b,TEXT("실제 사고 사례"),x,y+198.,15.,gold,Face::Heading);
        font.Draw(b,Incident.Place,right,y+198.,15.,sub,Face::Body,610.,1.);
        const bool compact=Incident.Title.Len()>22;
        font.Draw(b,Incident.Title,x,y+(compact?237.:241.),compact?24.:29.,b.White,Face::Heading,810.,0.,-40);
        double line=y+(compact?283.:290.);
        for(const auto& part:Incident.Lines){
            font.Draw(b,part,x,line,19.,b.White,Face::Serif,810.);
            line+=35.;
        }
        const double bottom=y+Incident.Height;
        b.Rect(x,bottom-164.,810.,1.,rule);
        font.Draw(b,Incident.Source,x,bottom-131.,14.,sub,Face::Serif,650.);
        font.Draw(b,TEXT("장면은 교육용으로 재구성했으며, 실제 사업장의 모습과 다를 수 있습니다."),
                  x,bottom-106.,14.,sub,Face::Serif,740.);
        font.Draw(b,Incident.Impact,right,bottom-130.,16.,red,Face::Heading,145.,1.);
        const bool over=MenuTarget(EKeys::E,x,bottom-64.,810.,64.);
        b.Box(x,bottom-64.,810.,64.,over?Color(1.f,.784f,.285f):gold,8.);
        font.Draw(b,TEXT("이 구역 점검 시작하기"),x+24.,bottom-32.,19.,ink,Face::Heading);
        TrainingArrow(b,right-37.,bottom-32.,ink);
        if(Now-DebriefTime<.34)b.Rect(0.,0.,b.W,b.H,Color(0,0,0,float(1.-Ease((Now-DebriefTime)/.34))));
    }
