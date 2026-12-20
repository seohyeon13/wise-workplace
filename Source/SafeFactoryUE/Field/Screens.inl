    // Use the same metrics for the 720p minimum, high-DPI and ultrawide.
    void DrawTrail(const Paint& b,const Round& r,double x,double y,double w,bool select)const
    {
        double row=select?53.:41.;
        for(int k=0;k<=r.Trail.Num();++k){
            int bit=k<r.Trail.Num()?r.Trail[k]:512;
            if(bit==512 && !select)break;
            const JO spec=Basis(r.Scenario,bit,(r.Mask&ALT)!=0);
            b.Rect(x,y,w,row-3,b.Navy);
            if(select)b.Key(Ito(k+1),x+9,y+11.,27.,25.);
            else b.Rect(x+12,y+14,8,8,b.Mint);
            b.Text(Label(r.Scenario,bit,(r.Mask&ALT)!=0),x+(select?49.:33.),y+(select?4.:8.),16.,b.White,w-58.);
            if(select)b.Text(Str(spec,TEXT("cite")),x+49,y+27.,13.,b.Fog,w-61.);
            y+=row;
        }
    }
    FString AfterAction(int id,int bit,bool alt,bool review)const
    {
        if(bit==STOP)return TEXT("표시된 물건을 더블클릭해 집고 실제 설비에 설치하세요.");
        if(bit==512)return Str(Test.Case(id),TEXT("conclusion"));
        if(review){
            const int needs=Num(Basis(id,bit,alt),TEXT("needs"));
            if(!needs)return TEXT("작업 중지 후 이 조치를 선택할 수 있습니다.");
            TArray<FString> prior;
            for(int k:{1,2,4,8,HELPER})if(k&needs)prior.Add(Label(id,k));
            return TEXT("먼저 확인한 조치    ")+FString::Join(prior,TEXT(" / "));
        }
        if(Test.Done())return TEXT("요청한 조치를 모두 확인했습니다. 담당자에게 인계하세요.");
        TArray<FString> choices;
        for(int a:{1,2,4,8,HELPER})
            if((Test.All(id)&a)&&!(Test.Current.Mask&a)&&!Test.Missing(a))choices.Add(Label(id,a));
        if(choices.IsEmpty())return TEXT("현장에서 다음 조치를 확인하세요.");
        if(choices.Num()==1)return TEXT("다음에 가능한 조치    ")+choices[0];
        return TEXT("지금 선택 가능   ·   순서 자유    ")+FString::Join(choices,TEXT(" / "));
    }
    // D05-1. The explanation, reference and actual case always appear together.
    void Explain(const Paint& b,int id,int bit,bool alt,double center,bool review)
    {
        const auto spec=Basis(id,bit,alt);
        const JO c=Test.Case(id);
        const FString why=Str(spec,TEXT("why")),cite=Str(spec,TEXT("cite"));
        const FString next=AfterAction(id,bit,alt,review);
        const Color night=Color::FromSRGBColor(FColor(11,18,21)),mint=Color::FromSRGBColor(FColor(143,227,184));
        const Color yellow=Color::FromSRGBColor(FColor(255,210,87));
        const double x=center-354.,top=(b.H-720.)*.5;
        const bool caseResult=CourseRun&&!review&&bit==512;
        const bool peek=!review&&ViewingField&&!caseResult;
        const double by=peek?b.H-86.:top+572.;
        if(!peek){
            b.Rect(0.,0.,b.W,b.H,Color(.003f,.008f,.01f,.60f));
            b.Vignette({center,b.H*.5},{855.,607.},.97);
            b.Disc({center,top+100.},42.,mint);
            b.Check(center,top+100.,night,2.18);
            const FString heading=review?TEXT("조치 기록 · "):TEXT("확인 완료 · ");
            b.Text(heading+Id(id)+TEXT(" ")+Card(c),center,top+155.,19.,mint,790.,.5,true);
            b.Text(Label(id,bit,alt),center,top+191.,36.,b.White,934.,.5,true);
            const auto question=bit==STOP?Child(Test.Book,TEXT("stop")):
                bit==512?Child(Test.Book,TEXT("verify")):Child(Test.Goal(id,bit),TEXT("reason"));
            const auto& options=List(question,TEXT("options"));
            const int correct=Num(question,TEXT("index"),-1);
            FString message;
            if(bit==STOP)message=TEXT("위험이 임박하면 작업부터 멈추고 사람을 먼저 대피시켜야 합니다.");
            else if(options.IsValidIndex(correct))message=options[correct]->AsString();
            b.Center(message,center,top+250.,22.,b.White,930.);
            b.Box(x,top+304.,708.,178.,Color(1,1,1,.09f),11.);
            b.Wrap(why,x+22.,top+320.,664.,18.,b.White,3,9.);
            b.Text(TEXT("근거"),x+22.,top+408.,18.,mint,83.,0.,true);
            b.Text(cite,x+120.,top+408.,18.,b.White,566.);
            b.Text(TEXT("공단 사례"),x+22.,top+438.,18.,mint,88.,0.,true);
            b.Text(Str(c,TEXT("caseTitle")),x+120.,top+438.,18.,b.White,566.);
            b.Center(next,center,top+510.,18.,b.Mist,1010.);
        }else b.Box(center-234.,by-8.,468.,76.,night,16.);
        const double left=center-(peek?204.:review?205.:164.);
        const double width=review?252.:166.;
        const bool over=MenuTarget(EKeys::E,left,by,width,60.);
        b.Box(left,by,width,60.,over?b.White:yellow,11.);
        b.Keycap(TEXT("E"),left+14.,by+13.,34.,33.,night,Color::White);
        b.Text(review?TEXT("조치 기록으로 돌아가기"):caseResult?(Test.Phase==Stage::Results?TEXT("최종 결과"):TEXT("다음 사례")):TEXT("계속 진행"),left+60.,by+16.,21.,night,width-73.,0.,true);
        const double right=left+width+29.;
        const bool tab=MenuTarget(EKeys::Tab,right,by,peek?224.:145.,60.);
        b.Keycap(TEXT("TAB"),right,by+13.,53.,33.,night,Color::White);
        b.Text(review?TEXT("이전"):caseResult?TEXT("결과표"):peek?TEXT("확인 내용 다시 보기"):TEXT("현장 보기"),right+64.,by+18.,18.,tab?yellow:b.White,peek?163.:87.,0.,true);
    }
    // C06 / C07. The browser uses the same two columns with its own
    // fullscreen, audio and frame meter controls. Standalone keeps its keys.
    void FieldMenu(const Paint& b)
    {
        const bool open=State==Page::Notes;
        const double x=(b.W-1280.)*.5+85.,y=(b.H-720.)*.5;
        const Color yellow(1.f,.704f,.117f),dim(.008f,.019f,.025f,.09f),night(.002f,.008f,.011f,.97f);
        b.Fade(0,0,b.W*(open?.60:.32),b.H,night,Color(.004f,.019f,.025f,.82f),true);
        b.Fade(b.W*(open?.60:.32),0,b.W*(open?.40:.68),b.H,Color(.004f,.019f,.025f,.82f),dim,true);
        b.Fade(0,b.H-201.,b.W,201.,Color(0,0,0,0),Color(.002f,.004f,.006f,.68f));
        b.Rect(x+3.,y+105.,4.,18.,b.White);b.Rect(x+12.,y+105.,4.,18.,b.White);
        b.Text(TEXT("현장 메뉴"),x+32.,y+98.,22.,b.White);
        const bool go=MenuTarget(EKeys::E,x,y+185.,361.,93.);
        const Color on=go||!open?yellow:b.White;
        b.Text(TEXT("계속하기"),x,y+202.,52.,on,231.);
        b.Keycap(TEXT("Esc"),x+261.,y+221.,52.,34.,on,night,true);
        const bool read=MenuTarget(open?EKeys::Escape:EKeys::One,x,y+283.,361.,93.);
        const Color active=read||open?yellow:b.White;
        b.Text(TEXT("현장 수첩"),x,y+300.,52.,active,250.);
        const double arrow=x+(open?278.:308.),sign=open?1.:-1.;
        b.Line(arrow,y+333.,arrow+sign*28.,y+333.,active,2.6);
        for(int j:{-1,1})b.Line(arrow,y+333.,arrow+sign*11.,y+333.+j*11.,active,2.6);
        const bool exit=MenuTarget(EKeys::Nine,x,y+400.,298.,64.);
        b.Text(TEXT("게임 종료"),x,y+415.,29.,exit?yellow:b.White);
        if(open){
            const double left=x+466.;
            double row=y+93.;
            auto item=[&](FKey key,const FString& label,const FString& note=FString(),bool focus=false){
                const double height=note.IsEmpty()?75.:100.;
                const bool over=MenuTarget(key,left-10.,row,484.,height);
                const Color ink=over||focus?yellow:b.White;
                b.Text(label,left+(over?6.:0.),row+13.,focus?36.:31.,ink,402.);
                if(!note.IsEmpty())b.Text(note,left,row+65.,18.,b.Paper,408.);
                b.Chevron(left+436.,row+height*.5,ink);
                row+=height;
            };
            if(ContinueTest())item(EKeys::Six,TEXT("이어하기"),ContinueLabel(),true);
            if(!CourseRun){
                item(EKeys::One,TEXT("새 점검 · 출제 유형 선택"));
                item(EKeys::Two,TEXT("자유 탐방"));
                item(EKeys::Three,TEXT("사례별 연습"));
            }
            item(EKeys::Four,TEXT("조작과 채점 기준"));
            if(!Paper().Closed.IsEmpty())item(EKeys::Five,OnShelf?TEXT("저장된 기록"):TEXT("이번 점검 기록"));
            b.Rect(left-58.,y+106.,1.6,row-y-117.,Color(1,1,1,.29f));
        }
        const bool info=MenuTarget(EKeys::H,x,y+608.,222.,53.);
        const bool help=MenuTarget(EKeys::Four,x+239.,y+608.,265.,53.);
        b.Text(Quiet?TEXT("H    화면 안내   꺼짐"):TEXT("H    화면 안내   켜짐"),x,y+624.,19.,info?yellow:b.White);
        b.Text(TEXT("4    조작과 채점 기준"),x+245.,y+624.,19.,help?yellow:b.White);
    }
    // A course shows the last handover here, then the combined final paper.
    void SessionSummary(const Paint& b,const Assessment& paper)
    {
        const auto& r=paper.Closed.Last();
        const double w=550.,x=(b.W-w)*.5,y=(b.H-720.)*.5+46.,cx=b.W*.5;
        const Color red(.38f,.015f,.012f),ink(.013f,.016f,.020f),rule(.41f,.43f,.45f);
        b.Rect(0.,0.,b.W,b.H,Color(0.f,0.f,0.f,.34f));
        b.Rect(x+6.,y+8.,w,634.,Color(0,0,0,.3f));
        b.Rect(x,y,w,634.,Color(.992f,.982f,.944f));
        b.Box(cx-86.,y-20.,172.,49.,rule,6.);
        b.Fade(cx-85.,y-17.,170.,43.,Color(.82f,.84f,.86f),Color(.32f,.34f,.36f));
        b.Box(cx-9.,y-14.,18.,18.,ink,9.);
        const FString title=CourseRun?FString::Printf(TEXT("사례 결과표   %d / %d"),paper.Closed.Num(),Assessment::Size):TEXT("연습 결과표");
        b.Center(title,cx,y+50.,35.,ink,w-82.);
        b.Center(Card(paper.Case(r.Scenario)),cx,y+106.,21.,ink,w-100.);
        b.Rect(x+50.,y+148.,w-100.,1.6,ink);b.Rect(x+50.,y+152.,w-100.,.9,ink);
        b.End(Ito(r.Points()),x+207.,y+170.,103.,red,143.);
        b.Text(TEXT("점"),x+216.,y+245.,34.,red);
        const V2 stamp(x+411.,y+243.);
        for(int i=0;i<60;++i){
            const double a=2.*PI*i/60.,c=2.*PI*(i+1)/60.;
            b.Line(stamp.X+62.*FMath::Cos(a),stamp.Y+62.*FMath::Sin(a),stamp.X+62.*FMath::Cos(c),stamp.Y+62.*FMath::Sin(c),red,3.8);
        }
        b.Center(CourseRun?TEXT("점검"):TEXT("연습"),stamp.X,stamp.Y-41.,28.,red);
        b.Center(TEXT("완료"),stamp.X,stamp.Y,28.,red);
        const FString labels[]={TEXT("조치 오류"),TEXT("순서 오류"),TEXT("이유 오류"),TEXT("힌트 사용")};
        const int values[]={r.Actions,r.Premature,r.Reasons,r.Hints.Num()};
        for(int i=0;i<=2;++i)b.Rect(x+50.,y+332.+49.*i,450.,1.,rule);
        for(double at:{50.,180.,275.,405.,500.})b.Rect(x+at,y+332.,1.,99.,rule);
        for(int i=0;i<4;++i){
            const double left=x+50.+225.*(i%2),row=y+345.+49.*(i/2);
            b.Center(labels[i],left+65.,row,18.,ink,120.);
            b.Center(Ito(values[i])+TEXT("회"),left+177.,row,19.,values[i]?red:ink,80.);
        }
        if(CourseRun){
            const bool last=paper.Phase==Stage::Results;
            const FString next=last?TEXT("5건의 점수와 이수 여부를 확인하세요."):
                TEXT("다음 현장   ·   ")+NameOf(paper.Current.Floor)+TEXT("   ")+Card(paper.Case(paper.Current.Scenario));
            b.Center(next,cx,y+455.,19.,ink,450.);
            const bool over=MenuTarget(EKeys::E,x+50.,y+500.,450.,64.);
            b.Rect(x+50.,y+500.,450.,64.,over?b.Gold:ink);
            b.Center(last?TEXT("E   최종 결과 보기"):TEXT("E   다음 사례"),cx,y+517.,22.,over?ink:Color::White,416.);
            const bool more=MenuTarget(EKeys::Tab,x+50.,y+578.,450.,43.);
            b.Center(TEXT("Tab   최종 확인 근거 보기"),cx,y+588.,16.,more?ink:b.Grey,450.);
            return;
        }
        const FKey keys[]={EKeys::E,EKeys::One,EKeys::N};
        const FString captions[]={TEXT("현장 복귀"),TEXT("조치 기록"),TEXT("정식 평가")};
        const FString hints[]={TEXT("E"),TEXT("1"),TEXT("N")};
        for(int i=0;i<3;++i){
            const double a=x+50.+(i==2?230.:0.),cy=y+(i?516.:452.),cw=i?220.:450.;
            const bool hot=MenuTarget(keys[i],a,cy,cw,56.);
            const Color bg=hot?b.Gold:i?Color::White:ink,fg=hot||i?ink:Color::White;
            b.Rect(a,cy,cw,56.,ink);b.Rect(a+1.,cy+1.,cw-2.,54.,bg);
            const double start=a+(cw-(b.Size(captions[i],21.)+47.))*.5;
            b.Keycap(hints[i],start,cy+12.,34.,31.,i?fg:ink,i?bg:Color::White,i>0);
            b.Text(captions[i],start+47.,cy+14.,21.,fg,cw-60.);
        }
        b.Center(TEXT("연습 점수는 종합 점검에 반영되지 않습니다."),cx,y+593.,15.,b.Grey,455.);
    }
    // G04. Use the same closed rounds and review keys as the record book.
    // The web report is opened separately after the bridge commits the result.
    int SelectedRow=-1,PrintId=0;
    TStrongObjectPtr<UTexture2D> CasePrint;
    void FinalPaper(const Paint& b,const Assessment& paper)
    {
        const double x=(b.W-1280.)*.5,y=(b.H-720.)*.5,X=x+105.,Y=y+209.,side=x+794.;
        const Color ink(.013f,.016f,.019f),red(.46f,.019f,.011f),rule(.13f,.15f,.16f),grey(.075f,.1f,.11f);
        const Color desk(.742f,.764f,.74f),paperWhite(.984f,.984f,.964f),mark(.92f,.838f,.565f);
        b.Rect(0,0,b.W,b.H,desk);
        b.Rect(x+54.,y+33.,702.,682.,Color(0,0,0,.06f));
        b.Rect(x+62.,y+40.,694.,675.,Color(0,0,0,.10f));
        b.Rect(x+60.,y+34.,690.,672.,paperWhite);
        b.Text(TEXT("현장 안전점검 결과"),X,y+82.,37.,ink,338.,0.,true);
        b.Text(TEXT("제 ")+Ito(paper.Sheet+1)+(paper.Legacy?TEXT(" 회   ·   이전 평가"):TEXT(" 회   ·   사고 상황 5건   /   50점")),X,y+142.,17.,grey,330.);
        b.End(Ito(paper.Score()),x+555.,y+65.,76.,ink,110.);
        b.Text(TEXT("점"),x+558.,y+119.,26.,ink);
        const V2 stamp(x+654.,y+120.);
        for(int i=0;i<60;++i){
            const double a=2.*PI*i/60.,c=2.*PI*(i+1)/60.;
            b.Line(stamp.X+49.*FMath::Cos(a),stamp.Y+49.*FMath::Sin(a),stamp.X+49.*FMath::Cos(c),stamp.Y+49.*FMath::Sin(c),red,4.);
        }
        b.Text(paper.Passed()?TEXT("이수"):TEXT("재시험"),stamp.X,stamp.Y-20.,32.,red,79.,.5,true);
        b.Rect(X,y+186.,600.,1.,ink);b.Rect(X,y+189.,600.,1.,ink);
        b.Rect(X,Y,600.,48.,Color(.86f,.87f,.86f));
        for(int col=0;col<3;col++){
            const TCHAR* const titles[]={TEXT("점검 현장"),TEXT("사업장"),TEXT("점수")};
            const double inset[]={12.,277.,535.};
            b.Text(titles[col],X+inset[col],Y+11.,20.,ink);
        }
        if(!paper.Closed.IsValidIndex(SelectedRow)){
            SelectedRow=0;
            for(int i=0;i<paper.Closed.Num();++i)if(paper.Failed(paper.Closed[i])){SelectedRow=i;break;}
        }
        const double rowH=324./paper.Closed.Num();
        for(int i=0;i<paper.Closed.Num();++i){
            if(MenuTarget(NumberKey(i+1),X,Y+48.+rowH*i,600.,rowH))SelectedRow=i;
        }
        for(int i=0;i<paper.Closed.Num();++i){
            const Round& row=paper.Closed[i];
            const double top=Y+48.+rowH*i;
            if(i==SelectedRow)b.Rect(X,top,600.,rowH,mark);
            b.Text(Ito(i+1),X+12.,top+16.,16.,grey);
            b.Text(Card(paper.Case(row.Scenario)),X+36.,top+14.,18.,ink,218.,0.,i==SelectedRow);
            b.Text(Str(paper.Floor(row.Floor),TEXT("title")),X+277.,top+14.,18.,ink,222.);
            b.Text(Ito(row.Points()),X+558.,top+14.,19.,paper.Failed(row)?red:ink,55.,.5,paper.Failed(row));
            if(paper.Failed(row))b.Center(TEXT("과락"),X+558.,top+36.,13.,red,64.);
            b.Rect(X,top,600.,1.,rule);
        }
        for(double pos:{0.,264.,516.,600.})b.Rect(X+pos,Y,1.,372.,rule);
        b.Rect(X,Y,601.,1.,rule);b.Rect(X,Y+372.,601.,1.,rule);
        b.Text(paper.Legacy?TEXT("이전 평가   ·   총 40점 이상, 중대 위험 현장별 1점 이상"):TEXT("이수 기준   ·   5건 모두 각각 6점 이상"),X,y+600.,16.,grey,585.);
        if(!paper.Passed())b.Text(TEXT("재시험 시 5건을 새로 배정합니다."),X,y+627.,15.,red,582.);
        bool back=MenuTarget(EKeys::E,X,y+648.,190.,49.);
        bool again=!CourseRun&&MenuTarget(EKeys::Nine,X+398.,y+648.,202.,49.);
        b.Text((Home||OnShelf)?TEXT("E   수첩으로"):TEXT("E   현장 복귀"),X,y+661.,17.,back?red:ink);
        if(!CourseRun)b.End(paper.Passed()?TEXT("9   새 점검 시작"):TEXT("9   재시험 시작"),X+600.,y+661.,17.,again?red:ink);
        const Round& r=paper.Closed[SelectedRow];
        if(PrintId!=r.Scenario){
            PrintId=r.Scenario;
            ReadStill(PrintId,CasePrint,true);
        }
        b.Rect(side-2.,y+39.,435.,225.,Color(0,0,0,.13f));
        b.Rect(side,y+34.,432.,224.,Color::White);
        if(CasePrint.IsValid()&&CasePrint->GetResource())
            b.C->K2_DrawTexture(CasePrint.Get(),V2(side+8.,y+42.)*b.S,V2(416.,208.)*b.S,
                V2(0,0),V2(1,1),Color::White,BLEND_Opaque);
        else b.Center(Id(PrintId),side+216.,y+123.,32.,ink);
        b.Text(Card(paper.Case(PrintId)),side,y+276.,29.,ink,430.,0.,true);
        b.Text(FString::Printf(TEXT("행동 오류 %d   순서 오류 %d   이유 오답 %d   힌트 %d"),r.Actions,r.Premature,r.Reasons,r.Hints.Num()),
            side,y+324.,17.,r.Points()<10?red:grey,432.);
        FString actions;
        for(int bit:r.Trail){
            if(!actions.IsEmpty())actions+=TEXT(" → ");
            actions+=Label(PrintId,bit,(r.Mask&ALT)!=0);
        }
        b.Wrap(actions,side,y+370.,430.,17.,grey,7,8.);
        b.Text(TEXT("표의 행을 누르거나 번호 키로 조치 근거를 확인하세요."),side,y+553.,15.,grey,432.);
        for(int i=CourseRun?1:0;i<2;++i){
            const double sx=side+(i?192.:0.),width=i?240.:180.;
            const bool over=MenuTarget(i?NumberKey(SelectedRow+1):EKeys::R,sx,y+592.,width,57.);
            b.Rect(sx,y+592.,width,57.,ink);
            b.Rect(sx+1.,y+593.,width-2.,55.,over?mark:i?ink:Color::White);
            b.Center(i?TEXT("조치 기록 보기"):TEXT("R  다시 연습"),sx+width*.5,y+607.,21.,over||!i?ink:Color::White,width-20.);
        }
    }
    void DrawPaper(const Paint& b)
    {
        const Assessment& paper=Paper();
        const bool full=paper.Phase==Stage::Results;
        const double h=615.,w=772.,x=(b.W-w)*.5,y=(b.H-h)*.5;
        const int score=paper.Score();
        FString total=Ito(score)+TEXT("  /  ")+Ito(paper.Closed.Num()*10)+TEXT("점");
        b.Frame(x,y,w,h,paper.Practice?TEXT("개별 연습   /   조치 기록"):TEXT("현장 평가   /   제 ")+Ito(paper.Sheet+1)+TEXT(" 회"),
               !full?TEXT("진행 중인 평가"):paper.Practice?TEXT("현장 연습 완료"):paper.Passed()?TEXT("평가 통과"):TEXT("다시 확인이 필요합니다"),total);
        b.Text(paper.Practice?TEXT("연습 점수는 평가 기록에 포함되지 않습니다."):TEXT("통과 기준   5건 모두 각각 6점 이상  ·  한 건이라도 미달하면 재시험"),x+24,y+106,15.,paper.Critical()?b.Brick:b.Fog,w-48);
        int row=0;
        for(const auto& r:paper.Closed){
            const int id=r.Scenario;
            auto c=paper.Case(id);
            const double a=y+140+row*61.;
            b.Rect(x+21,a,w-42,56,b.Navy);
            b.Key(Ito(row+1),x+32,a+15,29,26);
            b.Text(Str(paper.Floor(r.Floor),TEXT("code"))+TEXT("   ")+Card(c),x+79,a+6.,17.,b.White,380.);
            b.Text(Id(id)+TEXT("   /   ")+Str(c,TEXT("category"))+TEXT("   ·   ")+Str(c,TEXT("primaryArticle")),x+79,a+31,13.5,b.Fog,380.);
            b.End(FString::Printf(TEXT("조치 %d   선행 %d   이유 %d   힌트 %d"),r.Actions,r.Premature,r.Reasons,r.Hints.Num()),x+w-142,a+18.,13.5,r.Mistakes?b.Gold:b.Fog,234.);
            b.End(Ito(r.Points())+TEXT(" / 10"),x+w-38,a+14,21.,paper.Failed(r)?b.Brick:b.Mint,92.);
            row++;
        }
        b.Line(x+24,y+h-97.,x+w-24,y+h-97.,b.Stem);
        b.Text(TEXT("사례 번호를 누르면 조치 기록과 근거를 볼 수 있습니다."),x+24,y+h-82.,16.,b.White,w-48.);
        b.Key(TEXT("E"),x+24,y+h-46);
        b.Text((Home||OnShelf)?TEXT("수첩으로 돌아가기"):TEXT("현장 복귀"),x+65,y+h-43,15.,b.White);
        if(full&&!paper.Practice)b.End(TEXT("9   다음 평가"),x+w-24,y+h-43,15.,b.Gold);
    }
    // D03 · D04. A centred card: action title, three numbered answer rows and
    // a result line. The answer order belongs to the assessment and stays
    // fixed after a wrong choice. Rows are hit targets for keys 1-3.
    void Decisions(const Paint& b)
    {
        const auto& opts=List(Reason(),TEXT("options"));
        const bool accepted=ShowingCorrectReason();
        const Color qGold(1.f,.76f,.16f),qRed(.93f,.27f,.21f),qGreen(.42f,.80f,.27f);
        const Color qPanel(.067f,.074f,.082f,.975f),qRow(.035f,.038f,.043f,.97f);
        b.Rect(0,0,b.W,b.H,Color(.001f,.002f,.004f,.42f));
        const int qCount=FMath::Min(Answers.Num(),3);
        const double qRowH=64.,qGap=12.;
        const double pw=FMath::Min(b.W-120.,940.),ph=262.+qCount*(qRowH+qGap);
        const double x0=(b.W-pw)*.5,y0=FMath::Max(24.,(b.H-ph)*.5);
        b.Box(x0-1.5,y0-1.5,pw+3.,ph+3.,Color(1.f,1.f,1.f,.14f),20.);
        b.Box(x0,y0,pw,ph,qPanel,18.);
        b.Box(x0+22.,y0+24.,6.,ph-48.,qGold,3.);
        // Hazard stripes in the top right corner, fading towards the title.
        for(int k=0;k<5;++k){
            const double sx=x0+pw-206.+k*34.,sy=y0+16.,sh=28.;
            const Color ink(qGold.R,qGold.G,qGold.B,.25f+.16f*k);
            b.Facet(V2(sx,sy+sh),V2(sx+16.,sy),V2(sx+34.,sy),ink,ink,ink);
            b.Facet(V2(sx,sy+sh),V2(sx+34.,sy),V2(sx+18.,sy+sh),ink,ink,ink);
        }
        const double tx=x0+52.,tw=pw-86.;
        const FString qSite=NameOf(Test.Current.Floor);
        b.Text((qSite.IsEmpty()?FString():qSite+TEXT(" · "))+TEXT("조치 이유 확인"),tx,y0+26.,14.,b.Fog,tw-240.);
        const FString qTitle=Selected==STOP?FString(TEXT("작업 중지·안전구역 이탈 요청")):
            Selected==512?FString(TEXT("최종 확인 요청")):Label(Test.Active(),Selected,Alternate);
        b.Text(qTitle,tx,y0+50.,32.,b.White,tw-90.,0.,true);
        b.End(Ito(Test.Current.Points())+TEXT("점"),x0+pw-34.,y0+60.,20.,b.White,90.);
        b.Text(TEXT("이 조치를 한 이유를 하나 선택하세요."),tx,y0+102.,19.,b.White,tw-150.,0.,true);
        {
            const double pillW=124.,pillX=x0+pw-34.-pillW,pillY=y0+98.;
            b.Box(pillX,pillY,pillW,30.,qGold,15.);
            b.Box(pillX+1.5,pillY+1.5,pillW-3.,27.,qPanel,13.5);
            b.Center(TEXT("오답 시 −1점"),pillX+pillW*.5,pillY+6.,14.,qGold,pillW-16.);
        }
        const FKey keys[]={EKeys::One,EKeys::Two,EKeys::Three};
        Hot=0;
        double ry=y0+144.;
        for(int i=0;i<qCount;++i,ry+=qRowH+qGap){
            const double rx=tx,rw=tw;
            const bool right=accepted&&i==MarkedChoice,wrong=!accepted&&i==MarkedChoice;
            const bool over=!accepted&&MenuTarget(keys[i],rx,ry,rw,qRowH);
            if(over)Hot=i+11;
            const Color qEdge=right?qGreen:wrong?qRed:over?qGold:Color(1.f,1.f,1.f,.13f);
            const Color qFill=right?Color(.06f,.16f,.05f,.97f):wrong?Color(.22f,.05f,.04f,.97f):
                over?Color(.13f,.11f,.05f,.97f):qRow;
            const double bw=right||wrong||over?2.:1.;
            b.Box(rx-bw,ry-bw,rw+2.*bw,qRowH+2.*bw,qEdge,10.+bw);
            b.Box(rx,ry,rw,qRowH,qFill,10.);
            const double nx=rx+16.,ny=ry+(qRowH-32.)*.5;
            b.Box(nx-1.,ny-1.,44.,34.,Color(1.f,1.f,1.f,.55f),7.);
            b.Box(nx,ny,42.,32.,qFill,6.);
            b.Center(FString::Printf(TEXT("%02d"),i+1),nx+21.,ny+7.,15.,b.White,38.);
            const double textX=nx+60.,room=rw-(textX-rx)-((right||wrong)?60.:24.);
            if(opts.IsValidIndex(Answers[i])){
                const FString qText=opts[Answers[i]]->AsString();
                const double px=17.;
                const bool two=b.Size(qText,px)>room;
                b.Wrap(qText,textX,ry+qRowH*.5-(two?px+2.5:px*.62),room,px,b.White,2,5.);
            }
            if(right||wrong){
                const V2 c(rx+rw-30.,ry+qRowH*.5);
                b.Disc(c,14.,right?qGreen:qRed);
                if(right)b.Check(c.X,c.Y,b.White,.9);
                else{
                    b.Line(c.X-5.,c.Y-5.,c.X+5.,c.Y+5.,b.White,2.4);
                    b.Line(c.X-5.,c.Y+5.,c.X+5.,c.Y-5.,b.White,2.4);
                }
            }
        }
        const double fy=ry+6.;
        const V2 badge(tx+17.,fy+18.);
        if(accepted){
            b.Disc(badge,17.,qGreen);
            b.Check(badge.X,badge.Y,b.White,1.1);
            b.Text(TEXT("정답입니다"),tx+46.,fy+2.,24.,b.White,300.,0.,true);
            if(Selected==STOP)b.Text(TEXT("위험 범위에서 먼저 벗어나게 합니다."),tx+46.,fy+36.,15.,b.Fog,tw-60.);
        }else if(!Alert.IsEmpty()){
            b.Disc(badge,17.,qRed);
            b.Line(badge.X-6.,badge.Y-6.,badge.X+6.,badge.Y+6.,b.White,2.8);
            b.Line(badge.X-6.,badge.Y+6.,badge.X+6.,badge.Y-6.,b.White,2.8);
            b.Text(Alert,tx+46.,fy+8.,18.,Color(1.f,.55f,.47f),tw-60.);
        }else b.Text(TEXT("숫자 키 1 · 2 · 3을 누르거나 클릭해서 고르세요."),tx,fy+10.,15.,b.Fog,tw);
    }
    static FKey NumberKey(int n){
        const FKey digits[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine};
        return n>=1&&n<=9?digits[n-1]:FKey();
    }
    void Pages(const Paint& b)
    {
        if(State==Page::Map){
            FString tag=Header;
            if(Test.Phase==Stage::Entrance)tag=Code()+TEXT(" ")+Str(Arrival(),TEXT("text"));
            tag.ReplaceInline(TEXT("   "),TEXT(" "));
            tag.ReplaceInline(TEXT("  "),TEXT(" "));
            const V2 closeMap=b.Large(Campus,Area.Origin,Here,Yaw,IsGoal?&Goal:nullptr,tag,Route,Test.Phase==Stage::Off);
            MenuTarget(EKeys::M,closeMap.X,closeMap.Y-22.,137.,44.);
            return;
        }
        if(State==Page::Game)return;
        if(Home&&State==Page::Notes){TitlePage(b);return;}
        if(IsChat(State)){DialogPage(b);return;}
        if(State==Page::Reason){Decisions(b);return;}
        if(State==Page::Finish&&Paper().Phase==Stage::Results&&!Paper().Practice&&!Paper().Closed.IsEmpty()){
            FinalPaper(b,Paper());return;
        }
        if(State==Page::Finish&&Paper().Phase==Stage::Results&&Paper().Practice&&!Paper().Closed.IsEmpty()){
            SessionSummary(b,Paper());return;
        }
        if(State==Page::Notes||State==Page::Settings){
            if(LinkHome.IsEmpty()||State==Page::Settings)FieldMenu(b);
            return;
        }
        b.Shade();
        if(State==Page::Exit){ExitPage(b);return;}
        if(State==Page::Result){
            if(CourseRun&&Selected==512&&!Test.Closed.IsEmpty()&&!ViewingField)SessionSummary(b,Test);
            else Explain(b,Number,Selected,Alternate,b.W*.5,false);
            return;
        }
        if(State==Page::Finish){DrawPaper(b);return;}
        const double w=699.,h=624.,x=(b.W-w)*.5,y=(b.H-h)*.5,top=y+114.,rw=w-48.;
        FString tag=Area.Yard?TEXT("HAEJIN    /    해진조선"):TEXT("SAFE FACTORY    /    본단지");
        auto row=[&](int n,const FString& title,const FString& desc=FString(),double by=70.,bool hi=false){
            const bool hover=MenuTarget(NumberKey(n),x+24.,top+(n-1)*by,rw,by-6.);
            b.Row(n,title,desc,x+24.,top+(n-1)*by,rw,by-6.,false,hi||hover);
        };
        if(State==Page::Types){TypesPage(b);return;}
        if(State==Page::Help){
            b.Frame(x,y,w,h,tag,TEXT("현장 진행 안내"));
            const FString lines[][2]={
                {TEXT("이동"),TEXT("WASD / 방향키   이동     W 또는 ↑ 두 번 눌러 유지   달리기     SPACE   점프     V   시점")},
                {TEXT("현장"),TEXT("E   대화 · 출입문    더블클릭   물건 집기 · 설비 조작    M   지도")},
                {TEXT("수첩"),TEXT("숫자 키 · 클릭   선택     Esc   현장 메뉴와 수첩    H   안내 표시    Tab   이전")},
                {TEXT("포드"),TEXT("Q   안전 도우미    질문을 입력하거나 예시를 고른 뒤 Enter로 전송합니다. 새 사고 힌트 한 건당 1점 감점, Esc로 닫기")},
                {TEXT("진행"),TEXT("현장 도착 후 사고를 재연합니다. Tab   재연 건너뛰기    E 또는 Enter   점검 시작")},
                {TEXT("판정"),TEXT("조치·선행조건·이유 오류는 각각 1점씩 감점합니다. 서로 독립인 조치는 순서와 관계없이 인정합니다.")},
                {TEXT("평가"),TEXT("5건 모두 각각 10점 만점에 6점 이상이면 이수합니다. 하나라도 미달하면 전체 재시험입니다.")},
                {TEXT("출처"),TEXT("규칙 조문은 산업안전보건기준에 관한 규칙입니다. 조치별 원문 링크는 동봉된 현장 조치 근거집에서 확인할 수 있습니다.")}
            };
            for(int i=0;i<int(UE_ARRAY_COUNT(lines));i++){
                b.Chip(lines[i][0],x+24,top+56.*i,58.,b.Band,b.Mint);
                b.Wrap(lines[i][1],x+101,top+56.*i+1.,w-133,15.5,b.White,3,4.);
            }
        }else if(State==Page::Drills){
            b.Frame(x,y,w,h,tag,TEXT("사례별 연습   /   사업장 선택"),TEXT("01   /   02"));
            for(int i=0;i<6;i++){
                JO f=Test.Floor(i);
                row(i+1,Str(f,TEXT("code"))+TEXT("    ")+Str(f,TEXT("title")),Str(f,TEXT("route")),73.);
            }
        }else if(State==Page::Cases){
            JO f=Test.Floor(Facility);
            b.Frame(x,y,w,h,TEXT("사례별 연습    /    ")+Str(f,TEXT("code")),NameOf(Facility),TEXT("02   /   02"));
            const JA& rows=List(f,TEXT("choices"));
            for(int i=0;i<rows.Num();i++){
                int id=int(N(rows,i));
                auto c=Test.Case(id);
                row(i+1,Id(id)+TEXT("    ")+Card(c),Str(c,TEXT("category"))+TEXT("    /    ")+Str(c,TEXT("area")),86.);
            }
            b.Text(TEXT("번호를 선택하고 표시된 작업 구역으로 이동하세요."),x+26,y+504.,16.,b.Fog,rw);
        }else if(Paper().Closed.IsValidIndex(Detail)){
            const auto& r=Paper().Closed[Detail];
            int id=r.Scenario;
            if(State==Page::Proof){Explain(b,id,Proof,(r.Mask&ALT)!=0,b.W*.5,true);return;}
            auto c=Test.Case(id);
            b.Frame(x,y,w,h,Id(id)+TEXT("   /   ")+NameOf(r.Floor),Card(c),Ito(r.Points())+TEXT("점   /   10점"));
            DrawTrail(b,r,x+24,top,rw,true);
            b.Wrap(TEXT("공단 사례   /   ")+Str(c,TEXT("caseTitle")),x+24,y+458.,rw,16.,b.Gold,2);
            b.Text(TEXT("자료 번호   ")+Str(c,TEXT("reference")),x+24,y+508.,14.,b.Fog,rw);
            b.Text(TEXT("기록 번호를 눌러 조치별 근거를 확인하세요."),x+24,y+542.,15.,b.White,rw);
        }
        b.Line(x+23,y+h-52.,x+w-23,y+h-52.,b.Stem);
        const bool previous=MenuTarget(EKeys::Tab,x+19.,y+h-49.,152.,48.);
        b.Text(TEXT("Tab   이전"),x+24,y+h-36.,14.,previous?b.White:b.Mint);
    }
