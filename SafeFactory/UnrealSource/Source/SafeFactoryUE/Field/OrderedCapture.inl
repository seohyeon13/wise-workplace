// Pixel Capture's GPU fences can complete on different worker threads.
// Preserve submission order without waiting for the GPU on the render thread.
#include "IPixelStreaming2Module.h"
#include "PixelCaptureBufferFormat.h"
#include "PixelCaptureCapturerRHI.h"
#include "PixelCaptureInputFrameRHI.h"
#include "PixelCaptureOutputFrameRHI.h"
#include "Containers/Ticker.h"
#include "Misc/ScopeLock.h"
#include <atomic>

namespace FieldVideo
{
class FOrderedCapture final : public IPixelStreaming2VideoProducer, public TSharedFromThis<FOrderedCapture>
{
    struct FLane
    {
        TSharedPtr<FPixelCaptureCapturerRHI> Copy;
        FIntPoint Size = FIntPoint::ZeroValue;
        std::atomic<bool> Pending{false};
        uint64 Serial = 0;
    };

    TSharedPtr<IPixelStreaming2VideoProducer> Source;
    static constexpr int32 MaxPending = 2;
    FLane Lanes[MaxPending];
    uint64 Submitted = 0;
    std::atomic<bool> RenewPools{false};
    FCriticalSection PublishLock;
    uint64 Published = 0;
    uint32 OutOfOrder = 0;
    TArray<TSharedPtr<FPixelCaptureOutputFrameRHI>> Held;

    // The back buffer submits on the render thread. Each lane has its own
    // output pool and at most one copy pending on its GPU fence.
    void Submit(const IPixelCaptureInputFrame& Input)
    {
        if (Input.GetType() != PixelCaptureBufferFormat::FORMAT_RHI || IsEngineExitRequested()) return;
        const FIntPoint Size(Input.GetWidth(), Input.GetHeight());
        if (Size.X <= 0 || Size.Y <= 0) return;
        // A stalled consumer can keep old textures across a reconnect.
        // Retire both pools together after their last fence. In-use textures
        // remain alive via the consumer's own RHI references.
        if (RenewPools.load())
        {
            for (const auto& Lane : Lanes) if (Lane.Pending.load()) return;
            FScopeLock Lock(&PublishLock);
            for (auto& Lane : Lanes) Lane.Copy.Reset();
            Held.Reset();
            RenewPools.store(false);
        }
        for (int32 Index = 0; Index < MaxPending; ++Index)
        {
            auto& Lane = Lanes[Index];
            if (Lane.Pending.exchange(true)) continue;
            if (!Lane.Copy || Lane.Size != Size)
            {
                Lane.Size = Size;
                Lane.Copy = FPixelCaptureCapturerRHI::Create({ .OutputResolution = Size, .bIsSRGB = false });
                Lane.Copy->OnComplete.AddSP(AsShared(), &FOrderedCapture::Finish, Index);
            }
            Lane.Serial = ++Submitted;
            Lane.Copy->Capture(Input);
            return;
        }
        // Both GPU copies are still outstanding. Skip this input instead of
        // growing a queue that would add latency to the player's controls.
    }

    void Finish(int32 Index)
    {
        auto& Lane = Lanes[Index];
        const uint64 Serial = Lane.Serial;
        const auto Frame = StaticCastSharedPtr<FPixelCaptureOutputFrameRHI>(Lane.Copy->ReadOutput());
        // A later fence may signal first. Serialize the comparison and the
        // push so a slower completion cannot overwrite a newer picture.
        FScopeLock Lock(&PublishLock);
        if (Frame && Serial > Published && !IsEngineExitRequested())
        {
            // Keep each copy out of its pool while the downstream no-copy
            // layer holds the texture. GetFrameTexture returns one local ref.
            Held.RemoveAllSwap([](const TSharedPtr<FPixelCaptureOutputFrameRHI>& Old)
            {
                const auto Texture = Old->GetFrameTexture();
                return !Texture || Texture->GetRefCount() == 2;
            }, EAllowShrinking::No);
            // The one-player stream normally keeps four textures alive.
            Held.Add(Frame);
            Published = Serial;
            PushFrame(FPixelCaptureInputFrameRHI(Frame->GetFrameTexture()));
            if (Held.Num() >= 8) RenewPools.store(true);
        }
        else if (Frame && Serial <= Published)
        {
            ++OutOfOrder;
            if (OutOfOrder == 1 || OutOfOrder % 100 == 0)
                UE_LOG(LogTemp, Display, TEXT("SF_CAPTURE stale=%u skipped=%llu latest=%llu"), OutOfOrder, Serial, Published);
        }
        Lane.Pending.store(false);
    }

public:
    virtual EVideoProducerCapabilities GetCapabilities() override
    {
        return EVideoProducerCapabilities::ProducesPreprocessedFrames;
    }
    virtual FString ToString() override { return TEXT("SafeFactory ordered GPU capture"); }

    static bool Attach(float)
    {
        if (!IPixelStreaming2Module::IsAvailable() || IsEngineExitRequested()) return false;
        auto& Module = IPixelStreaming2Module::Get();
        if (!Module.IsReady()) return true;
        if (!FQuickSync::WasProbeSuccessful()) return false;
        const auto Streamer = Module.FindStreamer(Module.GetDefaultStreamerID());
        if (!Streamer) return false;
        const auto BackBuffer = Streamer->GetVideoProducer().Pin();
        if (!BackBuffer || BackBuffer->GetCapabilities() != EVideoProducerCapabilities::Default) return false;
        auto Ordered = MakeShared<FOrderedCapture>();
        Ordered->Source = BackBuffer;
        Streamer->SetVideoProducer(Ordered);
        BackBuffer->OnFramePushed.AddSP(Ordered, &FOrderedCapture::Submit);
        UE_LOG(LogTemp, Display, TEXT("SF_CAPTURE ordered GPU output"));
        return false;
    }
};
}
