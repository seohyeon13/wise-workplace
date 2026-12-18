// Field operations and the 3D site share the existing player viewport.
#pragma once
#include "CoreMinimal.h"
#include "Engine/GameViewportClient.h"
#include "ProceduralMeshComponent.h"
#include "FieldViewportClient.generated.h"

// Immutable backdrop only. Interaction, collision, work and animated props
// keep their independent representations.
UCLASS(Transient)
class SAFEFACTORYUE_API UFieldBackdropMesh : public UProceduralMeshComponent
{
    GENERATED_BODY()

public:
    virtual FPrimitiveSceneProxy* CreateSceneProxy() override;
    FString ArchivePath;
    int64 StartByte=0;
    int64 ByteCount=0;
    int32 SlotCount=0;
    int32 Triangles=0;
    int64 ReleasedBytes=0;
};

struct FFieldShift;
UCLASS(Transient)
class SAFEFACTORYUE_API UFieldViewportClient : public UGameViewportClient
{
    GENERATED_BODY()

public:
    virtual void FinalizeViews(FSceneViewFamily* ViewFamily, const TMap<ULocalPlayer*, FSceneView*>& PlayerViewMap) override;
    virtual void Draw(FViewport* InViewport, FCanvas* SceneCanvas) override;
    virtual bool InputKey(const FInputKeyEventArgs& EventArgs) override;
    virtual void LostFocus(FViewport* InViewport) override;
    virtual void DetachViewportClient() override;

private:
    TSharedPtr<FFieldShift> Shift;
};
