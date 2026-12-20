// Indoor and outdoor pedestrian routing. Cells carry clearance cost and a
// surveyed floor elevation. Closed doors are contractible by the player's
// regular interaction. Fences, docks, machines and pits are never traversable.
namespace SF
{
struct WalkGuide
{
    TArray<uint8> Cells;
    TArray<int32> Best;
    TArray<int8> Parent;
    TArray<V> Line;
    int W=0,H=0,L=0,T=0,Unit=0;
    V FrameOrigin=V::ZeroVector;
    V Dest=V::ZeroVector,Previous=V::ZeroVector;
    V LastBase=V::ZeroVector;
    double Length=0.,Checked=-100.,Rebuilt=-100.;
    int ID(int x,int y)const{return y*W+x;}
    int GridX(double x)const{return FMath::RoundToInt((x-L)/Unit);}
    int GridY(double y)const{return FMath::RoundToInt((y-T)/Unit);}
    int Cost(int i)const{return int(Cells[24+i]);}
    int Z(int i)const{return int(Cells[24+W*H+i])*3;}
    V Center(int i)const{return V(L+i%W*Unit,T+i/W*Unit,Z(i));}
    void Empty()
    {
        Line.Reset();Length=0.;Rebuilt=Checked=-100.;
    }
    bool Load(const V& offset)
    {
        if(W){
            if(offset!=FrameOrigin){
                L+=FMath::RoundToInt(FrameOrigin.X-offset.X);
                T+=FMath::RoundToInt(FrameOrigin.Y-offset.Y);
                FrameOrigin=offset;
                Empty();
            }
            return true;
        }
        FrameOrigin=offset;
        const FString file=Data(TEXT("Campus.walk"));
        if(!FFileHelper::LoadFileToArray(Cells,*file) || Cells.Num()<24
            || FMemory::Memcmp(Cells.GetData(),"WALK",4)!=0)return false;
        int32 a[5];FMemory::Memcpy(a,Cells.GetData()+4,20);
        if(a[0]<12||a[1]<12||a[0]>3600||a[1]>3600||a[4]<8||a[4]>64
            ||Cells.Num()!=24+2*a[0]*a[1])return false;
        W=a[0];H=a[1];L=a[2]-FMath::RoundToInt(offset.X);T=a[3]-FMath::RoundToInt(offset.Y);Unit=a[4];
        Best.SetNumUninitialized(W*H);Parent.SetNumUninitialized(W*H);
        return true;
    }
    int Nearest(const V& at,int radius=12)const
    {
        int u=GridX(at.X),v=GridY(at.Y);
        double best=1.e30;
        int candidate=-1;
        for(int y=FMath::Max(1,v-radius);y<=FMath::Min(H-2,v+radius);++y)
            for(int x=FMath::Max(1,u-radius);x<=FMath::Min(W-2,u+radius);++x){
                int i=ID(x,y);
                if(!Cost(i)||FMath::Abs(Z(i)-at.Z)>117.)continue;
                const double d=V::DistSquared(at,Center(i));
                if(d<best){best=d;candidate=i;}
            }
        return candidate;
    }
    // Check the supercover of a segment. Every crossed cell as well as the
    // two neighbours at a corner must be valid. This prevents clipping posts.
    bool Straight(int s,int e,int limit=255)const
    {
        if(s<0||e<0)return false;
        int dx=e%W-s%W,dy=e/W-s/W;
        int x=dx<0?-1:1,y=dy<0?-W:W;
        dx=FMath::Abs(dx);dy=FMath::Abs(dy);
        int u=0,v=0,p=s;
        while(u<dx||v<dy){
            const int delta=(1+u+u)*dy-(1+v+v)*dx;
            if(!delta&&(!Cost(p+x)||!Cost(p+y)))return false;
            if(delta<=0){p+=x;++u;}
            if(delta>=0){p+=y;++v;}
            if(!Cost(p)||Cost(p)>limit)return false;
        }
        return true;
    }
    struct Node
    {
        int Cell,G,F;
        bool operator<(const Node& b)const{return F==b.F?G>b.G:F<b.F;}
    };
    TArray<Node> Heap;
    bool Trace(int start,int end)
    {
        Line.Reset();Length=0.;
        if(start<0||end<0)return false;
        if(start==end){Line.Add(Center(end));return true;}
        const int goalX=end%W,goalY=end/W;
        auto h=[&](int i){
            const int a=FMath::Abs(i%W-goalX),b=FMath::Abs(i/W-goalY);
            // A continuous estimate avoids the cost jump at 43 m. A very
            // greedy long-range search favoured cuts through two closed
            // doors over a slightly longer run along the open promenade.
            return 16*FMath::Max(a,b)+6*FMath::Min(a,b);
        };
        // Outdoor paths start at 10. Indoor paths start at 13. Wall
        // clearance and the time to open a door are baked into the grid.
        // Slightly weighted octile A* keeps the first frame responsive.
        const int delta[8]={1,-1,W,-W,W+1,W-1,1-W,-1-W};
        FMemory::Memset(Best.GetData(),0x7f,SIZE_T(W)*H*sizeof(int32));
        Heap.Reset();
        Heap.HeapPush(Node{start,0,h(start)});
        Best[start]=0;
        int expanded=0;
        while(!Heap.IsEmpty()){
            Node node;
            Heap.HeapPop(node,EAllowShrinking::No);
            int p=node.Cell;
            if(node.G!=Best[p])continue;
            if(p==end)break;
            ++expanded;
            Best[p]=-1;
            const int xp=p%W;
            if(xp==0||xp==W-1||p<W||p>=W*(H-1))continue;
            for(int i=0;i<8;++i){
                const int q=p+delta[i];
                const int w=Cost(q);
                if(!w||Best[q]<0)continue;
                if(i>=4 && (!Cost(p+delta[i&1]) ||!Cost(p+delta[2+((i-4)>>1)])))continue;
                const int g=node.G+(i<4?w:(w*14+5)/10);
                if(g>=Best[q])continue;
                Parent[q]=int8(i);
                Best[q]=g;
                Heap.HeapPush(Node{q,g,g+h(q)});
            }
        }
        if(Best[end]>=0x7f7f7f7f)return false;
        TArray<int32> chain;
        for(int i=end;i!=start;i-=delta[Parent[i]]){
            if(chain.Num()>W*H)return false;
            chain.Add(i);
        }
        chain.Add(start);
        // Remove staircase bends without cutting a wall or leaving a marked
        // walkway for an unmarked shortcut. Keep centre clearance at corners.
        int i=chain.Num()-1;
        while(i>0){
            int chosen=i-1,limit=Cost(chain[i]);
            for(int j=i-1;j>=0;--j){
                limit=FMath::Max(limit,Cost(chain[j]));
                if((j==0||(i-j)<12||!(j%4)) && Straight(chain[i],chain[j],limit))chosen=j;
                if(i-j>40&&j+17<chosen)break;
            }
            Line.Add(Center(chain[chosen]));
            i=chosen;
        }
        if(Arg(TEXT("FieldRouteLog")))UE_LOG(LogTemp,Display,TEXT("SF_PATH %s -> %s  %d cells  %d points  %d nodes"),*Center(start).ToString(),*Center(end).ToString(),chain.Num(),Line.Num(),expanded);
        return true;
    }
    void Update(const V& offset,V origin,V end,double now)
    {
        if(!Load(offset))return;
        origin.Z-=90.;
        const bool fresh=Rebuilt<0.||!end.Equals(Dest,2.);
        if(!fresh && (now-Checked<.082 || V::DistSquared(Previous,origin)<FMath::Square(6.)))return;
        Checked=now;
        Previous=origin;
        Dest=end;
        int p=Nearest(origin);
        if(p<0){Line.Reset();Length=0.;return;}
        bool need=fresh||Line.IsEmpty();
        if(!need){
            // Skip corners that have been sighted from a new approach. Use
            // the most recent route segment to detect a real detour.
            int advance=0;
            for(int i=1;i<FMath::Min(Line.Num(),11);++i){
                if(V::Dist2D(Line[i-1],origin)>189.)break;
                const int next=ID(GridX(Line[i].X),GridY(Line[i].Y));
                if(Straight(p,next))advance=i;
            }
            if(advance>0){LastBase=origin;Line.RemoveAt(0,advance,EAllowShrinking::No);}
            const int q=ID(GridX(Line[0].X),GridY(Line[0].Y));
            need=!Straight(p,q);
            double d=V::Dist(origin,Line[0]);
            for(int i=1;i<Line.Num();++i)d+=V::Dist(Line[i-1],Line[i]);
            if(!need && now-Rebuilt>.88 && d>Length+60.)need=true;
            if(!need && now-Rebuilt>1.35 && d>819.){
                const V2 e=XY(Line[0]-LastBase),a=XY(origin-LastBase);
                const double t=FMath::Clamp(V2::DotProduct(e,a)/FMath::Max(1.,e.SizeSquared()),0.,1.);
                if((a-e*t).SizeSquared()>FMath::Square(316.))need=true;
            }
        }
        if(need && (fresh||now-Rebuilt>.25)){
            Rebuilt=now;LastBase=origin;
            const int q=Nearest(end,8);
            if(!Trace(p,q)){
                if(Arg(TEXT("FieldRouteLog")))UE_LOG(LogTemp,Display,TEXT("SF_PATH_FAILED %s -> %s"),*origin.ToString(),*end.ToString());
                return;
            }
        }
        Length=0.;
        V prev=origin;
        for(const V& v:Line){Length+=V::Distance(prev,v);prev=v;}
    }
    bool Next(V& corner)const
    {
        if(Line.Num()<2 || Length<=241.)return false;
        corner=Line[0];
        // Only look past a short bend when the next segment is visible
        // from this side of the doorpost or rail.
        if(Line.Num()>2&&V::Dist2D(corner,Previous)<96.){
            int p=Nearest(Previous);
            for(int i=1;i<Line.Num()-1&&V::Dist2D(corner,Previous)<96.;++i){
                if(!Straight(p,ID(GridX(Line[i].X),GridY(Line[i].Y))))break;
                corner=Line[i];
            }
        }
        return V::DistSquared2D(corner,Dest)>FMath::Square(63.);
    }
};
}
