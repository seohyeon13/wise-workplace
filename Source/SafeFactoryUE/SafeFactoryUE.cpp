#include "Modules/ModuleManager.h"

#if PLATFORM_WINDOWS && UE_GAME
#include "Field/IntelVideo.inl"
#include "Field/OrderedCapture.inl"
#endif

class FSafeFactoryGameModule final : public FDefaultGameModuleImpl
{
public:
    virtual void StartupModule() override
    {
        FDefaultGameModuleImpl::StartupModule();
#if PLATFORM_WINDOWS && UE_GAME
        const TCHAR* Args = FCommandLine::Get();
        if (FParse::Param(Args, TEXT("FieldAcademy")) && FParse::Param(Args, TEXT("FieldIntelVideo"))
            && FParse::Param(Args, TEXT("d3d11")))
        {
            FVideoEncoder::Register<FieldVideo::FQuickSync, FVideoResourceD3D11, FVideoEncoderConfigH264>(
                &FieldVideo::FQuickSync::Available);
            FString Codec;
            if (FParse::Param(Args, TEXT("FieldOrderedVideo"))
                && FParse::Value(Args, TEXT("PixelStreamingEncoderCodec="), Codec)
                && Codec.Equals(TEXT("H264"), ESearchCase::IgnoreCase))
            {
                FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateStatic(&FieldVideo::FOrderedCapture::Attach));
            }
        }
#endif
    }
};

IMPLEMENT_PRIMARY_GAME_MODULE(FSafeFactoryGameModule, SafeFactoryUE, "SafeFactoryUE");
