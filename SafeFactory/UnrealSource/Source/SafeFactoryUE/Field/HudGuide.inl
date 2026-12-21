    // Both reference views are captures from the game. Keep them independent
    // of the active case, camera and inventory, including during an assessment.
    TStrongObjectPtr<UTexture2D> GuideWorkshop,GuideMap;
    Page GuideReturn=Page::Game;
    bool GuideChecked=false;
    int GuideIndex=0;
    struct HudLesson
    {
        const TCHAR* Topic;
        const TCHAR* Title;
        const TCHAR* Line1;
        const TCHAR* Line2;
        double X,Y,W,H;
    };
    static constexpr HudLesson HudLessons[]={
        {TEXT("현재 목표"),TEXT("먼저 할 일을 확인하세요"),
         TEXT("상단에 현재 목표가 표시됩니다."),TEXT("이 예시에서는 희석제 통을 먼저 집으세요."),526,4,228,49},
        {TEXT("진행도와 점수"),TEXT("진행 상황을 확인하세요"),
         TEXT("오른쪽 위에서 현재 단계와 점수를 확인하세요."),TEXT("지금은 세 단계 중 첫 번째입니다."),1028,4,237,49},
        {TEXT("물체"),TEXT("흰색은 집을 수 있는 물체예요"),
         TEXT("흰색 이름표에서 희석제 통을 찾으세요."),TEXT("선 끝의 원이 물체의 위치를 가리킵니다."),837,201,154,173},
        {TEXT("조치"),TEXT("노란색은 해야 할 조치예요"),
         TEXT("노란색 이름표를 따라가세요. 희석제 통 두 개를"),TEXT("이 보관대에 넣으면 됩니다."),623,226,212,120},
        {TEXT("소지품"),TEXT("집은 물건은 여기에 보여요"),
         TEXT("화면 아래 네 칸에서 들고 있는 물건을"),TEXT("확인하세요. 지금은 모두 비어 있습니다."),462,632,359,84},
        {TEXT("포드"),TEXT("막히면 포드에게 물어보세요"),
         TEXT("Q를 누르면 포드가 열립니다. 추천 질문을"),TEXT("고르거나 궁금한 내용을 직접 입력하세요."),1154,642,106,59},
        {TEXT("지도"),TEXT("지도에서 목적지를 찾으세요"),
         TEXT("자유 탐방 중에 M을 누르면 지도가 열립니다."),TEXT("다시 M을 누르면 현장으로 돌아옵니다."),1047,642,106,59},
        {TEXT("튜토리얼"),TEXT("튜토리얼을 다시 볼 수 있어요"),
         TEXT("현장에서 T를 누르면 언제든 튜토리얼을"),TEXT("첫 단계부터 다시 볼 수 있어요."),911,642,135,59}
    };
    static constexpr int GuideCount=UE_ARRAY_COUNT(HudLessons);
    static FString GuideFile(){return Assessment::File()+TEXT(".hud-guide-v1");}
    void OpenHudGuide()
    {
        GuideChecked=true;
        GuideWorkshop.Reset(FImageUtils::ImportFileAsTexture2D(Data(TEXT("HudGuideWorkshop.png"))));
        GuideMap.Reset(FImageUtils::ImportFileAsTexture2D(Data(TEXT("HudGuideMap.png"))));
        if(!GuideWorkshop.IsValid()||!GuideMap.IsValid()){
            GuideWorkshop.Reset();GuideMap.Reset();
            UE_LOG(LogTemp,Warning,TEXT("SF_HUD_GUIDE missing tutorial images"));
            return;
        }
        GuideReturn=State;
        GuideIndex=0;
        Show(Page::HudGuide);
    }
    void MaybeShowHudGuide()
    {
        if(GuideChecked||!SceneReady()||Home||Quiet||!CanReadNotes()||Test.Phase==Stage::Results)return;
        GuideChecked=true;
        if(Assessment::Testing()&&!Arg(TEXT("FieldHudGuideQA")))return;
        if(!IFileManager::Get().FileExists(*GuideFile()))OpenHudGuide();
    }
    void HudGuideKey(FKey key)
    {
        if(key==EKeys::T){GuideIndex=0;return;}
        const int number=Digit(key);
        if(number>=1&&number<=GuideCount){GuideIndex=number-1;return;}
        if(key==EKeys::Left||key==EKeys::BackSpace){
            GuideIndex=FMath::Max(0,GuideIndex-1);
            return;
        }
        if(key!=EKeys::Escape){
            if(key!=EKeys::Right&&key!=EKeys::Enter&&key!=EKeys::E&&key!=EKeys::SpaceBar)return;
            if(GuideIndex+1<GuideCount){++GuideIndex;return;}
        }
        if(!Assessment::Testing()||Arg(TEXT("FieldHudGuideQA"))){
            const FString path=GuideFile();
            IFileManager::Get().MakeDirectory(*FPaths::GetPath(path),true);
            if(!FFileHelper::SaveStringToFile(TEXT("1"),*path))
                UE_LOG(LogTemp,Warning,TEXT("SF_HUD_GUIDE could not save preference"));
        }
        Show(GuideReturn);
    }
    void DrawHudGuide(const Paint& screen)
    {
        const auto& lesson=HudLessons[GuideIndex];
        const bool last=GuideIndex+1==GuideCount;
        UTexture2D* view=GuideIndex>=6?GuideMap.Get():GuideWorkshop.Get();
        const Color ink=Color::FromSRGBColor(FColor(18,58,50));
        const Color green=Color::FromSRGBColor(FColor(18,96,78));
        const Color mint=Color::FromSRGBColor(FColor(129,255,207));
        const Color sub=Color::FromSRGBColor(FColor(70,92,89));
        const Color paper=Color::FromSRGBColor(FColor(250,253,252));
        const Color dim(.004f,.018f,.024f,.54f);
        // Keep the game visible around the same centred dark frame as the map.
        // Only the reference view and its lesson controls use the reduced scale.
        constexpr double zoom=.70,pad=16.,header=54.;
        constexpr double fw=1280.*zoom+2.*pad,fh=720.*zoom+pad+header;
        const double fx=(screen.W-fw)*.5,fy=(screen.H-fh)*.5;
        const Color frame=Color::FromSRGBColor(FColor(16,19,21));
        const Color border=Color::FromSRGBColor(FColor(56,60,63));
        screen.Rect(0.,0.,screen.W,screen.H,Color(.003f,.005f,.006f,.68f));
        screen.Box(fx,fy+6.,fw,fh,Color(0,0,0,.24f),14.);
        screen.Box(fx,fy,fw,fh,border,14.);
        screen.Box(fx+1.,fy+1.,fw-2.,fh-2.,frame,13.);
        screen.Text(TEXT("HUD 튜토리얼"),fx+21.,fy+12.,22.,paper,159.,0.,true);
        screen.Rect(fx+191.,fy+17.,1.,20.,border);
        screen.Text(TEXT("궁금한 번호를 선택하세요"),fx+208.,fy+17.,15.,Color(.63f,.72f,.71f),270.);
        const bool close=MenuTarget(EKeys::Escape,fx+fw-133.,fy+5.,120.,44.);
        screen.OutlineKey(TEXT("Esc"),fx+fw-120.,fy+10.5,49.,close?mint:paper);
        screen.Text(TEXT("닫기"),fx+fw-59.,fy+16.,16.,close?mint:paper,40.,0.,true);
        Paint b=screen;
        b.S*=zoom;
        const double ox=(fx+pad)/zoom,oy=(fy+header)/zoom;
        const auto target=[&](FKey key,double x,double y,double w,double h){
            return MenuTarget(key,x*zoom,y*zoom,w*zoom,h*zoom);
        };
        if(view&&view->GetResource())
            b.C->K2_DrawTexture(view,V2(ox,oy)*b.S,V2(1280.,720.)*b.S,V2(0.,0.),V2(1.,1.),Color::White,BLEND_Opaque);
        const double l=ox+lesson.X,t=oy+lesson.Y,r=l+lesson.W,bot=t+lesson.H;
        b.Rect(ox,oy,1280.,t-oy,dim);b.Rect(ox,bot,1280.,oy+720.-bot,dim);
        b.Rect(ox,t,l-ox,lesson.H,dim);b.Rect(r,t,ox+1280.-r,lesson.H,dim);
        const double mid=(l+r)*.5;
        const V2 pivot(mid,(t+bot)*.5);
        // The dimmed surround must reach the arc or bright square corners
        // remain outside the highlight, especially over light floors.
        const auto corners=[&](double x,double y,double w,double h,Color col){
            for(double sx:{-1.,1.})for(double sy:{-1.,1.}){
                const V2 corner(sx<0.?x:x+w,sy<0.?y:y+h);
                const V2 centre=corner-V2(sx,sy)*12.;
                V2 prev=centre+V2(sx*12.,0.);
                for(int j=1;j<=6;++j){
                    const double a=j*UE_DOUBLE_HALF_PI/6.;
                    const V2 p=centre+V2(sx*FMath::Cos(a),sy*FMath::Sin(a))*12.;
                    b.Facet(corner,prev,p,col,col,col);
                    prev=p;
                }
            }
        };
        corners(ox,oy,1280.,720.,frame);
        b.Box(ox-1.,oy-1.,1282.,722.,border,13.,2.);
        corners(l,t,lesson.W,lesson.H,dim);
        b.Box(l-1.5,t-1.5,lesson.W+3.,lesson.H+3.,mint,13.5,3.);
        constexpr double width=444.,height=291.;
        const bool mapView=GuideIndex>=6;
        const double x=ox+42.,y=oy+183.;
        const bool low=GuideIndex>=4;
        const V2 anchor=low?V2(mid,t):V2(l,pivot.Y);
        const V2 origin=low?V2(x+width-55.,y+height):V2(x+width,y+115.);
        const V2 bend=low?V2(origin.X,origin.Y+35.):V2(origin.X+(anchor.X-origin.X)*.22,origin.Y);
        const V2 end=low?V2(anchor.X,anchor.Y-60.):V2(origin.X+(anchor.X-origin.X)*.58,anchor.Y);
        b.Line(origin.X,origin.Y,bend.X,bend.Y,mint,2.);
        b.Line(bend.X,bend.Y,end.X,end.Y,mint,2.);
        b.Line(end.X,end.Y,anchor.X,anchor.Y,mint,2.);
        b.Box(anchor.X-5.,anchor.Y-5.,10.,10.,mint,5.);
        b.Box(x-2.,y+5.,width+4.,height+3.,Color(.001f,.005f,.009f,.22f),20.);
        b.Box(x,y,width,height,paper,18.);
        MarkerBrush brush{b,PC,Area.Origin,{},MarkerTag};
        const V2 icon(x+37.,y+34.);
        brush.Ring(icon,7.6,1.65,green);
        b.Box(icon.X-2.3,icon.Y-2.3,4.6,4.6,green,2.3);
        for(double d:{-1.,1.}){
            b.Line(icon.X+d*6.,icon.Y,icon.X+d*11.,icon.Y,green,1.6);
            b.Line(icon.X,icon.Y+d*6.,icon.X,icon.Y+d*11.,green,1.6);
        }
        b.Text(lesson.Topic,x+56.,y+23.,16.,green,200.,0.,true);
        b.Text(FString::Printf(TEXT("%02d / %02d"),GuideIndex+1,GuideCount),x+width-27.,y+23.,16.,green,95.,1.,true);
        b.Text(lesson.Title,x+26.,y+59.,28.,ink,width-52.,0.,true);
        b.Text(lesson.Line1,x+26.,y+104.,18.,sub,width-52.);
        b.Text(lesson.Line2,x+26.,y+132.,18.,sub,width-52.);
        // Scene pins follow their actual HUD element. The index on the card
        // also reaches lessons in the other scene without stepping through it.
        for(int i=0;i<GuideCount;++i){
            const HudLesson& step=HudLessons[i];
            const FKey key=NumberKey(i+1);
            const bool active=i==GuideIndex;
            const double tabX=x+47.+50.*i,tabY=y+195.;
            bool over=target(key,tabX-21.,tabY-21.,42.,42.);
            if((i>=6)==mapView){
                const double cx=ox+FMath::Min(1252.,step.X+step.W),cy=oy+(step.Y>70.?step.Y:step.Y+step.H);
                over=target(key,cx-22.,cy-22.,44.,44.)||over;
                b.Box(cx-20.,cy-20.,40.,40.,Color(.003f,.007f,.009f,.24f),20.);
                if(active)b.Box(cx-22.,cy-22.,44.,44.,paper,22.);
                b.Box(cx-18.,cy-18.,36.,36.,active?ink:paper,18.);
                b.Box(cx-16.,cy-16.,32.,32.,active?mint:over?green:ink,16.);
                b.Text(Ito(i+1),cx,cy-12.,18.,active?ink:paper,27.,.5,true);
            }
            b.Box(tabX-17.,tabY-17.,34.,34.,active?green:over?mint:Color(.79f,.87f,.84f),17.);
            b.Text(Ito(i+1),tabX,tabY-11.,16.,active?paper:green,26.,.5,true);
        }
        const double by=y+height-62.;
        const bool skip=target(EKeys::Escape,x+16.,by,123.,42.);
        b.Text(TEXT("건너뛰기"),x+26.,by+10.,16.,skip?green:sub);
        const bool back=GuideIndex>0&&target(EKeys::Left,x+242.,by,67.,42.);
        b.Text(TEXT("이전"),x+275.,by+9.,17.,GuideIndex==0?Color(.40f,.49f,.46f):back?green:sub,60.,.5,true);
        const bool next=target(EKeys::Right,x+320.,by,98.,42.);
        b.Box(x+320.,by,98.,42.,next?ink:green,9.);
        b.Text(last?TEXT("완료"):TEXT("다음"),x+356.,by+9.,17.,paper,53.,.5,true);
        if(last)b.Check(x+396.,by+21.,paper,.85);
        else{
            b.Line(x+384.,by+21.,x+399.,by+21.,paper,2.);
            b.Chevron(x+397.,by+21.,paper);
        }
    }
