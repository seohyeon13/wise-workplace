    // A completed exercise unlocks the original hand motion. Only that motion
    // can commit. Wiping and tightening accumulate across separate drags.
    struct HandExercise
    {
        JO Game,Action;
        int Number=0,Token=-1,Step=0,Segment=0;
        double Progress=0.,ReadyAt=0.,MissUntil=0.;
        bool Down=false,OnDial=false;
        double Angle=0.,Backtrack=0.;
        TArray<V2> Wet;
        int InitialWet=0;
        V2 Cursor=V2::ZeroVector,Previous=V2::ZeroVector,Origin=V2::ZeroVector;
        FKey Key;
        FString Id;
        int Size()const{return List(Game,TEXT("steps")).Num();}
        JO Row()const{return Item(Game,TEXT("steps"),Step);}
        int Points()const{return List(Row(),TEXT("points")).Num();}
        V2 PointAt(int i)const
        {
            const auto& points=List(Row(),TEXT("points"));
            return points.IsValidIndex(i)?XY(Vec(points[i]->AsArray())):V2::ZeroVector;
        }
        double Radius()const{return Real(Row(),TEXT("r"),40.);}
        bool HoldStep()const{return Str(Row(),TEXT("mode"))==TEXT("hold");}
        bool Tracing()const{return Str(Row(),TEXT("mode"))==TEXT("trace");}
        bool Wiping()const{return Str(Row(),TEXT("mode"))==TEXT("wipe");}
        bool Rotating()const{return Str(Row(),TEXT("mode"))==TEXT("rotate");}
        bool Switching()const{return Str(Row(),TEXT("mode"))==TEXT("switch");}
        bool Accumulates()const{return Wiping()||Rotating();}
        int Turns()const{return Num(Row(),TEXT("turns"),2);}
        V2 Current()const
        {
            if(HoldStep())return PointAt(0);
            if(Down&&!Tracing())return Cursor;
            const V2 a=PointAt(Segment);
            return a+(PointAt(Segment+1)-a)*Progress;
        }
        FKey Required()const
        {
            if(HoldStep()||Accumulates()||Switching()||Segment+1>=Points())return FKey();
            const V2 d=PointAt(Segment+1)-PointAt(Segment);
            if(FMath::Abs(d.X)>=FMath::Abs(d.Y))return d.X>0.?EKeys::Right:EKeys::Left;
            return d.Y>0.?EKeys::Down:EKeys::Up;
        }
        void ResetStroke()
        {
            Key=FKey();Down=false;OnDial=false;Backtrack=0.;Segment=0;
            if(!Accumulates())Progress=0.;
            if(!Wiping())Cursor=Previous=PointAt(0);
        }
        void StartStep()
        {
            ResetStroke();
            Angle=Progress=0.;
            Wet.Reset();
            Cursor=Previous=PointAt(0);
            if(!Wiping())return;
            const int cell=Num(Row(),TEXT("cell"),8);
            for(const auto& span:List(Row(),TEXT("wet"))){
                const auto& a=span->AsArray();
                for(double x=N(a,0);x<N(a,2);x+=cell)Wet.Add({x+cell*.5,N(a,1)+cell*.5});
            }
            InitialWet=Wet.Num();
        }
        // Use the swept pad, including the distance between frames. Removed
        // cells no longer contribute when a player scrubs the same spot.
        bool WipeTo(V2 p)
        {
            const V2 from=Previous,d=p-from;
            const double d2=FMath::Max(1.,d.SizeSquared()),r2=FMath::Square(Radius());
            Wet.RemoveAll([&](const V2& q){
                const double t=FMath::Clamp(V2::DotProduct(q-from,d)/d2,0.,1.);
                return (q-(from+d*t)).SizeSquared()<=r2;
            });
            Cursor=Previous=p;
            Progress=1.-double(Wet.Num())/FMath::Max(1,InitialWet);
            return Progress>=Real(Row(),TEXT("clearAt"),.98);
        }
        bool RotateTo(V2 p)
        {
            const V2 center=PointAt(0),v=p-center;
            const double inner=Real(Row(),TEXT("inner")),outer=Real(Row(),TEXT("outer"));
            if(v.Size()<inner||v.Size()>outer){OnDial=false;return false;}
            Angle=FMath::Atan2(v.Y,v.X)+.5*PI;
            if(OnDial){
                const V2 u=Previous-center;
                // Signed angle works across 12 o'clock. Ignore jumps through
                // the socket and only count new clockwise travel after a wobble.
                const double delta=FMath::Atan2(u.X*v.Y-u.Y*v.X,V2::DotProduct(u,v));
                if(FMath::Abs(delta)<=2.*PI/3.){
                    Progress+=FMath::Max(0.,delta-Backtrack)/(2.*PI*Turns());
                    Backtrack=FMath::Max(0.,Backtrack-delta);
                }
            }
            Previous=p;OnDial=true;
            return Progress>=1.-.015/Turns();
        }
    } Manual;
    JO Exercises;
    KeepAssets ExerciseAssets;
    UTexture2D* ExerciseArt=nullptr;
    FString ExerciseSheet;
    void BeginObject()
    {
        const JO item=Object(Chosen);
        if(!ReadyFor(item)||!CanReach(item))return;
        if(Pick(item)){CollectItem(item);return;}
        if(!Exercises)Exercises=Json(Data(TEXT("Manual.json")));
        Manual=HandExercise();
        Manual.Number=Test.Active();
        Manual.Token=Chosen;
        const FString ref=Ito(Manual.Number)+TEXT("/")+Ito(Chosen);
        Manual.Action=Child(Child(Exercises,TEXT("operations")),*ref);
        Manual.Id=Str(Manual.Action,TEXT("id"));
        Manual.Game=Child(Child(Exercises,TEXT("games")),*Manual.Id);
        if(!Manual.Game||!Manual.Size()||!Manual.Points()){
            ErrorOut(TEXT("직접 조작 자료가 없습니다.  ")+ref);return;
        }
        if(ExerciseSheet!=Manual.Id||!ExerciseArt){
            ExerciseAssets.Items.Reset();
            ExerciseSheet=Manual.Id;
            ExerciseArt=ExerciseAssets.Picture(TEXT("Manual/")+Manual.Id+TEXT(".png"));
        }
        if(!ExerciseArt){ErrorOut(TEXT("조작 화면을 불러오지 못했습니다.  ")+Manual.Id);return;}
        Manual.StartStep();
        ToastEnd=0.;
        Show(Page::Manual);
        Pointer.Reset();
        UE_LOG(LogTemp,Display,TEXT("SF_MANUAL_BEGIN S%02d token=%d game=%s steps=%d"),Test.Active(),Chosen,*Manual.Id,Manual.Size());
    }
    void CancelExercise()
    {
        const int token=Manual.Token;
        Manual=HandExercise();
        Chosen=-1;PinGoal=token;
        Pointer.Reset();SetPointer(false);Show(Page::Game);
    }
    void ExerciseMiss()
    {
        Manual.ResetStroke();
        Manual.MissUntil=Now+1.65;
    }
    void ExerciseNext()
    {
        Sound(TEXT("Latch"),.18f);
        ++Manual.Step;
        UE_LOG(LogTemp,Display,TEXT("SF_MANUAL_STEP S%02d token=%d step=%d"),Test.Active(),Chosen,Manual.Step);
        Manual.MissUntil=0.;
        Manual.StartStep();
        if(Manual.Step>=Manual.Size())Manual.ReadyAt=Now+.43;
    }
    void ExerciseSample(V2 p)
    {
        auto& g=Manual;
        const JO step=g.Row();
        if(g.Accumulates()){
            if(g.Wiping()?g.WipeTo(p):g.RotateTo(p))ExerciseNext();
            return;
        }
        if(g.Switching()){
            // The pointer may move inward or outward. Only the angle of
            // the selector at its hub determines the switch position.
            const V2 pivot=XY(Pos(step,TEXT("pivot")));
            const V2 u=g.PointAt(0)-pivot,v=p-pivot;
            if(v.Size()>18.){
                const double arc=FMath::DegreesToRadians(Real(step,TEXT("stop"))-Real(step,TEXT("start")));
                const double turn=FMath::Atan2(u.X*v.Y-u.Y*v.X,V2::DotProduct(u,v))/arc;
                if(turn>=-.5&&turn<=1.6)g.Progress=FMath::Clamp(turn,0.,1.);
            }
            return;
        }
        if(g.HoldStep()){
            if((p-g.PointAt(0)).Size()>g.Radius()+14.)ExerciseMiss();
            return;
        }
        if(!g.Tracing()){
            V2 a=g.PointAt(0),b=g.PointAt(1);
            g.Progress=FMath::Clamp(V2::DotProduct(p-a,b-a)/FMath::Max(1.,(b-a).SizeSquared()),0.,1.);
            g.Cursor=Yes(step,TEXT("axis"))?a+(b-a)*g.Progress:V2(FMath::Clamp(p.X,10.,630.),FMath::Clamp(p.Y,10.,374.));
            return;
        }
        // Resample low-FPS cursor jumps. A shortcut across a corner misses
        // the intermediate checkpoints, even if it lands on the endpoint.
        const int samples=FMath::Clamp(FMath::CeilToInt((p-g.Previous).Size()/7.),1,180);
        for(int j=1;j<=samples;++j){
            V2 pt=g.Previous+(p-g.Previous)*(double(j)/samples);
            const V2 a=g.PointAt(g.Segment),b=g.PointAt(g.Segment+1),v=b-a;
            const double t=FMath::Clamp(V2::DotProduct(pt-a,v)/FMath::Max(1.,v.SizeSquared()),0.,1.);
            const double radius=Real(step,TEXT("tolerance"),38.);
            if((pt-(a+v*t)).Size()>radius+7.){ExerciseMiss();return;}
            g.Progress=FMath::Max(g.Progress,t);
            if(g.Segment+2<g.Points()&&(pt-b).Size()<FMath::Min(radius*.74,v.Size()*.48)){
                ++g.Segment;g.Progress=0.;
            }
        }
        g.Previous=p;
    }
    void ExerciseClick(const PointerEvent& e)
    {
        auto& g=Manual;
        if(g.ReadyAt>0.)return;
        V2 p=e.Pt-g.Origin;
        if(e.Down){
            if(g.Down)return;
            if(g.Accumulates()){
                if(p.X<0.||p.X>640.||p.Y<0.||p.Y>384.)return;
                g.ResetStroke();g.Down=true;g.MissUntil=0.;g.Previous=p;
                ExerciseSample(p);
                return;
            }
            g.ResetStroke();
            if((p-g.PointAt(0)).Size()>g.Radius()){ExerciseMiss();return;}
            g.Down=true;g.MissUntil=0.;
        }else if(g.Down){
            ExerciseSample(p);
            if(!g.Down)return;
            if(g.Accumulates()){g.ResetStroke();return;}
            if(g.Switching()){
                if(g.Progress>=.78)ExerciseNext();else ExerciseMiss();
                return;
            }
            if(!g.HoldStep()&&g.Segment+2==g.Points()&&
               (p-g.PointAt(g.Points()-1)).Size()<=Real(g.Row(),TEXT("snap"),g.Tracing()?27.:43.)){
                ExerciseNext();
            }else ExerciseMiss();
        }
    }
    bool ExerciseKey(FKey key,EInputEvent event)
    {
        // Consume Space here so it cannot jump or confirm another panel.
        if(key==EKeys::SpaceBar)return true;
        if(key!=EKeys::Left&&key!=EKeys::Right&&key!=EKeys::Up&&key!=EKeys::Down)return false;
        if(event==IE_Released&&Manual.Key==key)Manual.Key=FKey();
        else if(event==IE_Pressed&&!Manual.Down&&Manual.ReadyAt<=0.){
            const FKey required=Manual.Required();
            if(key==required){Manual.Key=key;Manual.MissUntil=0.;}
            else if(required.IsValid())Manual.MissUntil=Now+.85;
        }
        return true;
    }
    void ExerciseTick()
    {
        auto& g=Manual;
        if(g.Number!=Test.Active()||g.Token!=Chosen||!ReadyFor(Object(Chosen))||!CanReach(Object(Chosen))){
            CancelExercise();return;
        }
        if(g.ReadyAt>0.){
            if(Now<g.ReadyAt)return;
            UE_LOG(LogTemp,Display,TEXT("SF_MANUAL_END S%02d token=%d game=%s"),Test.Active(),Chosen,*g.Id);
            g=HandExercise();
            BeginMotion();
            return;
        }
        if(g.Down){
            float mx=0.f,my=0.f;
            if(ExerciseTestPointer.IsSet())ExerciseSample(ExerciseTestPointer.GetValue());
            else if(PC->GetMousePosition(mx,my))ExerciseSample(V2(mx,my)/UiScale-g.Origin);
            else g.ResetStroke();
            // Only a real press inside a hold target can accumulate time.
            // Wipes, rotations and switches advance in ExerciseSample.
            if(!g.Down||!g.HoldStep())return;
        }else if(!g.Key.IsValid()||g.Key!=g.Required())return;
        const double dt=FMath::Clamp(Delta,0.,.1);
        const double duration=g.HoldStep()?Real(g.Row(),TEXT("duration"),.5):
            FMath::Clamp((g.PointAt(g.Segment+1)-g.PointAt(g.Segment)).Size()/312.,.13,1.3);
        g.Progress+=dt/duration;
        if(g.Progress<1.)return;
        if(g.HoldStep()||g.Segment+2==g.Points()){ExerciseNext();return;}
        ++g.Segment;g.Progress=0.;
        if(g.Key!=g.Required())g.Key=FKey();
    }
    void ExercisePanel(const Paint& b)
    {
        auto& g=Manual;
        const JO row=g.Row();
        const bool done=g.ReadyAt>0.;
        const double x=(b.W-1032.)*.5,y=(b.H-580.)*.5;
        const double sx=x+28.,sy=y+107.,right=x+702.;
        g.Origin=V2(sx,sy);
        const double height=Real(g.Game,TEXT("height"));
        const Color green=Color::FromSRGBColor(FColor(197,234,92));
        const Color dark=Color::FromSRGBColor(FColor(19,31,32));
        const Color white=b.White;
        b.Rect(0.,0.,b.W,b.H,Color(.001f,.006f,.009f,.68f));
        b.Box(x-2.,y-2.,1036.,584.,b.Edge,18.);
        b.Box(x,y,1032.,580.,dark,17.);
        b.Box(sx,y+22.,59.,26.,green,5.);
        b.Center(Id(g.Number),sx+29.5,y+25.,15.,b.Type,51.);
        b.Text(Card(Case())+TEXT("     /     ")+Str(g.Action,TEXT("label")),sx+72.,y+24.,16.,b.Mist,750.);
        b.Text(Str(g.Action,TEXT("verb")),sx,y+54.,27.,b.Paper,855.,0.,true);
        const bool hover=MenuTarget(EKeys::Escape,x+898.,y+26.,109.,50.);
        b.Box(x+898.,y+26.,109.,50.,hover?b.Grey:b.Edge,8.);
        b.Center(TEXT("닫기   Esc"),x+952.,y+40.,16.,white);
        auto sheet=[&](double left,double top,double w,double h,double u,double v,double angle=0.){
            b.C->K2_DrawTexture(ExerciseArt,V2(left,top)*b.S,V2(w,h)*b.S,
                V2((u+.5)/640.,(v+.5)/height),V2((w-1.)/640.,(h-1.)/height),Color::White,BLEND_Translucent,
                float(FMath::RadiansToDegrees(angle)));
        };
        sheet(sx,sy,640.,384.,0.,(g.Wiping()?g.Step+1:g.Step)*384.);
        auto line=[&](V2 a,V2 c,Color color,double width){
            b.Line(sx+a.X,sy+a.Y,sx+c.X,sy+c.Y,color,width);
        };
        auto ring=[&](V2 at,double radius,Color c,double width,double portion=1.){
            const int count=48;
            V2 prev(at.X,at.Y-radius);
            for(int i=1;i<=count*portion;++i){
                const double a=2.*PI*i/count;
                V2 p=at+V2(FMath::Sin(a),-FMath::Cos(a))*radius;
                line(prev,p,c,width);prev=p;
            }
        };
        if(g.Accumulates()){
            const auto& sprite=List(row,TEXT("sprite"));
            const V2 pivot=g.PointAt(0);
            V2 pos=pivot;
            if(g.Wiping()){
                // Restore only the remaining water, batching adjacent wet
                // cells into strips without stretching their texture edges.
                const double cell=Real(row,TEXT("cell"));
                for(int i=0;i<g.Wet.Num();){
                    const V2 corner=g.Wet[i]-V2(cell*.5,cell*.5);
                    int j=i+1;
                    while(j<g.Wet.Num()&&g.Wet[j].Y==g.Wet[i].Y&&g.Wet[j].X==g.Wet[j-1].X+cell)++j;
                    const double w=(j-i)*cell;
                    b.C->K2_DrawTexture(ExerciseArt,(g.Origin+corner)*b.S,V2(w,cell)*b.S,
                        V2(corner.X/640.,corner.Y/height),V2(w/640.,cell/height),Color::White,BLEND_Translucent);
                    i=j;
                }
                if(g.Down){
                    pos=V2(FMath::Clamp(g.Cursor.X,62.,578.),FMath::Clamp(g.Cursor.Y,52.,332.));
                }else if(g.Progress>.85&&!g.Wet.IsEmpty()){
                    ring(g.Wet[0],22.+2.*FMath::Sin(Now*4.),green,3.);
                }
            }else{
                for(int i=0;i<g.Turns();++i){
                    const double fraction=FMath::Clamp(g.Progress*g.Turns()-i,0.,1.);
                    ring(pivot,Real(row,TEXT("outer"))-i*8.,green,5.,fraction);
                }
                if(g.Down&&!g.OnDial)ring(pivot,Real(row,TEXT("grip")),b.Gold,3.);
            }
            const double w=N(sprite,2),h=N(sprite,3);
            sheet(sx+pos.X-w*.5,sy+pos.Y-h*.5,w,h,N(sprite,0),N(sprite,1),g.Angle);
            const FString amount=g.Wiping()?Ito(FMath::FloorToInt(100.*g.Progress))+TEXT("%"):
                Ito(FMath::FloorToInt(g.Progress*g.Turns()+.001))+TEXT(" / ")+Ito(g.Turns())+TEXT("바퀴");
            b.Rect(right,sy+162.,202.,7.,b.Edge);
            if(g.Progress>0.)b.Rect(right,sy+162.,202.*g.Progress,7.,green);
            b.End(amount,right+300.,sy+154.,17.,green);
        }else if(g.Switching()){
            const auto& sprite=List(row,TEXT("sprite"));
            const V2 pivot=XY(Pos(row,TEXT("pivot")));
            const double angle=FMath::DegreesToRadians(FMath::Lerp(
                Real(row,TEXT("start")),Real(row,TEXT("stop")),g.Progress));
            const V2 grip=pivot+V2(FMath::Cos(angle),FMath::Sin(angle))*(g.PointAt(0)-pivot).Size();
            const double w=N(sprite,2),h=N(sprite,3);
            sheet(sx+pivot.X-w*.5,sy+pivot.Y-h*.5,w,h,N(sprite,0),N(sprite,1),angle);
            ring(g.PointAt(g.Points()-1),24.,green,3.);
            ring(grip,27.,b.Coal,6.);
            ring(grip,27.,g.Down?white:green,3.);
        }else if(!done){
            const auto& sprite=List(row,TEXT("sprite"));
            const V2 start=g.PointAt(0),end=g.PointAt(g.Points()-1),cur=g.Current();
            const FString extend=Str(row,TEXT("extend"));
            if(!extend.IsEmpty()&&cur.X>start.X+1.){
                if(extend==TEXT("sheet"))b.Rect(sx+start.X,sy+76.,cur.X-start.X,207.,b.Teal);
                else for(int i=0;i<6;++i){
                    const double left=start.X+(cur.X-start.X)*i/6.,to=left+(cur.X-start.X)/6.;
                    line({left,110.},{to,273.},b.Gold,11.);
                    line({left,273.},{to,110.},b.Brick,11.);
                }
            }
            const double trail=Real(row,TEXT("trail"));
            const Color stroke=Yes(row,TEXT("ink"))?Color(.004f,.084f,.25f):b.Gold;
            for(int j=0;j+1<g.Points();++j){
                const V2 a=g.PointAt(j),v=g.PointAt(j+1);
                if(j<=g.Segment&&trail>0.){
                    const V2 stop=j==g.Segment?cur:v;
                    line(a,stop,stroke,trail);
                }
                if(j<g.Segment)continue;
                const V2 q=j==g.Segment?cur:a;
                const int count=FMath::CeilToInt((v-q).Size()/19.);
                for(int k=0;k<count;++k){
                    const V2 dot=g.Origin+q+(v-q)*(double(k)/count);
                    b.Disc(dot,4.,b.Coal);b.Disc(dot,2.3,green);
                }
            }
            if(!g.HoldStep()){
                ring(end,23.,b.Coal,7.);ring(end,23.,green,3.);
                line(end-V2(8.,0.),end+V2(8.,0.),green,3.);
                line(end-V2(0.,8.),end+V2(0.,8.),green,3.);
            }
            const auto& dial=List(row,TEXT("dial"));
            if(dial.Num()>=2){
                const V2 axle(N(dial,0),N(dial,1));
                line(axle,cur,b.Coal,18.);line(axle,cur,b.Gold,10.);
                b.Disc(g.Origin+cur,14.,b.Coal);
            }
            if(sprite.Num()>=6){
                const double w=N(sprite,2),h=N(sprite,3);
                sheet(sx+cur.X+N(sprite,4)-w*.5,sy+cur.Y+N(sprite,5)-h*.5,w,h,N(sprite,0),N(sprite,1));
            }
            const double r=FMath::Min(g.Radius(),42.)+1.7*FMath::Sin(Now*4.);
            ring(cur,r,b.Coal,7.);
            ring(cur,r,g.Down||g.Key.IsValid()?white:green,3.);
            if(g.HoldStep()&&g.Progress>0.)ring(cur,r,green,7.,g.Progress);
        }
        b.Rect(right-17.,sy,1.,384.,b.Edge);
        b.Text(done?TEXT("조작 완료"):TEXT("직접 조작"),right,sy+5.,16.,green,169.,0.,true);
        b.End(Ito(FMath::Min(g.Step+1,g.Size()))+TEXT("  /  ")+Ito(g.Size()),x+1003.,sy+5.,16.,b.Mist);
        b.Text(done?Str(g.Game,TEXT("title")):Str(row,TEXT("label")),right,sy+44.,25.,white,300.,0.,true);
        b.Wrap(done?TEXT("현장에서 조치하는 모습을 확인하세요."):Str(row,TEXT("help")),right,sy+91.,295.,19.,b.Paper,3,6.);
        for(int i=0;i<g.Size();++i){
            const double top=sy+196.+42.*i;
            const bool active=i==g.Step;
            b.Disc({right+13.,top+12.},13.,i<=g.Step?green:b.Edge);
            b.Center(i<g.Step?TEXT("✓"):Ito(i+1),right+13.,top+2.,15.,i<=g.Step?b.Type:white);
            b.Text(Str(Item(g.Game,TEXT("steps"),i),TEXT("label")),right+39.,top,17.,active?white:b.Mist,259.);
        }
        const FString expert=Str(g.Action,TEXT("expert"));
        if(!expert.IsEmpty()){
            b.Box(right,sy+342.,300.,42.,b.Tint,7.);
            b.Text(expert,right+14.,sy+352.,16.,b.Paper,272.);
        }
        b.Rect(sx,y+516.,976.,1.,b.Edge);
        if(done)b.Text(TEXT("조작을 마쳤습니다."),sx,y+534.,17.,green);
        else{
            const FKey key=g.Required();
            b.Text(g.Wiping()?TEXT("마우스를 떼도 닦은 곳은 그대로 남습니다. 남은 물기만 닦으세요."):
                   g.Rotating()?(g.Down&&!g.OnDial?TEXT("초록색 원 안으로 돌아오면 이어서 돌릴 수 있습니다."):
                       TEXT("손을 떼어도 돌린 만큼 남습니다. 편한 위치에서 이어서 돌리세요.")):
                   g.Switching()?TEXT("흰 표시를 잡고 화살표 방향으로 돌린 뒤 OFF에서 놓으세요."):
                   g.MissUntil>Now?TEXT("표시된 시작점에서 다시 시도하세요. 감점은 없습니다."):
                   g.HoldStep()?TEXT("원 안을 누른 채로 기다리세요."):TEXT("밝은 원을 잡고 점선을 따라 이동한 뒤 십자 표시에서 놓으세요."),
                   sx,y+534.,16.,g.MissUntil>Now?b.Gold:b.Mist,632.);
            if(key.IsValid()){
                const FString name=key==EKeys::Down?TEXT("↓"):key==EKeys::Up?TEXT("↑"):key==EKeys::Left?TEXT("←"):TEXT("→");
                b.Text(TEXT("키보드"),right,y+534.,16.,b.Mist);
                b.Keycap(name,right+66.,y+528.,76.,34.,b.Type,b.Paper);
                b.Text(TEXT("길게 누르기"),right+158.,y+534.,16.,b.Paper,139.);
            }else{
                b.Text(TEXT("마우스 왼쪽 버튼"),right,y+534.,16.,b.Mist);
                b.Text(g.HoldStep()?TEXT("누르고 있기"):g.Wiping()?TEXT("문지르기"):TEXT("잡고 돌리기"),
                       right+158.,y+534.,16.,b.Paper,139.);
            }
        }
    }
