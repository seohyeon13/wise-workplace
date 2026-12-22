// Visuals, training and input share the real player and its existing pose graph.
// The workspace keeps its original Blueprint walkthrough as the default start.
#include "FieldViewportClient.h"
#include "Engine/Canvas.h"
#include "GenericPlatform/GenericPlatformInputDeviceMapper.h"
#include "SceneView.h"
#include "Animation/SkeletalMeshActor.h"
#include "Rendering/SkeletalMeshRenderData.h"
#include "CanvasTypes.h"
#include "CanvasItem.h"
#include "GlobalRenderResources.h"
#include "Engine/World.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/GameInstance.h"
#include "Engine/LocalPlayer.h"
#include "RHICommandList.h"
#include "Engine/Texture2D.h"
#include "TextureResource.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/HUD.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/SpringArmComponent.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "CollisionShape.h"
#include "Components/StaticMeshComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/AudioComponent.h"
#include "Animation/AnimSequence.h"
#include "Animation/AnimInstance.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
#include "Sound/SoundWaveProcedural.h"
#include "Sound/SoundWave.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "ReferenceSkeleton.h"
#include "HAL/FileManager.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Serialization/JsonReader.h"
#include "Dom/JsonObject.h"
#include "Misc/CommandLine.h"
#include "Misc/Paths.h"
#include "Misc/FileHelper.h"
#include "Math/Float16.h"
#include "ImageUtils.h"
#include "InputCoreTypes.h"
#include "UnrealClient.h"
#include "UObject/StrongObjectPtr.h"
#include "UObject/UnrealType.h"
#include "Misc/App.h"
#include "Misc/Crc.h"
#include "Misc/Compression.h"
#include "PixelFormat.h"
#include "Framework/Application/SlateApplication.h"
#include "Fonts/FontMeasure.h"
#include "Fonts/CompositeFont.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "Widgets/SBoxPanel.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SLeafWidget.h"
#include "Rendering/DrawElements.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Layout/SBox.h"
#include "Widgets/Layout/SScaleBox.h"
#include "Widgets/Layout/SScrollBox.h"
#include "Widgets/Input/SEditableText.h"
#include "Widgets/Input/SButton.h"
#include "Widgets/Text/STextBlock.h"

#include <algorithm>

#include "Field/Library.inl"
#include "Field/Site.inl"
#include "Field/Exam.inl"
#include "Field/Navigation.inl"
#include "Field/Canvas.inl"
#include "Field/CutBase.inl"
#include "Field/Works.inl"
#include "Field/Acoustics.inl"
#include "Field/Encounter.inl"
#include "Field/Play.inl"
#include "Field/Scenery.inl"

UFieldCameraAxis::UFieldCameraAxis()
{
    PrimaryComponentTick.bCanEverTick=true;
    PrimaryComponentTick.TickGroup=TG_PostPhysics;
}

void UFieldCameraAxis::Bind(USpringArmComponent* ViewArm)
{
    Arm=ViewArm;
    RegisterComponent();
    AddTickPrerequisiteActor(GetOwner());
    ViewArm->AddTickPrerequisiteComponent(this);
}

void UFieldCameraAxis::TickComponent(float DeltaTime,ELevelTick TickType,FActorComponentTickFunction* Tick)
{
    Super::TickComponent(DeltaTime,TickType,Tick);
    if(auto* boom=Arm.Get())boom->SocketOffset.Y=0.;
}

FPrimitiveSceneProxy* UFieldBackdropMesh::CreateSceneProxy()
{
    if(ArchivePath.IsEmpty()||GetNumSections()==0)return Super::CreateSceneProxy();
    if(GetProcMeshSection(0)->ProcVertexBuffer.IsEmpty()){
        TUniquePtr<FArchive> file(IFileManager::Get().CreateFileReader(*ArchivePath));
        if(!file||StartByte<4||ByteCount<12||StartByte+ByteCount>file->TotalSize())return nullptr;
        file->Seek(StartByte);
        const int32 count=GetNumSections();
        TArray<FProcMeshSection> decoded;
        decoded.SetNum(count);
        {
            int32 stored=0;
            *file<<stored;
            if(stored!=count)return nullptr;
            TArray<SF::PackedVertex> raw;
            for(int j=0;j<count;++j){
                int32 slot=0;
                if(!SF::Site::ReadSection(*file,StartByte+ByteCount,SlotCount,raw,slot,decoded[j])){
                    UE_LOG(LogTemp,Warning,TEXT("SF_BACKDROP_READ %s at %lld"),*ArchivePath,static_cast<long long>(StartByte));
                    return nullptr;
                }
            }
        }
        for(int j=0;j<count;++j){
            auto* section=GetProcMeshSection(j);
            section->ProcVertexBuffer=MoveTemp(decoded[j].ProcVertexBuffer);
            section->ProcIndexBuffer=MoveTemp(decoded[j].ProcIndexBuffer);
        }
    }
    // Both proxies own their upload data before returning. Keep the
    // bounds, materials and visibility for future registrations.
    static const bool compact=Arg(TEXT("FieldScenery"));
    auto* proxy=compact?new SF::FBackdropProxy(this):Super::CreateSceneProxy();
    if(proxy){
        Triangles=0;
        ReleasedBytes=0;
        for(int j=0;j<GetNumSections();++j){
            auto* section=GetProcMeshSection(j);
            Triangles+=section->ProcIndexBuffer.Num()/3;
            ReleasedBytes+=section->ProcVertexBuffer.GetAllocatedSize()+section->ProcIndexBuffer.GetAllocatedSize();
            section->ProcVertexBuffer.Empty();
            section->ProcIndexBuffer.Empty();
        }
    }
    return proxy;
}

void UFieldViewportClient::FinalizeViews(FSceneViewFamily* ViewFamily,const TMap<ULocalPlayer*, FSceneView*>& PlayerViewMap)
{
    Super::FinalizeViews(ViewFamily,PlayerViewMap);
    if(!Shift || !Shift->Live || !Shift->Area.Root || Shift->World.Get()!=GetWorld())return;
    static const bool fullScene=Arg(TEXT("FieldFullView"));
    for(const auto& pair:PlayerViewMap)if(pair.Value){
        if(!fullScene)Shift->Campus.CullView(*pair.Value);
    }
}

void UFieldViewportClient::Draw(FViewport* InViewport,FCanvas* SceneCanvas)
{
    // A full-screen cover is already drawn until the instructor session
    // starts. Let Slate and Pixel Capture present
    // that cover without rendering the hidden factory underneath it.
    static const bool academy=Arg(TEXT("FieldAcademy"));
    const bool covered=academy && (!Shift || !Shift->Live);
    const bool disabled=bDisableWorldRendering;
    if(covered)bDisableWorldRendering=true;
    Super::Draw(InViewport,SceneCanvas);
    if(covered)bDisableWorldRendering=disabled;
    UWorld* W = GetWorld();
    if (!SceneCanvas || !InViewport || !W || !W->IsGameWorld()) return;
    static const bool fieldStart=Arg(TEXT("FieldAcademy"))||Arg(TEXT("Exam"))||
        Arg(TEXT("Field"))||Arg(TEXT("FieldMenu"))||Arg(TEXT("Shipyard"));
    const FIntPoint Size=InViewport->GetSizeXY();
    auto cover=[&]{
        FCanvasTileItem tile(V2(0.,0.),V2(Size.X,Size.Y),Color(.003f,.009f,.010f,1.f));
        tile.BlendMode=SE_BLEND_Opaque;
        SceneCanvas->DrawItem(tile);
    };
    if (!W->GetFirstPlayerController() || !W->GetFirstPlayerController()->GetPawn()){
        if(fieldStart){cover();SceneCanvas->Flush_GameThread();}
        return;
    }
    APawn* pawn=W->GetFirstPlayerController()->GetPawn();
    if(CameraPawn.Get()!=pawn){
        CameraPawn=pawn;
        auto* arm=pawn->FindComponentByClass<USpringArmComponent>();
        if(arm&&arm->GetFName()==TEXT("ViewArm")&&!pawn->FindComponentByClass<UFieldCameraAxis>())
            NewObject<UFieldCameraAxis>(pawn)->Bind(arm);
    }
    if (!Shift || Shift->World.Get()!=W) {
        if(Shift){Shift->DetachPod();Shift->Mixer.Stop();}
        Shift = MakeShared<FFieldShift>();
        Shift->World = W;
        if(!OnOverrideInputAxis().IsBound()){
            OnOverrideInputAxis().BindWeakLambda(this,[this](FInputKeyEventArgs& e,float& raw,float& dt,int32& samples){
                return Shift&&Shift->World.Get()==GetWorld()&&Shift->FieldLook(e.Key,raw,dt,samples);
            });
        }
    }
    // Draw on the actual game target, including for screenshots and recordings.
    if(!Shift->Slate.IsValid())Shift->Slate.Reset(NewObject<UCanvas>(this));
    UCanvas* Canvas=Shift->Slate.Get();
    Canvas->Init(Size.X,Size.Y,nullptr,SceneCanvas);
    Canvas->Update();
    Shift->Tick(Canvas);
    if(fieldStart && Shift->HideInitialScene())cover();
    Canvas->Canvas=nullptr;
    SceneCanvas->Flush_GameThread();
}
bool UFieldViewportClient::InputKey(const FInputKeyEventArgs& EventArgs)
{
    if (Shift && Shift->Intercept(EventArgs.Key,EventArgs.Event)) return true;
    return Super::InputKey(EventArgs);
}
void UFieldViewportClient::LostFocus(FViewport* InViewport)
{
    if (Shift) Shift->LoseInput();
    Super::LostFocus(InViewport);
}
void UFieldViewportClient::DetachViewportClient()
{
    if(Shift){Shift->DetachPod();Shift->Mixer.Stop();}
    Shift.Reset();
    Super::DetachViewportClient();
}
