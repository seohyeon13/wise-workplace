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
    FString StartText()const
    {
        return TEXT("새 평가   ·   관리자 출제 유형 선택");
    }
    FString ProgressText()const
    {
        return TEXT("사고 유형을 고르면 5건을 배정합니다. 정문에서 출발하세요.");
    }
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
    void TitlePage(const Paint& b)const
    {
        const double w=FMath::Clamp(b.W*.383,489.,578.);
        const double x=46.,y=(b.H-690.)*.5;
        const double rw=w-2*x;
        b.Rect(0,0,w,b.H,Color(.004f,.014f,.024f,.981f));
        for(int i=0;i<26;++i){
            const float fade=1.f-i/26.f;
            b.Rect(w+4.*i,0,4.1,b.H,Color(.004f,.014f,.024f,.37f*fade*fade));
        }
        b.Rect(x,y+34,33,4,b.Mint);
        b.Text(TEXT("산업안전    /    현장 대응 훈련"),x+47,y+26.,15.,b.Mint,rw-52.);
        b.Text(TEXT("SafeFactory"),x-3.,y+56.,53.,b.White,rw);
        b.Text(TEXT("본단지 5개 공장과 해진조선   ·   통합 보행로"),x,y+142.,17.,b.Fog,rw);
        const Assessment& rec=Session();
        const int completed=ContinueTest()?rec.Closed.Num():0;
        const double unit=(rw-20.)/Assessment::Size;
        for(int i=0;i<Assessment::Size;++i){
            const double px=x+i*(unit+5.);
            const Color c=i<completed?b.Mint:i==completed?b.Gold:b.Stem;
            b.Rect(px,y+212,unit,4,c);
            b.Center(Ito(i+1)+TEXT("차"),px+unit*.5,y+182.,15.,i>completed?b.Fog:c,unit);
        }
        b.Row(1,StartText(),ProgressText(),x,y+237,rw,73.,false,true);
        b.Row(2,TEXT("자유 탐방"),TEXT("세이프팩토리 본단지 입구에서 시작"),x,y+318.,rw,60.);
        b.Row(3,TEXT("사례별 연습"),TEXT("24건 중 한 건 선택    ·    평가 기록과 별도"),x,y+384.,rw,60.);
        b.Row(4,TEXT("조작 방법과 채점 기준"),FString(),x,y+450.,rw,43.);
        if(!Paper().Closed.IsEmpty())
            b.Row(5,TEXT("최근 기록    ·    ")+Ito(Paper().Closed.Num())+TEXT("건의 조치와 근거"),FString(),x,y+499.,rw,43.);
        if(ContinueTest())b.Row(6,ContinueLabel(),FString(),x,y+548.,rw,43.);
        b.Line(x,y+594,w-x,y+594,b.Stem);
        b.Text(TEXT("숫자 키   선택         ENTER   새 평가"),x,y+613.,14.,b.Fog,rw-71.);
        b.End(TEXT("9   종료"),w-x,y+613.,14.,b.Fog,69.);
        b.Text(TEXT("교육용 시뮬레이션입니다. 실제 작업은 현장 절차를 따르세요."),x,y+652,13.,b.Fog,rw);
        const double rx=b.W-314.,ry=b.H-99.;
        b.Rect(rx,ry,280,65,b.Ink);
        b.Rect(rx,ry,4.,65.,b.Gold);
        b.Text(TEXT("사고 상황 5건   /   각 10점"),rx+18,ry+9.,16.,b.White,248.);
        b.Text(TEXT("매 사례 6점 이상   ·   한 건이라도 미달 시 재시험"),rx+18,ry+37.,13.5,b.Mint,248.);
    }
    void TypesPage(const Paint& b)
    {
        const double x=(b.W-686.)*.5,y=(b.H-570.)*.5;
        b.Frame(x,y,686.,570.,TEXT("관리자  /  종합 점검"),TEXT("출제 유형 선택"),TEXT("복수 선택 가능"));
        const auto kinds=Test.Categories();
        const int n=DraftTypes.Num();
        for(int i=0;i<kinds.Num();i++){
            const double px=x+26.+(i%2)*322.,py=y+125.+(i/2)*78.;
            const bool set=DraftTypes.Contains(kinds[i]);
            const bool over=MenuTarget(NumberKey(i+1),px,py,312.,68.);
            b.Rect(px,py,312.,68.,set?b.Teal:over?b.Band:b.Navy);
            b.Key(Ito(i+1),px+18.,py+21.);
            b.Text(Test.CategoryName(kinds[i]),px+68.,py+18.,22.,b.White,180.);
            if(set)b.End(TEXT("선택"),px+291.,py+21.,16.,b.Mint);
        }
        const bool all=MenuTarget(EKeys::Seven,x+24.,y+365.,184.,43.);
        b.Text(n==kinds.Num()?TEXT("7   전체 해제"):TEXT("7   전체 선택"),x+28.,y+374.,17.,all?b.White:b.Mint);
        b.End(TEXT("선택 유형   ")+Ito(n)+(Test.PassLine()==6?TEXT("개    ·    5건 각 6점 이상 이수"):TEXT("개    ·    5건 배정")),x+656.,y+374.,16.,b.Fog);
        b.Text(n==0?TEXT("출제할 사고 유형을 선택하세요."):
               n==1?TEXT("4건을 모두 푼 뒤 앞서 푼 사례 중 하나가 다시 나옵니다."):
               n==2?TEXT("두 유형에서 3건과 2건을 무작위로 뽑아 순서를 섞습니다."):
               n>5?TEXT("선택 유형 중 5개를 무작위로 뽑아 1건씩 배정합니다."):
               TEXT("선택한 각 유형에서 서로 다른 사례를 뽑아 순서를 섞습니다."),x+28.,y+425.,17.,n?b.White:b.Gold,630.);
        b.Line(x+25.,y+471.,x+661.,y+471.,b.Stem);
        MenuTarget(EKeys::Tab,x+23.,y+487.,166.,61.);
        b.Text(TEXT("Tab   이전"),x+29.,y+503.,17.,b.Fog);
        if(n){
            const bool over=MenuTarget(EKeys::Enter,x+403.,y+488.,256.,56.);
            b.Rect(x+403.,y+488.,256.,56.,over?b.White:b.Gold);
            b.Center(TEXT("Enter   새 점검 시작"),x+531.,y+503.,18.,b.Ink);
        }
    }
    void ExitPage(const Paint& b)const
    {
        const double w=536.,x=(b.W-w)*.5,y=(b.H-265.)*.5;
        b.Frame(x,y,w,265.,TEXT("SAFE FACTORY"),TEXT("게임을 종료할까요?"));
        const bool safe=Test.Healthy;
        const FString prompt=!safe?TEXT("진행 상태를 저장하지 못했습니다. 폴더 권한과 여유 공간을 확인해 주세요."):
            Test.Practice?TEXT("개별 연습은 저장되지 않습니다. 기존 평가 기록은 유지됩니다."):
            Test.Pending()?TEXT("완료한 조치까지 저장했습니다. 다음 실행에서 같은 평가를 이어갈 수 있습니다."):
            TEXT("실행 중인 게임을 닫습니다.");
        b.Wrap(prompt,x+26,y+113.,w-52.,17.,safe?b.Fog:b.Brick,3,6.);
        b.Key(TEXT("E"),x+26,y+208.);
        b.Text(TEXT("종료"),x+67,y+211.,17.,b.White);
        b.End(TEXT("TAB   취소"),x+w-26,y+211.,17.,b.Mint);
    }
