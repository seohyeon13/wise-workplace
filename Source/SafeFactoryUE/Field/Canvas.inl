// HUD drawn in the live viewport. Distances, pointers and both maps share the site frame.
namespace SF
{
struct Paint
{
    UCanvas* C;
    UFont* F;
    double S,W,H,FontFactor;
    const Color Ink=Color(.006f,.019f,.032f,.958f);
    const Color Navy=Color(.012f,.045f,.066f,.975f);
    const Color Band=Color(.025f,.078f,.098f,.972f);
    const Color Black=Color(.004f,.012f,.019f,.902f);
    const Color Mint=Color(.218f,.953f,.695f);
    const Color Gold=Color(1.f,.633f,.117f);
    const Color Brick=Color(1.f,.277f,.154f);
    const Color Fog=Color(.586f,.733f,.79f);
    const Color Teal=Color(.023f,.264f,.233f);
    const Color White=Color(.961f,.98f,.995f);
    const Color Stem=Color(.065f,.137f,.174f);
    // Soft chalk and yellow-green match the title's workwear palette. Solid
    // shapes share the same white canvas texture, including the cut corners.
    const Color Coal=Color(.006f,.013f,.012f,.96f);
    const Color Moss=Color(.019f,.039f,.033f,.98f);
    const Color Tint=Color(.038f,.068f,.058f,.99f);
    const Color Acid=Color(.696f,.82f,.195f);
    const Color Mist=Color(.52f,.635f,.575f);
    const Color Edge=Color(.082f,.125f,.109f);
    const Color Paper=Color(.91f,.935f,.869f);
    const Color Type=Color(.009f,.031f,.021f);
    const Color Grey=Color(.11f,.168f,.14f);
    Paint(UCanvas* in):C(in),F(UEngine::GetMediumFont())
    {
        S=FMath::Max(.1,FMath::Min(C->SizeX/1280.,C->SizeY/720.));
        W=C->SizeX/S; H=C->SizeY/S;
        const double unit=C->K2_TextSize(F,TEXT("가")).X;
        FontFactor=1./FMath::Max(9.,unit);
    }
    void Rect(double x,double y,double w,double h,Color rgb,double tilt=0.) const
    {
        C->K2_DrawTexture(nullptr,{x*S,y*S},{w*S,h*S},{0,0},{1,1},rgb,BLEND_Translucent,float(tilt));
    }
    // Full-frame design coordinates. Gradients interpolate on the GPU in two
    // triangles, including wide/portrait viewports and lower stream modes.
    void Facet(V2 a,V2 b,V2 c,Color ca,Color cb,Color cc,
               UTexture2D* image=nullptr,V2 ua={0.,0.},V2 ub={0.,0.},V2 uc={0.,0.})const
    {
        FCanvasUVTri tri;
        tri.V0_Pos=a*S;tri.V1_Pos=b*S;tri.V2_Pos=c*S;
        tri.V0_Color=ca;tri.V1_Color=cb;tri.V2_Color=cc;
        tri.V0_UV=ua;tri.V1_UV=ub;tri.V2_UV=uc;
        FCanvasTriangleItem item(tri,image&&image->GetResource()?static_cast<FTexture*>(image->GetResource()):GWhiteTexture);
        item.BlendMode=SE_BLEND_Translucent;
        C->DrawItem(item);
    }
    void Fade(double x,double y,double w,double h,Color first,Color last,bool horizontal=false)const
    {
        const V2 a(x,y),b(x+w,y),c(x+w,y+h),d(x,y+h);
        Facet(a,b,c,first,horizontal?last:first,last);
        Facet(a,c,d,first,last,horizontal?first:last);
    }
    void ShadowText(const FString& t,double x,double y,double px,Color ink,double limit=0.,double align=0.)const
    {
        Text(t,x+1.,y+2.,px,Color(.001f,.003f,.005f,.83f),limit,align);
        Text(t,x,y,px,ink,limit,align);
    }
    void Keycap(const FString& t,double x,double y,double w,double h,Color ink,Color fill,bool outline=false)const
    {
        if(outline){
            Box(x,y,w,h,ink,5.);
            Box(x+1.6,y+1.6,w-3.2,h-3.2,fill,3.);
        }else{
            Box(x,y+2.5,w,h,Color(.36f,.42f,.45f),5.);
            Box(x,y,w,h,fill,5.);
        }
        const double px=FMath::Min(19.,h*.55);
        Center(t,x+w*.5,y+(h-px*1.27)*.5,px,ink,w-7.);
    }
    void Line(double x,double y,double tx,double ty,Color rgb,double wide=1.2) const
    {
        C->K2_DrawLine({S*x,S*y},{S*tx,S*ty},float(wide*S),rgb);
    }
    double Size(const FString& text,double px)const{return C->K2_TextSize(F,text).X*px*FontFactor;}
    void Text(const FString& t,double x,double y,double px,Color rgb,double limit=0.,double align=0.,bool strong=false) const
    {
        if(t.IsEmpty())return;
        double w=0;
        if(limit>0||align!=0)w=Size(t,px);
        if(limit>0 && w>limit){px*=limit/w;w=limit;}
        const double sc=px*FontFactor*S;
        // Request the glyphs at their output size. Scaling the engine's small
        // default font blurs the Hangul in the title, subtitles and callouts.
        FSlateFontInfo face=F->GetLegacySlateFontInfo();
        const double em=FMath::Max(1.,double(face.Size))*sc;
        face.Size=float(FMath::Clamp(FMath::RoundToInt(em),7,108));
        FCanvasTextStringViewItem item(V2(FMath::RoundToDouble((x-w*align)*S),FMath::RoundToDouble(y*S)),
                                       FStringView(t),face,rgb);
        item.Scale=V2(em/face.Size,em/face.Size);
        C->DrawItem(item);
        // UE's Hangul fallback uses the regular face even for Bold. Reinforce
        // short headings at the native pixel grid without adding another font.
        if(strong&&px*S>=17.){
            item.Position.X+=FMath::Max(1.,FMath::RoundToDouble(.031*px*S));
            C->DrawItem(item);
        }
    }
    void Center(const FString& t,double x,double y,double px,Color rgb,double limit=0.)const{Text(t,x,y,px,rgb,limit,.5);}
    void End(const FString& t,double x,double y,double px,Color rgb,double limit=0.)const{Text(t,x,y,px,rgb,limit,1.);}
    double Wrap(const FString& text,double x,double y,double w,double px,Color ink,int maxlines=3,double gap=5.,bool strong=false) const
    {
        TArray<FString> words;
        text.ParseIntoArrayWS(words);
        FString buffer;
        int drawn=0;
        const double start=y;
        for(int j=0;j<words.Num();++j){
            FString test=buffer.IsEmpty()?words[j]:buffer+TEXT(" ")+words[j];
            if(!buffer.IsEmpty() && Size(test,px)>w && drawn<maxlines-1){
                Text(buffer,x,y,px,ink,w,0.,strong);
                buffer=words[j];
                y+=px+gap;
                drawn++;
            }else buffer=MoveTemp(test);
        }
        if(!buffer.IsEmpty())Text(buffer,x,y,px,ink,w,0.,strong);
        return y-start+px+gap;
    }
    void Box(double x,double y,double w,double h,Color fill,double r=7.)const
    {
        // Three unstacked bands. Never darken a translucent HUD twice.
        r=FMath::Clamp(r,0.,FMath::Min(w,h)*.5);
        if(r<2.){Rect(x,y,w,h,fill);return;}
        Rect(x,y+r,w,h-2*r,fill);
        const int bands=r>9.?7:4;
        for(int i=0;i<bands;i++){
            const double a=FMath::RoundToDouble(i*r*S/bands)/S;
            const double z=FMath::RoundToDouble((i+1)*r*S/bands)/S;
            if(z<=a)continue;
            const double cut=r-FMath::Sqrt(FMath::Max(0.,r*r-FMath::Square(r-(a+z)*.5)));
            Rect(x+cut,y+a,w-2*cut,z-a,fill);
            Rect(x+cut,y+h-z,w-2*cut,z-a,fill);
        }
    }
    void Cap(const FString& k,double x,double y,double w=28.,bool lit=false)const
    {
        Box(x,y,w,24.,lit?Acid:Edge,4.);
        Center(k,x+w*.5,y+3.,14.,lit?Type:White,w-6.);
    }
    void Check(double x,double y,Color ink,double s=1.)const
    {
        Line(x-7*s,y,x-2*s,y+5*s,ink,2.4*s);
        Line(x-2*s,y+5*s,x+8*s,y-6*s,ink,2.4*s);
    }
    void Chevron(double x,double y,Color ink)const
    {
        Line(x-3,y-5,x+2,y,ink,1.8);Line(x+2,y,x-3,y+5,ink,1.8);
    }
    void Key(const FString& k,double x,double y,double width=31.,double height=27.,bool gold=false)const
    {
        // One keycap for all interaction prompts. Proximity and hover only
        // affect the surrounding label, never the colour of the E key.
        Rect(x,y,width,height,(gold||k==TEXT("E"))?Gold:Mint);
        Center(k,x+width*.5,y+(height-17.)*.46,15.,Color(.004f,.035f,.044f),width-6.);
    }
    void Interaction(const FString& label,double mid,double centerY,double available,Color ink,double px=16.)const
    {
        const double textW=FMath::Min(Size(label,px),available-39.);
        const double left=mid-(textW+39.)*.5;
        Key(TEXT("E"),left,centerY-13.,29.,26.);
        Text(label,left+39.,centerY-px*.635,px,ink,textW);
    }
    void Chip(const FString& k,double x,double y,double width,Color bg,Color fg)const
    {
        Rect(x,y,width,25,bg);Center(k,x+width*.5,y+4.,14.,fg,width-10.);
    }
    void Spot(const V2& p,Color ink,double r) const
    {
        Rect(p.X-r-2,p.Y-r-2,r*2+4,r*2+4,Black,45.);
        Rect(p.X-r,p.Y-r,r*2,r*2,ink,45.);
    }
    void Arrow(const V2& at,double yaw,double r,Color col) const
    {
        const V2 d=XY(Facing(yaw)),side(-d.Y,d.X);
        const V2 head=at+d*r;
        for(int j=0;j<2;j++){
            const Color color=j?col:Ink;
            for(double i:{-1.,1.}){
                const V2 b=at-d*r*.77+side*i*r*.68;
                Line(head.X,head.Y,b.X,b.Y,color,j?3.8:7.);
                Line(b.X,b.Y,at.X-d.X*r*.38,at.Y-d.Y*r*.38,color,j?2.5:5.);
            }
        }
    }
    void Shade()const {Rect(0,0,W,H,Color(.0013f,.004f,.007f,.466f));}
    void Frame(double x,double y,double w,double h,const FString& top,const FString& title,const FString& right=FString())const
    {
        Rect(x+5,y+7,w,h,Color(0,0,0,.23f));
        Rect(x,y,w,h,Ink);
        Rect(x,y,w,89,Navy);
        Rect(x,y,5.,89,Mint);
        Text(top,x+26,y+14,14.,Mint,w*.65-12.);
        End(right,x+w-25,y+14,14.,Gold,w*.35-26.);
        Text(title,x+25,y+40,27.,White,w-50.);
    }
    void Row(int n,const FString& label,const FString& sub,double x,double y,double w,double h=58.,bool done=false,bool special=false)const
    {
        Rect(x,y,w,h,done?Color(.021f,.09f,.083f,.97f):special?Band:Navy);
        const double keyY=y+(h-26.)*.5;
        if(n>0)Key(Ito(n),x+12,keyY,28,26,special);
        else Chip(done?TEXT("완료"):TEXT("확인"),x+8,keyY,44,done?Teal:Stem,White);
        Text(label,x+62,y+(sub.IsEmpty()?(h-20.)*.48:8.),17.,done?Mint:White,w-76.);
        if(!sub.IsEmpty())Text(sub,x+62,y+h-24,13.5,special?Gold:Fog,w-76.);
    }
    void Progress(double x,double y,double width,double amount,Color color)const
    {
        Rect(x,y,width,4.,Stem);
        if(amount>0)Rect(x,y,width*FMath::Clamp(amount,0.,1.),4.,color);
    }
    // A soft local falloff keeps white lettering readable over bright steel.
    void Vignette(V2 center,V2 extent,double opacity,bool corner=false)const
    {
        const int sectors=corner?10:24;
        V2 a=center+V2(extent.X,0.);
        const Color inner(.002f,.004f,.006f,float(opacity)),edge(.002f,.004f,.006f,0.f);
        // K2_DrawTriangle uses an opaque pass for a null texture. Facet
        // explicitly requests translucent blending for per-vertex opacity.
        for(int i=1;i<=sectors;++i){
            const double t=(corner?UE_DOUBLE_HALF_PI:2.*UE_DOUBLE_PI)*i/sectors;
            const V2 z=center+V2(extent.X*FMath::Cos(t),extent.Y*FMath::Sin(t));
            Facet(center,a,z,inner,edge,edge);
            a=z;
        }
    }
    void Disc(V2 center,double r,Color ink)const
    {
        C->K2_DrawPolygon(nullptr,center*S,V2(r,r)*S,r>36.?72:24,ink);
    }
    void SideKey(V2 dot,const FString& who,const FString& action,bool enabled=true)const
    {
        if(action.IsEmpty())return;
        const double row=FMath::Min(334.,FMath::Max(Size(who,20.),Size(action,32.)+(enabled?54.:0.)));
        const double edge=W-25.;
        dot.X=FMath::Clamp(dot.X,24.,edge);
        dot.Y=FMath::Clamp(dot.Y,114.,H-149.);
        const bool flip=dot.X+80.+row>edge;
        const double sign=flip?-1.:1.;
        const double left=flip?dot.X-80.-row:dot.X+80.;
        const double y=FMath::Clamp(dot.Y,dot.X>W-625.?187.:140.,H-202.);
        Vignette({left+row*.55,y-8.},{row*.55+141.,119.},.71);
        Disc(dot,8.,Ink);Disc(dot,5.4,Color::White);
        const V2 a(dot.X+sign*10.,dot.Y),k(dot.X+sign*40.,y),end(dot.X+sign*68.,y);
        for(int pass=0;pass<2;++pass){
            const Color line=pass?Color::White:Color(0,0,0,.39f);
            const double width=pass?2.1:3.8;
            Line(a.X,a.Y,k.X,k.Y,line,width);Line(k.X,k.Y,end.X,end.Y,line,width);
        }
        ShadowText(who,left,y-48.,20.,White,row);
        if(enabled){
            Keycap(TEXT("E"),left,y-17.,40.,40.,Ink,Color::White);
        }
        const double x=left+(enabled?54.:0.),limit=row-(enabled?54.:0.);
        Text(action,x+1.5,y-14.,32.,Color(0,0,0,.82f),limit);
        Text(action,x,y-16.,32.,White,limit,0.,true);
    }
    // C03-1. Scale plan geometry and the live route in the same world space.
    V2 Large(const Site& area,const V& offset,V p,double yaw,const V* goal,const FString& tag,const WalkGuide& route,bool visiting) const
    {
        const Color frame=Color::FromSRGBColor(FColor(11,26,32));
        const Color border=Color::FromSRGBColor(FColor(72,106,117));
        const Color teal=Color::FromSRGBColor(FColor(30,87,75));
        const Color blue=Color::FromSRGBColor(FColor(33,76,111));
        const Color dark=Color::FromSRGBColor(FColor(23,47,56));
        const Color yellow=Color::FromSRGBColor(FColor(255,210,87));
        const Color path=Color::FromSRGBColor(FColor(127,240,207));
        Rect(0.,0.,W,H,Color(.002f,.006f,.008f,.81f));
        const JA& ext=List(area.Graph,TEXT("extent"));
        if(ext.Num()<4)return V2(-200.,-100.);
        const double sx=FMath::Max(1.,N(ext,2)-N(ext,0)),sy=FMath::Max(1.,N(ext,3)-N(ext,1));
        const double scale=FMath::Min((W-120.)/sy,(H-198.)/sx);
        const double w=sy*scale+36.,h=sx*scale+32.,x=(W-w)*.5,y=(H-h)*.5-7.;
        const V2 mid(x+w*.5,y+h*.5);
        auto project=[&](V2 q){const V2 d=q-area.Middle;return V2(-d.Y,d.X)*scale+mid;};
        const FString title=TEXT("공장 단지  ·  해진조선 통합 배치도");
        Text(visiting?TEXT("자유 탐방 · ")+title:title,x,y-46.,21.,White,goal?w*.43:w,0.,true);
        Box(x-6.,y-3.,w+12.,h+12.,Color(0,0,0,.33f),13.);
        Box(x,y,w,h,border,9.);
        Box(x+2.,y+2.,w-4.,h-4.,frame,8.);
        Rect(x+12.,y+12.,w-24.,h-24.,Color(.006f,.017f,.023f));
        // The same painted paths and thresholds used by the walking campus.
        // Clip the ends of the dock lanes to the extent of the plan.
        const Color lane=Color::FromSRGBColor(FColor(50,89,96));
        const Color door=Color::FromSRGBColor(FColor(161,206,219));
        auto pathPoint=[&](const JA& q){
            return project(V2(FMath::Clamp(N(q,0),N(ext,0),N(ext,2)),FMath::Clamp(N(q,1),N(ext,1),N(ext,3))));
        };
        for(const auto& item:List(area.Graph,TEXT("paths"))){
            const auto& r=item->AsArray();
            if(r.Num()<3)continue;
            const V2 a=pathPoint(r[0]->AsArray()),b=pathPoint(r[1]->AsArray());
            Line(a.X,a.Y,b.X,b.Y,lane,FMath::Max(2.4,N(r,2)*scale));
        }
        const auto& plan=List(area.Graph,TEXT("plan"));
        for(const auto& item:plan){
            const auto& r=item->AsArray();
            if(r.Num()<8)continue;
            const FString type=r[0]->AsString();
            if(type!=TEXT("hall")&&type!=TEXT("water")&&type!=TEXT("dock")&&type!=TEXT("ship"))continue;
            const FString color=r[7]->AsString();
            const Color fill=color==TEXT("cobalt")||color==TEXT("navy")?blue:
                color==TEXT("kelp")||color==TEXT("teal")||color==TEXT("pad")?teal:
                color==TEXT("maroon")?Color::FromSRGBColor(FColor(108,48,60)):
                type==TEXT("water")||type==TEXT("dock")?Color(.004f,.039f,.065f):dark;
            const V2 at=project(V2(N(r,1),N(r,2)));
            const double a=N(r,4)*scale,b=N(r,3)*scale;
            if(a<5.||b<5.)continue;
            Box(at.X-a*.5,at.Y-b*.5,a,b,border,4.);
            Box(at.X-a*.5+1.7,at.Y-b*.5+1.7,a-3.4,b-3.4,fill,3.);
        }
        for(const auto& item:List(area.Graph,TEXT("doors"))){
            const V2 q=project(XY(Pos(item->AsObject(),TEXT("at"))));
            Box(q.X-4.,q.Y-4.,8.,8.,frame,2.);
            Box(q.X-3.,q.Y-3.,6.,6.,door,1.);
        }
        for(const auto& item:plan){
            const auto& r=item->AsArray();
            if(r.Num()<9||r[0]->AsString()!=TEXT("pin"))continue;
            const FString label=r[6]->AsString();
            if(label.IsEmpty())continue;
            const V2 at=project(V2(N(r,1),N(r,2)));
            const double px=label.Len()>2?14.:16.;
            const bool plaque=(!N(r,8)||label==TEXT("F3")||label.Len()>3);
            const double width=Size(label,px)+13.;
            if(plaque){
                Box(at.X-width*.5,at.Y-13.,width,26.,dark,4.);
            }
            Text(label,at.X,at.Y-px*.65,px,White,112.,.5,true);
        }
        auto marker=[&](V v){
            V2 pt=project(XY(v+offset));
            pt.X=FMath::Clamp(pt.X,x+12.,x+w-12.);
            pt.Y=FMath::Clamp(pt.Y,y+12.,y+h-12.);
            return pt;
        };
        const V2 player=marker(p);
        if(goal){
            const V2 end=marker(*goal);
            for(int pass=0;pass<2;pass++){
                V2 last=player;
                for(const V& q:route.Line){
                    const V2 step=marker(q);
                    Line(last.X,last.Y,step.X,step.Y,pass?path:frame,pass?5.:8.);
                    last=step;
                }
                Line(last.X,last.Y,end.X,end.Y,pass?path:frame,pass?5.:8.);
            }
            const double length=route.Line.IsEmpty()?V::Dist2D(p,*goal):route.Length;
            const FString caption=tag+TEXT("  ")+Distance(length);
            // A fixed header keeps the entire path and door thresholds visible,
            // including the short connection between the factory and pier.
            const double cw=FMath::Min(w*.55,Size(caption,21.)+57.);
            const double ax=x+w-cw,ay=y-56.;
            Box(ax,ay,cw,43.,yellow,8.);
            Spot({ax+21.,ay+21.5},frame,6.);
            Text(caption,ax+39.,ay+8.,21.,frame,cw-53.,0.,true);
            Spot(end,yellow,10.);
        }
        Arrow(player,yaw+90.,14.,White);
        const double line=y+h+44.;
        if(goal){
            Spot({x+8.,line},yellow,5.);
            Text(TEXT("목표"),x+25.,line-11.,17.,White);
            Line(x+79.,line,x+104.,line,path,4.);
            Text(TEXT("이동 경로"),x+113.,line-11.,17.,White);
        }
        const double me=x+(goal?214.:9.);
        Arrow({me,line},-90.,8.,White);
        Text(TEXT("내 위치"),me+17.,line-11.,17.,White);
        if(me+322.<x+w-131.){
            Line(me+100.,line,me+125.,line,lane,5.);
            Text(TEXT("보행로"),me+134.,line-11.,17.,White);
            Box(me+214.,line-4.,8.,8.,door,1.);
            Text(TEXT("출입문"),me+232.,line-11.,17.,White);
        }
        Keycap(TEXT("M"),x+w-131.,line-16.,33.,32.,frame,Color::White);
        Text(TEXT("지도 닫기"),x+w-87.,line-12.,18.,White,87.,0.,true);
        return V2(x+w-131.,line);
    }
};
}
