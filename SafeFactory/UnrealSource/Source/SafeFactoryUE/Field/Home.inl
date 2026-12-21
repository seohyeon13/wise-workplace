    // The title view looks through the real visitor gate. Keep the persisted
    // paper separate so reading a result never replaces a drill or an open case.
    Assessment Shelf;
    bool Home=false,OnShelf=false,HaveShelf=false;
    double Opening=0.;
    void ReadShelf()
    {
        Shelf=Assessment();
        Shelf.Book=Test.Book;
        HaveShelf=Shelf.Book.IsValid() && Shelf.Restore();
        OnShelf=HaveShelf&&Test.Closed.IsEmpty();
    }
    const Assessment& Paper()const{return OnShelf?Shelf:Test;}
    const Assessment& Session()const{return HaveShelf&&(Test.Phase==Stage::Off||Test.Practice)?Shelf:Test;}
    bool ContinueTest()const{return Session().Pending()&&!Session().Practice;}
    FString ContinueLabel()const
    {
        const Assessment& a=Session();
        return TEXT("이어하기    ·    ")+Ito(a.Closed.Num())+TEXT(" / 5건    ·    ")+NameOf(a.Current.Floor);
    }
    void CloseHome()
    {
        if(Home && PC && P){
            PC->SetViewTarget(P);
            PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        }
        Home=false;
    }
    void HomeFrame()
    {
        const double t=.5-.5*FMath::Cos((Now-Opening)*.177);
        V eye(-896.-28.*t,7186.-21.*t,174.+14.*t);
        V focus(-785.+34.*t,5990.,78.-7.*t);
        if(!Cam.IsValid()||PC->GetViewTarget()!=Cam.Get()){
            Camera(eye,focus,76.);
            return;
        }
        CameraCenter=Here;
        Cam->SetActorLocationAndRotation(Area.Origin+eye,(focus-eye).Rotation());
    }
    // The title is typeset with the same Noto Serif KR wordmark as the web client.
    TStrongObjectPtr<UTexture2D> TitleMark;
    bool TriedTitleMark=false;
    void TitlePage(const Paint& b)
    {
        const NotebookStyle s(b);
        const double x=70.,y=(b.H-720.)*.5,w=502.;
        const Color ink=Color::FromSRGBColor(FColor(10,13,16));
        const Color gold=Color::FromSRGBColor(FColor(255,210,87));
        b.Rect(0.,0.,x+168.,b.H,ink);
        b.Fade(x+168.,0.,180.,b.H,ink,Color(.003f,.004f,.006f,.93f),true);
        b.Fade(x+348.,0.,395.,b.H,Color(.003f,.004f,.006f,.93f),Color(.002f,.003f,.004f,.18f),true);
        b.Rect(x+743.,0.,b.W-x-743.,b.H,Color(.002f,.003f,.004f,.18f));
        const double fy=y+48.;
        b.Line(x+2.,fy+4.,x+2.,fy+15.,gold,1.5);
        b.Line(x+2.,fy+15.,x+17.,fy+15.,gold,1.5);
        b.Line(x+17.,fy+15.,x+17.,fy+1.,gold,1.5);
        b.Line(x+17.,fy+1.,x+13.,fy+1.,gold,1.5);
        b.Line(x+13.,fy+1.,x+13.,fy+9.,gold,1.5);
        for(int i=0;i<2;i++){
            const double dx=x+2.+5.5*i;
            b.Line(dx,fy+5.,dx+5.5,fy+9.,gold,1.5);
            if(i)b.Line(dx,fy+5.,dx,fy+9.,gold,1.5);
        }
        b.Text(TEXT("산업안전    /    현장 대응 훈련"),x+27.,y+44.,16.,gold,w-28.,0.,true);
        if(!TriedTitleMark){
            TriedTitleMark=true;
            TitleMark.Reset(FImageUtils::ImportFileAsTexture2D(Data(TEXT("TitleMark.png"))));
        }
        if(TitleMark.IsValid()&&TitleMark->GetResource())
            b.C->K2_DrawTexture(TitleMark.Get(),V2(x,y+76.)*b.S,V2(386.,69.)*b.S,
                V2(0.,0.),V2(1.,1.),Color::White,BLEND_Translucent);
        else b.Text(TEXT("슬기로운 현장생활"),x,y+78.,46.,s.White,w,0.,true);

        const bool resume=ContinueTest(),records=!Paper().Closed.IsEmpty();
        const int completed=resume?Session().Closed.Num():0;
        const double unit=(w-8.*(Assessment::Size-1))/Assessment::Size;
        for(int i=0;i<Assessment::Size;i++){
            const double left=x+i*(unit+8.);
            b.Text(Ito(i+1)+TEXT("차"),left+unit*.5,y+173.,16.,i==completed?gold:i<completed?s.White:s.Sub,unit,.5,true);
            b.Rect(left,y+206.,unit,3.,i==completed?gold:i<completed?s.White:Color(1,1,1,.18f));
        }
        const double rh=330./(4+int(records)+int(resume))+(records?8.:0.);
        double top=y+231.;
        const bool compact=resume||records;
        auto entry=[&](int n,const FString& title,const FString& note){
            const bool hover=MenuTarget(NumberKey(n),x,top,w,rh);
            const bool active=n==1;
            if(active||hover)b.Box(x,top,w,rh,active?gold:s.Focus,9.);
            else b.Rect(x,top+rh-1.,w,1.,Color(1,1,1,.18f));
            const Color text=active?ink:hover?gold:s.White;
            const double cy=top+rh*.5;
            b.OutlineKey(Ito(n),x+18.,cy-16.,33.,text);
            b.Text(title,x+71.,cy-(compact?26.:29.),compact?19.:22.,text,w-125.,0.,true);
            b.Text(note,x+71.,cy+(compact?2.:6.),compact?14.:15.,active?ink:s.Sub,w-125.);
            b.Chevron(x+w-28.,cy,text);
            top+=rh;
        };
        entry(1,TEXT("새 평가"),TEXT("관리자 출제 유형 선택"));
        entry(2,TEXT("자유 탐방"),TEXT("본단지 정문에서 시작"));
        entry(3,TEXT("사례별 연습"),TEXT("24개 사례 중 하나 선택"));
        entry(4,TEXT("조작과 채점 기준"),TEXT("키 안내와 이수 조건"));
        if(records)entry(5,TEXT("최근 기록"),Ito(Paper().Closed.Num())+TEXT("건의 조치와 근거"));
        if(resume)entry(6,TEXT("이어하기"),Ito(Session().Closed.Num())+TEXT(" / 5건   ·   ")+NameOf(Session().Current.Floor));

        const double foot=y+652.;
        const Color go=MenuTarget(EKeys::Enter,x,foot-6.,184.,45.)?gold:s.White;
        b.OutlineKey(TEXT("Enter"),x,foot,57.,go);
        b.Text(TEXT("새 평가 시작"),x+66.,foot+5.,16.,go,115.,0.,true);
        const Color exit=MenuTarget(EKeys::Nine,x+w-80.,foot-6.,80.,45.)?gold:s.White;
        b.OutlineKey(TEXT("9"),x+w-69.,foot,33.,exit);
        b.Text(TEXT("종료"),x+w-26.,foot+5.,16.,exit,33.,0.,true);
        const double rx=b.W-488.,ry=y+600.;
        b.Box(rx,ry,400.,85.,gold,10.);
        b.Box(rx+4.,ry,396.,85.,s.Ink,9.);
        b.Disc({rx+35.,ry+42.},11.,gold);
        b.Disc({rx+35.,ry+42.},9.3,s.Ink);
        b.Check(rx+35.,ry+42.,gold,.7);
        b.Text(TEXT("5건 · 각 10점    /    모든 사례 6점 이상"),rx+61.,ry+17.,17.,s.White,323.,0.,true);
        b.Text(TEXT("한 건이라도 미달하면 5건 모두 재시험입니다."),rx+61.,ry+47.,14.,s.Sub,323.);
    }

    void ExitPage(const Paint& b)
    {
        const NotebookStyle s(b);
        const Color gold=Color::FromSRGBColor(FColor(255,210,87));
        const double w=609.,x=(b.W-w)*.5,y=(b.H-324.)*.5;
        b.Rect(0.,0.,b.W,b.H,Color(.002f,.003f,.004f,.44f));
        b.Box(x,y,w,324.,s.Edge,14.);
        b.Box(x+1.,y+1.,w-2.,33.,gold,13.);
        b.Box(x+1.,y+5.,w-2.,318.,s.Ink,13.);
        const double gx=x+47.,gy=y+48.;
        b.Line(gx,gy,gx,gy+16.,gold,2.);
        for(double dy:{0.,16.})b.Line(gx,gy+dy,gx+6.,gy+dy,gold,2.);
        b.Line(gx+6.,gy+8.,gx+19.,gy+8.,gold,2.);
        b.Chevron(gx+17.,gy+8.,gold);
        b.Text(TEXT("슬기로운 현장생활"),x+77.,y+44.,17.,gold,w-116.,0.,true);
        b.Text(TEXT("게임을 종료할까요?"),x+42.,y+91.,36.,s.White,w-84.,0.,true);
        const bool safe=Test.Healthy;
        const FString prompt=!safe?TEXT("진행 상태를 저장하지 못했습니다. 폴더 권한과 여유 공간을 확인해 주세요."):
            Test.Practice?TEXT("개별 연습은 저장되지 않습니다. 기존 평가 기록은 유지됩니다."):
            Test.Pending()?TEXT("완료한 조치까지 저장했습니다. 다음 실행에서 같은 평가를 이어갈 수 있습니다."):
            TEXT("실행 중인 게임을 닫습니다.");
        b.Wrap(prompt,x+42.,y+160.,w-84.,19.,safe?s.Sub:b.Brick,2,7.);
        for(int i=0;i<2;++i){
            const double left=x+42.+270.*i,top=y+224.;
            const bool over=MenuTarget(i?EKeys::Tab:EKeys::E,left,top,255.,61.);
            const Color text=i?(over?gold:s.White):s.Ink;
            b.Box(left,top,255.,61.,i?(over?gold:s.Edge):(over?Color::FromSRGBColor(FColor(255,224,138)):gold),9.);
            if(i)b.Box(left+1.,top+1.,253.,59.,over?s.Focus:s.Ink,8.);
            b.OutlineKey(i?TEXT("Tab"):TEXT("E"),left+(i?79.:87.),top+14.,i?45.:33.,text);
            b.Text(i?TEXT("취소"):TEXT("종료"),left+(i?139.:135.),top+17.,19.,text,64.,0.,true);
        }
    }
