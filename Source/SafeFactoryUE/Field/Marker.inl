    // The down marker lives in the same frame as the equipment, even at the
    // offshore worksite. Projecting the geometry in the HUD pass keeps it
    // visible through cladding without adding a collision actor to the aisle.
    V2 MarkerTag=V2(-999.,-999.);
    struct MarkerBrush
    {
        const Paint& B;
        APlayerController* Player;
        V Origin;
        TArray<FCanvasUVTri> Items;
        V2& Tag;
        bool Project(const V& point,V2& p)const
        {
            if(!Player->ProjectWorldLocationToScreen(Origin+point,p))return false;
            p/=B.S;
            return !p.ContainsNaN();
        }
        void Face(V2 a,V2 b,V2 c,Color color)
        {
            FCanvasUVTri& tri=Items.AddDefaulted_GetRef();
            tri.V0_Pos=a*B.S;tri.V1_Pos=b*B.S;tri.V2_Pos=c*B.S;
            tri.V0_UV=tri.V1_UV=tri.V2_UV=V2(.5,.5);
            tri.V0_Color=tri.V1_Color=tri.V2_Color=color;
        }
        void Flush()
        {
            if(!Items.IsEmpty())B.C->K2_DrawTriangle(nullptr,MoveTemp(Items));
        }
        void RoundBox(V2 p,double w,double h,double radius,Color ink)
        {
            V2 prev=p;
            for(int i=0;i<=24;++i){
                const int corner=(i%24)/6;
                const double theta=(corner+(i%6)*.2)*UE_DOUBLE_HALF_PI;
                const V2 c=p+V2((corner==0||corner==3?1.:-1.)*(w*.5-radius),
                                 (corner<2?1.:-1.)*(h*.5-radius));
                const V2 next=c+V2(FMath::Cos(theta),FMath::Sin(theta))*radius;
                if(i>0)Face(p,prev,next,ink);
                prev=next;
            }
        }
        void CardAt(V2 p,double w,double h,Color color,bool tag)
        {
            const double border=tag?3.:2.,r=tag?12.:8.;
            RoundBox(p+V2(0.,3.),w+3.,h+3.,r+1.,Color(0,0,0,.28f));
            RoundBox(p,w,h,r,color);
            RoundBox(p,w-2.*border,h-2.*border,r-border,Color(.0056f,.0091f,.0203f,.959f));
            Flush();
        }
        void Circle(V2 p,double radius,Color ink)
        {
            if(radius<.5)return;
            B.C->K2_DrawPolygon(nullptr,p*B.S,V2(radius,radius)*B.S,22,ink);
        }
        // Flat ellipse drawn as a thin outline; reads as a glow ring on the floor.
        void Ring(V2 p,double rx,double ry,Color ink,double wide)
        {
            V2 prev=p+V2(rx,0.);
            for(int i=1;i<=28;++i){
                const double a=i*UE_DOUBLE_TWO_PI/28.;
                const V2 next=p+V2(FMath::Cos(a)*rx,FMath::Sin(a)*ry);
                B.Line(prev.X,prev.Y,next.X,next.Y,ink,wide);
                prev=next;
            }
        }
        // Rounded navy speech bubble with a gold outline and a short tail
        // that points down at the target (tailX<0 hides the tail).
        void Bubble(V2 p,double w,double h,Color edge,double tailX)
        {
            const Color navy(.0078f,.0145f,.0420f,.955f);
            const double r=h*.5,border=2.5;
            RoundBox(p+V2(0.,4.),w+4.,h+4.,r+2.,Color(0,0,0,.30f));
            RoundBox(p,w,h,r,edge);
            RoundBox(p,w-2.*border,h-2.*border,r-border,navy);
            if(tailX>=0.){
                const double base=p.Y+h*.5,x=FMath::Clamp(tailX,p.X-w*.5+r,p.X+w*.5-r);
                Face(V2(x-10.,base-border-1.),V2(x+10.,base-border-1.),V2(x,base+10.),edge);
                Face(V2(x-6.5,base-border-1.5),V2(x+6.5,base-border-1.5),V2(x,base+6.),navy);
            }
            Flush();
        }
        // The point is a projection of the physical target. Fit the handle
        // and the title in the available space without ever clamping the point.
        void Down(const V& apex,double t,Color color,const FString& label,
                  bool chief,bool worker,bool nearTarget)
        {
            V2 tip;
            if(!Project(apex,tip)||tip.X<3.||tip.X>B.W-3.||tip.Y<4.||tip.Y>B.H-5.)return;
            const bool behind=tip.X<442.;
            const double freeTop=behind&&tip.Y>175.?170.:1.;
            const double available=tip.Y-freeTop;
            if(available<5.||(behind&&tip.Y<168.))return;
            // A stable vertical centre line also works while looking straight
            // down or up, where the projection of a world-space shaft folds.
            V2 cap;
            const double span=Project(apex+V(0,0,52.),cap)?V2::Distance(tip,cap):44.;
            const double wanted=nearTarget?32.:FMath::Clamp(span,37.,76.);
            const double size=FMath::Min(available,wanted);
            const double h=FMath::Min(39.,size*.55);
            const double r=FMath::Min(21.,h*.617);
            // Gold chevron over pulsing floor rings at the projected target.
            const double pulse=.5+.5*FMath::Sin(t*3.);
            for(int k=0;k<3;++k){
                const double rr=r*(.75+.42*k+.22*pulse);
                Ring(tip,rr,rr*.36,Color(color.R,color.G,color.B,.62f-.17f*k),1.7);
            }
            Circle(tip,r*.32,Color(color.R,color.G,color.B,.35f+.2f*float(pulse)));
            const double bob=2.5*FMath::Sin(t*3.);
            auto chevron=[&](double grow,const Color& left,const Color& right){
                const double k=r*.46,lift=h*.28-bob;
                const V2 o=tip-V2(0.,lift);
                const V2 l0=o+V2(-r-grow,-h*.72-grow),m0=o+V2(0.,-grow),m1=o+V2(0.,k+grow),l1=o+V2(-r-grow,-h*.72+k+grow);
                const V2 r0=o+V2(r+grow,-h*.72-grow),r1=o+V2(r+grow,-h*.72+k+grow);
                Face(l0,m0,m1,left);Face(l0,m1,l1,left);
                Face(m0,r0,r1,right);Face(m0,r1,m1,right);
            };
            const Color gleam=FMath::Lerp(color,Color::White,.3f);
            chevron(1.8,Color(.057f,.029f,.006f,.85f),Color(.057f,.029f,.006f,.85f));
            chevron(0.,gleam,color);
            Flush();
            if(nearTarget&&!worker&&!chief)return;
            const double font=nearTarget?16.:20.;
            const FString sub=chief?TEXT("최종 확인 요청"):worker?TEXT("다가가서 대화하세요"):TEXT("조치 위치");
            const double icon=nearTarget?0.:56.;
            const double width=nearTarget?FMath::Clamp(B.Size(label,font)+40.,151.,347.):
                FMath::Clamp(FMath::Max(B.Size(label,font)*1.05,B.Size(sub,12.5))+icon+42.,200.,400.);
            const double half=width*.5;
            const double height=nearTarget?34.:62.;
            const double above=tip.Y-size-11.-height*.5;
            V2 center(FMath::Clamp(tip.X,half+10.,B.W-half-10.),above);
            auto safe=[&](V2 p){
                return p.X>half+5.&&p.X<B.W-half-5.&&p.Y>height*.5+6.&&p.Y<B.H-height*.5-17.&&
                    (p.X-half>441.||p.Y-height*.5>169.)&&(p.X+half<B.W-260.||p.Y+height*.5<B.H-249.);
            };
            if(!safe(center)){
                // Near the upper edge the card moves sideways. Only the
                // label is optional. Never draw a false tip on someone's face.
                const double y=FMath::Clamp(tip.Y-size*.52,height*.5+9.,B.H-height*.5-24.);
                const double side=tip.X<B.W*.5?1.:-1.;
                const double dx=side*(r+half+19.);
                center=V2(tip.X+dx,y);
                if(!safe(center))center.X=tip.X-dx;
                if(!safe(center))return;
                const double edge=center.X+(center.X<tip.X?half:-half);
                B.Line(edge,y,tip.X+(center.X<tip.X?-r:r),tip.Y-h,color,1.62);
            }
            Tag=center;
            const bool over=FMath::Abs(center.X-tip.X)<half&&center.Y<tip.Y;
            Bubble(center,width,height,color,over?tip.X:-1.);
            if(nearTarget){
                B.Text(label,center.X,center.Y-10.,font,B.White,width-30.,.5,true);
                return;
            }
            // Gold circle with a speech icon (or "!" for an action spot).
            const double left=center.X-half;
            const V2 dot(left+height*.5+2.,center.Y);
            Circle(dot,height*.31,color);
            const Color navy(.0078f,.0145f,.0420f,1.f);
            if(worker||chief){
                for(int k=-1;k<=1;++k)Circle(dot+V2(k*6.2,0.),2.3,navy);
            }else B.Text(TEXT("!"),dot.X,dot.Y-11.,20.,navy,0.,.5,true);
            const double x0=left+icon+8.;
            B.Text(sub,x0,center.Y-23.,12.5,Color(1.f,.93f,.80f),width-icon-30.);
            B.Text(label,x0,center.Y-4.,font,B.White,width-icon-30.,0.,true);
        }
    };
    // Helmet crest relative to the neck pivot in the imported neutral pose.
    // Apply the pose delta so looking down at a tablet moves the pointer too.
    static V HelmetOffset(FQuat rotation,double scale)
    {
        const V up=rotation.RotateVector(V::UpVector);
        const V peak=rotation.RotateVector(V(.78,0.,26.05));
        const double z=FMath::Max(peak.Z,14.*up.Z+10.7*FMath::Sqrt(FMath::Max(0.,1.-up.Z*up.Z)));
        return V(peak.X,peak.Y,z)*scale;
    }
    V HatTop(const JO& job,bool chief)const
    {
        if(chief){
            const V foot=Pos(job,TEXT("lead"));
            for(const auto& person:Area.Crowd)if(person.Chief&&person.Story==Test.Active()&&IsValid(person.Rig)){
                const int h=person.Rig->GetBoneIndex(TEXT("head"));
                auto* skin=person.Rig->GetSkeletalMeshAsset();
                if(h==INDEX_NONE||!skin)break;
                const auto& ref=skin->GetRefSkeleton();
                if(!ref.GetRefBonePose().IsValidIndex(h))break;
                FQuat bind=FQuat::Identity;
                for(int k=h;k>=0;k=ref.GetParentIndex(k))bind=ref.GetRefBonePose()[k].GetRotation()*bind;
                const FTransform pose=person.Rig->GetBoneTransform(h);
                const V head=pose.GetLocation()-Area.Origin;
                if(V::DistSquared2D(head,foot)<FMath::Square(73.)&&head.Z>foot.Z+100.&&head.Z<foot.Z+205.)
                    return head+HelmetOffset((pose.GetRotation()*bind.Inverse()).GetNormalized(),person.Size);
                break;
            }
            return foot+V(0.,0.,182.);
        }
        if(Before.Action.On&&Before.Action.Id==Test.Active()&&Before.Role(NearestWorker)){
            const V head=Before.At(NearestWorker,true);
            const int who=Before.Performer(NearestWorker);
            const auto& crew=Before.Action.CastList;
            if(crew.IsValidIndex(who)&&!head.IsNearlyZero()&&head.Z>WorkerSpot.Z+35.){
                const auto& actor=crew[who];
                const int h=actor.Slots.IsValidIndex(actor.Head)?actor.Slots[actor.Head]:-1;
                if(actor.Current.IsValidIndex(h)&&actor.Reference.IsValidIndex(h)){
                    FQuat delta=(actor.Current[h].GetRotation()*actor.Reference[h].GetRotation().Inverse()).GetNormalized();
                    return head+HelmetOffset(delta,FMath::Clamp(actor.Reference[h].GetLocation().Z/153.,.91,1.09));
                }
                return head+V(0.,0.,26.);
            }
        }
        return WorkerSpot+V(0.,0.,182.);
    }
    V HardwareTop(const JO& item)const
    {
        V top=Pos(item);
        const int id=Num(item,TEXT("mesh"),-1);
        if(Pick(item)&&Area.Model.IsValidIndex(id)){
            const auto& obj=Area.Model[id];
            // The packing bounds belong to the pickup location. They are
            // valid before streaming as well as after it, without a pop.
            top=obj.Center+V(0,0,obj.Half.Z);
        }else if(List(item,TEXT("pointer")).Num()==3)top=Pos(item,TEXT("pointer"));
        return top;
    }
    void DrawTargets(const Paint& b)
    {
        MarkerTag=V2(-999.,-999.);Tags.Reset();
        const JO j=Job();
        const JO target=Child(j,TEXT("marker"));
        if(!Test.Active()||!target||!PC->PlayerCameraManager)return;
        MarkerBrush drawer{b,PC,Area.Origin,{},MarkerTag};
        const Color orange=Color::FromSRGBColor(FColor(255,106,0));
        const Color yellow=Color::FromSRGBColor(FColor(245,197,24));
        const V eye=PC->PlayerCameraManager->GetCameraLocation()-Area.Origin;
        const bool chief=Test.Done();
        const int mask=Test.Current.Mask;
        const bool worker=!Stopped();
        const auto item=worker||chief?JO():Object(Aim);
        const bool take=item&&Pick(item);
        const bool settled=(Test.Active()==17&&(mask&HELPER))||(Test.Active()==10&&(mask&1));
        const V top=worker||chief?HatTop(j,chief):item?HardwareTop(item):
                    settled?Pos(target,TEXT("settled")):Pos(target);
        const V apex=top+V(0,0,worker||chief?13.:12.);
        const bool nearby=Close||V::Dist2D(eye,top)<184.;
        const FString label=worker?Str(Interview(NearestWorker),TEXT("host"))+TEXT(" 작업자"):
            chief?TEXT("작업반장"):item?Str(item,TEXT("label")):Str(target,TEXT("label"));
        // Pickups already have a clickable gold label in DrawObjectMarks.
        if(!Performing&&!take)drawer.Down(apex,Now,Color::FromSRGBColor(FColor(255,221,51)),label,chief,worker,nearby);
        if(TraceHands&&Arg(TEXT("FieldPointerTrace"))&&Frame%4==0)
            UE_LOG(LogTemp,Display,TEXT("SF_POINTER_TOP S%02d mode=%d token=%d top=%s pin=%s tag=%s"),
                Test.Active(),chief?2:worker?1:0,Aim,*top.ToString(),*apex.ToString(),*MarkerTag.ToString());
        if(!Stopped()||chief||Performing)return;
        DrawObjectMarks(b);
        auto line=[&](const V& a,const V& d){
            const int count=FMath::Max(1,FMath::RoundToInt(V::Dist(a,d)/51.));
            for(int step=0;step<count;++step){
                V2 u,v;
                if(drawer.Project(FMath::Lerp(a,d,double(step)/count),u)&&drawer.Project(FMath::Lerp(a,d,(step+.56)/count),v)
                    &&u.X>0.&&u.X<b.W&&u.Y>0.&&u.Y<b.H)b.Line(u.X,u.Y,v.X,v.Y,orange,2.8);
            }
        };
        if(Test.Active()==3){
            if(!(mask&1))for(double y:{550.,755.})line(V(-11602.,y,3.),V(-10219.,y,3.));
            if(!(mask&2))line(V(-11638.,491.,4.),V(-10225.,491.,4.));
        }
        if(Test.Active()==17&&!(mask&2)){
            for(int side:{-1,1}){
                const double x=6530.+side*599.,y=92.+side*456.;
                line(V(x,-364.,4.),V(x,548.,4.));
                line(V(5931.,y,4.),V(7129.,y,4.));
            }
        }
    }
