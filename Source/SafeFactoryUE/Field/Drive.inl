    // Travel between the main campus and the shipyard. World simulation remains in the
    // live level during boarding, driving, leaving the car and re-entering it.
    struct FTrip
    {
        enum Step : uint8 { Foot, Approach, Enter, AtWheel, Leave, Arrive, Parked };
        Step Phase=Foot;
        TSet<FKey> Held;
        TArray<V> ApproachPath;
        int Destination=0,Directory=INDEX_NONE,PortFrame=0;
        V Walker=V::ZeroVector;
        double Facing=0.,Travelled=0.,Elapsed=0.,Clock=0.,Speed=0.,Throttle=0.;
        double ViewYaw=0.,Orbit=0.,Tilt=0.,PointerUntil=0.,HitUntil=-1.;
        int Perspective=0;
        double SinceHeight=30.,RoadZ=1.;
        bool Paused=false,Blocked=false,Braking=false,Running=false;
        bool WasHidden=false,HadCollision=true,WasTicking=true;
        FString Advice;
        bool Inside()const{return Phase!=Foot;}
        bool Key(FKey a,FKey b)const{return Held.Contains(a)||Held.Contains(b);}
        void MoveTo(Step p){Phase=p;Elapsed=0.;}
        void Halt(){Held.Reset();Speed=0.;Throttle=0.;Braking=true;}
    } Trip;
    bool AtCar()const
    {
        if(!Coupe.Ready||Area.Yard||State!=Page::Game||!Live||Trip.Inside()||Performing||
            (Test.Pending()&&Test.Phase!=Stage::Transfer))return false;
        const V p=Coupe.Frame().InverseTransformPosition(Here);
        return FMath::Abs(p.Z)<192. && FMath::Abs(p.X)<378. && FMath::Abs(p.Y)<335.;
    }
    void CarAnchor()
    {
        if(!Coupe.Ready||Area.Yard)return;
        const bool parked=(Coupe.At-V(-1208.,4594.,1.)).SizeSquared2D()<9.;
        const V p=Coupe.Frame().TransformPosition(parked?V(192.,-254.,0.):V(-39.,-155.,0.));
        Area.Spots.Add(TEXT("Depart"),Point(p,(Coupe.At-p).Rotation().Yaw,TEXT("G1   해진조선 출장 차량")));
    }
    void DriverView(FSceneView& view)const
    {
        // The directory is right behind the parking space. Only hide it for the
        // chase camera when the sight line to the coupe actually crosses its panel.
        if(!Trip.Inside()||!Area.Model.IsValidIndex(Trip.Directory)||Area.Yard)return;
        const V eye=view.ViewMatrices.GetViewOrigin()-Area.Origin;
        if(eye.Y<4906.||Coupe.At.Y>=4906.||Coupe.At.Y<3890.)return;
        const double t=TransferCar::Unit((4938.-Coupe.At.Y)/(eye.Y-Coupe.At.Y));
        if(FMath::Abs(FMath::Lerp(Coupe.At.X,eye.X,t)+1206.)>306.)return;
        if(const auto* board=Area.Model[Trip.Directory].Mesh)
            view.HiddenPrimitives.Add(board->GetPrimitiveSceneId());
    }
    void DriveMessage(const FString& text,double duration=2.1)
    {
        Trip.Advice=text;Trip.HitUntil=Now+duration;
    }
    // The two districts have separate geometry and texture atlases. Leave a few
    // black frames for the renderer to retire the old allocations before loading
    // the shipyard. Never call CollectGarbage in the middle of viewport drawing.
    void ReleaseCampus()
    {
        const V exit=Coupe.At;
        Coupe.Audio.Close();
        Coupe.Gate(Area,false);
        Coupe=TransferCar();
        Coupe.At=exit;
        Before.Close(Area,PC,P);
        Mixer.Stop();
        FactoryWork.Cells.Empty();
        FactoryWork.Stream.Reset();
        Area.Clear();
        Trip.Directory=INDEX_NONE;
        Trip.PortFrame=Frame+6;
        if(GEngine)GEngine->ForceGarbageCollection(true);
        UE_LOG(LogTemp,Display,TEXT("SF_CAR_RELEASE frame=%d"),Frame);
    }
    bool CrossingToPort(UCanvas* canvas)
    {
        if(!Trip.PortFrame)return false;
        Keys.Reset();
        Paint b(canvas);
        DrivePanel(b);
        if(Frame>=Trip.PortFrame){
            FMemory::Trim(true);
            ParkAtPort();
        }
        return true;
    }
    void ParkAtPort()
    {
        const bool formal=Test.Phase==Stage::Transfer;
        UE_LOG(LogTemp,Display,TEXT("SF_CAR_ARRIVE formal=%d x=%.1f y=%.1f"),int(formal),Coupe.At.X,Coupe.At.Y);
        Trip.PortFrame=0;
        if(formal)Sail();
        else GoFree(true);
        ACharacter* player=Cast<ACharacter>(P);
        if(Error||!Area.Yard||!Coupe.Ready||!player||!Cam.IsValid()||
           !Coupe.Driver.Spawn(Area,player->GetMesh())){
            // Asset failures must still return a controllable character.
            UE_LOG(LogTemp,Error,TEXT("SF_CAR_PORT_SETUP_FAILED"));
            RestoreDriver();
            if(!Error&&Area.Yard)Goto(TEXT("Gate"));
            return;
        }
        // Preserve the pre-trip pawn state, but discard all road controls.
        // Leaving the throttle down across a loading frame cannot move the car.
        Trip.Halt();Trip.MoveTo(FTrip::Parked);
        Trip.ViewYaw=Coupe.Heading;
        Trip.Paused=Trip.Blocked=Trip.Running=false;
        Trip.Orbit=Trip.Tilt=Trip.PointerUntil=0.;
        Trip.Clock=1.;Trip.Perspective=0;Trip.HitUntil=-1.;
        ToastEnd=0.;Keys.Reset();ClearMovement();Route.Empty();
        auto* move=player->GetCharacterMovement();
        move->StopMovementImmediately();move->DisableMovement();
        P->SetActorEnableCollision(false);P->SetActorHiddenInGame(true);P->SetActorTickEnabled(false);
        Coupe.Driver.Set(Coupe.Body(Area),1,.5);
        Coupe.Update(Area,false,true,false);
        DriveCamera(0.);
        PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        UE_LOG(LogTemp,Display,TEXT("SF_CAR_PARKED formal=%d at=%s seated=%d"),int(formal),*Coupe.At.ToString(),
               int(Coupe.Driver.Puppet&&Coupe.Driver.Puppet->IsVisible()&&P->IsHidden()));
    }
    void RestoreDriver()
    {
        PC->SetViewTarget(P);
        PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        P->SetActorTickEnabled(Trip.WasTicking);
        P->SetActorHiddenInGame(Trip.WasHidden);
        P->SetActorEnableCollision(Trip.HadCollision);
        if(auto* c=Cast<ACharacter>(P))c->GetCharacterMovement()->SetMovementMode(MOVE_Walking);
        Trip=FTrip();
        ClearMovement();
    }
    void DriverReturn()
    {
        if(!Trip.Inside())return;
        Coupe.Audio.Close();
        if(Coupe.Driver.Puppet)Coupe.Driver.Puppet->SetVisibility(false);
        Coupe.Door=Coupe.Angle=Coupe.Lean=Coupe.Kick=0.;
        // Keep the street, open gate and its collision under a vehicle parked
        // outside G1. The same car can be re-entered at its actual location.
        Coupe.Update(Area,false,false,false);
        RestoreDriver();
        const V ground=Coupe.Frame().TransformPosition(V(-39.,-155.,0.));
        Go(Point(ground,Area.Yard?-78.:Coupe.Heading+69.,TEXT("운전석 옆")));
        CarAnchor();
        if(Area.Yard){
            const bool free=Test.Phase==Stage::Off;
            Notify(Notice::Route,TEXT("해진조선  ·  Y1 주차장"),free?TEXT("M으로 전체 지도를 열 수 있습니다."):TEXT("배정된 현장으로 이동하세요."));
        }else ToastEnd=0.;
        UE_LOG(LogTemp,Display,TEXT("SF_CAR_LEAVE at=%s yard=%d"),*ground.ToString(),int(Area.Yard));
    }
    void Board()
    {
        if(!AtCar())return;
        ACharacter* player=Cast<ACharacter>(P);
        if(!player||player->GetCharacterMovement()->IsFalling()){
            Message(TEXT("지면에 선 다음 탑승하세요."));return;
        }
        if(!Coupe.Read(Area,true)||!Coupe.Driver.Spawn(Area,player->GetMesh())){
            Message(TEXT("차량 탑승 자료를 불러오지 못했습니다."),true);
            UE_LOG(LogTemp,Error,TEXT("SF_CAR_DRIVER_FAILED"));return;
        }
        ClearMovement();Route.Empty();ToastEnd=0.;
        Trip=FTrip();
        Trip.MoveTo(FTrip::Approach);
        Trip.RoadZ=Coupe.At.Z;
        Trip.Directory=Area.Model.IndexOfByPredicate([](const Surface& part){
            return part.Key==TEXT("Wayfinding / G1 주차장 방향");
        });
        Trip.WasHidden=P->IsHidden();Trip.HadCollision=P->GetActorEnableCollision();Trip.WasTicking=P->IsActorTickEnabled();
        Trip.Walker=Coupe.Frame().InverseTransformPosition(Here);Trip.Walker.Z=0.;
        Trip.Facing=Yaw-Coupe.Heading;
        const V pos=Trip.Walker;
        // Walk round the nearest end if the player approached on the passenger side.
        if(pos.Y>-118.){
            const double x=pos.X>=-18.?288.:-288.;
            if(FMath::Abs(pos.X)<261.)Trip.ApproachPath.Add(V(x,FMath::Max(148.,pos.Y),0.));
            Trip.ApproachPath.Add(V(x,-162.,0.));
        }
        Trip.ApproachPath.Add(V(-39.,-146.,0.));
        player->UnCrouch();
        auto* move=player->GetCharacterMovement();
        move->StopMovementImmediately();move->DisableMovement();
        P->SetActorEnableCollision(false);P->SetActorHiddenInGame(true);P->SetActorTickEnabled(false);
        if(!Cam.IsValid()){
            Cam=World->SpawnActor<ACameraActor>();
            Cam->GetCameraComponent()->bConstrainAspectRatio=false;
        }
        Trip.ViewYaw=Coupe.Heading;
        PC->SetViewTarget(Cam.Get());PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        UE_LOG(LogTemp,Display,TEXT("SF_CAR_BOARD formal=%d near=%s"),int(Test.Phase==Stage::Transfer),*pos.ToString());
    }
    void DriveReset()
    {
        Trip.Halt();Trip.Paused=false;
        Coupe.At=V(-1208.,4594.,1.);
        Coupe.Angle=Coupe.Door=Coupe.Kick=Coupe.Lean=Coupe.Boom=Coupe.Slide=Coupe.ShipArm=0.;
        Coupe.Departed=Coupe.Entered=false;Trip.RoadZ=1.;Trip.SinceHeight=30.;
        Coupe.Heading=Trip.ViewYaw=-90.;
        Trip.Orbit=Trip.Tilt=Trip.PointerUntil=0.;
        Trip.Perspective=0;
        Trip.Blocked=false;
        CarAnchor();
        PC->PlayerCameraManager->SetGameCameraCutThisFrame();
        DriveMessage(TEXT("승차장으로 돌아왔습니다.   앞 도로에서 오른쪽으로 돌아 나가세요."));
    }
    void DrivePress(FKey k)
    {
        const bool parked=Trip.Phase==FTrip::Parked;
        if(Trip.Phase!=FTrip::AtWheel&&!parked)return;
        if(k==EKeys::Escape||k==EKeys::Tab){
            Trip.Halt();Trip.Paused=!Trip.Paused;
            return;
        }
        if(Trip.Paused){
            if(k==EKeys::Enter||k==EKeys::SpaceBar)Trip.Paused=false;
            if(k==EKeys::R&&!parked)DriveReset();
            if(k==EKeys::E){
                Trip.Paused=false;
                if(!parked)DriveReset();
                Trip.MoveTo(FTrip::Leave);Trip.Perspective=0;
            }
            return;
        }
        if(k==EKeys::R&&!parked){DriveReset();return;}
        if(k==EKeys::V){
            Trip.Perspective=(Trip.Perspective+1)%3;Trip.Orbit=Trip.Tilt=0.;
            PC->PlayerCameraManager->SetGameCameraCutThisFrame();return;
        }
        if(k!=EKeys::E)return;
        if(FMath::Abs(Trip.Speed)>12.){DriveMessage(TEXT("브레이크로 완전히 정차한 뒤 내리세요."));return;}
        FCollisionQueryParams exitQuery(SCENE_QUERY_STAT(DriverExit),false,P);
        for(const V& pt:{V(-39.,-155.,88.),V(22.,-168.,88.)}){
            const V door=Area.Origin+Coupe.Frame().TransformPosition(pt);
            if(World->OverlapBlockingTestByChannel(door,FQuat::Identity,ECC_Pawn,
                        FCollisionShape::MakeCapsule(35.,73.),exitQuery)){
                DriveMessage(TEXT("운전석 쪽에 공간이 필요합니다.   R   승차장 복귀"));return;
            }
        }
        Trip.Halt();Trip.MoveTo(FTrip::Leave);Trip.Perspective=0;
        UE_LOG(LogTemp,Display,TEXT("SF_CAR_STOP at=%s"),*Coupe.At.ToString());
    }
    bool DriveInput(FKey k,EInputEvent event)
    {
        if(!Trip.Inside())return false;
        if(k==EKeys::MouseX||k==EKeys::MouseY)return false;
        const bool drive=k==EKeys::W||k==EKeys::S||k==EKeys::A||k==EKeys::D||k==EKeys::Up||
            k==EKeys::Left||k==EKeys::Right||k==EKeys::Down||k==EKeys::SpaceBar||k==EKeys::G;
        if(drive){
            if(event==IE_Released)Trip.Held.Remove(k);
            else if(!Trip.Paused&&(Trip.Phase==FTrip::AtWheel||Trip.Phase==FTrip::Enter))Trip.Held.Add(k);
        }
        if(event==IE_Pressed&&(!drive||Trip.Paused))Keys.AddUnique(k);
        return true;
    }
    #include "Road.inl"
    void DrivePhysics(double dt)
    {
        const bool w=Trip.Key(EKeys::W,EKeys::Up),s=Trip.Key(EKeys::S,EKeys::Down);
        const bool hard=Trip.Held.Contains(EKeys::SpaceBar);
        const int steer=int(Trip.Key(EKeys::D,EKeys::Right))-int(Trip.Key(EKeys::A,EKeys::Left));
        const int gas=int(w)-int(s);
        const bool guide=Trip.Held.Contains(EKeys::G)&&!steer&&gas>=0;
        Trip.Braking=hard||(w&&s)||(gas*Trip.Speed< -4.);
        Trip.Throttle=(!hard&&gas!=0&&!Trip.Braking)?1.:0.;
        Trip.Blocked=false;
        const int steps=FMath::Max(1,FMath::CeilToInt(dt*120.));
        const double step=dt/steps;
        for(int sample=0;sample<steps;++sample){
            const double previousY=Coupe.At.Y;
            const double control=guide?TurnGuide():double(steer);
            Coupe.Angle=FMath::FInterpConstantTo(Coupe.Angle,control,step,guide?6.2:4.9);
            const bool bay=(Coupe.At.X< -835.&&Coupe.At.Y<5040.)||Coupe.At.Y<3810.;
            const double limit=bay?393.:FMath::Lerp(555.,393.,FMath::Abs(Coupe.Angle));
            const double prev=Trip.Speed;
            if(hard||(w&&s))Trip.Speed=FMath::FInterpConstantTo(prev,0.,step,845.);
            else if(gas*prev<0.)Trip.Speed=FMath::FInterpConstantTo(prev,0.,step,574.);
            else if(gas)Trip.Speed=FMath::FInterpConstantTo(prev,gas>0?limit:-259.,step,gas>0?293.:211.);
            else Trip.Speed=FMath::FInterpConstantTo(prev,0.,step,119.);
            const double move=.5*(prev+Trip.Speed)*step;
            const double radius=FMath::Tan(FMath::DegreesToRadians(28.*Coupe.Angle))/271.;
            const double change=FMath::RadiansToDegrees(move*radius);
            const auto front=[](double a){return Rot(0.,a,0.).Vector();};
            // Single-track chassis with a rear axle 140.8 cm behind the body origin.
            const double yaw=Coupe.Heading+change;
            V at=Coupe.At+(front(yaw)-front(Coupe.Heading))*140.8+front(yaw-.5*change)*move;
            if(FMath::Abs(move)>.000001&&!CarFits(at,yaw)){
                if(FMath::Abs(prev)>100.)UE_LOG(LogTemp,Display,TEXT("SF_CAR_BRAKE %.0f %.0f at %.2f"),at.X,at.Y,yaw);
                Trip.Speed=0.;Trip.Blocked=true;Trip.Braking=true;Trip.Throttle=0.;
                if(Trip.HitUntil<Now+.24)DriveMessage(TEXT("앞뒤 공간을 확인하세요.   S   후진      R   승차장 복귀"),1.7);
            }else{
                Coupe.At=at;Coupe.Heading=FRotator::NormalizeAxis(yaw);
                DriveHeight(at,move);
                Coupe.Odometer+=move;
            }
            const double tilt=FMath::Clamp((Trip.Speed-prev)/step*.0018,-1.25,.75);
            Coupe.Kick=FMath::FInterpTo(Coupe.Kick,tilt,step,8.);
            Coupe.Lean=FMath::FInterpTo(Coupe.Lean,-.92*Coupe.Angle*FMath::Square(Trip.Speed/515.),step,7.);
            // Open from either side. A stopped car never has the arm lowered
            // on it. Raising the arm does not disable collision with its post.
            const bool g1=Coupe.At.X> -752.&&Coupe.At.X<415.;
            const bool raised=g1&&FMath::Abs(Coupe.At.Y-5739.)<1450.;
            const bool gate=g1&&FMath::Abs(Coupe.At.Y-7240.)<1760.;
            const bool yard=FMath::Abs(Coupe.At.X-TransferCar::EntryX)<1150.&&
                            FMath::Abs(Coupe.At.Y-TransferCar::EntryY)<1830.;
            Coupe.Boom=FMath::FInterpConstantTo(Coupe.Boom,raised?1.:0.,step,.92);
            Coupe.Slide=FMath::FInterpConstantTo(Coupe.Slide,gate?1.:0.,step,.72);
            Coupe.ShipArm=FMath::FInterpConstantTo(Coupe.ShipArm,yard?1.:0.,step,.96);
            if(previousY<7240.&&Coupe.At.Y>=7240.&&Coupe.At.X> -407.&&Coupe.At.X<0.){
                Coupe.Departed=true;
                UE_LOG(LogTemp,Display,TEXT("SF_CAR_EXIT X=%.1f Y=%.1f speed=%.2f gate=%.2f"),Coupe.At.X,Coupe.At.Y,Trip.Speed,Coupe.Slide);
            }
            if(previousY>7240.&&Coupe.At.Y<=7240.)Coupe.Departed=false;
            const double delta=Coupe.At.Y-TransferCar::EntryY;
            if(delta<0.||FMath::Abs(Coupe.At.X-TransferCar::EntryX)>416.)Coupe.Entered=false;
            else if(previousY<TransferCar::EntryY&&Coupe.Departed&&Trip.Speed>0.&&
                    front(Coupe.Heading).Y>.52&&Coupe.ShipArm>.77){
                Coupe.Entered=true;
                UE_LOG(LogTemp,Display,TEXT("SF_CAR_Y1 X=%.1f Y=%.1f arm=%.2f"),Coupe.At.X,Coupe.At.Y,Coupe.ShipArm);
            }
            if(Coupe.Entered&&delta>=353.&&Trip.Speed>0.&&front(Coupe.Heading).Y>.46){
                Trip.MoveTo(FTrip::Arrive);Trip.Held.Reset();Trip.Throttle=0.;
                break;
            }
        }
    }
    void DriveCamera(double dt)
    {
        if(!Cam.IsValid())return;
        const FTransform car=Coupe.Frame();
        V eye,look;
        double fov=58.;
        if(Trip.Phase==FTrip::Enter||Trip.Phase==FTrip::Leave||Trip.Phase==FTrip::Approach){
            const bool approaching=Trip.Phase==FTrip::Approach;
            const double t=approaching?0.:Trip.Clock;
            const double along=TransferCar::Ease(t);
            const V actor=approaching?Trip.Walker:V(-39.,-146.,0.);
            // Remain on the driver's side during entry. A clear oblique view shows
            // the hand on the handle and the trailing foot crossing the sill.
            const double back=TransferCar::Ease((t-.54)/.46);
            const double angle=FMath::DegreesToRadians(27.+along*34.+back*119.);
            const double distance=546.+15.*back;
            eye=car.TransformPosition(V(FMath::Cos(angle)*distance,-FMath::Sin(angle)*distance,173.+45.*back));
            const V focus=FMath::Lerp(V(actor.X*.53,actor.Y*.49,83.-15.*along),V(64.,0.,68.),back);
            look=car.TransformPosition(focus);
            if(approaching){
                const double skew=TransferCar::Ease((actor.Y+146.)/311.);
                eye=car.TransformPosition(V(486.49,-247.88+skew*518.,173.));
            }
            fov=62.-back;
            Trip.ViewYaw=Coupe.Heading;
        }else{
            float mx=0,my=0;PC->GetInputMouseDelta(mx,my);
            if(!Trip.Paused&&FMath::Abs(mx)+FMath::Abs(my)>.01){
                Trip.Orbit=FRotator::NormalizeAxis(Trip.Orbit+mx*.185);
                Trip.Tilt=FMath::Clamp(Trip.Tilt+my*.15,-12.,26.);
                Trip.PointerUntil=Now+1.27;
            }else if(Now>Trip.PointerUntil){
                Trip.Orbit=FMath::FInterpTo(Trip.Orbit,0.,dt,3.8);
                Trip.Tilt=FMath::FInterpTo(Trip.Tilt,0.,dt,3.8);
            }
            const double swivel=FMath::FindDeltaAngleDegrees(Trip.ViewYaw,Coupe.Heading);
            Trip.ViewYaw=FRotator::NormalizeAxis(Trip.ViewYaw+swivel*(1.-FMath::Exp(-dt*5.65)));
            const double v=FMath::Abs(Trip.Speed)/615.;
            if(Trip.Perspective==1){
                const double side=FMath::Clamp(Trip.Orbit,-84.,84.);
                eye=Coupe.Body(Area).TransformPosition(V(8.,-38.6,96.15))-Area.Origin;
                look=eye+Rot(-8.+Trip.Tilt,Coupe.Heading+side,0.).Vector()*600.;
                fov=85.+v*2.;
            }else{
                const bool far=Trip.Perspective==2;
                const bool parked=Trip.Phase==FTrip::Parked;
                const double sweep=parked?28.+12.*(1.-TransferCar::Ease(Trip.Elapsed/3.2)):0.;
                const double turn=Trip.ViewYaw+Trip.Orbit+sweep;
                const double h=FMath::Clamp(1.-Trip.Tilt*.022,.38,1.75);
                // Look farther ahead at the public intersection. Make space in
                // the frame for the crane, the canopy sign and the driver.
                const double street=Area.Yard?0.:TransferCar::Ease((Coupe.At.Y-6440.)/1540.);
                const double distance=(far?718.:561.)+v*49.+street*91.+(parked?109.:0.);
                eye=Coupe.At-Rot(0.,turn,0.).Vector()*distance+V(0.,0.,76.+(far?262.:142.)*h+24.*v+(parked?17.:0.));
                look=Coupe.At+Rot(0.,turn,0.).Vector()*(64.+v*83.)+V(0.,0.,68.+street*91.+(parked?29.:0.));
                fov=(far?60.:61.)+5.*v+street*4.;
            }
        }
        CameraCenter=Coupe.At;
        Cam->SetActorLocationAndRotation(Area.Origin+eye,(look-eye).Rotation(),false,nullptr,ETeleportType::TeleportPhysics);
        Cam->GetCameraComponent()->SetFieldOfView(float(fov));
        if(PC->GetViewTarget()!=Cam.Get())PC->SetViewTarget(Cam.Get());
    }
    void DriveTick()
    {
        if(!Trip.Inside())return;
        const double dt=Trip.Paused?0.:FMath::Clamp(Delta,0.,.12);
        Trip.Elapsed+=dt;
        if(Trip.Phase==FTrip::Approach){
            const V dest=Trip.ApproachPath[Trip.Destination];
            const V delta=dest-Trip.Walker;
            const double d=delta.Size2D();
            const bool last=Trip.Destination+1==Trip.ApproachPath.Num();
            const double length=FMath::Min(d,dt*(last?172.:196.));
            if(d>.001)Trip.Walker+=delta*(length/d);
            Trip.Travelled+=length;
            const double desired=d>14.?delta.Rotation().Yaw:69.;
            Trip.Facing+=FMath::Clamp(FMath::FindDeltaAngleDegrees(Trip.Facing,desired),-dt*531.,dt*531.);
            const double blend=last?TransferCar::Ease((36.-d)/34.):0.;
            const FTransform walk(Rot(0.,Coupe.Heading+Trip.Facing,0.),Area.Origin+Coupe.Frame().TransformPosition(Trip.Walker));
            Coupe.Driver.Set(walk,2,FMath::Fmod(Trip.Travelled/151.,1.),false,3,blend);
            if(d-length<.15){
                if(!last)++Trip.Destination;
                else if(FMath::Abs(FMath::FindDeltaAngleDegrees(Trip.Facing,69.))<8.){
                    Trip.MoveTo(FTrip::Enter);Trip.Clock=0.;
                }
            }
        }else if(Trip.Phase==FTrip::Enter||Trip.Phase==FTrip::Leave){
            const bool leave=Trip.Phase==FTrip::Leave;
            const double previous=Trip.Clock;
            Trip.Clock=TransferCar::Unit(leave?1.-Trip.Elapsed/2.15:Trip.Elapsed/2.52);
            const double t=Trip.Clock;
            Coupe.Door=TransferCar::Ease((t-.091)/.223)*(1.-TransferCar::Ease((t-.742)/.225));
            if((!leave&&t>=.092&&previous<.092)||(leave&&t<.957&&previous>=.957))Coupe.Audio.Door(false);
            if((!leave&&t>=.947&&previous<.947)||(leave&&t<.105&&previous>=.105))Coupe.Audio.Door(true);
            Trip.Running=t>.81;Trip.Braking=t>.72;
            Coupe.Angle=FMath::FInterpTo(Coupe.Angle,0.,dt,10.);
            Coupe.Driver.Set(Coupe.Body(Area),0,t);
            if(!leave&&t>=1.){
                Trip.MoveTo(FTrip::AtWheel);Coupe.Gate(Area,true);
                UE_LOG(LogTemp,Display,TEXT("SF_CAR_READY at=%s yaw=%.2f"),*Coupe.At.ToString(),Coupe.Heading);
            }else if(leave&&t<=0.){DriverReturn();return;}
        }else{
            if(Trip.Phase==FTrip::AtWheel&&dt>0.)DrivePhysics(dt);
            if(Trip.Phase==FTrip::Arrive){
                const double old=Trip.Speed;
                Trip.Speed=FMath::FInterpConstantTo(Trip.Speed,0.,dt,1040.);
                const double move=.5*(old+Trip.Speed)*dt;
                const V coast=Coupe.At+Coupe.Rotation().GetForwardVector()*move;
                if(move>0.&&CarFits(coast,Coupe.Heading)){Coupe.At=coast;Coupe.Odometer+=move;}
                Trip.Braking=true;
                if(Trip.Elapsed>.62){ReleaseCampus();return;}
            }
            Coupe.Driver.Set(Coupe.Body(Area),1,.5+.5*Coupe.Angle,Trip.Perspective==1);
        }
        Coupe.Update(Area,Trip.Running&&!Trip.Paused,Trip.Braking,Trip.Speed< -2.);
        Coupe.Audio.Update(Area,Trip.Speed,Trip.Throttle,Trip.Running&&!Trip.Paused,Trip.Perspective==1);
        DriveCamera(dt);
    }
    void DrivePanel(const Paint& b)const
    {
        if(Trip.Phase==FTrip::Arrive){
            const float alpha=float(TransferCar::Ease(Trip.Elapsed/.55));
            b.Rect(0.,0.,b.W,b.H,Color(.002f,.009f,.013f,alpha));
            if(alpha>.76f)b.Center(TEXT("해진조선   /   정문 진입"),b.W*.5,b.H*.51,25.,b.White);
            return;
        }
        const bool parked=Trip.Phase==FTrip::Parked;
        if(parked&&Trip.Elapsed<.91){
            const float alpha=1.f-float(TransferCar::Ease((Trip.Elapsed-.09)/.82));
            b.Rect(0.,0.,b.W,b.H,Color(.002f,.009f,.013f,alpha));
            if(alpha>.76f)b.Center(TEXT("해진조선   /   정문 진입"),b.W*.5,b.H*.51,25.,b.White);
            if(alpha>.08f)return;
        }
        if(Quiet)return;
        if(Trip.Phase!=FTrip::AtWheel&&!parked){
            const FString text=Trip.Phase==FTrip::Leave?TEXT("하차 중"):TEXT("해진조선    ·    차량 탑승");
            b.Rect(28.,28.,244.,50.,b.Black);b.Rect(28.,28.,4.,50.,b.Mint);
            b.Text(text,48.,41.,18.,b.White,209.);
            return;
        }
        if(Trip.Paused){
            b.Rect(0.,0.,b.W,b.H,Color(.002f,.01f,.018f,.49f));
            const double x=(b.W-462.)*.5,y=(b.H-226.)*.5;
            b.Rect(x,y,462.,226.,b.Ink);b.Rect(x,y,462.,4.,b.Mint);
            b.Text(parked?TEXT("해진조선   /   주차 완료"):TEXT("운전 일시정지"),x+27,y+22.,26.,b.White);
            b.Text(parked?TEXT("ESC    차량으로 돌아가기"):TEXT("ESC    운전 계속"),x+28,y+84.,18.,b.Mint);
            if(!parked)b.Text(TEXT("R       차량을 승차장으로 복귀"),x+28,y+125.,18.,b.White);
            b.Keycap(TEXT("E"),x+28.,y+161.,31.,30.,b.Ink,Color::White);
            b.Text(parked?TEXT("운전석에서 내리기"):TEXT("승차장에 주차하고 내리기"),x+74.,y+166.,18.,b.White);
            return;
        }
        const double mid=b.W*.5;
        if(parked||FMath::Abs(Trip.Speed)<=12.){
            if(Trip.Perspective==1)b.SideKey({b.W*.58,b.H*.48},TEXT("베이론"),TEXT("내리기"));
            else Proximity(b,Coupe.Frame().TransformPosition(V(-20.,-61.,94.)),TEXT("베이론"),TEXT("내리기"));
        }
        if(parked){
            b.ShadowText(TEXT("해진조선   Y1   ·   주차 완료"),32.,b.H-89.,23.,b.White);
            b.ShadowText(TEXT("V   시점 전환"),32.,b.H-51.,17.,b.White);
            return;
        }
        const auto& road=DriveLine();
        const V2 here(Coupe.At.X,Coupe.At.Y);
        const double along=road.Closest(here);
        const bool outside=Coupe.Departed||along>road.Exit-418.;
        const bool assisted=Trip.Held.Contains(EKeys::G)&&!Trip.Key(EKeys::A,EKeys::Left)&&!Trip.Key(EKeys::D,EKeys::Right);
        const bool lost=(here-road.Sample(along)).Size()>798.;
        const bool loop=along<road.Lane-173.;
        const bool right=outside&&along<road.West-100.;
        const bool left=outside&&along>=road.West-100.&&along<road.Inbound-94.;
        const bool turning=right?along>road.Junction-181.:left?along>road.Left-217.:loop&&along>road.Bay-139.;
        const bool assistOn=assisted&&Trip.Speed>=0.;
        const FString cue=lost?TEXT("경로를 벗어남   ·   R  승차장 복귀"):
            assistOn?(loop?TEXT("주차장 도로에서 회전 중"):!outside?TEXT("첫 정문 출구까지 직진"):
                right?TEXT("교차로에서 우회전"):left?TEXT("해진조선 정문 방향으로 좌회전"):TEXT("입차 차로로 진입 중")):
            !outside?(loop?(turning?TEXT("D   오른쪽으로 크게 돌기"):TEXT("직진 후 오른쪽으로 회전")):TEXT("G1 출구로 직진")):
            right?(turning?TEXT("D   교차로에서 우회전"):TEXT("교차로에서 우회전")):
            left?(turning?TEXT("A   해진조선 입구로 좌회전"):TEXT("직진 후 해진조선에서 좌회전")):
            TEXT("입차 차로를 따라 직진");
        const Color trace=b.Gold;
        const auto lane=[&](double offset){
            const V2 p=road.Sample(FMath::Min(road.End,along+offset));
            return V(p.X,p.Y,Coupe.At.Z+3.);
        };
        // A free drive has no assigned destination until the driver
        // chooses to board the shuttle. The crossing then leads to Y1.
        if(!lost)GroundGuide(b,outside?TEXT("해진조선 정문"):TEXT("G1 정문 출구"),
            FMath::Max(0.,(outside?road.End:road.Exit)-along),Coupe.At,lane,true);
        b.Vignette({151.,b.H-55.},{207.,70.},.83);
        b.ShadowText(cue,27.,b.H-63.,17.,b.White,269.);
        const double x=b.W-236.,y=b.H-142.;
        const double kph=FMath::Abs(Trip.Speed)*.036;
        b.Rect(x,y,210.,117.,b.Black);
        b.Rect(x,y+113.,210.,4.,b.Stem);
        b.Rect(x,y+113.,210.*TransferCar::Unit(kph/20.),4.,Trip.Braking?b.Brick:b.Mint);
        b.Key(Trip.Speed< -2.?TEXT("R"):Trip.Braking&&kph<1.?TEXT("P"):TEXT("D"),x+14.,y+25.,36.,35.,true);
        b.End(Ito(FMath::RoundToInt(kph)),x+129.,y+8.,49.,b.White);
        b.Text(TEXT("km/h"),x+139.,y+40.,15.,b.Fog);
        b.Line(x+15.,y+72.,x+195.,y+72.,b.Stem);
        b.Text(TEXT("해진조선"),x+16.,y+81.,16.,b.White);
        b.End(assisted?TEXT("조향 보조"):TEXT("직접 운전"),x+195.,y+81.,14.,trace);
        if((Trip.Elapsed<12.||kph<1.3)&&(Trip.Perspective!=1||kph<1.3)&&
           (Trip.Perspective!=1||Now>=Trip.HitUntil)){
            const double help=Trip.Perspective==1?23.:b.H-87.;
            b.Rect(mid-338.,help,676.,62.,b.Black);
            b.Center(TEXT("W 가속     S 제동·후진     A D 조향     SPACE 급제동     V 시점"),mid,help+9.,16.,b.White,635.);
            b.Center(TEXT("W + G   누르는 동안 정문까지 조향 보조      R   승차장 복귀"),mid,help+35.,14.,b.Fog,634.);
        }
        if(Now>=Trip.HitUntil&&!assisted&&!lost&&Trip.Speed>0.&&(turning||right||left)){
            b.Rect(mid-170.,27.,340.,46.,b.Black);
            b.Center(cue,mid,39.,18.,b.Mint,312.);
        }
        if(Now<Trip.HitUntil){
            b.Rect(mid-280.,30.,560.,46.,b.Black);
            b.Center(Trip.Advice,mid,42.,17.,b.Gold,526.);
        }
    }
