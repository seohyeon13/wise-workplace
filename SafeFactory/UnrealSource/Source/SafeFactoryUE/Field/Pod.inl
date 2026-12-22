    // Port of the companion from the original SafeFactory. Angles belong to the
    // pod's own freely steering swim, independent of the third-person camera.
    struct PodFlight
    {
        double Bearing=.8,ElevationPhase=.4,Heading=.65,Steer=0.,Desired=0.,Turn=0.;
        double Radius=131.,Roll=0.,Scale=0.,Clearance=999.;
        bool Valid=false;
        FRandomStream Random{197804};
        V LastPlace=V::ZeroVector,Offset=V::ZeroVector;
        void Advance(double dt)
        {
            Turn-=dt;
            if(Turn<=0.){
                Desired=(Random.FRand()*2.-1.)*1.5;
                Turn=1.3*(.65+.7*Random.FRand());
            }
            Steer+=(Desired-Steer)*(1.-FMath::Exp(-4.*dt));
            Heading+=Steer*dt;
            ElevationPhase+=FMath::Sin(Heading)*.78*dt/.34;
            const double slope=.34*FMath::Sin(ElevationPhase);
            Bearing+=FMath::Cos(Heading)*.84*dt/FMath::Cos(slope);
            Roll+=(-9.*Steer+3.*FMath::Sin(ElevationPhase)-Roll)*(1.-FMath::Exp(-4.*dt));
        }
    } Swim;
    static V2 PodScreenOffset(){return V2(-356.,-60.);}
    void MovePod()
    {
        const int index=Num(Area.Graph,TEXT("pod"),-1);
        if(!Area.Model.IsValidIndex(index))return;
        auto& body=Area.Model[index];
        body.Controlled=true;
        bool play=(State==Page::Game||State==Page::Pod)&&!Performing&&!Speaking&&
                  (!Quiet||State==Page::Pod)&&PC->GetViewTarget()==P&&!P->IsHidden();
        if(!play){
            if(body.Mesh&&body.Mesh->IsVisible())body.Mesh->SetVisibility(false);
            Swim.Valid=false;
            Swim.Scale=0.;
            return;
        }
        if(!body.Mesh&&!Area.Build(body))return;
        if(State==Page::Pod&&PC->PlayerCameraManager){
            // Project the real helper onto the origin of the light beam.
            // Once dismissed, the companion resumes its ordinary flight.
            int32 screenW=0,screenH=0;
            PC->GetViewportSize(screenW,screenH);
            const double unit=FMath::Min(screenW/1280.,screenH/720.);
            V point,ray;
            const V2 anchor=V2(screenW*.5,screenH*.5)+PodScreenOffset()*unit;
            if(unit>.05&&PC->DeprojectScreenPositionToWorld(float(anchor.X),float(anchor.Y),point,ray)){
                const V eyePos=PC->PlayerCameraManager->GetCameraLocation();
                const V where=eyePos+ray*47.;
                const double fov=PC->PlayerCameraManager->GetFOVAngle();
                const double r=2.*47.*FMath::Tan(FMath::DegreesToRadians(fov*.5))*unit/screenW;
                Rot face=(eyePos-where).Rotation();
                face.Yaw+=27.;face.Pitch+=6.;face.Roll=3.*FMath::Sin(Now*1.6);
                body.Mesh->SetWorldTransform(FTransform(face,where,V(r*6.05*Sizes.PodBot)));
                if(!body.Mesh->IsVisible())body.Mesh->SetVisibility(true);
                Swim.Valid=false;Swim.Scale=0.;
                return;
            }
        }
        const bool eye=Flag(P,TEXT("FirstPerson"));
        double half=90.;
        if(auto* player=Cast<ACharacter>(P))half=player->GetCapsuleComponent()->GetScaledCapsuleHalfHeight();
        const V centre=P->GetActorLocation()+V(0.,0.,FMath::Min(132.,2.*half-30.)-half);
        const double dt=FMath::Clamp(Delta,0.,.08);
        Swim.Advance(dt);
        const double rise=.297*FMath::Sin(Swim.ElevationPhase);
        const double angle=Swim.Bearing;
        const double speed=FMath::Min(1.,P->GetVelocity().Size2D()/600.);
        const V forward=Rot(0.,Compass,0.).Vector();
        const V side=Rot(0.,Compass+90.,0.).Vector();
        const double size=eye?1.27:1.;
        // A swept sphere encloses the shell, antenna tips and display. Use
        // the same blocking geometry as the player, even on camera-pass rails.
        const FCollisionShape shape=FCollisionShape::MakeSphere(float(15.4*size));
        FCollisionQueryParams query(SCENE_QUERY_STAT(SFPod),false,P);
        auto room=[&](const V& origin,const V& travel){
            FHitResult hit;
            if(World->SweepSingleByChannel(hit,origin,origin+travel,FQuat::Identity,ECC_Pawn,shape,query))
                return FMath::Max(0.,hit.Distance-1.6);
            return travel.Size();
        };
        const double desired=131.+7.5*FMath::Sin(.79*Swim.ElevationPhase+angle)+speed*8.;
        const bool start=!Swim.Valid||V::Dist(centre,Swim.LastPlace)>260.;
        const V cam=PC->PlayerCameraManager?PC->PlayerCameraManager->GetCameraLocation():centre;
        // Project a short sightline to the helmet, shoulders and working hands
        // of the current speaker. A point behind a person cannot cover them.
        struct FocusPoint {V Ray;double Inv;double Radius;};
        TArray<FocusPoint,TInlineAllocator<10>> sights;
        auto protect=[&](const V& target,double radius){
            const V ray=target-cam;
            const double length=ray.SizeSquared();
            if(length>FMath::Square(52.)&&V::DotProduct(ray,forward)>-42.)
                sights.Add({ray,1./length,radius});
        };
        if(!eye){
            protect(centre+V(0.,0.,34.),18.5);
            protect(centre,27.);
            protect(centre-V(0.,0.,37.),20.);
        }
        if(Test.Active()&&Job()){
            const bool chief=Test.Done();
            if(chief||!Stopped()){
                auto portrait=[&](const V& neck){
                    protect(neck+V(0.,0.,10.),20.);
                    protect(neck-V(0.,0.,25.),33.);
                    protect(neck-V(0.,0.,50.),28.);
                };
                portrait(Area.Origin+HatTop(Job(),chief)-V(0.,0.,25.));
                const int other=NearestWorker==0?1:0;
                if(!chief&&Before.Action.On&&Before.Role(other))portrait(Area.Origin+Before.At(other,true));
            }else if(const JO item=Object(Aim)){
                protect(Area.Origin+HardwareTop(item),24.);
                protect(Area.Origin+Pos(item),23.);
            }
        }
        auto sightMargin=[&](const V& offset){
            const V v=centre+offset-cam;
            double margin=999.;
            for(const auto& item:sights){
                const double depth=V::DotProduct(v,item.Ray)*item.Inv;
                if(depth<=0.||depth>1.12)continue;
                const double gap=(v-item.Ray*depth).Size()-item.Radius*depth;
                margin=FMath::Min(margin,gap-15.4*size);
            }
            return margin;
        };
        V selected=V::ZeroVector;
        double best=-1.e6;
        auto consider=[&](double heading,double z){
            V ray(FMath::Cos(heading)*FMath::Cos(z),FMath::Sin(heading)*FMath::Cos(z),FMath::Sin(z));
            // Keep the first-person crosshair and the back of the player's
            // helmet clear. The camera can rotate independently of the pawn.
            if(eye && V::DotProduct(ray,forward)>.69 && FMath::Abs(V::DotProduct(ray,side))<.48)return;
            const double span=room(centre,ray*desired);
            if(span<62.)return;
            const V test=ray*span;
            if(test.SizeSquared2D()<FMath::Square(56.))return;
            const double margin=sightMargin(test);
            const double cover=136.*(1.-Ease((margin+9.)/36.));
            const double score=span+(30.*FMath::Cos(heading-angle))-cover-
                (start?0.:.126*V::Dist(test,Swim.Offset))-FMath::Abs(z-rise)*20.;
            if(score>best){best=score;selected=test;}
        };
        consider(angle,rise);
        if(best<desired+17.){
            // Try both shoulders and a short lift before backing away from
            // a wall. Do not orbit faster to compensate for a blocked path.
            for(double delta:{.61,-.61,1.21,-1.21,1.96,-1.96,2.7,-2.7})
                consider(angle+delta,FMath::Lerp(rise,.27,.37));
            // Allow a gentle vertical arc when both lateral paths would
            // cut across a hard hat or an item under the pointer.
            if(!eye)for(double delta:{0.,-.35,.35}){
                consider(angle+delta,.69);
                consider(angle+delta,-.57);
            }
        }
        bool ok=best>0.;
        V offset=selected;
        if(!start&&ok){
            const double a=1.-FMath::Exp(-dt*(speed*2.+6.8));
            V from=Swim.Offset;
            // Smooth by angular distance. Linear interpolation cuts through
            // the player on an abrupt 180 degree change of free space.
            Rot old=from.Rotation(),turn=(selected.Rotation()-old).GetNormalized();
            const double maxSwing=dt*216.;
            Rot rot=old+Rot(turn.Pitch*a,FMath::Clamp(turn.Yaw*a,-maxSwing,maxSwing),0.);
            V unit=rot.Vector();
            double span=FMath::Lerp(from.Size(),selected.Size(),a);
            span=FMath::Min(span,room(centre,unit*span));
            if(span>=58.&&unit.Size2D()*span>54.)offset=unit*span;
            else if(Swim.Scale>.015){
                // Ease out only while the previous pocket of space is free.
                if(room(centre,from)>=from.Size()-1.)
                    offset=from;
                else offset=selected;
            }
        }
        const V pos=centre+offset;
        const V toPod=pos-cam;
        const V view=PC->GetControlRotation().Vector();
        const double forwardDot=V::DotProduct(toPod.GetSafeNormal(),view);
        const double cross=(forwardDot>.0)?V::CrossProduct(toPod,view).Size():1000.;
        // Fade only when the lens nearly hits the companion or the centre
        // of an interaction would be hidden. Never cover hand work.
        const double near=Ease((toPod.Size()-45.)/38.);
        const double focus=eye?Ease((cross-13.)/28.):1.;
        Swim.Clearance=sightMargin(offset);
        // Most passes use a full-sized shell on the clear shoulder. Only
        // ease away for a sudden camera turn or a confined passage.
        const double clear=Ease((Swim.Clearance+10.)/21.);
        const double want=ok?size*FMath::Min3(near,focus,clear):0.;
        Swim.Scale=FMath::FInterpConstantTo(Swim.Scale,want,dt,want<Swim.Scale?8.:4.7);
        Swim.LastPlace=centre;Swim.Valid=ok||Swim.Scale>.01;
        Swim.Offset=offset;
        Rot face=(-offset+V(0.,0.,6.)).Rotation();
        face.Roll=Swim.Roll;
        const bool visible=ok&&Swim.Scale>.01;
        if(visible)body.Mesh->SetWorldTransform(FTransform(face,pos,V(Swim.Scale)));
        if(body.Mesh->IsVisible()!=visible)body.Mesh->SetVisibility(visible);
    }
    #include "PodHelp.inl"
    #include "PodChat.inl"
