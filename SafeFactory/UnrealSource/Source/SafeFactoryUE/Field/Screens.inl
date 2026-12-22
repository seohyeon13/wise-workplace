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
    // The reason quiz and action result share the same field card.
    struct ActionSheet
    {
        const Paint& B;
        const Color Gold=Color(1.f,.624f,.089f),Sub=Color(.68f,.69f,.66f);
        const Color Ink=Color(.004f,.006f,.0075f,.985f),Tile=Color(.011f,.014f,.016f,.98f);
        const Color Rule=Color(.055f,.065f,.068f);
        double X,Y,W;
        ActionSheet(const Paint& b,double height):B(b)
        {
            const double width=FMath::Min(b.W-30.,1078.),left=(b.W-width)*.5;
            X=left+51.;Y=(b.H-height)*.5;W=width-95.;
            b.Box(left-3.,Y+6.,width+6.,height+6.,Color(0,0,0,.24f),18.);
            b.Box(left,Y,width,height,Color(.17f,.19f,.18f,.27f),16.);
            b.Box(left,Y,32.,height,Gold,16.);
            b.Box(left+8.,Y+1.5,width-9.5,height-3.,Ink,14.);
        }
        void Stripes(double x,double y)const
        {
            for(int k=0;k<4;++k){
                const double sx=x+k*23.;
                const Color ink(Gold.R,Gold.G,Gold.B,.28f+.23f*k);
                B.Facet(V2(sx,y+11.),V2(sx+13.,y-11.),V2(sx+26.,y-11.),ink,ink,ink);
                B.Facet(V2(sx,y+11.),V2(sx+26.,y-11.),V2(sx+13.,y+11.),ink,ink,ink);
            }
        }
        void Heading(const FString& title,const FString& lead)const
        {
            B.Text(title,X,Y+91.,42.,B.White,W,0.,true);
            B.Text(lead,X,Y+157.,24.,Sub,W);
        }
    };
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

        if(!review){
            const double readingH=b.Size(why,21.)>1750.?246.:216.;
            const double buttonW=206.,controls=buttonW+(caseResult?132.:0.);
            const double extraH=b.Size(next,17.)>958.-controls?24.:0.;
            const ActionSheet sheet(b,344.+readingH+extraH);
            const double tx=sheet.X,tw=sheet.W,my=sheet.Y+55.;
            b.Disc(V2(tx+20.,my),20.,sheet.Gold);
            b.Check(tx+20.,my,sheet.Ink,1.3);
            b.Text(TEXT("확인 완료"),tx+52.,my-12.,19.,sheet.Gold,88.,0.,true);
            b.Rect(tx+145.,my-10.,1.5,20.,sheet.Rule);
            b.Text(Id(id)+TEXT(" ")+Card(c),tx+161.,my-12.,19.,sheet.Gold,tw-285.,0.,true);
            sheet.Stripes(tx+tw-96.,my);
            sheet.Heading(Label(id,bit,alt),message);

            const double ry=sheet.Y+219.,ruleY=ry+readingH-111.,ix=tx+27.;
            b.Box(tx,ry,tw,readingH,sheet.Rule,10.);
            b.Box(tx+1.4,ry+1.4,tw-2.8,readingH-2.8,sheet.Tile,9.);
            b.Wrap(why,ix,ry+20.,tw-54.,21.,b.White,readingH>220.?3:2,11.);
            b.Rect(ix,ruleY,tw-54.,1.4,sheet.Rule);
            auto symbol=[&](const V2* pts,int count,double y){
                for(int i=1;i<count;++i)
                    b.Line(ix+pts[i-1].X,y+pts[i-1].Y,ix+pts[i].X,y+pts[i].Y,sheet.Gold,1.7);
            };
            const V2 file[]={{2,1},{12,1},{18,7},{18,20},{2,20},{2,1},{12,1},{12,7},{18,7}};
            const V2 fire[]={{10,1},{16,8},{18,13},{16,18},{11,21},{6,20},{2,16},{2,11},
                             {5,6},{6,11},{9,8},{10,1}};
            symbol(file,UE_ARRAY_COUNT(file),ruleY+22.);
            b.Rect(ix+5.,ruleY+33.,9.,1.6,sheet.Gold);
            b.Rect(ix+5.,ruleY+37.,7.,1.6,sheet.Gold);
            symbol(fire,UE_ARRAY_COUNT(fire),ruleY+63.);
            b.Text(TEXT("근거"),ix+31.,ruleY+19.,19.,sheet.Gold,95.,0.,true);
            b.Text(cite,ix+137.,ruleY+19.,19.,sheet.Sub,tw-191.);
            b.Text(TEXT("공단 사례"),ix+31.,ruleY+60.,19.,sheet.Gold,95.,0.,true);
            b.Text(Str(c,TEXT("caseTitle")),ix+137.,ruleY+60.,19.,sheet.Sub,tw-191.);

            const double fy=ry+readingH+24.,bx=tx+tw-controls,by=fy+extraH*.5;
            b.Text(follow,tx,fy,18.,b.White,tw-controls-24.,0.,true);
            b.Wrap(next,tx,fy+30.,tw-controls-24.,17.,sheet.Sub,2,6.);
            const bool over=MenuTarget(EKeys::E,bx,by,buttonW,60.);
            b.Box(bx,by,buttonW,60.,over?Color(1.f,.784f,.285f):sheet.Gold,10.);
            b.Keycap(TEXT("E"),bx+19.,by+14.,32.,31.,sheet.Ink,s.White);
            const FString action=caseResult?(Test.Phase==Stage::Results?TEXT("최종 결과"):TEXT("다음 사례")):TEXT("계속 진행");
            b.Text(action,bx+62.,by+16.,21.,sheet.Ink,95.,0.,true);
            b.Line(bx+166.,by+30.,bx+186.,by+30.,sheet.Ink,2.);
            for(int side:{-1,1})b.Line(bx+178.,by+30.+side*8.,bx+186.,by+30.,sheet.Ink,2.);
            if(caseResult){
                const double right=bx+buttonW+22.;
                const bool tab=MenuTarget(EKeys::Tab,right,by,110.,60.);
                s.Key(TEXT("Tab"),right,by+12.,45.,tab);
                b.Text(TEXT("결과표"),right+54.,by+17.,18.,tab?s.Gold:s.White,65.,0.,true);
            }
            return;
        }
        const double x=center-424.,caption=b.Size(follow,17.);
        const double boxH=b.Size(why,19.)<766.?153.:b.Size(why,19.)<1440.?184.:214.;
        const double extra=b.Size(next,17.)>818.-caption?26.:0.;
        const double top=(b.H-371.-boxH-extra)*.5,boxY=top+244.,bottom=boxY+boxH;
        b.Rect(0.,0.,b.W,b.H,Color(.002f,.003f,.005f,.68f));
        b.Disc({center,top+40.},40.,s.White);
        b.Check(center,top+40.,s.Ink,2.15);
        const FString heading=TEXT("조치 기록  ·  ");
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

        const double width=300.,by=bottom+68.+extra;
        const double left=center-(width+129.)*.5;
        const bool over=MenuTarget(EKeys::E,left,by,width,58.);
        b.Box(left,by,width,58.,over?s.White:s.Gold,9.);
        const FString action=TEXT("조치 기록으로 돌아가기");
        const double bw=FMath::Min(width-76.,b.Size(action,21.)),keyX=left+(width-bw-46.)*.5;
        b.Keycap(TEXT("E"),keyX,by+12.,32.,32.,s.Ink,s.White);
        b.Text(action,keyX+46.,by+15.,21.,s.Ink,bw,0.,true);
        const double right=left+width+26.;
        const bool tab=MenuTarget(EKeys::Tab,right,by,110.,58.);
        s.Key(TEXT("Tab"),right,by+12.,45.,tab);
        b.Text(TEXT("이전"),right+54.,by+17.,18.,tab?s.Gold:s.White,65.,0.,true);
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
        if(!open){
            const bool guideOver=MenuTarget(EKeys::T,x,y+478.,324.,56.);
            b.Text(TEXT("T    HUD 튜토리얼"),x,y+490.,23.,guideOver?yellow:b.White);
        }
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
        if(paper.Closed.IsEmpty())return;
        const double x=(b.W-1280.)*.5,y=(b.H-720.)*.5;
        const double left=x+84.,right=x+688.,width=508.;
        const Color ink(.025f,.055f,.048f),sub(.19f,.25f,.23f),green(.035f,.22f,.16f);
        const Color red(.53f,.065f,.035f),line(.71f,.74f,.67f),white(.985f,.98f,.947f);
        const Color selected(.84f,.91f,.79f),soft(.925f,.935f,.88f),desk(.69f,.74f,.70f);
        b.Rect(0,0,b.W,b.H,desk);
        b.Box(x+47.,y+40.,1196.,651.,Color(0,0,0,.12f),15.);
        b.Box(x+40.,y+28.,1200.,652.,green,14.);
        // Stacked page edges and two warm paper leaves around a shaded gutter.
        b.Box(x+49.,y+36.,1182.,635.,Color(.77f,.79f,.71f),9.);
        b.Box(x+50.,y+32.,581.,632.,white,8.);
        b.Box(x+649.,y+32.,581.,632.,white,8.);
        b.Fade(x+604.,y+40.,27.,616.,Color(0,0,0,0),Color(0,0,0,.10f),true);
        b.Fade(x+649.,y+40.,27.,616.,Color(0,0,0,.10f),Color(0,0,0,0),true);
        // Eleven metal rings, with punched holes and offset contact shadows.
        for(int ring=0;ring<11;++ring){
            const double cy=y+82.+52.*ring;
            b.Disc(V2(x+622.,cy+2.),4.5,ink);
            b.Disc(V2(x+658.,cy+2.),4.5,ink);
            for(int k=0;k<24;++k){
                const double a=2.*PI*k/24.,c=2.*PI*(k+1)/24.;
                const double ax=x+640.+18.*FMath::Cos(a),ay=cy+8.*FMath::Sin(a);
                const double bx=x+640.+18.*FMath::Cos(c),by=cy+8.*FMath::Sin(c);
                b.Line(ax,ay+2.,bx,by+2.,Color(0,0,0,.20f),4.5);
                b.Line(ax,ay,bx,by,Color(.21f,.26f,.25f),3.6);
                b.Line(ax,ay-1.,bx,by-1.,Color(.77f,.82f,.80f),1.6);
            }
        }
        b.Text(TEXT("점검 리뷰 노트"),left,y+61.,14.,green,width,0.,true);
        b.Text(TEXT("현장 안전점검 결과"),left,y+88.,29.,ink,width,0.,true);
        b.Text(TEXT("제 ")+Ito(paper.Sheet+1)+(paper.Legacy?TEXT("회 · 이전 평가"):TEXT("회 · 5개 현장 점검 완료")),left,y+133.,15.,sub,width);
        b.Box(left,y+169.,width,65.,soft,8.);
        b.Text(TEXT("종합 점수"),left+18.,y+181.,14.,sub);
        b.Text(Ito(paper.Score())+TEXT("점"),left+18.,y+201.,24.,ink,180.,0.,true);
        b.Text(paper.Legacy?TEXT("이전 평가"):TEXT("50점 만점"),left+139.,y+210.,13.,sub,140.);
        b.Box(left+width-115.,y+187.,97.,31.,paper.Passed()?green:red,15.);
        b.Center(paper.Passed()?TEXT("이수 완료"):TEXT("재시험"),left+width-66.5,y+194.,15.,Color::White,79.);
        b.Text(TEXT("점검 현장"),left,y+250.,15.,ink,220.,0.,true);
        b.End(TEXT("클릭 또는 1–5 키로 선택"),left+width,y+252.,12.,sub,250.);
        if(!paper.Closed.IsValidIndex(SelectedRow)){
            SelectedRow=0;
            for(int i=0;i<paper.Closed.Num();++i)if(paper.Failed(paper.Closed[i])){SelectedRow=i;break;}
        }
        const double rowH=300./paper.Closed.Num();
        for(int i=0;i<paper.Closed.Num();++i){
            const Round& row=paper.Closed[i];
            const double top=y+280.+rowH*i;
            const bool hover=MenuTarget(NumberKey(i+1),left,top,width,rowH-6.);
            const bool active=i==SelectedRow;
            b.Box(left,top,width,rowH-6.,active?selected:hover?soft:Color(.958f,.96f,.925f),7.);
            if(active)b.Box(left,top+9.,4.,rowH-24.,green,2.);
            b.Box(left+14.,top+13.,27.,27.,active?green:soft,7.);
            b.Center(Ito(i+1),left+27.5,top+19.,13.,active?Color::White:sub,23.);
            b.Text(Card(paper.Case(row.Scenario)),left+54.,top+8.,17.,ink,width-162.,0.,active);
            b.Text(Str(paper.Floor(row.Floor),TEXT("title")),left+54.,top+32.,12.,sub,width-170.);
            b.End(Ito(row.Points())+TEXT("점"),left+width-37.,top+10.,20.,paper.Failed(row)?red:green,65.);
            b.End(paper.Failed(row)?TEXT("과락"):TEXT("/ 10"),left+width-37.,top+35.,11.,paper.Failed(row)?red:sub,65.);
            if(active)b.Check(left+width-18.,top+27.,green,.65);
        }
        b.Text(paper.Legacy?TEXT("이전 기준 · 총 40점 이상, 중대 위험 현장별 1점 이상"):TEXT("이수 기준 · 5개 현장 모두 각각 6점 이상"),left,y+592.,13.,sub,width);
        if(!paper.Passed())b.Text(TEXT("재시험에서는 5개 현장을 새로 배정합니다."),left,y+614.,12.,red,width);
        const bool back=MenuTarget(EKeys::E,left,y+635.,180.,28.);
        b.Text((Home||OnShelf)?TEXT("E  수첩으로"):TEXT("E  현장 복귀"),left,y+640.,13.,back?green:sub,180.);
        if(!CourseRun){
            const bool again=MenuTarget(EKeys::Nine,left+width-180.,y+635.,180.,28.);
            b.End(paper.Passed()?TEXT("9  새 점검 시작"):TEXT("9  재시험 시작"),left+width,y+640.,13.,again?green:sub,180.);
        }
        const Round& r=paper.Closed[SelectedRow];
        if(PrintId!=r.Scenario){PrintId=r.Scenario;ReadStill(PrintId,CasePrint);}
        b.Text(TEXT("선택한 현장 기록"),right,y+61.,14.,green,width,0.,true);
        b.End(Ito(SelectedRow+1)+TEXT(" / ")+Ito(paper.Closed.Num()),right+width,y+61.,14.,sub,70.);
        b.Box(right,y+91.,width,198.,soft,8.);
        if(CasePrint.IsValid()&&CasePrint->GetResource()){
            // Preserve the recap's 2:1 proportions when filling the wider photo.
            b.C->K2_DrawTexture(CasePrint.Get(),V2(right+6.,y+97.)*b.S,V2(width-12.,186.)*b.S,
                V2(0.,.125),V2(1.,.75),Color::White,BLEND_Opaque);
        }
        else b.Center(TEXT("현장 이미지 · ")+Id(PrintId),right+width*.5,y+175.,22.,sub,width-30.);
        b.Text(Card(paper.Case(PrintId)),right,y+305.,26.,ink,width,0.,true);
        b.Text(Str(paper.Floor(r.Floor),TEXT("title"))+TEXT("  ·  ")+Ito(r.Points())+TEXT(" / 10점"),right,y+345.,14.,sub,width);
        const TCHAR* const labels[]={TEXT("행동 오류"),TEXT("순서 오류"),TEXT("이유 오답"),TEXT("힌트 사용")};
        const int values[]={r.Actions,r.Premature,r.Reasons,r.Hints.Num()};
        for(int i=0;i<4;++i){
            const double sx=right+i*129.;
            b.Box(sx,y+375.,121.,57.,soft,6.);
            b.Center(labels[i],sx+60.5,y+384.,12.,sub,109.);
            b.Center(Ito(values[i])+TEXT("회"),sx+60.5,y+405.,17.,values[i]?red:green,109.);
        }
        b.Text(TEXT("수행한 조치 순서"),right,y+450.,15.,ink,width,0.,true);
        b.Rect(right,y+478.,width,1.,line);
        FString actions;
        for(int bit:r.Trail){
            if(!actions.IsEmpty())actions+=TEXT("  →  ");
            actions+=Label(PrintId,bit,(r.Mask&ALT)!=0);
        }
        b.Wrap(actions.IsEmpty()?TEXT("저장된 조치 기록이 없습니다."):actions,right,y+491.,width,15.,sub,4,7.);
        b.Text(TEXT("상세 기록에서 조치 이유와 안전 근거를 확인하세요."),right,y+591.,12.,sub,width);
        const bool review=MenuTarget(EKeys::Tab,right+226.,y+615.,282.,39.);
        b.Box(right+226.,y+615.,282.,39.,review?selected:green,7.);
        b.Center(TEXT("Tab  조치 기록 · 근거 보기"),right+367.,y+626.,15.,review?ink:Color::White,258.);
        if(!CourseRun){
            const bool practise=MenuTarget(EKeys::R,right,y+615.,210.,39.);
            b.Box(right,y+615.,210.,39.,practise?selected:soft,7.);
            b.Center(TEXT("R  이 현장 다시 연습"),right+105.,y+626.,14.,green,190.);
        }
    }

    // D03 · D04. A centred card: action title, three numbered answer rows and
    // a result line. The answer order belongs to the assessment and stays
    // fixed after a wrong choice. Rows are hit targets for keys 1-3.
    void Decisions(const Paint& b)
    {
        const auto& opts=List(Reason(),TEXT("options"));
        const bool accepted=ShowingCorrectReason();
        b.Shade();
        const int qCount=FMath::Min(Answers.Num(),3);
        const double qRowH=85.,qGap=13.;
        const ActionSheet sheet(b,304.+qCount*(qRowH+qGap));
        const Color qGold=sheet.Gold,qRed(.93f,.22f,.15f),qGreen(.24f,.78f,.31f);
        const Color qPanel=sheet.Ink,qRow=sheet.Tile,qRule=sheet.Rule,qSub=sheet.Sub;
        const double tx=sheet.X,tw=sheet.W,y0=sheet.Y,my=y0+54.;
        // Site pictogram and hazard stripes share the heading baseline.
        const V2 factory[]={{0,9},{0,-2},{6,2},{6,-2},{12,2},{12,-8},{16,-8},{18,9},{0,9}};
        for(int i=1;i<UE_ARRAY_COUNT(factory);++i)
            b.Line(tx+factory[i-1].X,my+factory[i-1].Y,tx+factory[i].X,my+factory[i].Y,qGold,1.8);
        for(int i=0;i<3;++i)b.Rect(tx+3.+i*5.,my+5.,2.,2.,qGold);
        const FString qSite=NameOf(Test.Current.Floor);
        const FString meta=(qSite.IsEmpty()?FString():qSite+TEXT("    /    "))+TEXT("조치 이유 확인");
        const double metaW=FMath::Min(b.Size(meta,19.),tw-385.);
        b.Text(meta,tx+29.,my-12.,19.,qGold,metaW,0.,true);
        sheet.Stripes(tx+metaW+60.,my);
        const double scoreX=tx+tw-167.;
        b.Box(scoreX,my-20.,65.,40.,qGold,7.);
        b.Box(scoreX+1.5,my-18.5,62.,37.,qPanel,5.5);
        b.Text(Ito(Test.Current.Points())+TEXT("점"),scoreX+32.5,my-14.,21.,qGold,58.,.5,true);
        b.End(TEXT("오답 시 −1점"),tx+tw,my-11.,17.,qSub,94.);
        const FString qTitle=Selected==STOP?FString(TEXT("작업 중지·안전구역 이탈 요청")):
            Selected==512?FString(TEXT("최종 확인 요청")):Label(Test.Active(),Selected,Alternate);
        sheet.Heading(qTitle,TEXT("이 조치를 한 이유를 하나 선택하세요."));
        const FKey keys[]={EKeys::One,EKeys::Two,EKeys::Three};
        Hot=0;
        double ry=y0+222.;
        for(int i=0;i<qCount;++i,ry+=qRowH+qGap){
            const double rx=tx,rw=tw;
            const bool right=accepted&&i==MarkedChoice,wrong=!accepted&&i==MarkedChoice;
            const bool over=!accepted&&MenuTarget(keys[i],rx,ry,rw,qRowH);
            if(over)Hot=i+11;
            const Color qEdge=right?qGreen:wrong?qRed:over?qGold:qRule;
            const Color qFill=right?Color(.025f,.12f,.045f):wrong?Color(.17f,.027f,.022f):
                over?Color(.074f,.054f,.018f):qRow;
            const double bw=right||wrong||over?2.5:1.5;
            b.Box(rx,ry,rw,qRowH,qEdge,9.);
            b.Box(rx+bw,ry+bw,rw-2.*bw,qRowH-2.*bw,qFill,8.);
            const double nx=rx+22.,ny=ry+(qRowH-44.)*.5;
            const Color number=right||wrong?qEdge:qGold;
            b.Box(nx,ny,44.,44.,number,9.);
            b.Box(nx+1.7,ny+1.7,40.6,40.6,qFill,7.);
            b.Text(Ito(i+1),nx+22.,ny+8.,21.,number,35.,.5,true);
            const double textX=nx+65.,room=rw-(textX-rx)-((right||wrong)?60.:24.);
            if(opts.IsValidIndex(Answers[i])){
                const FString qText=opts[Answers[i]]->AsString();
                const double px=21.;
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
        const double fy=ry+9.;
        const V2 badge(tx+17.,fy+18.);
        if(accepted){
            b.Disc(badge,17.,qGreen);
            b.Check(badge.X,badge.Y,b.White,1.1);
            b.Text(TEXT("정답입니다"),tx+46.,fy+3.,22.,b.White,115.,0.,true);
            if(Selected==STOP)b.Text(TEXT("위험 범위에서 먼저 벗어나게 합니다."),tx+183.,fy+7.,18.,qSub,tw-190.);
        }else if(!Alert.IsEmpty()){
            b.Disc(badge,17.,qRed);
            b.Line(badge.X-6.,badge.Y-6.,badge.X+6.,badge.Y+6.,b.White,2.8);
            b.Line(badge.X-6.,badge.Y+6.,badge.X+6.,badge.Y-6.,b.White,2.8);
            b.Text(Alert,tx+46.,fy+8.,18.,Color(1.f,.55f,.47f),tw-60.);
        }else{
            for(int i=0;i<qCount;++i){
                const double keyX=tx+36.*i;
                b.Box(keyX,fy+2.,30.,30.,qRule,5.);
                b.Box(keyX+1.,fy+3.,28.,26.,qRow,4.);
                b.Text(Ito(i+1),keyX+15.,fy+5.,17.,b.White,25.,.5,true);
            }
            const double inset=36.*qCount+10.;
            b.Text(TEXT("숫자 키를 누르거나 보기를 클릭하세요."),tx+inset,fy+5.,18.,qSub,tw-inset);
        }
    }
    static FKey NumberKey(int n){
        const FKey digits[]={EKeys::One,EKeys::Two,EKeys::Three,EKeys::Four,EKeys::Five,EKeys::Six,EKeys::Seven,EKeys::Eight,EKeys::Nine};
        return n>=1&&n<=9?digits[n-1]:FKey();
    }
    bool ResultShowsSummary()const
    {
        return CourseRun&&Selected==512&&!Test.Closed.IsEmpty()&&!ReviewingFinalReason;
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
        if(ViewingFinalPaper()){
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
            if(ResultShowsSummary())SessionSummary(b,Test);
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
