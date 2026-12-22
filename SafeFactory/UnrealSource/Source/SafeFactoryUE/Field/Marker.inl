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
        FBox2D ArrowBounds=FBox2D(ForceInit);
        FBox2D CardBounds=FBox2D(ForceInit);
        bool Project(const V& point,V2& p)const
        {
            if(!Player->ProjectWorldLocationToScreen(Origin+point,p))return false;
            p/=B.S;
            return !p.ContainsNaN();
        }
        void Face(V2 a,V2 b,V2 c,Color ca,Color cb,Color cc)
        {
            FCanvasUVTri& tri=Items.AddDefaulted_GetRef();
            tri.V0_Pos=a*B.S;tri.V1_Pos=b*B.S;tri.V2_Pos=c*B.S;
            tri.V0_UV=tri.V1_UV=tri.V2_UV=V2(.5,.5);
            tri.V0_Color=ca;tri.V1_Color=cb;tri.V2_Color=cc;
        }
        void Face(V2 a,V2 b,V2 c,Color color){Face(a,b,c,color,color,color);}
        void Flush()
        {
            if(!Items.IsEmpty())B.C->K2_DrawTriangle(nullptr,MoveTemp(Items));
        }
        void RoundBox(V2 p,double w,double h,double radius,Color ink)const
        {
            B.Box(p.X-w*.5,p.Y-h*.5,w,h,ink,radius);
        }
        void CardAt(V2 p,double w,double h,Color color,bool tag)
        {
            const double border=tag?3.:2.,r=tag?12.:8.;
            RoundBox(p+V2(0.,3.),w+3.,h+3.,r+1.,Color(0,0,0,.28f));
            RoundBox(p,w,h,r,color);
            RoundBox(p,w-2.*border,h-2.*border,r-border,Color(.0056f,.0091f,.0203f,.959f));
        }
        void Circle(V2 p,double radius,Color ink)
        {
            if(radius<.5)return;
            RoundBox(p,2.*radius,2.*radius,radius,ink);
        }
        void Ring(V2 p,double radius,double width,Color ink)
        {
            // Only the rim has geometry. Leave the scene pixels inside it untouched.
            B.Box(p.X-radius,p.Y-radius,2.*radius,2.*radius,ink,radius,width);
        }
        // F: orthographic projection of a square pyramid and a bevelled
        // square shaft. Rotate both about the fixed tip, once per 5.12 s.
        void RotatingArrow(V2 tip,double t,double scale,double lift,double rise,bool chief)
        {
            const double yaw=t*(2.*UE_DOUBLE_PI/5.12);
            const double cs=FMath::Cos(yaw),sn=FMath::Sin(yaw);
            const V2 normal[]={{sn,cs},{cs,-sn},{-sn,-cs},{-cs,sn}};
            V2 corner[4];
            for(int i=0;i<4;++i){
                const V2 v=normal[i]+normal[(i+3)%4];
                corner[i]=V2(v.X,v.Y*lift)*scale;
            }
            auto point=[&](int i,double r,double z){
                return tip+corner[i]*r-V2(0.,z*rise*scale);
            };
            // The foreman uses gold. Workers and equipment share orange.
            auto shade=[chief](double light){
                const float f=float(FMath::Clamp(light,0.,1.));
                if(chief)return Color(FMath::Min(1.f,.62f+.68f*f),.25f+.59f*f,.003f+.038f*f*f);
                return Color(FMath::Min(1.f,.46f+.95f*f),.018f+.38f*f*f,.001f+.025f*f);
            };
            const Color highlight=chief?Color(1.f,.97f,.57f):Color(1.f,.78f,.38f);
            auto band=[&](double r0,double z0,double r1,double z1,bool bevel=false){
                for(int i=0;i<4;++i){
                    const V2 n=normal[i];
                    if(n.Y*rise*(z1-z0)+lift*(r0-r1)<=0.)continue;
                    const int j=(i+1)%4;
                    const V2 a=point(i,r0,z0),b=point(j,r0,z0);
                    const V2 c=point(j,r1,z1),d=point(i,r1,z1);
                    const double light=.47-.47*n.X+.12*n.Y+
                        .17*FMath::Pow(FMath::Max(0.,.952*n.Y-.306*n.X),18.);
                    const Color lo=shade(light+(bevel?.17:-.12));
                    const Color hi=bevel?highlight:shade(light+.13);
                    if(r0>0.)Face(a,b,c,lo,lo,hi);
                    Face(a,c,d,lo,hi,hi);
                }
            };
            auto lid=[&](double r,double z,Color ink){
                const V2 a=point(0,r,z),b=point(1,r,z),c=point(2,r,z),d=point(3,r,z);
                Face(a,b,c,ink);Face(a,c,d,ink);
            };
            band(0.,0.,32.,58.);
            band(32.,58.,32.,60.);
            band(32.,60.,30.5,62.,true);
            lid(30.5,62.,chief?Color(1.f,.80f,.12f):Color(1.f,.415f,.064f));
            lid(15.,62.,chief?Color(.72f,.34f,.004f):Color(.68f,.079f,.002f));
            band(13.,62.,13.,109.);
            band(13.,109.,11.4,111.,true);
            lid(11.4,111.,chief?Color(1.f,.94f,.40f):Color(1.f,.65f,.227f));
        }
        // The point is a projection of the physical target. Fit the handle
        // and the title in the available space without ever clamping the point.
        void Down(const V& apex,double t,Color color,const FString& label,
                  bool chief,bool worker,bool nearTarget,double headerHeight)
        {
            V2 tip;
            if(!Project(apex,tip)||tip.X<3.||tip.X>B.W-3.||tip.Y<4.||tip.Y>B.H-5.)return;
            const bool action=!worker&&!chief;
            const bool behind=!action&&tip.X<442.;
            const double freeTop=behind&&tip.Y>175.?170.:headerHeight+4.;
            const double available=tip.Y-freeTop;
            if(available<5.||(behind&&tip.Y<168.))return;
            V2 cap;
            const double span=Project(apex+V(0,0,52.),cap)?V2::Distance(tip,cap):44.;
            const double wanted=nearTarget?32.:FMath::Clamp(span,37.,76.);
            // Keep a little of the top face visible at eye level. Reserve
            // the full diagonal so the label never bobs during rotation.
            const V eye=Player->PlayerCameraManager->GetCameraLocation()-Origin-apex;
            const double lift=FMath::Clamp(eye.GetSafeNormal().Z,.228,1.);
            const double rise=FMath::Sqrt(1.-lift*lift);
            const double extent=FMath::Max(111.*rise+13.*UE_DOUBLE_SQRT_2*lift,62.*rise+32.*UE_DOUBLE_SQRT_2*lift);
            const double scale=FMath::Min(FMath::Max(wanted,62.*lift)*1.25/111.,available/extent);
            const double size=extent*scale,h=60.*rise*scale,r=32.*UE_DOUBLE_SQRT_2*scale;
            ArrowBounds=FBox2D(tip-V2(r,size),tip+V2(r,FMath::Max(0.,r*lift-58.*rise*scale)));
            RotatingArrow(tip,t,scale,lift,rise,chief);
            Flush();
            if(nearTarget&&!worker&&!chief)return;
            const double font=action?28.:nearTarget?16.:20.;
            const double width=FMath::Clamp(B.Size(label,font)+(action?56.:35.),151.,action?420.:347.);
            const double half=width*.5;
            const double height=action?84.:nearTarget?32.:56.;
            const double above=tip.Y-size-11.-height*.5;
            V2 center(FMath::Clamp(tip.X,half+10.,B.W-half-10.),above);
            auto safe=[&](V2 p){
                return p.X>half+5.&&p.X<B.W-half-5.&&p.Y>height*.5+headerHeight+4.&&p.Y<B.H-height*.5-17.&&
                    (action||p.X-half>441.||p.Y-height*.5>169.)&&(p.X+half<B.W-260.||p.Y+height*.5<B.H-249.);
            };
            if(!safe(center)){
                // Near the upper edge the card moves sideways. Only the
                // label is optional. Never draw a false tip on someone's face.
                const double y=FMath::Clamp(tip.Y-size*.52,height*.5+headerHeight+7.,B.H-height*.5-24.);
                const double side=tip.X<B.W*.5?1.:-1.;
                const double dx=side*(r+half+19.);
                center=V2(tip.X+dx,y);
                if(!safe(center))center.X=tip.X-dx;
                if(!safe(center))return;
                const double edge=center.X+(center.X<tip.X?half:-half);
                B.Line(edge,y,tip.X+(center.X<tip.X?-r:r),tip.Y-h,color,1.62);
            }
            Tag=center;
            CardBounds=FBox2D(center-V2(half+3.,height*.5+3.),center+V2(half+3.,height*.5+6.));
            CardAt(center,width,height,color,true);
            if(action){
                B.Text(TEXT("조치 위치"),center.X,center.Y-32.,17.,Color(1.f,.49f,.195f),width-20.,.5,true);
                B.Text(label,center.X,center.Y-8.,font,B.White,width-32.,.5,true);
                return;
            }
            if(!nearTarget){
                B.Center(chief?TEXT("최종 확인 요청"):TEXT("다가가서 대화하세요"),
                         center.X,center.Y-20.,12.5,chief?Color(1.f,.777f,.206f):Color(1.f,.49f,.195f),width-20.);
            }
            B.Center(label,center.X,center.Y+(nearTarget?-10.:-4.),font,B.White,width-25.);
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
        const bool nearby=Close||(worker||chief?V::Dist2D(eye,top):V::Dist(eye,top))<184.;
        const FString label=worker?Str(Interview(NearestWorker),TEXT("host"))+TEXT(" 작업자"):
            chief?TEXT("작업반장"):item?Str(item,TEXT("label")):Str(target,TEXT("label"));
        // Pickup names are drawn with the other object markers below.
        if(!Performing&&!take)drawer.Down(apex,Now,chief?yellow:orange,label,chief,worker,nearby,Sizes.ObjectiveHeight());
        if(drawer.ArrowBounds.bIsValid)PlayerMask.Region+=drawer.ArrowBounds.ExpandBy(2.);
        if(drawer.CardBounds.bIsValid)PlayerMask.Region+=drawer.CardBounds;
        if(TraceHands&&Arg(TEXT("FieldPointerTrace"))&&Frame%4==0)
            UE_LOG(LogTemp,Display,TEXT("SF_POINTER_TOP S%02d mode=%d token=%d top=%s pin=%s tag=%s"),
                Test.Active(),chief?2:worker?1:0,Aim,*top.ToString(),*apex.ToString(),*MarkerTag.ToString());
        if(!Stopped()||chief||Performing)return;
        DrawObjectMarks(b,drawer.ArrowBounds);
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
