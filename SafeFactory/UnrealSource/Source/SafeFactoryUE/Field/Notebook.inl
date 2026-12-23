    // Shared field notebook. Paint works in a centred 1280 x 720 area, so
    // button hit tests and drawing use exactly the same logical coordinates.
    struct NotebookStyle
    {
        const Paint& b;
        const Color Gold=Color::FromSRGBColor(FColor(255,207,84));
        const Color White=Color::FromSRGBColor(FColor(250,250,247));
        const Color Sub=Color::FromSRGBColor(FColor(207,211,212));
        const Color Ink=Color::FromSRGBColor(FColor(16,21,23));
        const Color Edge=Color::FromSRGBColor(FColor(77,82,84));
        const Color Tile=Color::FromSRGBColor(FColor(33,39,42));
        const Color Focus=Color::FromSRGBColor(FColor(48,45,34));
        explicit NotebookStyle(const Paint& paint):b(paint){}
        void Panel(double x,double y,double w,double h)const
        {
            b.Box(x,y+7.,w,h,Color(0,0,0,.27f),13.);
            b.Box(x,y,w,h,Edge,13.);
            b.Box(x+1.,y+1.,w-2.,h-2.,Ink,12.);
            b.Box(x+5.,y,w-10.,3.5,Gold,1.7);
        }
        void Title(double x,double y,const FString& sub,const FString& title,double w)const
        {
            b.Text(sub,x,y,17.,Gold,w,0.,true);
            b.Text(title,x,y+30.,35.,White,w,0.,true);
        }
        void Pill(double end,double y,const FString& text)const
        {
            const double w=b.Size(text,16.)+26.;
            b.Box(end-w,y,w,36.,Gold,9.);
            b.Box(end-w+1.,y+1.,w-2.,34.,Ink,8.);
            b.Center(text,end-w*.5,y+7.,16.,Gold,w-12.);
        }
        void CardBox(double x,double y,double w,double h,bool active=false,bool hover=false)const
        {
            const double edge=active?2.:1.;
            b.Box(x,y,w,h,active?Gold:Edge,9.);
            b.Box(x+edge,y+edge,w-2.*edge,h-2.*edge,hover?Focus:Tile,9.-edge);
        }
        void Key(const FString& key,double x,double y,double w=32.,bool lit=false,double h=32.,double px=16.)const
        {
            b.Box(x,y+1.,w,h+1.,lit?Gold:Edge,5.);
            b.Box(x+1.,y+1.,w-2.,h-2.,lit?Gold:Color(.026f,.032f,.036f),4.);
            b.Text(key,x+w*.5,y+(h-px*1.3)*.5,px,lit?Ink:White,w-7.,.5,true);
        }
        void Arrow(double x,double y,bool active=false)const
        {
            Color col=active?Gold:Sub;
            b.Line(x-4.,y-7.,x+3.,y,col,2.);
            b.Line(x+3.,y,x-4.,y+7.,col,2.);
        }
        void Score(double right,double y,int points)const
        {
            b.Text(Ito(points),right-70.,y,36.,Gold,56.,1.,true);
            b.End(TEXT("/ 10점"),right,y+17.,19.,Sub,62.);
        }
        void Step(double right,double y,bool second)const
        {
            b.Text(second?TEXT("02"):TEXT("01"),right-48.,y,30.,Gold,48.,1.,true);
            b.End(TEXT("/ 02"),right,y+12.,18.,Sub,39.);
        }
    };

    // Read only the thumbnails in view. The existing colour recap atlas
    // already contains an indexed still of each of the 24 real locations.
    TMap<int,TStrongObjectPtr<UTexture2D>> NotebookPhotos;
    void NotebookPhoto(const Paint& b,int id,double x,double y,double w,double h,bool shade=false)
    {
        if(!NotebookPhotos.Contains(id))ReadStill(id,NotebookPhotos.Add(id));
        const auto& photo=NotebookPhotos.FindChecked(id);
        if(!photo.IsValid()||!photo->GetResource())return;
        const double u=FMath::Min(1.,w/(2.*h)),v=FMath::Min(1.,2.*h/w);
        // Crop the texture to match the rounded edge of the card. A square
        // texture drawn over the border would cover its highlighted corners.
        constexpr double radius=7.;
        auto strip=[&](double top,double height,double cut){
            if(height<=0.)return;
            b.C->K2_DrawTexture(photo.Get(),V2(x+cut,y+top)*b.S,V2(w-2.*cut,height)*b.S,
                V2((1.-u)*.5+cut/w*u,(1.-v)*.5+top/h*v),V2((w-2.*cut)/w*u,height/h*v),Color::White,BLEND_Opaque);
            if(shade){
                auto shadow=[h](double dy){return Color(.002f,.004f,.006f,float(.12+.87*dy/h));};
                b.Fade(x+cut,y+top,w-2.*cut,height,shadow(top),shadow(top+height));
            }
        };
        strip(radius,h-2.*radius,0.);
        for(int j=0;j<4;++j){
            const double a=FMath::RoundToDouble(j*radius*b.S/4.)/b.S;
            const double z=j==3?radius:FMath::RoundToDouble((j+1)*radius*b.S/4.)/b.S;
            const double cut=radius-FMath::Sqrt(FMath::Max(0.,radius*radius-FMath::Square(radius-(a+z)*.5)));
            strip(a,z-a,cut);
            strip(h-z,z-a,cut);
        }
    }
    void NotebookBack(const NotebookStyle& s,double x,double y,double w,const FString& hint=FString(),double px=16.)
    {
        s.b.Rect(x,y,w,1.,s.Edge);
        const bool over=MenuTarget(EKeys::Tab,x-5.,y+9.,116.,50.);
        s.Key(TEXT("Tab"),x,y+18.,45.,over);
        s.b.Text(TEXT("이전"),x+55.,y+22.,18.,over?s.Gold:s.White);
        s.b.End(hint,x+w-(px<15.?36.:11.),y+23.,px,s.Sub,w-158.);
    }
    // Outlines identify the six categories independently of selection colour.
    void TypeGlyph(const Paint& b,const FString& type,double x,double y,Color ink)const
    {
        auto line=[&](double x0,double y0,double x1,double y1){
            b.Line(x+x0,y+y0,x+x1,y+y1,ink,1.9);
        };
        auto ring=[&](double cx,double cy,double r){
            for(int j=0;j<16;++j){
                double a=j*PI/8.,z=(j+1)*PI/8.;
                line(cx+r*FMath::Cos(a),cy+r*FMath::Sin(a),cx+r*FMath::Cos(z),cy+r*FMath::Sin(z));
            }
        };
        if(type==TEXT("machine")){
            ring(16,16,10);ring(16,16,4);
            for(int j=0;j<8;++j){
                double a=j*PI/4.,u=FMath::Cos(a),v=FMath::Sin(a);
                b.Line(x+16.+10.*u,y+16.+10.*v,x+16.+14.*u,y+16.+14.*v,ink,4.);
            }
        }else if(type==TEXT("transport")){
            line(2,22,2,6);line(2,6,19,6);line(19,6,19,22);line(2,22,5,22);
            line(19,12,25,12);line(25,12,30,17);line(30,17,30,22);line(30,22,28,22);
            ring(9,23,3.6);ring(24,23,3.6);line(13,22,20,22);
        }else if(type==TEXT("fall")){
            line(2,5,15,5);line(15,5,15,10);line(15,10,2,10);line(2,10,2,5);
            line(23,4,23,21);line(17,15,23,21);line(23,21,29,15);line(2,27,30,27);
        }else if(type==TEXT("fire")){
            line(15,2,25,12);line(25,12,27,20);line(27,20,23,27);line(23,27,16,30);
            line(16,30,8,27);line(8,27,5,20);line(5,20,9,10);line(9,10,13,16);
            line(13,16,16,10);line(16,10,15,2);line(12,28,12,24);line(12,24,17,18);
            line(17,18,21,24);line(21,24,20,28);
        }else if(type==TEXT("chem")){
            line(10,3,22,3);line(13,3,13,12);line(19,3,19,12);
            line(13,12,4,27);line(4,27,28,27);line(28,27,19,12);line(9,19,23,19);
        }else{
            line(19,2,5,18);line(5,18,14,18);line(14,18,12,30);
            line(12,30,27,13);line(27,13,18,13);line(18,13,19,2);
        }
    }
    void TypesPage(const Paint& b)
    {
        const NotebookStyle s(b);
        const double x=(b.W-802.)*.5,y=(b.H-636.)*.5;
        const auto kinds=Test.Categories();
        const int n=DraftTypes.Num();
        s.Panel(x-43.,y,888.,636.);
        s.Title(x,y+39.,TEXT("관리자  /  종합 점검"),TEXT("출제 유형 선택"),640.);
        s.Pill(x+802.,y+61.,TEXT("복수 선택 가능"));
        b.Text(Ito(n)+TEXT("개 유형 선택"),x,y+141.,18.,n?s.White:s.Gold,177.,0.,true);
        b.End(n==0?TEXT("출제할 사고 유형을 선택하세요."):
              n==1?TEXT("4건을 모두 푼 뒤 앞서 푼 사례 중 하나가 다시 나옵니다."):
              n==2?TEXT("두 유형에서 3건과 2건을 무작위로 뽑습니다."):
              n>5?TEXT("선택한 유형 중 5개를 무작위로 뽑아 1건씩 배정합니다."):
              TEXT("선택한 각 유형에서 서로 다른 사례를 뽑습니다."),x+802.,y+142.,17.,n?s.Sub:s.Gold,605.);
        for(int i=0;i<kinds.Num();++i){
            const double px=x+i%2*407.,py=y+188.+i/2*91.;
            const bool set=DraftTypes.Contains(kinds[i]);
            const bool over=MenuTarget(NumberKey(i+1),px,py,395.,78.);
            s.CardBox(px,py,395.,78.,over,over);
            b.Center(Ito(i+1),px+28.,py+27.,17.,s.Sub);
            TypeGlyph(b,kinds[i],px+57.,py+23.,set?s.Sub:s.Edge);
            b.Text(Test.CategoryName(kinds[i]),px+107.,py+22.,24.,set?s.White:s.Sub,210.,0.,true);
            b.Box(px+345.,py+25.,29.,29.,set?s.Gold:s.Edge,5.);
            if(set)b.Check(px+359.,py+39.,s.Ink,1.25);
            else b.Box(px+347.,py+27.,25.,25.,over?s.Focus:s.Tile,4.);
        }
        const bool all=MenuTarget(EKeys::Seven,x,y+459.,159.,51.);
        s.Key(TEXT("7"),x,y+469.,32.,all);
        b.Text(n==kinds.Num()?TEXT("전체 해제"):TEXT("전체 선택"),x+42.,y+473.,18.,all?s.Gold:s.White);
        b.End(TEXT("이수 기준    5건 모두 각각 ")+Ito(Test.PassLine())+TEXT("점 이상"),x+802.,y+474.,17.,s.Sub,540.);
        NotebookBack(s,x,y+522.,802.);
        const bool start=n&&MenuTarget(EKeys::Enter,x+557.,y+541.,245.,58.);
        b.Box(x+557.,y+541.,245.,58.,n?(start?s.White:s.Gold):s.Tile,9.);
        b.Keycap(TEXT("Enter"),x+572.,y+553.,55.,32.,s.Ink,n?s.White:s.Sub);
        b.Text(TEXT("새 점검 시작"),x+640.,y+556.,19.,n?s.Ink:s.Sub,109.,0.,true);
        const Color tip=n?s.Ink:s.Sub;
        b.Line(x+763.,y+570.,x+779.,y+570.,tip,2.);
        b.Line(x+772.,y+563.,x+779.,y+570.,tip,2.);
        b.Line(x+772.,y+577.,x+779.,y+570.,tip,2.);
    }
    void PracticePages(const Paint& b)
    {
        const NotebookStyle s(b);
        const bool pick=State==Page::Cases;
        const double w=pick?872.:916.,h=pick?644.:652.,x=(b.W-w)*.5,y=(b.H-h)*.5;
        const double width=(w-12.)*.5,height=pick?192.:122.,first=y+(pick?140.:146.);
        const auto plant=Test.Floor(pick?Facility:0);
        const JA& choices=List(plant,TEXT("choices"));
        const int count=pick?choices.Num():List(Test.Book,TEXT("floors")).Num();
        s.Panel(x-44.,y,w+88.,h);
        s.Title(x,y+39.,pick?TEXT("사례별 연습  /  ")+Str(plant,TEXT("code")):TEXT("현장 수첩  /  사례별 연습"),
            pick?NameOf(Facility):TEXT("사업장 선택"),w-132.);
        s.Step(x+w,y+56.,pick);
        int focus=0;
        for(int i=0;i<count;i++){
            const double px=x+i%2*(width+12.),py=first+i/2*(height+12.);
            if(MenuTarget(NumberKey(i+1),px,py,width,height))focus=i;
        }
        for(int i=0;i<count;i++){
            const double px=x+i%2*(width+12.),py=first+i/2*(height+12.);
            const bool on=focus==i;
            s.CardBox(px,py,width,height,on,on);
            if(pick){
                const int id=int(N(choices,i));
                auto c=Test.Case(id);
                const double pad=on?2.:1.;
                NotebookPhoto(b,id,px+pad,py+pad,width-2.*pad,height-2.*pad,true);
                s.Key(Ito(i+1),px+17.,py+14.,32.,on);
                b.Text(Id(id)+TEXT("  ·  ")+Str(c,TEXT("category")),px+20.,py+86.,15.,s.Gold,width-70.,0.,true);
                b.Text(Card(c),px+20.,py+111.,23.,s.White,width-67.,0.,true);
                b.Text(Str(c,TEXT("area")),px+20.,py+148.,16.,s.Sub,width-67.);
                s.Arrow(px+width-30.,py+140.,on);
            }else{
                auto f=Test.Floor(i);
                s.Key(Ito(i+1),px+20.,py+45.,32.,on);
                b.Text(Str(f,TEXT("code"))+TEXT("   ·   ")+Ito(List(f,TEXT("choices")).Num())+TEXT("건"),px+68.,py+18.,15.,s.Gold,225.,0.,true);
                b.Text(Str(f,TEXT("title")),px+68.,py+43.,23.,s.White,width-117.,0.,true);
                b.Text(Str(f,TEXT("route")),px+68.,py+81.,16.,s.Sub,width-117.);
                s.Arrow(px+width-30.,py+61.,on);
            }
        }
        NotebookBack(s,x,y+h-88.,w,pick?TEXT("번호를 선택하고 표시된 작업 구역으로 이동하세요."):TEXT("연습할 사업장을 고르세요."));
    }
    void HelpPage(const Paint& b)
    {
        const NotebookStyle s(b);
        const double x=(b.W-926.)*.5,y=(b.H-678.)*.5;
        s.Panel(x-44.,y,1014.,678.);
        s.Title(x,y+38.,TEXT("현장 수첩  /  도움말"),TEXT("조작과 채점 기준"),837.);
        const bool guideOver=MenuTarget(EKeys::T,x+607.,y+53.,230.,49.);
        b.Box(x+607.,y+53.,230.,49.,guideOver?s.White:s.Gold,8.);
        b.Text(TEXT("T    HUD 튜토리얼"),x+722.,y+65.,19.,s.Ink,208.,.5,true);
        for(int sign:{-1,1}){
            const double spine=x+905.,edge=spine+sign*16.;
            b.Line(spine,y+68.,edge,y+64.,s.White,2.);
            b.Line(spine,y+91.,edge,y+87.,s.White,2.);
            b.Line(edge,y+64.,edge,y+87.,s.White,2.);
            b.Line(spine,y+68.,spine,y+91.,s.White,2.);
        }
        const TCHAR* labels[]={TEXT("이동"),TEXT("현장"),TEXT("수첩"),TEXT("포드"),TEXT("진행")};
        const TCHAR* keys[][5]={
            {TEXT("WASD"),TEXT("방향키"),TEXT("W 또는 ↑ 두 번"),TEXT("Space"),TEXT("V")},
            {TEXT("E"),TEXT("E 두 번"),TEXT("M")},
            {TEXT("Esc"),TEXT("숫자 / 클릭"),TEXT("H"),TEXT("Tab")},
            {TEXT("Q"),TEXT("Enter"),TEXT("Esc")},
            {TEXT("Tab"),TEXT("E / Enter")}
        };
        const TCHAR* notes[][5]={
            {TEXT("이동"),TEXT("이동"),TEXT("유지할 때 달리기"),TEXT("점프"),TEXT("시점")},
            {TEXT("대화 · 출입문"),TEXT("물건 집기 · 설치 · 설비 조작"),TEXT("지도")},
            {TEXT("메뉴 · 수첩"),TEXT("선택"),TEXT("안내 표시"),TEXT("이전")},
            {TEXT("안전 도우미"),TEXT("질문 전송"),TEXT("닫기")},
            {TEXT("사고 재연 건너뛰기"),TEXT("점검 시작")}
        };
        for(int i=0;i<5;++i){
            const double py=y+147.+i*56.;
            if(i)b.Rect(x,py-14.,926.,1.,s.Edge);
            b.Text(labels[i],x,py+1.,19.,s.Gold,63.,0.,true);
            double px=x+73.;
            for(int j=0;j<5&&keys[i][j];++j){
                const double w=FMath::Max(29.,b.Size(keys[i][j],15.)+17.);
                s.Key(keys[i][j],px,py,w,false,28.,15.);
                b.Text(notes[i][j],px+w+9.,py+3.,16.,s.White);
                px+=w+b.Size(notes[i][j],16.)+31.;
            }
        }
        for(int j=0;j<2;++j){
            const double px=x+j*419.,py=y+434.,w=j?507.:405.;
            s.CardBox(px,py,w,139.);
            b.Text(j?TEXT("감점 기준"):TEXT("이수 기준"),px+21.,py+15.,15.,s.Gold,w-42.,0.,true);
            b.Text(j?TEXT("오류 또는 새 힌트마다 1점"):TEXT("5건 모두 각각 ")+Ito(Test.PassLine())+TEXT("점 이상"),px+21.,py+41.,21.,s.White,w-42.,0.,true);
            b.Wrap(j?TEXT("조치·선행조건·이유 오류와 포드의 새 사고 힌트에 적용됩니다. 독립된 조치는 순서와 무관합니다."):
                TEXT("한 건이라도 ")+Ito(Test.PassLine())+TEXT("점 미만이면 5건 모두 재시험입니다."),px+21.,py+78.,w-42.,15.,s.Sub,2,7.);
        }
        NotebookBack(s,x,y+591.,926.,TEXT("조문 출처   산업안전보건기준에 관한 규칙   ·   원문 링크는 현장 조치 근거집에서 확인하세요."),14.);
    }
    // A single completed case has room for a large still and a full breakdown.
    // Keep all completed cases on screen as the assessment progresses.
    void DrawPaper(const Paint& b)
    {
        const NotebookStyle s(b);
        const Assessment& paper=Paper();
        const int count=paper.Closed.Num(),total=paper.Practice?1:paper.Legacy?6:Assessment::Size;
        const bool full=paper.Phase==Stage::Results,expanded=count==1;
        const double h=count<3?544.:650.,x=(b.W-872.)*.5,y=(b.H-h)*.5;
        s.Panel(x-44.,y,960.,h);
        s.Title(x,y+39.,paper.Practice?TEXT("개별 연습  /  조치 기록"):TEXT("현장 평가  /  제 ")+Ito(paper.Sheet+1)+TEXT("회"),
            !full?TEXT("진행 중인 점검"):paper.Practice?TEXT("현장 연습 완료"):paper.Passed()?TEXT("평가 통과"):TEXT("다시 확인이 필요합니다"),680.);
        s.Pill(x+872.,y+61.,full&&!paper.Practice?Ito(paper.Score())+TEXT(" / ")+Ito(total*10)+TEXT("점"):
            Ito(count)+TEXT(" / ")+Ito(total)+TEXT("건 완료"));
        b.Text(TEXT("점검 진행도"),x,y+147.,17.,s.White,100.,0.,true);
        const double segment=361./total;
        for(int j=0;j<total;++j){
            const double px=x+103.+j*segment;
            b.Box(px,y+155.,segment-7.,8.,j<=count?s.Gold:s.Edge,4.);
            if(j==count)b.Box(px+1.,y+156.,segment-9.,6.,s.Tile,3.);
        }
        b.End(paper.Practice?TEXT("연습 점수는 평가 기록에 포함되지 않습니다."):
            paper.Legacy?TEXT("통과 기준   총 40점 이상  ·  중대재해 사례 0점 제외"):
            TEXT("5건 모두 각각 ")+Ito(paper.PassLine())+TEXT("점 이상 이수  ·  한 건이라도 미달하면 전체 재시험"),
            x+846.,y+149.,15.,s.Sub,359.);
        const double first=y+204.,bottom=y+h-85.,step=(bottom-first-18.)/FMath::Max(1,count);
        for(int i=0;i<count;++i){
            const auto& r=paper.Closed[i];
            const int id=r.Scenario;
            auto c=paper.Case(id);
            const double py=first+step*i,rh=expanded?223.:step-8.;
            const bool over=MenuTarget(NumberKey(i+1),x,py,872.,rh);
            s.CardBox(x,py,872.,rh,over,over);
            const FString info=Id(id)+TEXT("  ·  ")+Str(c,TEXT("category"))+TEXT("  /  ")+NameOf(r.Floor);
            const int amounts[]={r.Actions,r.Premature,r.Reasons,r.Hints.Num()};
            const TCHAR* labels[]={TEXT("조치 오류"),TEXT("순서 오류"),TEXT("이유 오답"),TEXT("힌트 사용")};
            if(expanded){
                NotebookPhoto(b,id,x+20.,py+20.,213.,183.);
                s.Key(Ito(i+1),x+252.,py+50.,32.,over);
                b.Text(info,x+299.,py+19.,15.,s.Sub,420.);
                b.Text(Card(c),x+299.,py+45.,28.,s.White,420.,0.,true);
                b.Text(Str(c,TEXT("area")),x+299.,py+85.,16.,s.Sub,420.);
                s.Score(x+852.,py+43.,r.Points());
                b.Rect(x+252.,py+129.,600.,1.,s.Edge);
                for(int j=0;j<4;j++){
                    const double lx=x+252.+150.*j;
                    if(j)b.Rect(lx,py+144.,1.,58.,s.Edge);
                    b.Center(labels[j],lx+75.,py+144.,15.,s.Sub);
                    b.Text(Ito(amounts[j])+TEXT("회"),lx+75.,py+170.,21.,s.White,133.,.5,true);
                }
            }else{
                const double mid=py+rh*.5;
                s.Key(Ito(i+1),x+15.,mid-16.,32.,over);
                const double left=x+(rh>80.?172.:64.);
                if(rh>80.)NotebookPhoto(b,id,x+61.,mid-30.,98.,60.);
                b.Text(Card(c),left,mid-22.,18.,s.White,x+409.-left,0.,true);
                b.Text(info,left,mid+4.,14.,s.Sub,x+409.-left);
                for(int j=0;j<4;j++){
                    const double cx=x+454.+j*76.;
                    b.Center(labels[j],cx,mid-20.,13.,s.Sub,73.);
                    b.Center(Ito(amounts[j])+TEXT("회"),cx,mid+1.,15.,amounts[j]?s.Gold:s.White,72.);
                }
                b.Text(Ito(r.Points())+TEXT(" / 10점"),x+821.,mid-13.,19.,s.Gold,103.,1.,true);
                s.Arrow(x+848.,mid,over);
            }
        }
        b.Rect(x,bottom,872.,1.,s.Edge);
        const bool back=MenuTarget(EKeys::E,x-4.,bottom+8.,196.,52.);
        s.Key(TEXT("E"),x,bottom+18.,32.,back);
        b.Text((Home||OnShelf)?TEXT("수첩으로 돌아가기"):TEXT("현장 복귀"),x+43.,bottom+22.,18.,back?s.Gold:s.White);
        if(count){
            const double right=x+863.;
            const bool open=expanded&&MenuTarget(EKeys::One,right-216.,bottom+8.,216.,52.);
            s.Key(expanded?TEXT("1"):TEXT("1 – ")+Ito(count),right-(expanded?216.:249.),bottom+18.,expanded?32.:65.,true);
            b.Text(TEXT("조치 기록과 근거 보기"),right-171.,bottom+22.,18.,open?s.Gold:s.White,171.);
        }
        if(full&&!paper.Practice&&!CourseRun){
            const bool more=MenuTarget(EKeys::Nine,x+320.,bottom+10.,167.,50.);
            b.Text(TEXT("9   다음 평가"),x+333.,bottom+22.,18.,more?s.White:s.Gold);
        }
    }
    void ActionRecord(const Paint& b,const Round& r)
    {
        const NotebookStyle s(b);
        const int id=r.Scenario,rows=r.Trail.Num()+1;
        const auto c=Test.Case(id);
        const bool alt=(r.Mask&ALT)!=0;
        const double rh=FMath::Min(74.,370./rows),h=272.+rh*rows,x=(b.W-818.)*.5,y=(b.H-h)*.5;
        s.Panel(x-40.,y,898.,h);
        s.Title(x,y+31.,Id(id)+TEXT("  /  ")+NameOf(r.Floor),Card(c),659.);
        s.Score(x+818.,y+47.,r.Points());
        int focus=0;
        for(int i=0;i<rows;++i)
            if(MenuTarget(NumberKey(i+1),x,y+125.+i*rh,818.,rh-6.))focus=i;
        for(int i=0;i<rows;++i){
            const int bit=i<r.Trail.Num()?r.Trail[i]:512;
            const double py=y+125.+i*rh,mid=py+(rh-6.)*.5;
            const bool on=i==focus;
            s.CardBox(x,py,818.,rh-6.,on);
            s.Key(Ito(i+1),x+16.,mid-16.,32.,on);
            b.Text(Label(id,bit,alt),x+66.,mid-24.,19.,s.White,692.,0.,true);
            b.Text(Str(Basis(id,bit,alt),TEXT("cite")),x+66.,mid+3.,14.,s.Sub,692.);
            s.Arrow(x+790.,mid,on);
        }
        b.Text(TEXT("공단 사례"),x,y+h-141.,16.,s.Gold,87.,0.,true);
        b.Text(Str(c,TEXT("caseTitle")),x+97.,y+h-144.,18.,s.White,716.,0.,true);
        b.Text(TEXT("자료 번호   ")+Str(c,TEXT("reference")),x,y+h-112.,14.,s.Sub,818.);
        NotebookBack(s,x,y+h-76.,818.,TEXT("기록 번호를 눌러 조치별 근거를 확인하세요."));
        if(CanRepeatCase()){
            const bool over=MenuTarget(EKeys::R,x+139.,y+h-67.,208.,50.);
            s.Key(TEXT("R"),x+145.,y+h-58.,32.,over);
            b.Text(TEXT("이 현장 다시 연습"),x+187.,y+h-54.,16.,over?s.Gold:s.White);
        }
    }
