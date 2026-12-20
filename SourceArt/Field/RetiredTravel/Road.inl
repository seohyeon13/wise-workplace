    // The guide, the distance display and the lighted route use one rear-axle
    // path. It is advisory only. The road has no position whitelist.
    struct FDriveLine
    {
        struct PointOnLine { V2 P; double S; };
        TArray<PointOnLine> Nodes;
        double Bay=0.,Lane=0.,Exit=0.,Junction=0.,West=0.,Left=0.,Inbound=0.,End=0.;
        static constexpr double StartX=-1208.,LaneX=-158.,LaneY=3880.;
        static constexpr double JunctionY=8150.,StreetY=8840.,Radius=706.;
        static constexpr double X=TransferCar::EntryX,Y=TransferCar::EntryY;
        double Add(double x,double y)
        {
            const V2 end(x,y);
            const double s=Nodes.Num()?Nodes.Last().S+(end-Nodes.Last().P).Size():0.;
            Nodes.Add(PointOnLine{end,s});
            return s;
        }
        FDriveLine()
        {
            Add(StartX,4734.8);
            Bay=Add(StartX,LaneY);
            for(int j=1;j<=32;++j){
                const double a=UE_DOUBLE_PI*j/32.;
                Lane=Add(-683.-525.*FMath::Cos(a),LaneY-525.*FMath::Sin(a));
            }
            Exit=Add(LaneX,7240.);
            Junction=Add(LaneX,JunctionY);
            const double radius=StreetY-JunctionY;
            for(int j=1;j<=18;++j){
                const double a=UE_DOUBLE_PI*j/36.;
                West=Add(LaneX-radius+radius*FMath::Cos(a),JunctionY+radius*FMath::Sin(a));
            }
            Left=Add(X+Radius,StreetY);
            for(int j=1;j<=18;++j){
                const double a=UE_DOUBLE_PI*j/36.;
                Inbound=Add(X+Radius-Radius*FMath::Sin(a),StreetY+Radius-Radius*FMath::Cos(a));
            }
            End=Add(X,Y+353.);
        }
        double Closest(const V2& p)const
        {
            double best=UE_DOUBLE_BIG_NUMBER,result=0.;
            for(int j=1;j<Nodes.Num();++j){
                const auto& a=Nodes[j-1];const auto& b=Nodes[j];
                const V2 delta=b.P-a.P;
                const double t=TransferCar::Unit(V2::DotProduct(p-a.P,delta)/delta.SizeSquared());
                const double d=(p-a.P-delta*t).SizeSquared();
                if(d<best){best=d;result=FMath::Lerp(a.S,b.S,t);}
            }
            return result;
        }
        V2 Sample(double distance)const
        {
            for(int j=1;j<Nodes.Num();++j)if(Nodes[j].S>=distance){
                const auto& a=Nodes[j-1];const auto& b=Nodes[j];
                return a.P+(b.P-a.P)*((distance-a.S)/(b.S-a.S));
            }
            return V2(X,Y+353.+distance-End);
        }
    };
    static const FDriveLine& DriveLine(){static const FDriveLine line;return line;}

    bool CarFits(const V& at,double yaw)const
    {
        // Query the actual scene. In particular the retracted gates, lamp
        // posts, parked cars and workers have their own shapes. A low curb
        // can go under the wheels. Narrower bumpers clear a corner naturally.
        FCollisionQueryParams query(SCENE_QUERY_STAT(TransferVehicle),false,P);
        if(Coupe.Box)query.AddIgnoredComponent(Coupe.Box);
        const FQuat rotation=Rot(0.,yaw,0.).Quaternion();
        const V dir=rotation.GetForwardVector(),origin=Area.Origin+at;
        auto contact=[&](double x,double low,double high,double halfLength,double halfWidth){
            return World->OverlapBlockingTestByChannel(origin+dir*x+V(0.,0.,.5*(low+high)),rotation,ECC_Pawn,
                FCollisionShape::MakeBox(V(halfLength,halfWidth,.5*(high-low))),query);
        };
        if(!contact(0.,21.,118.,222.,99.))return true;
        return !(contact(-4.,21.,84.,165.,98.)||contact(193.,21.,68.,29.,81.)||
                 contact(-194.,21.,75.,28.,84.)||contact(-19.,84.,118.,104.,79.));
    }
    void DriveHeight(const V& at,double distance)
    {
        // Sample the paving rather than assuming every point outside the
        // bay is at a single height. Keep wheel travel smooth at the apron.
        Trip.SinceHeight+=FMath::Abs(distance);
        if(Trip.SinceHeight>=22.){
            Trip.SinceHeight=0.;
            FCollisionQueryParams query(SCENE_QUERY_STAT(TransferPavement),false,P);
            if(Coupe.Box)query.AddIgnoredComponent(Coupe.Box);
            const V start=Area.Origin+V(at.X,at.Y,17.);
            FHitResult hit;
            if(World->LineTraceSingleByChannel(hit,start,start-V(0.,0.,45.),ECC_Pawn,query)&&hit.ImpactNormal.Z>.82){
                const double ground=hit.ImpactPoint.Z-Area.Origin.Z;
                if(ground>=-13.&&ground<11.)Trip.RoadZ=ground+(ground< -2.?.4:1.);
            }
        }
        Coupe.At.Z+=FMath::Clamp(Trip.RoadZ-Coupe.At.Z,-FMath::Abs(distance)*.066,FMath::Abs(distance)*.066);
    }
    double TurnGuide()const
    {
        const auto& line=DriveLine();
        const V dir=Coupe.Rotation().GetForwardVector();
        const V axle=Coupe.At-dir*140.8;
        const V2 tail(axle.X,axle.Y);
        const double along=line.Closest(tail);
        const V2 aim=line.Sample(along+265.)-tail;
        const double across=dir.X*aim.Y-dir.Y*aim.X;
        // Pure pursuit using the same wheelbase and steering lock as manual
        // control. A or D always takes priority. No position snapping.
        if(aim.X*dir.X+aim.Y*dir.Y<=0.)return across>0.?1.:-1.;
        const double curvature=2.*across/FMath::Max(1.,aim.SizeSquared());
        return FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan(271.*curvature))/28.,-1.,1.);
    }
