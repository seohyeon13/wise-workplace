// Local WebRTC video on Intel D3D11. The encoder gets Pixel Capture's
// shared texture, with no RGB readback or software RGB -> I420 conversion.
// AVCodecs' standard RHI wrapper owns the capture frame for SendFrame().
#include "CoreMinimal.h"
#include "CoreUObject.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Video/Encoders/Configs/VideoEncoderConfigH264.h"
#include "Video/Resources/D3D/VideoResourceD3D.h"
THIRD_PARTY_INCLUDES_START
#include "Windows/AllowWindowsPlatformTypes.h"
#include <d3d11_4.h>
#include <wrl/client.h>
#include <icodecapi.h>
#include <atomic>
#include <chrono>
#include <vector>
THIRD_PARTY_INCLUDES_END

namespace FieldVideo
{
using Microsoft::WRL::ComPtr;

struct FComScope
{
    const HRESULT Code = CoInitializeEx(nullptr, COINIT_MULTITHREADED);
    ~FComScope() { if (SUCCEEDED(Code)) CoUninitialize(); }
    bool Ready() const { return SUCCEEDED(Code) || Code == RPC_E_CHANGED_MODE; }
};

#define FIELD_CHECK_HR(Op) do { const HRESULT Result_ = (Op); if (FAILED(Result_)) return Result_; } while (false)

// Keep transforms and outstanding samples bounded even if a driver stops
// delivering output events. The input is never copied through system memory.
struct FEncoder
{
    ComPtr<ID3D11Device> Device;
    ComPtr<ID3D11DeviceContext> Context;
    ComPtr<ID3D11VideoProcessorEnumerator> Modes;
    ComPtr<ID3D11VideoProcessor> Processor;
    ComPtr<ID3D11VideoDevice> VideoDevice;
    ComPtr<ID3D11VideoContext> VideoContext;
    ComPtr<IMFDXGIDeviceManager> Manager;
    ComPtr<IMFActivate> Activation;
    ComPtr<IMFTransform> Transform;
    ComPtr<IMFMediaEventGenerator> Events;
    ComPtr<ICodecAPI> Control;
    D3D11_VIDEO_PROCESSOR_INPUT_VIEW_DESC InputViewDesc{};
    struct FSurface
    {
        ComPtr<ID3D11Texture2D> NV12;
        ComPtr<ID3D11VideoProcessorOutputView> Output;
    } Pool[4];
    struct FImport
    {
        HANDLE Handle = nullptr;
        ComPtr<ID3D11VideoProcessorInputView> View;
    } Imports[8];
    UINT Width = 0, Height = 0, Rate = 0, Bitrate = 0, Queue = 0, Credit = 0;
    UINT64 Counter = 0;
    bool PlatformStarted = false;

    // The MFT and the video processor may use the immediate context from
    // different threads. Never change threading policy on Unreal's device.
    HRESULT SetupDevice(ID3D11Texture2D* Source)
    {
        ComPtr<ID3D11Device> GameDevice;
        Source->GetDevice(&GameDevice);
        ComPtr<IDXGIDevice> Graphics;
        FIELD_CHECK_HR(GameDevice.As(&Graphics));
        ComPtr<IDXGIAdapter> Adapter;
        FIELD_CHECK_HR(Graphics->GetAdapter(&Adapter));
        DXGI_ADAPTER_DESC Info{};
        FIELD_CHECK_HR(Adapter->GetDesc(&Info));
        if (Info.VendorId != 0x8086) return E_NOINTERFACE;
        D3D_FEATURE_LEVEL Level;
        FIELD_CHECK_HR(D3D11CreateDevice(Adapter.Get(), D3D_DRIVER_TYPE_UNKNOWN, nullptr,
             D3D11_CREATE_DEVICE_VIDEO_SUPPORT | D3D11_CREATE_DEVICE_BGRA_SUPPORT, nullptr, 0,
             D3D11_SDK_VERSION, &Device, &Level, &Context));
        ComPtr<ID3D11Multithread> Threads;
        FIELD_CHECK_HR(Device.As(&Threads));
        Threads->SetMultithreadProtected(TRUE);
        FIELD_CHECK_HR(Device.As(&VideoDevice));
        FIELD_CHECK_HR(Context.As(&VideoContext));
        UINT Token = 0;
        FIELD_CHECK_HR(MFCreateDXGIDeviceManager(&Token, &Manager));
        FIELD_CHECK_HR(Manager->ResetDevice(Device.Get(), Token));
        return S_OK;
    }

    HRESULT SetupVideo()
    {
        D3D11_VIDEO_PROCESSOR_CONTENT_DESC Description{};
        Description.InputFrameFormat = D3D11_VIDEO_FRAME_FORMAT_PROGRESSIVE;
        Description.InputFrameRate = { Rate, 1 };
        Description.OutputFrameRate = { Rate, 1 };
        Description.InputWidth = Description.OutputWidth = Width;
        Description.InputHeight = Description.OutputHeight = Height;
        Description.Usage = D3D11_VIDEO_USAGE_PLAYBACK_NORMAL;
        FIELD_CHECK_HR(VideoDevice->CreateVideoProcessorEnumerator(&Description, &Modes));
        FIELD_CHECK_HR(VideoDevice->CreateVideoProcessor(Modes.Get(), 0, &Processor));
        VideoContext->VideoProcessorSetStreamFrameFormat(Processor.Get(), 0, D3D11_VIDEO_FRAME_FORMAT_PROGRESSIVE);
        VideoContext->VideoProcessorSetStreamAutoProcessingMode(Processor.Get(), 0, FALSE);
        ComPtr<ID3D11VideoContext1> V1;
        FIELD_CHECK_HR(VideoContext.As(&V1));
        V1->VideoProcessorSetStreamColorSpace1(Processor.Get(), 0, DXGI_COLOR_SPACE_RGB_FULL_G22_NONE_P709);
        V1->VideoProcessorSetOutputColorSpace1(Processor.Get(), DXGI_COLOR_SPACE_YCBCR_STUDIO_G22_LEFT_P709);
        D3D11_TEXTURE2D_DESC Tex{};
        Tex.Width = Width;
        Tex.Height = Height;
        Tex.MipLevels = Tex.ArraySize = Tex.SampleDesc.Count = 1;
        InputViewDesc.ViewDimension = D3D11_VPIV_DIMENSION_TEXTURE2D;
        D3D11_VIDEO_PROCESSOR_OUTPUT_VIEW_DESC Out{};
        Out.ViewDimension = D3D11_VPOV_DIMENSION_TEXTURE2D;
        Tex.Format = DXGI_FORMAT_NV12;
        Tex.BindFlags = D3D11_BIND_RENDER_TARGET;
        for (auto& Surface : Pool)
        {
            FIELD_CHECK_HR(Device->CreateTexture2D(&Tex, nullptr, &Surface.NV12));
            FIELD_CHECK_HR(VideoDevice->CreateVideoProcessorOutputView(Surface.NV12.Get(), Modes.Get(), &Out, &Surface.Output));
        }
        return S_OK;
    }

    HRESULT Blit(ID3D11Texture2D* Source, FSurface& Surface)
    {
        ComPtr<IDXGIResource> Resource;
        FIELD_CHECK_HR(Source->QueryInterface(IID_PPV_ARGS(&Resource)));
        HANDLE Shared = nullptr;
        FIELD_CHECK_HR(Resource->GetSharedHandle(&Shared));
        if (!Shared) return E_HANDLE;
        FImport* Import = nullptr;
        for (auto& Item : Imports)
        {
            if (Shared == Item.Handle) { Import = &Item; break; }
        }
        if (!Import)
        {
            Import = &Imports[Counter % 8];
            ComPtr<ID3D11Texture2D> Texture;
            FIELD_CHECK_HR(Device->OpenSharedResource(Shared, IID_PPV_ARGS(&Texture)));
            Import->View.Reset();
            Import->Handle = nullptr;
            FIELD_CHECK_HR(VideoDevice->CreateVideoProcessorInputView(Texture.Get(), Modes.Get(), &InputViewDesc, &Import->View));
            Import->Handle = Shared;
        }
        D3D11_VIDEO_PROCESSOR_STREAM Stream{};
        Stream.Enable = TRUE;
        Stream.pInputSurface = Import->View.Get();
        FIELD_CHECK_HR(VideoContext->VideoProcessorBlt(Processor.Get(), Surface.Output.Get(), static_cast<UINT>(Counter), 1, &Stream));
        Context->Flush();
        return S_OK;
    }

    HRESULT Option(const GUID& Key, ULONG Value, bool Boolean = false)
    {
        VARIANT Data{};
        Data.vt = Boolean ? VT_BOOL : VT_UI4;
        if (Boolean) Data.boolVal = Value ? VARIANT_TRUE : VARIANT_FALSE;
        else Data.ulVal = Value;
        return Control->SetValue(&Key, &Data);
    }

    HRESULT Format(bool Output, IMFMediaType** Result)
    {
        ComPtr<IMFMediaType> Type;
        FIELD_CHECK_HR(MFCreateMediaType(&Type));
        FIELD_CHECK_HR(Type->SetGUID(MF_MT_MAJOR_TYPE, MFMediaType_Video));
        FIELD_CHECK_HR(Type->SetGUID(MF_MT_SUBTYPE, Output ? MFVideoFormat_H264 : MFVideoFormat_NV12));
        FIELD_CHECK_HR(Type->SetUINT32(MF_MT_INTERLACE_MODE, MFVideoInterlace_Progressive));
        FIELD_CHECK_HR(MFSetAttributeSize(Type.Get(), MF_MT_FRAME_SIZE, Width, Height));
        FIELD_CHECK_HR(MFSetAttributeRatio(Type.Get(), MF_MT_FRAME_RATE, Rate, 1));
        FIELD_CHECK_HR(MFSetAttributeRatio(Type.Get(), MF_MT_PIXEL_ASPECT_RATIO, 1, 1));
        Type->SetUINT32(MF_MT_VIDEO_PRIMARIES, MFVideoPrimaries_BT709);
        Type->SetUINT32(MF_MT_TRANSFER_FUNCTION, MFVideoTransFunc_709);
        Type->SetUINT32(MF_MT_YUV_MATRIX, MFVideoTransferMatrix_BT709);
        Type->SetUINT32(MF_MT_VIDEO_NOMINAL_RANGE, MFNominalRange_16_235);
        if (Output)
        {
            FIELD_CHECK_HR(Type->SetUINT32(MF_MT_AVG_BITRATE, Bitrate));
            FIELD_CHECK_HR(Type->SetUINT32(MF_MT_MPEG2_PROFILE, eAVEncH264VProfile_Base));
        }
        *Result = Type.Detach();
        return S_OK;
    }


    HRESULT Open(ID3D11Texture2D* Source, UINT Fps, UINT Bits)
    {
        D3D11_TEXTURE2D_DESC Desc{};
        Source->GetDesc(&Desc);
        Width = Desc.Width;
        Height = Desc.Height;
        Rate = Fps;
        Bitrate = Bits;
        if (!Width || !Height || ((Width | Height) & 1) || !Fps) return E_INVALIDARG;
        FIELD_CHECK_HR(MFStartup(MF_VERSION, MFSTARTUP_LITE));
        PlatformStarted = true;
        FIELD_CHECK_HR(SetupDevice(Source));
        FIELD_CHECK_HR(SetupVideo());

        MFT_REGISTER_TYPE_INFO From{MFMediaType_Video, MFVideoFormat_NV12};
        MFT_REGISTER_TYPE_INFO To{MFMediaType_Video, MFVideoFormat_H264};
        IMFActivate** List = nullptr;
        UINT32 Count = 0;
        FIELD_CHECK_HR(MFTEnumEx(MFT_CATEGORY_VIDEO_ENCODER, MFT_ENUM_FLAG_HARDWARE | MFT_ENUM_FLAG_SORTANDFILTER,
                         &From, &To, &List, &Count));
        for (UINT32 i = 0; i < Count; ++i)
        {
            wchar_t Vendor[64]{};
            if (!Transform && SUCCEEDED(List[i]->GetString(MFT_ENUM_HARDWARE_VENDOR_ID_Attribute, Vendor, 64, nullptr))
                && _wcsicmp(Vendor, L"VEN_8086") == 0 && SUCCEEDED(List[i]->ActivateObject(IID_PPV_ARGS(&Transform))))
                Activation = List[i];
            List[i]->Release();
        }
        CoTaskMemFree(List);
        if (!Transform) return MF_E_TOPO_CODEC_NOT_FOUND;
        ComPtr<IMFAttributes> Attr;
        FIELD_CHECK_HR(Transform->GetAttributes(&Attr));
        FIELD_CHECK_HR(Attr->SetUINT32(MF_TRANSFORM_ASYNC_UNLOCK, TRUE));
        Attr->SetUINT32(MF_LOW_LATENCY, TRUE);
        if (!MFGetAttributeUINT32(Attr.Get(), MF_SA_D3D11_AWARE, 0)) return E_NOINTERFACE;
        FIELD_CHECK_HR(Transform.As(&Events));
        FIELD_CHECK_HR(Transform.As(&Control));
        FIELD_CHECK_HR(Transform->ProcessMessage(MFT_MESSAGE_SET_D3D_MANAGER, reinterpret_cast<ULONG_PTR>(Manager.Get())));
        Option(CODECAPI_AVLowLatencyMode, TRUE, true);
        Option(CODECAPI_AVScenarioInfo, eAVScenarioInfo_DisplayRemoting);
        Option(CODECAPI_AVEncCommonRateControlMode, eAVEncCommonRateControlMode_CBR);
        Option(CODECAPI_AVEncMPVDefaultBPictureCount, 0);
        Option(CODECAPI_AVEncMPVGOPSize, Rate * 2);
        Option(CODECAPI_AVEncCommonMeanBitRate, Bitrate);
        Option(CODECAPI_AVEncCommonQualityVsSpeed, 80);
        ComPtr<IMFMediaType> In, Out;
        FIELD_CHECK_HR(Format(true, &Out));
        FIELD_CHECK_HR(Transform->SetOutputType(0, Out.Get(), 0));
        FIELD_CHECK_HR(Format(false, &In));
        FIELD_CHECK_HR(Transform->SetInputType(0, In.Get(), 0));
        MFT_OUTPUT_STREAM_INFO Stream{};
        FIELD_CHECK_HR(Transform->GetOutputStreamInfo(0,&Stream));
        if (!(Stream.dwFlags & MFT_OUTPUT_STREAM_PROVIDES_SAMPLES)) return E_NOTIMPL;
        FIELD_CHECK_HR(Transform->ProcessMessage(MFT_MESSAGE_NOTIFY_BEGIN_STREAMING, 0));
        FIELD_CHECK_HR(Transform->ProcessMessage(MFT_MESSAGE_NOTIFY_START_OF_STREAM, 0));
        return S_OK;
    }

    HRESULT Output(std::vector<uint8_t>& Packet, bool& Key)
    {
        MFT_OUTPUT_DATA_BUFFER Buffer{};
        DWORD Status = 0;
        HRESULT Hr = Transform->ProcessOutput(0, 1, &Buffer, &Status);
        if (Buffer.pEvents) Buffer.pEvents->Release();
        ComPtr<IMFSample> Sample;
        Sample.Attach(Buffer.pSample);
        if (Hr == MF_E_TRANSFORM_STREAM_CHANGE)
        {
            ComPtr<IMFMediaType> Type;
            FIELD_CHECK_HR(Transform->GetOutputAvailableType(0, 0, &Type));
            FIELD_CHECK_HR(Transform->SetOutputType(0, Type.Get(), 0));
            return S_FALSE;
        }
        if (Hr == MF_E_TRANSFORM_NEED_MORE_INPUT) return S_FALSE;
        FIELD_CHECK_HR(Hr);
        if (!Sample) return E_UNEXPECTED;
        if (Queue) --Queue;
        ComPtr<IMFMediaBuffer> Bytes;
        FIELD_CHECK_HR(Sample->ConvertToContiguousBuffer(&Bytes));
        BYTE* Data = nullptr;
        DWORD Size = 0;
        FIELD_CHECK_HR(Bytes->Lock(&Data, nullptr, &Size));
        if (Size) Packet.assign(Data, Data + Size);
        Bytes->Unlock();
        Key = MFGetAttributeUINT32(Sample.Get(), MFSampleExtension_CleanPoint, 0) != 0;
        return S_OK;
    }

    // The Intel hardware MFT is asynchronous. Use its actual input credits
    // and return at most one access unit for this WebRTC timestamp. Only the
    // encoder worker waits. The game and render threads never enter this loop.
    HRESULT Pump(std::vector<uint8_t>& Packet, bool& Key, bool NeedCredit, DWORD Wait)
    {
        const auto End = std::chrono::steady_clock::now() + std::chrono::milliseconds(Wait);
        for (int i = 0; i < 128; ++i)
        {
            if ((NeedCredit && Credit) || !Packet.empty()) return S_OK;
            ComPtr<IMFMediaEvent> Event;
            HRESULT Hr = Events->GetEvent(MF_EVENT_FLAG_NO_WAIT, &Event);
            if (Hr == MF_E_NO_EVENTS_AVAILABLE)
            {
                if (std::chrono::steady_clock::now() >= End) return S_FALSE;
                Sleep(1);
                continue;
            }
            FIELD_CHECK_HR(Hr);
            MediaEventType Kind;
            FIELD_CHECK_HR(Event->GetType(&Kind));
            FIELD_CHECK_HR(Event->GetStatus(&Hr));
            FIELD_CHECK_HR(Hr);
            if (Kind == METransformNeedInput) ++Credit;
            if (Kind == METransformHaveOutput) FIELD_CHECK_HR(Output(Packet, Key));
        }
        return S_FALSE;
    }


    HRESULT Frame(ID3D11Texture2D* Source, bool Force, std::vector<uint8_t>& Packet, bool& Key)
    {
        Packet.clear();
        FIELD_CHECK_HR(Pump(Packet, Key, true, Counter ? 6 : 300));
        if (Credit && Queue < 3)
        {
            auto& Surface = Pool[Counter % 4];
            FIELD_CHECK_HR(Blit(Source, Surface));
            ComPtr<IMFMediaBuffer> Pixels;
            FIELD_CHECK_HR(MFCreateDXGISurfaceBuffer(__uuidof(ID3D11Texture2D), Surface.NV12.Get(), 0, FALSE, &Pixels));
            ComPtr<IMFSample> Sample;
            FIELD_CHECK_HR(MFCreateSample(&Sample));
            FIELD_CHECK_HR(Sample->AddBuffer(Pixels.Get()));
            FIELD_CHECK_HR(Sample->SetSampleTime(10000000LL * Counter / Rate));
            FIELD_CHECK_HR(Sample->SetSampleDuration(10000000LL / Rate));
            if (Force) Option(CODECAPI_AVEncVideoForceKeyFrame, 1);
            FIELD_CHECK_HR(Transform->ProcessInput(0, Sample.Get(), 0));
            --Credit;
            ++Queue;
            ++Counter;
        }
        if (Packet.empty()) FIELD_CHECK_HR(Pump(Packet, Key, false, Counter == 1 ? 160 : 16));
        return Packet.empty() ? S_FALSE : S_OK;
    }

    ~FEncoder()
    {
        if (Transform)
        {
            Transform->ProcessMessage(MFT_MESSAGE_COMMAND_FLUSH, 0);
            Transform->ProcessMessage(MFT_MESSAGE_NOTIFY_END_STREAMING, 0);
        }
        Control.Reset();
        Events.Reset();
        Transform.Reset();
        if (Activation) Activation->ShutdownObject();
        Activation.Reset();
        Manager.Reset();
        if (PlatformStarted) MFShutdown();
    }
};
#undef FIELD_CHECK_HR

// The AVCodecs wrapper is shared by all Pixel Streaming peers. Only the
// academy launcher requests this path. A negative preflight leaves UE's
// existing encoders and the built-in VP8 fallback in charge of negotiation.
class FQuickSync final : public TVideoEncoder<FVideoResourceD3D11, FVideoEncoderConfigH264>
{
    using FBase = TVideoEncoder<FVideoResourceD3D11, FVideoEncoderConfigH264>;
    TUniquePtr<FEncoder> Stream;
    std::vector<uint8_t> Data;
    TOptional<FVideoPacket> Packet;
    uint32 FrameIndex = 0;
    uint32 Late = 0;
    bool bOpen = false;
    inline static std::atomic<bool> ProbeSucceeded{false};
    bool bRequestKey = false;
    double RetryAt = 0;

    // Rate control must budget each frame against the game's cadence,
    // not WebRTC's higher admission limit. Older launchers still use 30.
    static uint32 CaptureRate()
    {
        int32 Value=30;
        FParse::Value(FCommandLine::Get(), TEXT("FieldVideoRate="), Value);
        return static_cast<uint32>(FMath::Clamp(Value, 24, 60));
    }

    static bool Probe(ID3D11Device* Game)
    {
        ComPtr<IDXGIDevice> Dxgi;
        ComPtr<IDXGIAdapter> Adapter;
        DXGI_ADAPTER_DESC Info{};
        if (FAILED(Game->QueryInterface(IID_PPV_ARGS(&Dxgi))) || FAILED(Dxgi->GetAdapter(&Adapter))
            || FAILED(Adapter->GetDesc(&Info)) || Info.VendorId != 0x8086) return false;
        FComScope Com;
        if (!Com.Ready()) return false;
        D3D11_TEXTURE2D_DESC Desc{};
        int32 W = 0, H = 0;
        FParse::Value(FCommandLine::Get(), TEXT("ResX="), W);
        FParse::Value(FCommandLine::Get(), TEXT("ResY="), H);
        if (W < 320 || W > 1920 || H < 180 || H > 1080 || ((W|H)&1)) return false;
        Desc.Width = W;
        Desc.Height = H;
        Desc.MipLevels = Desc.SampleDesc.Count = Desc.ArraySize = 1;
        Desc.Format = DXGI_FORMAT_B8G8R8A8_UNORM;
        Desc.MiscFlags = D3D11_RESOURCE_MISC_SHARED;
        Desc.BindFlags = D3D11_BIND_SHADER_RESOURCE | D3D11_BIND_RENDER_TARGET;
        TArray<uint32> Pixels;
        Pixels.AddZeroed(W*H);
        D3D11_SUBRESOURCE_DATA Initial{ Pixels.GetData(), Desc.Width * 4u, Desc.Width * Desc.Height * 4u };
        ComPtr<ID3D11Texture2D> Texture;
        if (FAILED(Game->CreateTexture2D(&Desc, &Initial, &Texture))) return false;
        FEncoder ProbeStream;
        if (FAILED(ProbeStream.Open(Texture.Get(), CaptureRate(), 8000000))) return false;
        bool bKey = false;
        std::vector<uint8_t> Output;
        return ProbeStream.Frame(Texture.Get(), true, Output, bKey) == S_OK && bKey
            && Output.size() > 5 && Output[0] == 0 && Output[1] == 0 && (Output[2] == 1 || (Output[2] == 0 && Output[3] == 1));
    }

public:
    static bool WasProbeSuccessful() { return ProbeSucceeded.load(); }

    static bool Available(TSharedRef<FAVDevice> const& Hardware, TSharedRef<FAVInstance> const&)
    {
        if (!Hardware->HasContext<FVideoContextD3D11>()) return false;
        const auto& Context = Hardware->GetContext<FVideoContextD3D11>();
        if (!Context.IsValid() || !Context->Device) return false;
        static const bool bSupported = [&] {
            const bool Supported = Probe(Context->Device.GetReference());
            ProbeSucceeded.store(Supported);
            UE_LOG(LogTemp, Display, TEXT("SF_INTEL_VIDEO ready=%d"), Supported ? 1 : 0);
            return Supported;
        }();
        return bSupported;
    }

    virtual ~FQuickSync() override { Close(); }
    virtual bool IsOpen() const override { return bOpen; }

    virtual FAVResult Open(TSharedRef<FAVDevice> const& NewDevice, TSharedRef<FAVInstance> const& NewInstance) override
    {
        Close();
        const FAVResult Init = FBase::Open(NewDevice, NewInstance);
        bOpen = Init.IsSuccess();
        return Init;
    }

    virtual void Close() override
    {
        FComScope Com;
        Stream.Reset();
        Packet.Reset();
        FrameIndex = Late = 0;
        RetryAt = 0;
        bRequestKey = bOpen = false;
    }

    FAVResult ResetStream(HRESULT Reason)
    {
        UE_LOG(LogTemp, Warning, TEXT("SF_INTEL_VIDEO reset=0x%08x"), static_cast<uint32>(Reason));
        Stream.Reset();
        RetryAt = FPlatformTime::Seconds() + 0.5;
        Late = 0;
        bRequestKey = true;
        return EAVResult::PendingInput;
    }

    virtual FAVResult SendFrame(TSharedPtr<FVideoResourceD3D11> const& Resource, uint32 Timestamp, bool bForceKeyframe = false) override
    {
        FComScope Com;
        if (!Com.Ready() || !bOpen) return EAVResult::ErrorInvalidState;
        if (!Resource.IsValid())
        {
            Stream.Reset();
            return EAVResult::Success;
        }
        bRequestKey |= bForceKeyframe;
        if (!Stream && FPlatformTime::Seconds() < RetryAt) return EAVResult::PendingInput;
        ID3D11Texture2D* Texture = Resource->GetRaw().GetReference();
        if (!Texture) return EAVResult::PendingInput;
        D3D11_TEXTURE2D_DESC Desc{};
        Texture->GetDesc(&Desc);
        const auto& Config = GetPendingConfig();
        const uint32 Bits = static_cast<uint32>(FMath::Clamp(Config.TargetBitrate, 1500000, 21000000));
        if (!Stream || Desc.Width != Stream->Width || Desc.Height != Stream->Height)
        {
            Stream = MakeUnique<FEncoder>();
            const HRESULT Hr = Stream->Open(Texture, CaptureRate(), Bits);
            if (FAILED(Hr)) return ResetStream(Hr);
            bRequestKey = true;
        }

        // Avoid reprogramming the rate controller for small bandwidth estimates.
        if ((Bits > Stream->Bitrate * 11 / 10 || Bits < Stream->Bitrate * 9 / 10) && FrameIndex % 15 == 0)
        {
            if (SUCCEEDED(Stream->Option(CODECAPI_AVEncCommonMeanBitRate, Bits))) Stream->Bitrate = Bits;
        }
        bool bKey = false;
        const HRESULT Hr = Stream->Frame(Texture, bRequestKey, Data, bKey);
        if (FAILED(Hr)) return ResetStream(Hr);
        if (Data.empty())
        {
            if (++Late >= 12) return ResetStream(MF_E_NOTACCEPTING);
            return EAVResult::PendingInput;
        }
        if (bKey) bRequestKey = false;
        Late = 0;
        TSharedPtr<uint8> Compressed(static_cast<uint8*>(FMemory::Malloc(Data.size())), [](uint8* Bytes){ FMemory::Free(Bytes); });
        FMemory::Memcpy(Compressed.Get(), Data.data(), Data.size());
        Packet.Emplace(Compressed, Data.size(), Timestamp, ++FrameIndex, MAX_uint32, bKey);
        if (FrameIndex == 1)
        {
            UE_LOG(LogTemp, Display, TEXT("SF_INTEL_VIDEO H264 %ux%u key=%d rate=%u"), Desc.Width, Desc.Height, bKey ? 1 : 0, Stream->Rate);
        }
        return EAVResult::Success;
    }

    virtual FAVResult ReceivePacket(FVideoPacket& Out) override
    {
        if (!Packet.IsSet()) return EAVResult::PendingInput;
        Out = MoveTemp(Packet.GetValue());
        Packet.Reset();
        return EAVResult::Success;
    }
};
}
#include "Windows/HideWindowsPlatformTypes.h"
