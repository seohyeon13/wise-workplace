    FString AfterAction(int id,int bit,bool alt,bool review,FString& title)const
    {
        title=TEXT("다음 단계");
        if(bit==STOP){
            title=TEXT("조작 방법");
            return TEXT("물건 근처에서 E를 두 번 눌러 집고, 설치 지점에서도 E를 두 번 누르세요.");
        }
        if(bit==512){title=TEXT("점검 정리");return Str(Test.Case(id),TEXT("conclusion"));}
        if(review){
            title=TEXT("선행 조치");
            const int needs=Num(Basis(id,bit,alt),TEXT("needs"));
            if(!needs)return TEXT("작업 중지 후 이 조치를 선택할 수 있습니다.");
            TArray<FString> prior;
            for(int k:{1,2,4,8,HELPER})if(k&needs)prior.Add(Label(id,k,alt));
            return FString::Join(prior,TEXT(" / "));
        }
        if(Test.Done())return TEXT("요청한 조치를 모두 확인했습니다. 담당자에게 인계하세요.");
        TArray<FString> choices;
        for(int a:{1,2,4,8,HELPER})
            if((Test.All(id)&a)&&!(Test.Current.Mask&a)&&!Test.Missing(a))choices.Add(Label(id,a));
        if(choices.IsEmpty())return TEXT("현장에서 다음 조치를 확인하세요.");
        title=choices.Num()==1?TEXT("다음 조치"):TEXT("선택 가능한 조치");
        return FString::Join(choices,TEXT(" 또는 "));
    }
    // D05 and the notebook use the same content, but distinct return actions.
    void Explain(const Paint& b,int id,int bit,bool alt,double center,bool review)
    {
        const NotebookStyle s(b);
        const auto spec=Basis(id,bit,alt);
        const JO c=Test.Case(id);
        const FString why=Str(spec,TEXT("why")),cite=Str(spec,TEXT("cite"));
        FString follow;
        const FString next=AfterAction(id,bit,alt,review,follow);
        const bool caseResult=CourseRun&&!review&&bit==512;
        const auto question=bit==STOP?Child(Test.Book,TEXT("stop")):
            bit==512?Child(Test.Book,TEXT("verify")):Child(Test.Goal(id,bit),TEXT("reason"));
        const auto& options=List(question,TEXT("options"));
        const int correct=Num(question,TEXT("index"),-1);
        FString message;
        if(bit==STOP)message=TEXT("위험이 임박하면 작업부터 멈추고 사람을 먼저 대피시켜야 합니다.");
        else if(options.IsValidIndex(correct))message=options[correct]->AsString();

        const double x=center-424.,caption=b.Size(follow,17.);
        const double boxH=b.Size(why,19.)<766.?153.:b.Size(why,19.)<1440.?184.:214.;
        const double extra=b.Size(next,17.)>818.-caption?26.:0.;
        const double top=(b.H-371.-boxH-extra)*.5,boxY=top+244.,bottom=boxY+boxH;
        b.Rect(0.,0.,b.W,b.H,Color(.002f,.003f,.005f,.68f));
        b.Disc({center,top+40.},40.,s.White);
        b.Check(center,top+40.,s.Ink,2.15);
        const FString heading=review?TEXT("조치 기록  ·  "):TEXT("확인 완료  ·  ");
        b.Text(heading+Id(id)+TEXT(" ")+Card(c),center,top+96.,18.,s.White,848.,.5,true);
        b.Text(Label(id,bit,alt),center,top+129.,36.,s.White,930.,.5,true);
        b.Center(message,center,top+193.,22.,s.White,907.);
        s.CardBox(x,boxY,848.,boxH);
        b.Wrap(why,x+26.,boxY+19.,778.,19.,s.White,boxH>200.?3:boxH>170.?2:1,11.);
        b.Text(TEXT("근거"),x+26.,bottom-79.,17.,s.White,85.,0.,true);
        b.Text(cite,x+128.,bottom-79.,17.,s.Sub,692.);
        b.Text(TEXT("공단 사례"),x+26.,bottom-47.,17.,s.White,90.,0.,true);
        b.Text(Str(c,TEXT("caseTitle")),x+128.,bottom-47.,17.,s.Sub,692.);
        const double tx=center-FMath::Min(848.,caption+18.+b.Size(next,17.))*.5;
        b.Text(follow,tx,bottom+20.,17.,s.White,caption+1.,0.,true);
        b.Wrap(next,tx+caption+16.,bottom+20.,832.-caption,17.,s.Sub,extra>0.?2:1,8.);

        const bool two=review||caseResult;
        const double width=review?300.:209.,by=bottom+68.+extra;
        const double left=center-(width+(two?129.:0.))*.5;
        const bool over=MenuTarget(EKeys::E,left,by,width,58.);
        b.Box(left,by,width,58.,over?s.White:s.Gold,9.);
        const FString action=review?TEXT("조치 기록으로 돌아가기"):caseResult?(Test.Phase==Stage::Results?TEXT("최종 결과"):TEXT("다음 사례")):TEXT("계속 진행");
        const double bw=FMath::Min(width-76.,b.Size(action,21.)),keyX=left+(width-bw-46.)*.5;
        b.Keycap(TEXT("E"),keyX,by+12.,32.,32.,s.Ink,s.White);
        b.Text(action,keyX+46.,by+15.,21.,s.Ink,bw,0.,true);
        if(!two)return;
        const double right=left+width+26.;
        const bool tab=MenuTarget(EKeys::Tab,right,by,110.,58.);
        s.Key(TEXT("Tab"),right,by+12.,45.,tab);
        b.Text(review?TEXT("이전"):TEXT("결과표"),right+54.,by+17.,18.,tab?s.Gold:s.White,65.,0.,true);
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
    // D03 · D04. One full-width choice area per displayed answer. The answer
    // order belongs to the assessment and stays fixed after a wrong choice.
    void Decisions(const Paint& b)
    {
        const auto& opts=List(Reason(),TEXT("options"));
        const double top=b.H*.39,wide=b.W/FMath::Max(1,Answers.Num());
        b.Fade(0,0,b.W,top,Color(.002f,.004f,.006f,.85f),Color(.002f,.004f,.006f,.42f));
        const FString question=Selected==STOP?TEXT("작업을 왜 멈춰야 할까요?"):
            Selected==512?TEXT("최종 확인이 왜 필요할까요?"):TEXT("이 조치가 왜 필요할까요?");
        b.Text(question,60.,40.,44.,b.White,b.W-282.,0.,true);
        b.End(Ito(Test.Current.Points())+TEXT("점"),b.W-60.,62.,24.,b.White,144.);
        double noteY=111.;
        if(Selected!=STOP&&Selected!=512){
            b.Text(Label(Test.Active(),Selected,Alternate),60.,noteY,20.,b.White,b.W-120.);
            noteY+=39.;
        }
        const bool accepted=ShowingCorrectReason();
        if(accepted){
            const TCHAR* message=Selected==STOP?TEXT("맞습니다. 위험 범위에서 먼저 벗어나게 합니다."):TEXT("맞습니다.");
            b.Text(message,60.,noteY,22.,b.Mint,b.W-120.,0.,true);
        }else if(!Alert.IsEmpty())b.Text(Alert,60.,noteY,22.,Color(1.f,.46f,.37f),b.W-120.);
        const FKey keys[]={EKeys::One,EKeys::Two,EKeys::Three};
        const Color green(.008f,.15f,.069f);
        Hot=0;
        for(int i=0;i<Answers.Num()&&i<3;++i){
            const double x=i*wide,content=x+43.;
            const bool right=accepted&&i==MarkedChoice,wrong=!accepted&&i==MarkedChoice;
            const bool over=!accepted&&MenuTarget(keys[i],x,top,wide,b.H-top);
            if(over)Hot=i+11;
            const Color paper=right?green:wrong?Color(.38f,.012f,.009f,.92f):
                over?Color(1.f,.72f,.13f,.974f):Color(.002f,.005f,.008f,.87f);
            const Color ink=over&&!wrong?b.Ink:b.White;
            b.Rect(x,top,wide,b.H-top,paper);
            if(i)b.Rect(x,top,1.5,b.H-top,Color(1,1,1,.5f));
            if(right){
                const V2 center(content+25.,top+84.);
                b.Disc(center,26.,b.White);
                b.Disc(center,18.5,green);
            }else if(wrong){
                b.Line(content+5.,top+67.,content+38.,top+100.,ink,6.);
                b.Line(content+5.,top+100.,content+38.,top+67.,ink,6.);
            }else b.Text(Ito(i+1),content,top+45.,54.,ink,75.);
            if(opts.IsValidIndex(Answers[i]))
                b.Wrap(opts[Answers[i]]->AsString(),content,top+139.,wide-84.,25.,ink,6,14.,true);
        }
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
            if(CourseRun&&Selected==512&&!Test.Closed.IsEmpty()&&!ReviewingFinalReason)SessionSummary(b,Test);
            else Explain(b,Number,Selected,Alternate,b.W*.5,false);
            return;
        }
        if(State==Page::Finish){DrawPaper(b);return;}
        if(State==Page::Types){TypesPage(b);return;}
        if(State==Page::Help){HelpPage(b);return;}
        if(State==Page::Drills||State==Page::Cases){PracticePages(b);return;}
        if(Paper().Closed.IsValidIndex(Detail)){
            const auto& r=Paper().Closed[Detail];
            if(State==Page::Proof)Explain(b,r.Scenario,Proof,(r.Mask&ALT)!=0,b.W*.5,true);
            else ActionRecord(b,r);
        }
    }
