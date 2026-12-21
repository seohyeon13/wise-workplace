// Read-only, collision-free SFM4 sections. Keep the authored corners and all
// four UV channels. No CPU copy of the upload buffers is needed after creation
// because UFieldBackdropMesh can read the same bytes again on re-registration.
#include "DynamicMeshBuilder.h"
#include "PrimitiveSceneProxy.h"
#include "PrimitiveViewRelevance.h"
#include "PrimitiveUniformShaderParametersBuilder.h"
#include "MaterialDomain.h"
#include "Materials/Material.h"
#include "Materials/MaterialRenderProxy.h"
#include "RawIndexBuffer.h"
#include "SceneInterface.h"
#include "StaticMeshResources.h"

namespace SF
{
class FBackdropProxy final : public FPrimitiveSceneProxy
{
    struct FBlock
    {
        FBox Box{ForceInit};
        uint32 First=0,Count=0;
    };
    struct FSection
    {
        FStaticMeshVertexBuffers Vertices;
        FRawStaticIndexBuffer Index{false};
        FLocalVertexFactory Factory;
        TArray<FBlock> Blocks;
        UMaterialInterface* Material=nullptr;
        uint32 Indices=0;

        explicit FSection(ERHIFeatureLevel::Type Level) : Factory(Level,"FieldScenery") {}
        ~FSection()
        {
            Factory.ReleaseResource();
            Index.ReleaseResource();
            Vertices.ColorVertexBuffer.ReleaseResource();
            Vertices.StaticMeshVertexBuffer.ReleaseResource();
            Vertices.PositionVertexBuffer.ReleaseResource();
        }

        // Wide terrain sheets often cross the whole view even when only one
        // corner is visible. Keep one vertex buffer per material and group
        // complete triangles into bounded ranges in the index buffer.
        void BuildRanges(const FProcMeshSection& Input)
        {
            const auto& Source=Input.ProcIndexBuffer;
            Indices=Source.Num();
            const FBox& Box=Input.SectionLocalBox;
            const FVector Size=Box.GetSize();
            if(Indices<12000 || FMath::Max(Size.X,Size.Y)<3900. ||
               (Material->GetBlendMode()!=BLEND_Opaque && Material->GetBlendMode()!=BLEND_Masked)){
                Index.SetIndices(Source,EIndexBufferStride::AutoDetect);
                return;
            }
            const int target=FMath::Clamp<int>(Indices/6100,4,64);
            const double ratio=FMath::Clamp(Size.X/FMath::Max(Size.Y,1.),1./8.,8.);
            const int cols=FMath::Clamp(FMath::RoundToInt(FMath::Sqrt(target*ratio)),1,12);
            const int rows=FMath::Clamp((target+cols-1)/cols,1,12);
            const double sx=cols/FMath::Max(Size.X,1.),sy=rows/FMath::Max(Size.Y,1.);
            TArray<FBlock> Cells;
            Cells.SetNum(cols*rows);
            TArray<uint8> Tags;
            Tags.SetNumUninitialized(Indices/3);
            const auto& Vert=Input.ProcVertexBuffer;
            for(uint32 i=0;i<Indices;i+=3){
                const V& a=Vert[Source[i]].Position;
                const V& b=Vert[Source[i+1]].Position;
                const V& c=Vert[Source[i+2]].Position;
                const V p=(a+b+c)*(1./3.)-Box.Min;
                const int y=FMath::Clamp(int(p.Y*sy),0,rows-1);
                const int x=FMath::Clamp(int(p.X*sx),0,cols-1);
                const int bucket=y*cols+((y&1)?cols-1-x:x);
                FBlock& cell=Cells[bucket];
                cell.Box+=a;
                cell.Box+=b;
                cell.Box+=c;
                cell.Count+=3;
                Tags[i/3]=uint8(bucket);
            }
            uint32 next=0;
            for(auto& cell:Cells)if(cell.Count){
                cell.First=next;
                next+=cell.Count;
                Blocks.Add(cell);
            }
            TArray<uint32> Sorted;
            Sorted.SetNumUninitialized(Indices);
            for(uint32 i=0;i<Indices;i+=3){
                uint32& out=Cells[Tags[i/3]].First;
                Sorted[out++]=Source[i];
                Sorted[out++]=Source[i+1];
                Sorted[out++]=Source[i+2];
            }
            Index.SetIndices(Sorted,EIndexBufferStride::AutoDetect);
        }
        void Upload(const FProcMeshSection& Input)
        {
            const uint32 n=Input.ProcVertexBuffer.Num();
            auto& Props=Vertices.StaticMeshVertexBuffer;
            Vertices.PositionVertexBuffer.Init(n,false);
            Props.Init(n,4,false);
            Vertices.ColorVertexBuffer.Init(n,false);
            for(uint32 i=0;i<n;++i){
                const auto& src=Input.ProcVertexBuffer[i];
                Vertices.PositionVertexBuffer.VertexPosition(i)=FVector3f(src.Position);
                Vertices.ColorVertexBuffer.VertexColor(i)=src.Color;
                // Match the procedural mesh vertex factory's packed basis.
                FDynamicMeshVertex v;
                v.TangentX=src.Tangent.TangentX;
                v.TangentZ=src.Normal;
                v.TangentZ.Vector.W=src.Tangent.bFlipTangentY?-127:127;
                Props.SetVertexTangents(i,v.TangentX.ToFVector3f(),v.GetTangentY(),v.TangentZ.ToFVector3f());
                Props.SetVertexUV(i,0,FVector2f(src.UV0));
                Props.SetVertexUV(i,1,FVector2f(src.UV1));
                Props.SetVertexUV(i,2,FVector2f(src.UV2));
                Props.SetVertexUV(i,3,FVector2f(src.UV3));
            }
            BuildRanges(Input);
            ENQUEUE_RENDER_COMMAND(FieldUploadStaticSection)([this](FRHICommandListImmediate& RHICmdList) {
                Vertices.PositionVertexBuffer.InitResource(RHICmdList);
                Vertices.StaticMeshVertexBuffer.InitResource(RHICmdList);
                Vertices.ColorVertexBuffer.InitResource(RHICmdList);
                Index.InitResource(RHICmdList);
                FLocalVertexFactory::FDataType Layout;
                Vertices.PositionVertexBuffer.BindPositionVertexBuffer(&Factory,Layout);
                Vertices.StaticMeshVertexBuffer.BindTangentVertexBuffer(&Factory,Layout);
                Vertices.StaticMeshVertexBuffer.BindPackedTexCoordVertexBuffer(&Factory,Layout);
                Vertices.StaticMeshVertexBuffer.BindLightMapVertexBuffer(&Factory,Layout,0);
                Vertices.ColorVertexBuffer.BindColorVertexBuffer(&Factory,Layout);
                Factory.SetData(RHICmdList,Layout);
                Factory.InitResource(RHICmdList);
            });
        }
    };
    const FMaterialRelevance Relevance;
    TArray<TUniquePtr<FSection>> Parts;
public:
    explicit FBackdropProxy(UFieldBackdropMesh* Node)
        : FPrimitiveSceneProxy(Node),Relevance(Node->GetMaterialRelevance(GetScene().GetShaderPlatform()))
    {
        for(int32 i=0;i<Node->GetNumSections();++i){
            const FProcMeshSection* part=Node->GetProcMeshSection(i);
            if(!part||!part->bSectionVisible||!part->ProcIndexBuffer.Num()||!part->ProcVertexBuffer.Num())continue;
            auto& section=Parts.Add_GetRef(MakeUnique<FSection>(GetScene().GetFeatureLevel()));
            section->Material=Node->GetMaterial(i);
            if(!section->Material)section->Material=UMaterial::GetDefaultMaterial(MD_Surface);
            section->Upload(*part);
        }
    }
    virtual void GetDynamicMeshElements(const TArray<const FSceneView*>& Views,const FSceneViewFamily& Family,
                                        uint32 VisibilityMask,FMeshElementCollector& Collector)const override
    {
        for(int32 vi=0;vi<Views.Num();++vi){
            if(!(VisibilityMask&(1u<<vi)))continue;
            const FSceneView* view=Views[vi];
            const bool whole=Family.EngineShowFlags.DynamicShadows && IsShadowCast(view);
            FDynamicPrimitiveUniformBuffer* uniform=nullptr;
            for(const auto& section:Parts){
                FMeshBatch* batch=nullptr;
                auto submit=[&](uint32 first,uint32 count){
                    if(!count)return;
                    if(!uniform){
                        uniform=&Collector.AllocateOneFrameResource<FDynamicPrimitiveUniformBuffer>();
                        FPrimitiveUniformShaderParametersBuilder builder;
                        BuildUniformShaderParameters(builder);
                        uniform->Set(Collector.GetRHICommandList(),builder);
                    }
                    if(!batch){
                        batch=&Collector.AllocateMesh();
                        batch->VertexFactory=&section->Factory;
                        batch->MaterialRenderProxy=section->Material->GetRenderProxy();
                        batch->ReverseCulling=IsLocalToWorldDeterminantNegative();
                        batch->Type=PT_TriangleList;
                        batch->DepthPriorityGroup=SDPG_World;
                        batch->bCanApplyViewModeOverrides=false;
                    }else batch->Elements.AddDefaulted();
                    auto& item=batch->Elements.Last();
                    item.IndexBuffer=&section->Index;
                    item.PrimitiveUniformBufferResource=&uniform->UniformBuffer;
                    item.FirstIndex=first;
                    item.NumPrimitives=count/3;
                    item.MinVertexIndex=0;
                    item.MaxVertexIndex=section->Vertices.PositionVertexBuffer.GetNumVertices()-1;
                };
                if(whole || section->Blocks.IsEmpty())submit(0,section->Indices);
                else{
                    uint32 first=0,count=0;
                    for(const FBlock& block:section->Blocks){
                        const FBox world=block.Box.TransformBy(GetLocalToWorld());
                        // Include the full triangle extent plus a generous
                        // guard band for jitter and displacement near the edge.
                        if(view->ViewFrustum.IntersectBox(world.GetCenter(),world.GetExtent()+V(180.))){
                            if(!count)first=block.First;
                            count+=block.Count;
                        }else if(count){
                            submit(first,count);
                            count=0;
                        }
                    }
                    submit(first,count);
                }
                if(batch)Collector.AddMesh(vi,*batch);
            }
        }
    }
    virtual FPrimitiveViewRelevance GetViewRelevance(const FSceneView* View)const override
    {
        FPrimitiveViewRelevance result;
        result.bDrawRelevance=IsShown(View);
        result.bShadowRelevance=IsShadowCast(View);
        result.bDynamicRelevance=true;
        result.bRenderInMainPass=ShouldRenderInMainPass();
        result.bUsesLightingChannels=GetLightingChannelMask()!=GetDefaultLightingChannelMask();
        result.bRenderCustomDepth=ShouldRenderCustomDepth();
        result.bTranslucentSelfShadow=bCastVolumetricTranslucentShadow;
        Relevance.SetPrimitiveViewRelevance(result);
        result.bVelocityRelevance=DrawsVelocity()&&result.bOpaque&&result.bRenderInMainPass;
        return result;
    }
    virtual bool CanBeOccluded()const override {return !Relevance.bDisableDepthTest;}
    virtual SIZE_T GetTypeHash()const override
    {
        static uint8 tag;
        return reinterpret_cast<SIZE_T>(&tag);
    }
    virtual uint32 GetMemoryFootprint()const override
    {
        SIZE_T bytes=sizeof(*this)+FPrimitiveSceneProxy::GetAllocatedSize()+Parts.GetAllocatedSize();
        for(const auto& p:Parts)bytes+=sizeof(FSection)+p->Blocks.GetAllocatedSize();
        return uint32(bytes);
    }
};
}
