    // Restore only the operator's pixels between world markers and the HUD.
    // The mask uses the same skeleton as the player, never the capsule or NPCs.
    struct OperatorMask
    {
        struct Vertex { FVector3f Rest; uint8 Joint[4],Weight[4]; };
        struct Copy { FTextureRHIRef Image; };
        TSharedPtr<Copy,ESPMode::ThreadSafe> Scratch=MakeShared<Copy,ESPMode::ThreadSafe>();
        TWeakObjectPtr<USkeletalMesh> Bound;
        TArray<Vertex> Vertices;
        TArray<uint16> Indices;
        TArray<int> Joints;
        TArray<FTransform> Bind;
        TArray<FVector2f> Screen;
        TArray<uint8> Coverage;
        FBox2D Region=FBox2D(ForceInit);
        bool BindModel(USkeletalMesh* model)
        {
            if(Bound.Get()==model)return !Indices.IsEmpty();
            Bound=model;
            Indices.Reset();
            TArray<uint8> bytes;
            if(!FFileHelper::LoadFileToArray(bytes,*Data(TEXT("OperatorMask.bin")))||bytes.Num()<16)return false;
            int32 header[4];
            FMemory::Memcpy(header,bytes.GetData(),16);
            const int count=header[1],nv=header[2],ni=header[3];
            if(header[0]!=0x314d4653||count<1||count>256||nv<1||nv>65535||ni<3||ni>600000||ni%3||
               bytes.Num()!=16+32*count+20*nv+2*ni)return false;
            const auto& ref=model->GetRefSkeleton();
            Bind=ref.GetRefBonePose();
            for(int i=0;i<Bind.Num();++i){
                const int parent=ref.GetParentIndex(i);
                if(parent>=0)Bind[i]=Bind[i]*Bind[parent];
            }
            Joints.Reset();
            const uint8* p=bytes.GetData()+16;
            for(int i=0;i<count;i++,p+=32){
                if(p[31])return false;
                const int bone=ref.FindBoneIndex(FName(ANSI_TO_TCHAR(reinterpret_cast<const ANSICHAR*>(p))));
                if(!Bind.IsValidIndex(bone))return false;
                Joints.Add(bone);
            }
            static_assert(sizeof(Vertex)==20);
            Vertices.SetNumUninitialized(nv);Screen.SetNumUninitialized(nv);
            FMemory::Memcpy(Vertices.GetData(),p,20*nv);
            for(const Vertex& v:Vertices)for(uint8 j:v.Joint)if(j>=count)return false;
            Indices.SetNumUninitialized(ni);
            FMemory::Memcpy(Indices.GetData(),p+20*nv,2*ni);
            for(uint16 i:Indices)if(i>=nv){Indices.Reset();return false;}
            return true;
        }
        bool ProjectBody(USkeletalMeshComponent* mesh,APlayerController* pc,FBox2D& bounds)
        {
            ULocalPlayer* local=pc->GetLocalPlayer();
            FSceneViewProjectionData view;
            if(!local||!local->ViewportClient||!local->GetProjectionData(local->ViewportClient->Viewport,view))return false;
            const FMatrix projection=view.ComputeViewProjectionMatrix();
            const FIntRect rect=view.GetConstrainedViewRect();
            TArray<FMatrix,TInlineAllocator<64>> pose;
            for(int bone:Joints)
                pose.Add(Bind[bone].ToInverseMatrixWithScale()*mesh->GetBoneTransform(bone).ToMatrixWithScale()*projection);
            for(int i=0;i<Vertices.Num();++i){
                const Vertex& v=Vertices[i];
                const V rest(v.Rest);
                FVector4 point(0.,0.,0.,0.);
                for(int k=0;k<4&&v.Weight[k];++k)
                    point+=pose[v.Joint[k]].TransformPosition(rest)*(double(v.Weight[k])/255.);
                Screen[i]=point.W>1.?FVector2f(float(rect.Min.X+rect.Width()*.5*(1.+point.X/point.W)),
                                               float(rect.Min.Y+rect.Height()*.5*(1.-point.Y/point.W))):
                                      FVector2f(-1.e8f,-1.e8f);
                if(point.W>1.)bounds+=V2(Screen[i]);
            }
            return true;
        }
        // Rasterise the small skinned mesh only where a marker was drawn.
        TArray<FIntRect> Runs(FIntRect area)
        {
            const int width=area.Width(),height=area.Height();
            Coverage.SetNumUninitialized(width*height);
            FMemory::Memzero(Coverage.GetData(),Coverage.Num());
            for(int i=0;i<Indices.Num();i+=3){
                FVector2f a=Screen[Indices[i]],b=Screen[Indices[i+1]],c=Screen[Indices[i+2]];
                if(a.Y>b.Y)Swap(a,b);
                if(b.Y>c.Y)Swap(b,c);
                if(a.Y>b.Y)Swap(a,b);
                if(a.Y<-1.e7f||c.Y<=area.Min.Y||a.Y>=area.Max.Y||c.Y-a.Y<.001f||
                   FMath::Max3(a.X,b.X,c.X)<area.Min.X||FMath::Min3(a.X,b.X,c.X)>=area.Max.X)continue;
                const int first=FMath::Max(area.Min.Y,FMath::CeilToInt(a.Y-.5f));
                const int end=FMath::Min(area.Max.Y,FMath::CeilToInt(c.Y-.5f));
                for(int y=first;y<end;++y){
                    const float cy=y+.5f;
                    const FVector2f u=cy<b.Y?a:b,v=cy<b.Y?b:c;
                    const float x0=a.X+(c.X-a.X)*((cy-a.Y)/(c.Y-a.Y));
                    const float x1=u.X+(v.X-u.X)*((cy-u.Y)/FMath::Max(.0001f,v.Y-u.Y));
                    const int l=FMath::Max(area.Min.X,FMath::FloorToInt(FMath::Min(x0,x1)));
                    const int r=FMath::Min(area.Max.X,FMath::CeilToInt(FMath::Max(x0,x1)));
                    if(r>l)FMemory::Memset(Coverage.GetData()+(y-area.Min.Y)*width+l-area.Min.X,1,r-l);
                }
            }
            TArray<FIntRect> runs;
            for(int row=0;row<height;++row){
                const uint8* pixels=Coverage.GetData()+row*width;
                const int y=row+area.Min.Y;
                for(int x=0;x<width;){
                    if(!pixels[x]){++x;continue;}
                    const int start=x;
                    while(x<width&&pixels[x])++x;
                    const int l=area.Min.X+start,r=area.Min.X+x;
                    int prev=runs.Num()-1;
                    for(;prev>=0&&runs[prev].Max.Y>=y;--prev)
                        if(runs[prev].Min.X==l&&runs[prev].Max.X==r&&runs[prev].Max.Y==y)break;
                    if(prev>=0&&runs[prev].Max.Y==y)runs[prev].Max.Y++;
                    else runs.Add(FIntRect(l,y,r,y+1));
                }
            }
            return runs;
        }
        void Composite(const Paint& b,APawn* pawn,APlayerController* pc)
        {
            auto* character=Cast<ACharacter>(pawn);
            auto* mesh=character?character->GetMesh():nullptr;
            FBox2D bounds(ForceInit);
            if(!Region.bIsValid||!mesh||!mesh->IsVisible()||pawn->IsHidden()||!mesh->GetSkeletalMeshAsset()||
               !BindModel(mesh->GetSkeletalMeshAsset())||!ProjectBody(mesh,pc,bounds)||!bounds.bIsValid)return;
            Region.Min=V2::Max(Region.Min,bounds.Min/b.S);
            Region.Max=V2::Min(Region.Max,bounds.Max/b.S);
            FIntRect area(FMath::Max(0,FMath::FloorToInt(Region.Min.X*b.S)),FMath::Max(0,FMath::FloorToInt(Region.Min.Y*b.S)),
                          FMath::Min(b.C->SizeX,FMath::CeilToInt(Region.Max.X*b.S)),FMath::Min(b.C->SizeY,FMath::CeilToInt(Region.Max.Y*b.S)));
            if(area.Width()<=0||area.Height()<=0)return;
            auto runs=Runs(area);
            if(runs.IsEmpty())return;
            FCanvas* canvas=b.C->Canvas;
            FRenderTarget* target=canvas->GetRenderTarget();
            // Canvas batches are still queued on the game thread. Copy the
            // underlying scene before submitting them. No GPU readback.
            ENQUEUE_RENDER_COMMAND(SFSaveBody)([target,cache=Scratch,area](FRHICommandListImmediate& cmd){
                const auto& src=target->GetRenderTargetTexture();
                if(!src||int(src->GetSizeX())<area.Max.X||int(src->GetSizeY())<area.Max.Y){cache->Image.SafeRelease();return;}
                auto& image=cache->Image;
                if(!image||image->GetSizeX()!=src->GetSizeX()||image->GetSizeY()!=src->GetSizeY()||image->GetFormat()!=src->GetFormat()){
                    image=cmd.CreateTexture(FRHITextureCreateDesc::Create2D(TEXT("SFOperatorPixels"),src->GetSizeX(),src->GetSizeY(),src->GetFormat())
                        .SetFlags(ETextureCreateFlags::ShaderResource).SetInitialState(ERHIAccess::CopyDest));
                }else cmd.Transition(FRHITransitionInfo(image,ERHIAccess::CopySrc,ERHIAccess::CopyDest));
                cmd.Transition(FRHITransitionInfo(src,ERHIAccess::Unknown,ERHIAccess::CopySrc));
                FRHICopyTextureInfo info;
                info.SourcePosition=info.DestPosition=FIntVector(area.Min.X,area.Min.Y,0);
                info.Size=FIntVector(area.Width(),area.Height(),1);
                cmd.CopyTexture(src,image,info);
                cmd.Transition(FRHITransitionInfo(src,ERHIAccess::CopySrc,ERHIAccess::RTV));
                cmd.Transition(FRHITransitionInfo(image,ERHIAccess::CopyDest,ERHIAccess::CopySrc));
            });
            canvas->Flush_GameThread();
            ENQUEUE_RENDER_COMMAND(SFRestoreBody)([target,cache=Scratch,rects=MoveTemp(runs)](FRHICommandListImmediate& cmd){
                const auto& dst=target->GetRenderTargetTexture();
                if(!dst||!cache->Image)return;
                cmd.Transition(FRHITransitionInfo(dst,ERHIAccess::Unknown,ERHIAccess::CopyDest));
                for(const FIntRect& rect:rects){
                    FRHICopyTextureInfo info;
                    info.SourcePosition=info.DestPosition=FIntVector(rect.Min.X,rect.Min.Y,0);
                    info.Size=FIntVector(rect.Width(),rect.Height(),1);
                    cmd.CopyTexture(cache->Image,dst,info);
                }
                cmd.Transition(FRHITransitionInfo(dst,ERHIAccess::CopyDest,ERHIAccess::RTV));
            });
        }
    } PlayerMask;
